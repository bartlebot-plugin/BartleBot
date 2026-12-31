#!/usr/bin/env python3
"""
md2docx.py — Convert legal markdown to a styled Word document.

Uses mistune for inline formatting (bold/italic delimiter pairing) and
python-docx for Word output. Handles legal-specific conventions:
Westlaw pinpoints, citation blanks, pilcrow/section markers, em/en dashes.

Also handles:
- Markdown tables -> Word tables (full borders, bolded shaded header row,
  header-row repeat across pages)
- Markdown footnotes [^n] -> proper Word footnotes (footnotes.xml)
- Smart curly quotes (straight -> curly)
- NULL-byte stripping (some Dropbox-saved files contain trailing padding)
- .dotx reference templates (rewrites content type for python-docx)

Usage:
    python md2docx.py input.md output.docx
    python md2docx.py input.md output.docx --reference reference.docx
    python md2docx.py input.md output.docx --reference template.dotx
    python md2docx.py input.md output.docx --keep-numbering
    python md2docx.py body.md out.docx --reference "<case>/templates/Shell.docx" \
        --case-no 1:26-cv-00001 --title "Jane Doe"
"""

import argparse
import copy
import re
import sys
import os
import zipfile

try:
    import mistune
except ImportError:
    sys.exit("Error: mistune not installed. Run: pip install mistune --break-system-packages")

try:
    from docx import Document
    from docx.shared import Pt, Inches, Emu
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.shared import RGBColor
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    from lxml import etree
except ImportError:
    sys.exit("Error: python-docx not installed. Run: pip install python-docx --break-system-packages")


# ---------------------------------------------------------------------------
# Pre-processing: escape legal patterns before markdown parsing
# ---------------------------------------------------------------------------

# Placeholders -- chosen to never appear in real legal text
_WESTLAW = "\x00WLSTAR"
_XREF    = "\x00XREF"
_LEGBLK  = "\x00LEGBLK"
_FN_MARK = "\x01FN{}\x01"      # wraps footnote-ref numbers after extraction
_FN_RE   = re.compile(r'\x01FN(\d+)\x01')

# OOXML namespace constants (used by footnote injection)
_W   = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
_R   = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
_XML = 'http://www.w3.org/XML/1998/namespace'


def preprocess(text):
    """Escape patterns that conflict with markdown syntax, then convert
    legal shorthand characters."""

    # 0. Word documents carry no links (conventions §32, 11/4/2026):
    #    Obsidian embeds are dropped; wikilinks keep only their visible text.
    #    ([text](path) links already reduce to their text in parse_inline.)
    text = re.sub(r'[ \t]?!\[\[[^\]\n]*\]\]', '', text)
    text = re.sub(r'\[\[([^\]|\n]+?)(?:\|([^\]\n]+))?\]\]',
                  lambda m: (m.group(2) or re.sub(r'\.md$', '',
                             m.group(1).split('#')[0].rsplit('/', 1)[-1])).strip(),
                  text)

    # 1. Escape Westlaw pinpoints: *7  *11  etc. -> placeholder + digits
    #    Must happen first so * isn't consumed as emphasis by mistune.
    text = re.sub(r'\*(\d)', _WESTLAW + r'\1', text)

    # 2. Escape cross-reference blanks: {__} -> placeholder
    text = text.replace('{__}', _XREF)

    # 3. Escape legal citation blanks: 3+ consecutive underscores -> placeholder
    text = re.sub(r'(_{3,})', lambda m: _LEGBLK + str(len(m.group(1))) + '\x00', text)

    # 4. Character conversions (order matters: --- before --)
    text = text.replace('{P}', '¶')       # pilcrow
    text = text.replace('{S}', '§')       # section
    text = text.replace('---', '—')       # em dash
    text = text.replace('--',  '–')       # en dash

    # 5. Em dashes never take surrounding spaces (firm style / CMOS).
    text = re.sub(r'(?<=\S)[ \t]*—[ \t]*(?=\S)', '—', text)

    return text


def postprocess(text):
    """Restore escaped placeholders to their original characters."""
    text = re.sub(re.escape(_WESTLAW) + r'(\d)', r'*\1', text)
    text = text.replace(_XREF, '{__}')
    text = re.sub(re.escape(_LEGBLK) + r'(\d+)\x00',
                  lambda m: '_' * int(m.group(1)), text)
    return text


def smart_quotes(text):
    """Convert straight quotes to curly (smart) quotes."""
    # An opening mark follows a space, an opening bracket, or a dash.
    text = re.sub(r'(^|(?<=[\s(\[{—–]))"', '“', text)
    text = text.replace('"', '”')
    text = re.sub(r"(^|(?<=[\s(\[{—–]))'", '‘', text)
    text = text.replace("'", '’')
    # Section signs and pilcrows are followed by a non-breaking space so a
    # line break never separates the sign from its number (conventions §22,
    # 9/18/2026): "§ 631", "§§ 631-632", "¶ 12".
    text = re.sub(r'([§¶]+)[ \u00a0]+(?=\d)', '\\1\u00a0', text)
    return text


# ---------------------------------------------------------------------------
# Footnote extraction and injection
# ---------------------------------------------------------------------------

_FN_DEF_RE = re.compile(r'^\[\^(\d+)\]:\s+(.+)$', re.MULTILINE)
_FN_REF_RE = re.compile(r'\[\^(\d+)\]')


def extract_footnotes(text):
    """Remove [^n]: text definitions from the source; return
    (cleaned_text, {n: text}) where n is an int key."""
    fns = {}
    for m in _FN_DEF_RE.finditer(text):
        fns[int(m.group(1))] = m.group(2).strip()
    cleaned = _FN_DEF_RE.sub('', text)
    return cleaned, fns


def mark_fn_refs(text):
    """Replace inline [^n] refs with internal placeholders so the
    classifier and inline parser do not consume them."""
    return _FN_REF_RE.sub(lambda m: _FN_MARK.format(m.group(1)), text)


def _fn_ref_run(para, fn_id):
    """Append a superscripted w:footnoteReference run to a paragraph.

    Uses raw OxmlElement calls for full control over rPr ordering.
    python-docx's Part.relate_to() API does not reliably update
    [Content_Types].xml; footnotes.xml is injected via zip manipulation
    after doc.save() (see inject_footnotes_zip).
    """
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rStyle = OxmlElement('w:rStyle')
    rStyle.set(qn('w:val'), 'FootnoteReference')
    rPr.append(rStyle)
    # Explicit superscript -- works even if FootnoteReference style is absent
    vertAlign = OxmlElement('w:vertAlign')
    vertAlign.set(qn('w:val'), 'superscript')
    rPr.append(vertAlign)
    r.append(rPr)
    ref = OxmlElement('w:footnoteReference')
    ref.set(qn('w:id'), str(fn_id))
    r.append(ref)
    para._element.append(r)


def _build_footnote_el(fn_id, fn_text):
    """Return a <w:footnote> lxml Element for one footnote."""
    W_ = '{%s}' % _W

    fn = etree.Element(W_ + 'footnote')
    fn.set(W_ + 'id', str(fn_id))

    p = etree.SubElement(fn, W_ + 'p')
    pPr = etree.SubElement(p, W_ + 'pPr')
    pStyle = etree.SubElement(pPr, W_ + 'pStyle')
    pStyle.set(W_ + 'val', 'FootnoteText')

    # Auto footnote marker (w:footnoteRef) -- superscripted explicitly
    r_mark = etree.SubElement(p, W_ + 'r')
    rPr_m = etree.SubElement(r_mark, W_ + 'rPr')
    rStyle_m = etree.SubElement(rPr_m, W_ + 'rStyle')
    rStyle_m.set(W_ + 'val', 'FootnoteReference')
    va_m = etree.SubElement(rPr_m, W_ + 'vertAlign')
    va_m.set(W_ + 'val', 'superscript')
    etree.SubElement(r_mark, W_ + 'footnoteRef')

    # Separator: dedicated unstyled space run between the footnote number
    # and the footnote text. Must be a separate run -- if the space is
    # prepended to a bold/italic run, Word silently drops the leading space.
    r_sp = etree.SubElement(p, W_ + 'r')
    t_sp = etree.SubElement(r_sp, W_ + 't')
    t_sp.set('{%s}space' % _XML, 'preserve')
    t_sp.text = ' '

    # Footnote text runs -- supports bold/italic from inline markdown
    inline = parse_inline(fn_text)
    if not inline:
        inline = [(postprocess(smart_quotes(fn_text)), False, False)]

    for txt, b, it in inline:
        if not txt:
            continue
        r = etree.SubElement(p, W_ + 'r')
        if b or it:
            rPr = etree.SubElement(r, W_ + 'rPr')
            if b:
                etree.SubElement(rPr, W_ + 'b')
            if it:
                etree.SubElement(rPr, W_ + 'i')
        t = etree.SubElement(r, W_ + 't')
        t.set('{%s}space' % _XML, 'preserve')
        t.text = txt

    return fn


def _build_footnotes_xml(footnotes_dict):
    """Return the complete footnotes.xml content as bytes."""
    W_ = '{%s}' % _W
    nsmap = {'w': _W, 'r': _R}
    root = etree.Element(W_ + 'footnotes', nsmap=nsmap)

    # Word requires separator and continuationSeparator stubs (id -1 and 0)
    for fn_type, fn_id_str in [('separator', '-1'), ('continuationSeparator', '0')]:
        stub = etree.SubElement(root, W_ + 'footnote')
        stub.set(W_ + 'type', fn_type)
        stub.set(W_ + 'id', fn_id_str)
        p_stub = etree.SubElement(stub, W_ + 'p')
        # separator paragraphs carry 0 pt space after (conventions §22)
        ppr_stub = etree.SubElement(p_stub, W_ + 'pPr')
        sp_stub = etree.SubElement(ppr_stub, W_ + 'spacing')
        sp_stub.set(W_ + 'after', '0')
        r_stub = etree.SubElement(p_stub, W_ + 'r')
        tag = 'separator' if fn_type == 'separator' else 'continuationSeparator'
        etree.SubElement(r_stub, W_ + tag)

    for fn_id, fn_text in sorted(footnotes_dict.items()):
        root.append(_build_footnote_el(fn_id, fn_text))

    return etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


def inject_footnotes_zip(docx_path, footnotes_dict):
    """Post-process the saved .docx zip to inject footnotes.xml.

    python-docx's Part.relate_to() API does not reliably update
    [Content_Types].xml or word/_rels/document.xml.rels, so we do it
    at the zip level after doc.save().

    Three changes are made atomically via a temp-file swap:
      1. word/footnotes.xml -- written fresh from footnotes_dict
      2. [Content_Types].xml -- Override element injected if absent
      3. word/_rels/document.xml.rels -- Relationship element injected if absent
    """
    if not footnotes_dict:
        return

    footnotes_xml = _build_footnotes_xml(footnotes_dict)

    tmp = docx_path + '.tmp'
    RELS_PATH = 'word/_rels/document.xml.rels'
    CT_PATH   = '[Content_Types].xml'
    FN_PATH   = 'word/footnotes.xml'
    FN_CT = ('application/vnd.openxmlformats-officedocument'
             '.wordprocessingml.footnotes+xml')
    FN_RT = ('http://schemas.openxmlformats.org/officeDocument'
             '/2006/relationships/footnotes')

    with zipfile.ZipFile(docx_path, 'r') as zin, \
         zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:

        existing_names = set(zin.namelist())

        # Find a free relationship ID to avoid collisions
        rel_id = 'rIdFN'
        if RELS_PATH in existing_names:
            rels_xml = zin.read(RELS_PATH)
            used = set(re.findall(r'Id="rId(\d+)"', rels_xml.decode()))
            n = 1
            while str(n) in used:
                n += 1
            rel_id = f'rId{n}'

        for item in zin.namelist():
            if item == FN_PATH:
                # a template's own footnotes.xml (separator stubs only) is
                # replaced, never duplicated — Word rejects duplicate entries
                continue
            data = zin.read(item)

            if item == CT_PATH:
                if b'footnotes' not in data:
                    override = (
                        f'<Override PartName="/word/footnotes.xml"'
                        f' ContentType="{FN_CT}"/>'
                    ).encode()
                    data = data.replace(b'</Types>', override + b'</Types>')

            elif item == RELS_PATH:
                if b'footnotes' not in data:
                    rel = (
                        f'<Relationship Id="{rel_id}"'
                        f' Type="{FN_RT}"'
                        f' Target="footnotes.xml"/>'
                    ).encode()
                    data = data.replace(b'</Relationships>', rel + b'</Relationships>')

            zout.writestr(item, data)

        zout.writestr(FN_PATH, footnotes_xml)

    os.replace(tmp, docx_path)


# ---------------------------------------------------------------------------
# Outline-marker stripping
# ---------------------------------------------------------------------------

_OUTLINE_MARKER_RE = re.compile(
    r'''^
    (?:
        # Bracketed/parenthesized: (a), (1), [a], [1]
        [\[\(] [A-Za-z0-9]{1,3} [\)\]]
      |
        # Multi-level: A.1, 1.1.1, B.4(a), I.A.1
        (?:[A-Z]|[IVXLCM]{1,4}|\d{1,3})
        (?:\.[A-Za-z0-9]{1,3}){1,4}
        (?:\([a-z0-9]{1,3}\))?
      |
        # Single-level + period: I., A., 1.
        (?:[IVXLCM]{1,4}|[A-Z]|\d{1,3})\.
    )
    (?:
        \s+ (?:[—–\-:]\s*)?
      |
        [—–:]\s*
    )
    (?=[A-Z(]|$)
    ''',
    re.VERBOSE,
)


def strip_outline_marker(text):
    """Remove a leading outline marker like 'I. ', 'A.1 -- ', '(a) ' from
    a heading. Return the cleaned text."""
    m = _OUTLINE_MARKER_RE.match(text)
    if m:
        return text[m.end():].strip()
    return text


# ---------------------------------------------------------------------------
# Line classification: identify paragraph type from markdown markers
# ---------------------------------------------------------------------------

_TABLE_SEPARATOR_RE = re.compile(
    r'^\s*\|?\s*:?[-–—]+:?\s*(\|\s*:?[-–—]+:?\s*)+\|?\s*$'
)

# <!-- section: cover -->, <!-- section: preliminary -->, <!-- section: memorandum -->
_SECTION_MARKER_RE = re.compile(
    r'^<!--\s*section\s*:\s*(cover|preliminary|memorandum)\s*-->$', re.I)

# A signature line: optional label, then 10+ underscores (already escaped by
# preprocess() into the _LEGBLK placeholder, so match the placeholder).
_SIGLINE_RE = re.compile(
    r'^(.*?)\s*' + re.escape(_LEGBLK) + r'(\d+)\x00\s*$')

# Title text that starts the Memorandum of Points and Authorities section.
_MEMORANDUM_TITLE_RE = re.compile(
    r'^\s*MEMORANDUM\s+OF\s+POINTS\s+AND\s+AUTHORITIES\s*$', re.I)


def _split_table_row(line):
    """Split a markdown table row into cells, handling leading/trailing pipes."""
    s = line.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


class _Item(str):
    """List-item text that remembers the number or letter typed in the
    markdown, so a list that starts again at 1 or a. restarts in Word."""
    num = None


def _item(text, num):
    item = _Item(text)
    item.num = num
    return item


def classify_lines(text, strip_outline_numbers=True, outline=False):
    """Split text into lines and classify each as a (style, content) pair."""
    lines = text.split('\n')
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            result.append(('empty', ''))
            i += 1
            continue

        # --- Section markers: <!-- section: cover|preliminary|memorandum --> ---
        sm = _SECTION_MARKER_RE.match(stripped)
        if sm:
            result.append(('Section', sm.group(1).lower()))
            i += 1
            continue

        # --- Signature lines: a line that ends in 10+ underscores ---
        #     "____________" -> declarant line at 3.5"; "Dated: ______" -> date line
        sl = _SIGLINE_RE.match(stripped)
        if sl and int(sl.group(2)) >= 10 and _LEGBLK not in sl.group(1):
            result.append(('Signature Line', sl.group(1).strip()))
            i += 1
            continue

        # --- Tables ---
        if stripped.startswith('|') and i + 1 < len(lines) \
                and _TABLE_SEPARATOR_RE.match(lines[i + 1]):
            header = _split_table_row(stripped)
            rows = [header]
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith('|'):
                cells = _split_table_row(lines[j])
                if any(c.strip() for c in cells):
                    rows.append(cells)
                j += 1
            result.append(('Table', rows))
            i = j
            continue

        # --- Headings ---
        hm = re.match(r'^(#{1,6})\s+(.*)', stripped)
        if hm:
            # Deposition outlines use Heading 1-6 (10/23/2026); every
            # other document caps at Heading 5.
            level = min(len(hm.group(1)), 6 if outline else 5)
            heading_text = hm.group(2).strip()
            if strip_outline_numbers:
                heading_text = strip_outline_marker(heading_text)
            result.append((f'Heading {level}', heading_text))
            i += 1
            continue

        # --- Block quotes ---
        if stripped.startswith('>'):
            content = stripped[1:].lstrip()
            # Deposition outlines: exhibit and document references go in the
            # template's shaded, bordered "Text" box style (10/23/2026).
            result.append(('Text' if outline else 'Block Quote', content))
            i += 1
            continue

        # --- Bulleted lists ---
        bm = re.match(r'^[\*\-\+]\s+(.*)', stripped)
        if bm:
            result.append(('Bulleted List', bm.group(1).strip()))
            i += 1
            continue

        # --- Numbered lists ---
        # "1." is a numbered item: Numbered Paragraph in court documents,
        # Numbered List elsewhere (resolved in build_docx). "1)" is always a
        # Numbered List -- the escape for a short list inside a brief
        # (11/3/2026).
        nm = re.match(r'^(\d{1,3})([\.\)])\s+(.*)', stripped)
        if nm:
            kind = 'Numbered Item' if nm.group(2) == '.' else 'Numbered List'
            result.append((kind, _item(nm.group(3).strip(), int(nm.group(1)))))
            i += 1
            continue

        # --- Lettered lists ---
        lm = re.match(r'^([a-zA-Z])[\.\)]\s+(.*)', stripped)
        if lm:
            result.append(('ABC List', _item(lm.group(2).strip(),
                                             ord(lm.group(1).lower()) - 96)))
            i += 1
            continue

        # --- Default: body text ---
        result.append(('Body Text', stripped))
        i += 1

    return result


# ---------------------------------------------------------------------------
# Inline formatting: use mistune to parse bold/italic correctly
# ---------------------------------------------------------------------------

_md_parser = mistune.create_markdown(renderer='ast')


def parse_inline(content):
    """Parse a content string for inline formatting; return list of
    (text, bold, italic) run tuples."""
    if not content:
        return []
    tokens = _md_parser(content)
    runs = []
    for token in tokens:
        _extract_runs(token, runs, bold=False, italic=False)
    return _fix_cross_run_quotes(runs)


# What may come before an opening quotation mark.
_OPEN_QUOTE_CONTEXT = set(' \t\n\u00a0([{\u2018\u201c\u2014\u2013/-')


def _fix_cross_run_quotes(runs):
    """Pair a quotation mark that begins a run by what precedes it in the
    line, not by the run boundary. Each run is smart-quoted alone, so a mark
    that follows an italic or bold span ("*Smith*'s", "*clear*\"") began its
    run and came out as an opening mark. After a word it is a closing mark
    or an apostrophe (12/4/2026)."""
    out = []
    tail = ''
    for text, bold, italic in runs:
        if text and tail and tail not in _OPEN_QUOTE_CONTEXT:
            if text[0] == '\u2018':
                text = '\u2019' + text[1:]
            elif text[0] == '\u201c':
                text = '\u201d' + text[1:]
        out.append((text, bold, italic))
        if text:
            tail = text[-1]
    return out


def _extract_runs(node, runs, bold, italic):
    """Recursively walk a mistune AST node, accumulating formatted runs."""
    ntype = node.get('type', '')

    if ntype == 'text':
        raw = node.get('raw', node.get('text', ''))
        raw = postprocess(raw)
        raw = smart_quotes(raw)
        if raw:
            runs.append((raw, bold, italic))

    elif ntype == 'softbreak':
        runs.append((' ', bold, italic))

    elif ntype == 'linebreak':
        runs.append(('\n', bold, italic))

    elif ntype == 'emphasis':
        for child in node.get('children', []):
            _extract_runs(child, runs, bold=bold, italic=True)

    elif ntype == 'strong':
        for child in node.get('children', []):
            _extract_runs(child, runs, bold=True, italic=italic)

    elif ntype == 'codespan':
        raw = postprocess(node.get('raw', node.get('text', '')))
        if raw:
            runs.append((raw, bold, italic))

    elif ntype in ('paragraph', 'block_text', 'list_item', 'block_quote',
                    'heading', 'list'):
        for child in node.get('children', []):
            _extract_runs(child, runs, bold, italic)

    elif ntype == 'blank_line':
        pass

    else:
        for child in node.get('children', []):
            _extract_runs(child, runs, bold, italic)
        raw = node.get('raw', node.get('text', ''))
        if raw and not node.get('children'):
            raw = postprocess(raw)
            raw = smart_quotes(raw)
            if raw:
                runs.append((raw, bold, italic))


# ---------------------------------------------------------------------------
# Style creation: define Word styles when no reference doc is provided
# ---------------------------------------------------------------------------

def _set_run_font(font_obj, name='Times New Roman', size_pt=12, color=(0, 0, 0)):
    """Set font name (with East-Asia/CS fallbacks), size, and color."""
    font_obj.name = name
    font_obj.size = Pt(size_pt)
    font_obj.color.rgb = RGBColor(*color)
    rPr = font_obj.element
    if rPr.tag.endswith('}rPr'):
        target = rPr
    else:
        target = rPr.find(qn('w:rPr'))
        if target is None:
            target = OxmlElement('w:rPr')
            rPr.append(target)
    rFonts = target.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        target.insert(0, rFonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rFonts.set(qn(attr), name)


def _apply_style_props(style, props):
    """Apply font/paragraph properties from a dict to a style."""
    rf = style.font
    _set_run_font(rf, name=props.get('font', 'Times New Roman'),
                  size_pt=props.get('size', 12),
                  color=props.get('color', (0, 0, 0)))
    pf = style.paragraph_format
    if 'space_before' in props:
        pf.space_before = Pt(props['space_before'])
    if 'space_after' in props:
        pf.space_after = Pt(props['space_after'])
    if props.get('line_spacing'):
        pf.line_spacing = Pt(props['line_spacing'])
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    if props.get('alignment') is not None:
        pf.alignment = props['alignment']
    if props.get('left_indent') is not None:
        pf.left_indent = props['left_indent']
    if props.get('right_indent') is not None:
        pf.right_indent = props['right_indent']
    if props.get('first_indent') is not None:
        pf.first_line_indent = props['first_indent']
    if props.get('hanging') is not None:
        pf.first_line_indent = -props['hanging']
    if props.get('keep_with_next'):
        pf.keep_with_next = True


def _set_style_font_name(style, name='Times New Roman'):
    """Font-name sweep only: leave size, color, and paragraph format alone."""
    rPr = style.element.find(qn('w:rPr'))
    if rPr is None:
        rPr = OxmlElement('w:rPr')
        pPr = style.element.find(qn('w:pPr'))
        if pPr is not None:
            pPr.addnext(rPr)
        else:
            style.element.append(rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rFonts.set(qn(attr), name)
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]


def _style_sets_indent(style):
    """True when the style's own definition carries a w:ind element."""
    pPr = style.element.find(qn('w:pPr'))
    return pPr is not None and pPr.find(qn('w:ind')) is not None


def _effective_spacing(style):
    """The w:spacing attributes a paragraph style ends up with, read through
    its based-on chain (the style's own values win)."""
    chain, seen = [], set()
    st = style
    while st is not None and st.style_id not in seen:
        seen.add(st.style_id)
        chain.append(st)
        st = st.base_style
    out = {}
    for st in reversed(chain):
        sp = st.element.find(qn('w:pPr') + '/' + qn('w:spacing'))
        if sp is not None:
            for attr in ('w:before', 'w:after', 'w:line', 'w:lineRule'):
                v = sp.get(qn(attr))
                if v is not None:
                    out[attr] = v
    return out


def _write_style_spacing(style, spacing):
    """Write explicit w:spacing attributes on a style (python-docx keeps the
    element in schema order)."""
    pPr = style.element.get_or_add_pPr()
    sp = pPr.find(qn('w:spacing'))
    if sp is None:
        style.paragraph_format.space_before = Pt(0)
        sp = pPr.find(qn('w:spacing'))
        del sp.attrib[qn('w:before')]
    for attr, v in spacing.items():
        sp.set(qn(attr), v)


def _nearest_heading(styles, level, created):
    """The nearest heading style the template itself defines: the next level
    up first (Heading 4 for a missing Heading 5), then the next level down.
    Headings this run created are skipped."""
    for k in list(range(level - 1, 0, -1)) + list(range(level + 1, 6)):
        n = 'Heading %d' % k
        if n in created:
            continue
        try:
            return styles[n]
        except KeyError:
            continue
    return None


# Styles that follow the heading or title they are based on when its spacing
# changes; every other style based on a heading keeps the spacing it had.
_HEADING_FOLLOWERS = {'Section Title', 'Answer Heading', 'Affirmative Defense'}


def _heading_based_spacing(styles):
    """Effective spacing of each paragraph style that is based on a heading
    or the Title but is not one (Rog, RFP, RFA, and the like)."""
    out = {}
    for st in styles.element.findall(qn('w:style')):
        if st.get(qn('w:type')) != 'paragraph':
            continue
        style = next((s for s in styles if s.element is st), None)
        if style is None or style.name in _HEADING_FOLLOWERS \
                or re.match(r'(?i)(heading [1-9]|title)$', style.name):
            continue
        base, seen = style.base_style, set()
        while base is not None and base.style_id not in seen:
            seen.add(base.style_id)
            if re.match(r'(?i)(heading [1-9]|title)$', base.name):
                out[style.name] = (style, _effective_spacing(style))
                break
            base = base.base_style
    return out


def _clear_heading_first_line(doc):
    """No heading style has a first-line indent (12/31/2026). Removes one
    from every heading style, and from every list level linked to a heading;
    a hanging indent under the outline number is kept. Returns the names of
    the styles changed."""
    changed, ids = [], {}
    for style in doc.styles:
        if not re.match(r'(?i)heading [1-9]$', style.name or ''):
            continue
        ids[style.style_id] = style.name
        chain, st, seen = [], style, set()
        while st is not None and st.style_id not in seen:
            seen.add(st.style_id)
            chain.append(st)
            st = st.base_style
        for k, st in enumerate(chain):
            ind = st.element.find(qn('w:pPr') + '/' + qn('w:ind'))
            if ind is None or (ind.get(qn('w:firstLine')) is None
                               and ind.get(qn('w:hanging')) is None):
                continue
            if ind.get(qn('w:hanging')) is None \
                    and int(ind.get(qn('w:firstLine')) or 0) > 0:
                if k == 0:
                    del ind.attrib[qn('w:firstLine')]
                    if not ind.attrib:
                        ind.getparent().remove(ind)
                    changed.append(style.name)
                    continue        # an inherited indent may still apply
                if not re.match(r'(?i)heading [1-9]$', st.name or ''):
                    style.paragraph_format.first_line_indent = Pt(0)
                    changed.append(style.name)
            break
    try:
        root = doc.part.numbering_part.element
    except Exception:
        root = None
    if root is not None:
        for lvl in root.iter(qn('w:lvl')):
            link = lvl.find(qn('w:pStyle'))
            ind = lvl.find(qn('w:pPr') + '/' + qn('w:ind'))
            if link is None or ind is None or link.get(qn('w:val')) not in ids:
                continue
            if int(ind.get(qn('w:firstLine')) or 0) > 0:
                ind.set(qn('w:firstLine'), '0')
                changed.append(ids[link.get(qn('w:val'))])
    return sorted(set(changed))


def ensure_styles(doc, fonts_only=False, keep_fonts=False, court_template=False,
                  unlined_court=False, lined_court=False):
    """Configure firm-standard styles on the document.

    fonts_only (correspondence and internal templates — letterheads, fax,
    memo, and case letters built from them; 9/14/2026): the reference's
    own Body Text, Heading 1–3, and list style definitions are kept as they
    are (a letter is 1.2-line, 12 pt after, no first-line indent — not the
    pleading's exact 24 pt with a 0.5" indent). Existing styles get only the
    Times New Roman font sweep; styles the reference lacks are still created
    with the firm defaults so the converted body has something to wear.

    keep_fonts (internal memos built from Memorandum.dotx; 10/23/2026):
    no Times New Roman sweep at all — styles the reference already defines
    are left untouched, and styles it lacks are created in the reference's
    own Normal font so they match the template. (The plugin's Memorandum.dotx
    uses Times New Roman text and Arial headings since 11/4/2026, so no
    licensed font is required; a firm's own memo template may use its own.)

    court_template (court papers under --court-spacing template, unlined
    paper only; used with fonts_only): a style the firm's court template
    lacks takes its spacing from the template, never from the letter values.
    A created list or Flush Body Text follows the template's Body Text with
    nothing added (no 6 pt after), and a created Heading takes the line
    spacing and space before and after of the nearest heading the template
    defines. Each style created this way is reported.

    unlined_court (court papers without line numbers; 12/31/2026): headings
    are single-spaced with 6 pt after, and the Title is single-spaced with
    the template's own space before and after (conventions §23). Line-numbered
    paper keeps the exact spacing of §22.

    lined_court (line-numbered California paper; 12/31/2026): the Title is at
    exactly 15 pt with 9 pt after and nothing before, which together fill one
    24 pt line of the grid, so the text stays beside the line numbers. Heading 2
    takes 6 pt after for the same reason.

    The Bulleted List is exactly 18 pt, 6 pt after, with a 0.5" right indent
    in every paper, letter, and memo, except under --court-spacing template.
    """
    styles = doc.styles
    from docx.enum.style import WD_STYLE_TYPE
    new_style_font = None
    if keep_fonts:
        try:
            new_style_font = styles['Normal'].font.name or 'Times New Roman'
        except KeyError:
            new_style_font = 'Times New Roman'

    body_props = {
        'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
        'space_before': 0, 'space_after': 0,
        'line_spacing': 24,
        'first_indent': Inches(0.5),
        'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY,
    }

    style_defs = {
        'Normal': {'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0)},
        'Body Text': body_props,
        'Flush Body Text': {**body_props, 'first_indent': None},
        'Block Quote': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'left_indent': Inches(0.5), 'right_indent': Inches(0.5),
            'first_indent': None, 'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY,
        },
        'Bulleted List': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'left_indent': Inches(0.75), 'right_indent': Inches(0.5),
            'hanging': Inches(0.25),
            'alignment': WD_ALIGN_PARAGRAPH.LEFT,
        },
        'Numbered List': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 0, 'line_spacing': 24,
            'left_indent': Inches(0.75), 'hanging': Inches(0.25),
            'alignment': WD_ALIGN_PARAGRAPH.LEFT,
        },
        # ABC List, Block Text/Block Quote, Claim for Relief, Heading 1 and
        # Heading 2 values per conventions §22 (9/18 and 9/22/2026).
        'ABC List': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'left_indent': Inches(0.8), 'right_indent': Inches(0.75),
            'hanging': Inches(0.3),
            'alignment': WD_ALIGN_PARAGRAPH.LEFT,
        },
        'Block Text': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'left_indent': Inches(1.0), 'right_indent': Inches(1.0),
            'first_indent': None, 'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY,
        },
        'Claim for Relief': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 0, 'line_spacing': 15,
            'left_indent': Inches(1.0), 'right_indent': Inches(1.0),
            'first_indent': None, 'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY,
        },
        'Title': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 12, 'space_after': 6, 'line_spacing': 24,
            'alignment': WD_ALIGN_PARAGRAPH.CENTER, 'keep_with_next': True,
        },
        'Heading 1': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 0, 'line_spacing': 24,
            'alignment': WD_ALIGN_PARAGRAPH.CENTER, 'keep_with_next': True,
        },
        'Heading 2': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 12, 'line_spacing': 18,
            'alignment': WD_ALIGN_PARAGRAPH.LEFT, 'keep_with_next': True,
        },
        'Heading 3': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY, 'keep_with_next': True,
        },
        'Heading 4': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY, 'keep_with_next': True,
        },
        'Heading 5': {
            'font': 'Times New Roman', 'size': 12, 'color': (0, 0, 0),
            'space_before': 0, 'space_after': 6, 'line_spacing': 18,
            'alignment': WD_ALIGN_PARAGRAPH.JUSTIFY, 'keep_with_next': True,
        },
    }

    if lined_court and not fonts_only and not keep_fonts:
        style_defs['Title'].update(space_before=0, line_spacing=15,
                                   space_after=9)
        # 18 pt + 6 pt fills one line of the grid (was 12 pt after).
        style_defs['Heading 2'].update(space_after=6)
    restyle = unlined_court and not fonts_only and not keep_fonts
    based_on_heading = _heading_based_spacing(styles) if restyle else {}
    created_headings = set()
    for name, props in style_defs.items():
        existed = True
        try:
            style = styles[name]
        except KeyError:
            existed = False
            try:
                style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
                style.base_style = styles['Normal']
            except (ValueError, KeyError):
                continue
        if (fonts_only or keep_fonts) and not existed and name == 'Body Text':
            # A Body Text the reference lacks (Fax.dotx defines none) follows
            # the reference's Normal style, never the pleading's exactly-24 pt,
            # indented, justified values (12/4/2026).
            props = {k: v for k, v in props.items()
                     if k not in ('line_spacing', 'line_rule', 'space_before',
                                  'space_after', 'first_indent', 'alignment')}
        if (fonts_only or keep_fonts) and not existed and name in (
                'Flush Body Text', 'Bulleted List', 'Numbered List', 'ABC List'):
            # A body-level style the reference lacks follows the reference's
            # own Body Text spacing (a letter is 1.2-line), not the pleading
            # grid; lists get 6 pt after (12/4/2026).
            try:
                style.base_style = styles['Body Text']
            except KeyError:
                pass
            props = {k: v for k, v in props.items()
                     if k not in ('line_spacing', 'line_rule', 'space_before',
                                  'space_after')}
            if name == 'Bulleted List' and court_template:
                props.pop('right_indent', None)
            if name == 'Flush Body Text':
                props.pop('alignment', None)
                props['first_indent'] = Inches(0)
            elif not court_template:
                props['space_after'] = 6
                if name == 'Bulleted List':
                    props['line_spacing'] = 18
            if court_template:
                print(f'Court spacing: the template has no "{name}" style; '
                      'created with the template\'s Body Text spacing.')
        heading_spacing = None
        if court_template and not existed and name.startswith('Heading '):
            near = _nearest_heading(styles, int(name[-1]), created_headings)
            created_headings.add(name)
            if near is not None:
                heading_spacing = _effective_spacing(near)
                props = {k: v for k, v in props.items()
                         if k not in ('line_spacing', 'line_rule',
                                      'space_before', 'space_after')}
                print(f'Court spacing: the template has no "{name}" style; '
                      f'created with the spacing of "{near.name}".')
            else:
                print(f'Court spacing: the template has no "{name}" style and '
                      'no other heading to copy; house spacing used.')
        if existed and name in ('Heading 3', 'Heading 4', 'Heading 5') \
                and _style_sets_indent(style):
            # The reference template gives this heading its own indent (a
            # hanging indent under the outline number). Keep the template's
            # indent and alignment; a first-line indent written here would
            # replace the hanging indent (11/10/2026).
            props = {k: v for k, v in props.items()
                     if k not in ('first_indent', 'alignment')}
        single = None
        if restyle and (name == 'Title' or name.startswith('Heading ')):
            single = {'w:line': '240', 'w:lineRule': 'auto'}
            props = {k: v for k, v in props.items() if k != 'line_spacing'}
            if name == 'Title':
                if existed:     # the template's own space before and after
                    props = {k: v for k, v in props.items()
                             if k not in ('space_before', 'space_after')}
            else:
                props['space_before'] = 6 if name == 'Heading 2' else 0
                props['space_after'] = 6
        if existed and name == 'Bulleted List' and (fonts_only or keep_fonts) \
                and not court_template:
            # A letter's or memo's own bulleted list keeps its left indent
            # and alignment and takes the house spacing (12/31/2026).
            _write_style_spacing(style, {'w:line': '360', 'w:lineRule': 'exact',
                                         'w:after': '120'})
            style.paragraph_format.right_indent = Inches(0.5)
        try:
            if keep_fonts and existed:
                continue
            if fonts_only and existed:
                _set_style_font_name(style, props.get('font', 'Times New Roman'))
            elif new_style_font:
                _apply_style_props(style, {**props, 'font': new_style_font})
            else:
                _apply_style_props(style, props)
            if heading_spacing:
                _write_style_spacing(style, heading_spacing)
            if single:
                _write_style_spacing(style, single)
        except Exception:
            pass

    for name, (style, before) in based_on_heading.items():
        if name in style_defs:
            continue
        now = _effective_spacing(style)
        kept = {k: v for k, v in before.items() if now.get(k) != v}
        if kept:
            _write_style_spacing(style, kept)
    cleared = _clear_heading_first_line(doc)
    if cleared:
        print('First-line indent removed from heading style(s): '
              + ', '.join(cleared))

    # Table of Authorities is left-aligned, never justified (9/3/2026).
    for st in styles.element.findall(qn('w:style')):
        if st.get(qn('w:styleId')) in ('TableofAuthorities', 'TOAHeading'):
            pPr = st.find(qn('w:pPr'))
            if pPr is None:
                pPr = OxmlElement('w:pPr')
                rPr = st.find(qn('w:rPr'))
                if rPr is not None:
                    rPr.addprevious(pPr)
                else:
                    st.append(pPr)
            jc = pPr.find(qn('w:jc'))
            if jc is None:
                jc = OxmlElement('w:jc')
                rPr = pPr.find(qn('w:rPr'))
                if rPr is not None:
                    rPr.addprevious(jc)
                else:
                    pPr.append(jc)
            jc.set(qn('w:val'), 'left')


# ---------------------------------------------------------------------------
# Lists: every list style has a list definition, and a new list restarts
# ---------------------------------------------------------------------------

_LIST_FORMATS = {
    'Bulleted List': ('bullet', '\u2022'),
    'Numbered List': ('decimal', '%1.'),
    'ABC List': ('lowerLetter', '%1.'),
}
_RESTARTING_LISTS = ('Numbered List', 'ABC List')


def _style_numpr(style):
    """(has_numbering, numId, ilvl) for a paragraph style, looking through
    its base styles. numId is None when numbering is present but carries no
    usable id (linked through the list definition, or switched off)."""
    s = style
    while s is not None:
        pPr = s.element.find(qn('w:pPr'))
        numPr = pPr.find(qn('w:numPr')) if pPr is not None else None
        if numPr is not None:
            nid = numPr.find(qn('w:numId'))
            lvl = numPr.find(qn('w:ilvl'))
            ilvl = int(lvl.get(qn('w:val'))) if lvl is not None else 0
            val = nid.get(qn('w:val')) if nid is not None else None
            if val == '0':
                return (False, None, ilvl)
            return (True, int(val) if val is not None else None, ilvl)
        s = s.base_style
    return (False, None, 0)


def _numbering_root(doc):
    """The document's numbering part, created when the reference has none
    (a template with no lists carries no numbering.xml)."""
    try:
        return doc.part.numbering_part.element
    except (NotImplementedError, KeyError):
        from docx.opc.constants import RELATIONSHIP_TYPE as RT
        from docx.opc.packuri import PackURI
        from docx.oxml import parse_xml
        from docx.parts.numbering import NumberingPart
        xml = ('<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
               'wordprocessingml/2006/main"/>')
        part = NumberingPart(
            PackURI('/word/numbering.xml'),
            'application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.numbering+xml',
            parse_xml(xml), doc.part.package)
        doc.part.relate_to(part, RT.NUMBERING)
        return part.element


def _next_numbering_id(root, tag, attr):
    ids = [int(e.get(qn(attr))) for e in root.findall(qn(tag))
           if e.get(qn(attr)) is not None]
    return max(ids, default=0) + 1


def _append_num(root, abstract_id, restart_ilvl=None):
    """Add a w:num for an abstract list; with restart_ilvl, one that starts
    that level again at 1. Returns the new numId."""
    num_id = _next_numbering_id(root, 'w:num', 'w:numId')
    num = OxmlElement('w:num')
    num.set(qn('w:numId'), str(num_id))
    a = OxmlElement('w:abstractNumId')
    a.set(qn('w:val'), str(abstract_id))
    num.append(a)
    if restart_ilvl is not None:
        ov = OxmlElement('w:lvlOverride')
        ov.set(qn('w:ilvl'), str(restart_ilvl))
        so = OxmlElement('w:startOverride')
        so.set(qn('w:val'), '1')
        ov.append(so)
        num.append(ov)
    cleanup = root.find(qn('w:numIdMacAtCleanup'))
    if cleanup is not None:
        cleanup.addprevious(num)
    else:
        root.append(num)
    return num_id


def ensure_list_numbering(doc):
    """Give Bulleted List, Numbered List, and ABC List a list definition when
    the reference's style has none, so bullets, numbers, and letters print.
    A style that already has numbering is left as the template defines it
    (12/4/2026)."""
    added = []
    root = None
    for name, (fmt, text) in _LIST_FORMATS.items():
        try:
            style = doc.styles[name]
        except KeyError:
            continue
        if _style_numpr(style)[0]:
            continue
        if root is None:
            root = _numbering_root(doc)
        pf = style.paragraph_format
        left = int(pf.left_indent.twips) if pf.left_indent is not None else 1080
        hang = 360
        if pf.first_line_indent is not None and pf.first_line_indent < 0:
            hang = int(-pf.first_line_indent.twips)
        abs_id = _next_numbering_id(root, 'w:abstractNum', 'w:abstractNumId')
        absn = OxmlElement('w:abstractNum')
        absn.set(qn('w:abstractNumId'), str(abs_id))
        mlt = OxmlElement('w:multiLevelType')
        mlt.set(qn('w:val'), 'singleLevel')
        absn.append(mlt)
        lvl = OxmlElement('w:lvl')
        lvl.set(qn('w:ilvl'), '0')
        for tag, val in (('w:start', '1'), ('w:numFmt', fmt),
                         ('w:lvlText', text), ('w:lvlJc', 'left')):
            el = OxmlElement(tag)
            el.set(qn('w:val'), val)
            lvl.append(el)
        lpPr = OxmlElement('w:pPr')
        ind = OxmlElement('w:ind')
        ind.set(qn('w:left'), str(left))
        ind.set(qn('w:hanging'), str(hang))
        lpPr.append(ind)
        lvl.append(lpPr)
        absn.append(lvl)
        first_num = root.find(qn('w:num'))
        if first_num is not None:
            first_num.addprevious(absn)
        else:
            cleanup = root.find(qn('w:numIdMacAtCleanup'))
            if cleanup is not None:
                cleanup.addprevious(absn)
            else:
                root.append(absn)
        num_id = _append_num(root, abs_id)
        numPr = style.element.get_or_add_pPr().get_or_add_numPr()
        numPr.get_or_add_ilvl().val = 0
        numPr.get_or_add_numId().val = num_id
        added.append(name)
    if added:
        print("List definitions added (the reference's style had none): "
              + ", ".join(added))
    return added


def _restart_list(doc, style_name):
    """A numbering instance that starts style_name's list again at 1 (or a.).
    Returns (numId, ilvl), or None when the style has no usable numbering."""
    try:
        style = doc.styles[style_name]
    except KeyError:
        return None
    has, num_id, ilvl = _style_numpr(style)
    if not has or num_id is None:
        return None
    root = _numbering_root(doc)
    abstract = None
    for num in root.findall(qn('w:num')):
        if num.get(qn('w:numId')) == str(num_id):
            a = num.find(qn('w:abstractNumId'))
            abstract = a.get(qn('w:val')) if a is not None else None
            break
    if abstract is None:
        return None
    return (_append_num(root, abstract, restart_ilvl=ilvl), ilvl)


def _set_paragraph_list(para, num_id, ilvl):
    numPr = para._p.get_or_add_pPr().get_or_add_numPr()
    numPr.get_or_add_ilvl().val = ilvl
    numPr.get_or_add_numId().val = num_id


# ---------------------------------------------------------------------------
# Court-paper line spacing: a firm setting (word.court_line_spacing)
# ---------------------------------------------------------------------------

_LINED_NAME_RE = re.compile(r'^(CA|CAND|CACD)[ _-]|[ _-](CAND|CACD)\b', re.I)


def _is_lined_reference(doc, reference_path):
    """Line-numbered pleading paper (California). Its text must stay at
    exactly 24 pt so each line sits beside its number."""
    if reference_path and _LINED_NAME_RE.search(os.path.basename(reference_path)):
        return True
    try:
        for section in doc.sections:
            # Read only the headers the document already has. Going through
            # section.header would make python-docx create an empty header
            # part on a document that has none.
            for ref in section._sectPr.findall(qn('w:headerReference')):
                part = doc.part.related_parts.get(ref.get(qn('r:id')))
                if part is None:
                    continue
                xml = part.element.xml
                if re.search(r'>\s*27\s*<', xml) and re.search(r'>\s*28\s*<', xml):
                    return True
    except Exception:
        pass
    return False


def _double_space_styles(doc):
    """Turn every paragraph style set to exactly 24 pt into Word's "Double"
    (line 480, rule auto). Styles at other spacings are left alone."""
    n = 0
    for st in doc.styles.element.findall(qn('w:style')):
        if st.get(qn('w:type')) != 'paragraph':
            continue
        pPr = st.find(qn('w:pPr'))
        sp = pPr.find(qn('w:spacing')) if pPr is not None else None
        if sp is not None and sp.get(qn('w:line')) == '480' \
                and sp.get(qn('w:lineRule')) == 'exact':
            sp.set(qn('w:lineRule'), 'auto')
            n += 1
    return n


# ---------------------------------------------------------------------------
# Signature lines: exact 15 pt, underlined tab to a fixed stop (never underscores)
# ---------------------------------------------------------------------------

def _text_width_twips(doc):
    sec = doc.sections[-1]
    return int((sec.page_width - sec.left_margin - sec.right_margin) / 635)


def add_signature_line(doc, label):
    """Append a signature-line paragraph. No label: the line runs from a 3.5"
    indent to a left tab stop at 6.25" (declarant / attorney line to be signed
    by hand, conventions §§4, 39; the right margin where the text block is
    narrower than 6.25"). With a label ("Dated:"): label at the margin, line
    to 3.0" from the margin. Exact 15 pt line spacing; the line is an
    underlined italic tab to a fixed stop."""
    try:
        para = doc.add_paragraph(style='Signature')
    except KeyError:
        para = doc.add_paragraph(style='Normal')
    pf = para.paragraph_format
    pf.line_spacing = Pt(15)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Inches(0)
    width = _text_width_twips(doc)
    if label:
        stop = 4320                      # 3.0" from the left margin
        pf.left_indent = Inches(0)
        r = para.add_run(label + ' ')
        _set_run_font(r.font)
        r.font.underline = False
    else:
        stop = min(width, 9000)          # 6.25" (conventions §39)
        pf.left_indent = Inches(3.5)
    pPr = para._p.get_or_add_pPr()
    tabs = pPr.find(qn('w:tabs'))
    if tabs is None:
        tabs = OxmlElement('w:tabs')
        # schema order: tabs precede spacing/ind/jc
        anchor = None
        for tag in ('w:spacing', 'w:ind', 'w:jc', 'w:rPr'):
            anchor = pPr.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(tabs)
        else:
            pPr.append(tabs)
    tab = OxmlElement('w:tab')
    tab.set(qn('w:val'), 'left')
    tab.set(qn('w:pos'), str(stop))
    tabs.append(tab)
    r = para.add_run()
    r.font.underline = True
    r.font.italic = True
    _set_run_font(r.font)
    r._r.append(OxmlElement('w:tab'))
    return para


_ADDL_COUNSEL_RE = re.compile(
    r'^\s*\[?\s*Additional\s+Counsel\s+(Listed\s+)?on\s+(the\s+)?Signature\s+Pages?\s*\]?\s*$',
    re.I)

# Children of w:pPr that follow w:spacing in the schema (CT_PPr order).
_PPR_AFTER_SPACING = ('ind', 'contextualSpacing', 'mirrorIndents', 'suppressOverlap',
                      'jc', 'textDirection', 'textAlignment', 'textboxTightWrap',
                      'outlineLvl', 'divId', 'cnfStyle', 'rPr', 'sectPr', 'pPrChange')


def _set_ppr_spacing(p_el, **attrs):
    """Set w:spacing attributes on a paragraph (plain lxml element), creating
    w:pPr / w:spacing in schema order. Returns True if anything changed."""
    w = '{%s}' % _W
    pPr = p_el.find(w + 'pPr')
    if pPr is None:
        pPr = etree.Element(w + 'pPr')
        p_el.insert(0, pPr)
    sp = pPr.find(w + 'spacing')
    changed = False
    if sp is None:
        sp = etree.Element(w + 'spacing')
        for tag in _PPR_AFTER_SPACING:
            anchor = pPr.find(w + tag)
            if anchor is not None:
                anchor.addprevious(sp)
                break
        else:
            pPr.append(sp)
        changed = True
    for k, v in attrs.items():
        if sp.get(w + k) != v:
            sp.set(w + k, v)
            changed = True
    # "Auto" and line-count spacing would override the point values just set.
    drop = []
    if 'before' in attrs:
        drop += ['beforeAutospacing', 'beforeLines']
    if 'after' in attrs:
        drop += ['afterAutospacing', 'afterLines']
    for k in drop:
        if sp.get(w + k) is not None:
            del sp.attrib[w + k]
            changed = True
    return changed


def _blank_removable(p_el):
    """(blank, removable) for a paragraph: blank = prints nothing; removable =
    blank and holds nothing whose loss would change the document (a section
    break, a field, a bookmark, a drawing, a comment mark, a tracked change)."""
    w = '{%s}' % _W
    if p_el.tag != w + 'p':
        return False, False
    if ''.join(t.text or '' for t in p_el.iter(w + 't')).strip():
        return False, False
    printing = ('drawing', 'pict', 'object', 'br', 'sym', 'footnoteReference',
                'endnoteReference', 'fldSimple', 'instrText')
    if any(p_el.find('.//' + w + t) is not None for t in printing):
        return False, False
    if p_el.find('.//{*}AlternateContent') is not None:
        return False, False
    keep = ('sectPr', 'fldChar', 'bookmarkStart', 'bookmarkEnd', 'commentRangeStart',
            'commentRangeEnd', 'commentReference', 'ins', 'del', 'sdt')
    if any(p_el.find('.//' + w + t) is not None for t in keep):
        return True, False
    return True, True


def conform_cover_and_dated_lines(docx_path):
    """Two frame lines a conversion keeps (12/18/2026).

    Conventions §50: "[Additional Counsel on Signature Page]" follows the last
    counsel block with no blank paragraph between, at exactly 12 pt line
    spacing, 12 pt before, no space after. An empty paragraph before the line
    is removed and the spacing is set; a blank paragraph that cannot be
    removed draws a warning.

    Conventions §51: a "Dated:" line still drawn with underscores (a shell
    built before §18) is set to exactly 15 pt line spacing.

    Returns the text of each "Dated:" line this call set to exactly 15 pt,
    so the underscore warning does not report the same line twice."""
    w = '{%s}' % _W
    with zipfile.ZipFile(docx_path) as z:
        data = z.read('word/document.xml')
    root = etree.fromstring(data)
    removed = spaced = dated = 0
    stuck = []
    dated_ok = []
    for p in list(root.iter(w + 'p')):
        if p.getparent() is None:
            continue
        text = ''.join(t.text or '' for t in p.iter(w + 't'))
        if _ADDL_COUNSEL_RE.match(text):
            while True:
                prev = p.getprevious()
                if prev is None:
                    break
                blank, removable = _blank_removable(prev)
                if not blank:
                    break
                if not removable:
                    stuck.append(text.strip()[:60])
                    break
                prev.getparent().remove(prev)
                removed += 1
            if _set_ppr_spacing(p, before='240', after='0', line='240', lineRule='exact'):
                spaced += 1
        elif '___' in text and re.match(r'\s*Dated\s*:', text, re.I):
            if _set_ppr_spacing(p, line='300', lineRule='exact'):
                dated += 1
                dated_ok.append(text.strip()[:60])
    if removed or spaced or dated:
        new = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
        tmp = docx_path + '.lines'
        with zipfile.ZipFile(docx_path, 'r') as zin, \
                zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                zout.writestr(item, new if item.filename == 'word/document.xml'
                              else zin.read(item.filename))
        os.replace(tmp, docx_path)
    if removed or spaced:
        print('"[Additional Counsel on Signature Page]" line (conventions §50): '
              f"{removed} blank paragraph(s) before it removed; spacing set on "
              f"{spaced} line(s) (exactly 12 pt, 12 pt before, none after).")
    if stuck:
        print('Warning: a blank paragraph before "[Additional Counsel on Signature '
              'Page]" could not be removed (it holds a section break, a field, or a '
              "bookmark) - fix in Word (conventions §50).")
    if dated:
        print(f'"Dated:" line (conventions §51): {dated} underscore line(s) set to '
              "exactly 15 pt. The line is still drawn with underscores; rebuild the "
              "shell's line as an underlined tab when convenient (conventions §18).")
    return dated_ok


def check_signature_underscores(docx_path, skip=()):
    """Warn about underscore runs of 3+ in signature-style paragraphs or on a
    'Dated:'/'By:' line — those must be underlined tabs (9/7/2026). Lines in
    `skip` were just set to exactly 15 pt and reported (conventions §51)."""
    hits = []
    with zipfile.ZipFile(docx_path) as z:
        xml = z.read('word/document.xml').decode('utf-8', errors='replace')
    for p in re.findall(r'<w:p[ >].*?</w:p>', xml, re.S):
        text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
        if '___' not in text:
            continue
        sty = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        sty = sty.group(1) if sty else ''
        if sty.startswith('Signature') or re.match(r'\s*(Dated|By)\s*:', text):
            if text.strip()[:60] in skip:
                continue
            hits.append(text.strip()[:60])
    if hits:
        print("Warning: underscore signature line(s) found — firm rule is an "
              "underlined tab at exact 15 pt; write the line as 10+ underscores "
              "on its own line so md2docx renders it, or fix in Word:\n  "
              + "\n  ".join(hits))
    return hits


# ---------------------------------------------------------------------------
# Font sweep of styles/numbering/theme after save (rule B, 9/3/2026)
# ---------------------------------------------------------------------------

_EQUITY_FACES = ('Equity Text B', 'Equity Caps B', 'Equity Text A', 'Equity Caps A',
                 'Times New Roman Bold')


def sweep_package_fonts(docx_path, theme=False):
    """Replace Equity faces on every w:rFonts in styles.xml and numbering.xml
    (heading numbers live there) with Times New Roman. With theme=True also
    point the theme's major/minor Latin fonts at Times New Roman so runs that
    reference the theme resolve to it (court templates only — letterheads
    keep their branded theme)."""
    tmp = docx_path + '.sweep'
    changed = 0
    with zipfile.ZipFile(docx_path, 'r') as zin, \
            zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in ('word/styles.xml', 'word/numbering.xml'):
                text = data.decode('utf-8')
                for face in _EQUITY_FACES:
                    n = text.count(f'"{face}"')
                    if n:
                        text = text.replace(f'"{face}"', '"Times New Roman"')
                        changed += n
                data = text.encode('utf-8')
            elif theme and re.match(r'word/theme/theme\d*\.xml$', item.filename):
                text = data.decode('utf-8')
                text, n = re.subn(r'(<a:(?:majorFont|minorFont)>\s*<a:latin typeface=")[^"]*(")',
                                  r'\1Times New Roman\2', text)
                changed += n
                data = text.encode('utf-8')
            zout.writestr(item, data)
    os.replace(tmp, docx_path)
    return changed


# ---------------------------------------------------------------------------
# Placeholder fill: --fill "{Hearing Date}=March 3, 2027" (run-aware, all parts)
# ---------------------------------------------------------------------------

def fill_placeholders(docx_path, fills):
    """Replace {Placeholder} text in document, header, and footer parts.
    Works run by run first; when a placeholder is split across runs in one
    paragraph, the replacement lands in the run holding the opening brace and
    the remaining fragments are cleared, so run formatting survives."""
    if not fills:
        return {}
    counts = {k: 0 for k in fills}
    tmp = docx_path + '.fill'
    with zipfile.ZipFile(docx_path, 'r') as zin, \
            zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if re.match(r'word/(document|header\d*|footer\d*)\.xml$', item.filename):
                root = etree.fromstring(data)
                for p in list(root.iter(f'{{{_W}}}p')):
                    ts = list(p.iter(f'{{{_W}}}t'))
                    if not ts:
                        continue
                    # No one gets a copy: --fill "{cc}=" removes the cc: line
                    # instead of leaving an empty label (conventions §44).
                    whole = ''.join(t.text or '' for t in ts)
                    gone = [k for k, v in fills.items()
                            if v == '' and k.lower() == '{cc}' and k in whole]
                    if gone:
                        parent = p.getparent()
                        if parent is not None and not (
                                parent.tag == f'{{{_W}}}tc'
                                and len(parent.findall(f'{{{_W}}}p')) == 1):
                            parent.remove(p)
                        else:
                            for t in ts:
                                t.text = ''
                        counts[gone[0]] += 1
                        continue
                    for key, val in fills.items():
                        # single-run hits
                        for t in ts:
                            if t.text and key in t.text:
                                t.text = t.text.replace(key, val)
                                t.set(f'{{{_XML}}}space', 'preserve')
                                counts[key] += 1
                        # split across runs
                        joined = ''.join(t.text or '' for t in ts)
                        while key in joined:
                            start = joined.index(key)
                            end = start + len(key)
                            pos = 0
                            done_first = False
                            for t in ts:
                                s = t.text or ''
                                a, b = pos, pos + len(s)
                                pos = b
                                if b <= start or a >= end:
                                    continue
                                lo, hi = max(start, a) - a, min(end, b) - a
                                if not done_first:
                                    t.text = s[:lo] + val + s[hi:]
                                    done_first = True
                                else:
                                    t.text = s[:lo] + s[hi:]
                                t.set(f'{{{_XML}}}space', 'preserve')
                            counts[key] += 1
                            joined = ''.join(t.text or '' for t in ts)
                _expand_newlines_to_breaks(root)
                data = etree.tostring(root, xml_declaration=True, encoding='UTF-8',
                                      standalone=True)
            zout.writestr(item, data)
    os.replace(tmp, docx_path)
    return counts


_CP = 'http://schemas.openxmlformats.org/package/2006/metadata/core-properties'


def _recipient_sdts(root):
    """Content controls tagged "Recipient" (conventions §28)."""
    out = []
    for sdt in root.iter(f'{{{_W}}}sdt'):
        pr = sdt.find(f'{{{_W}}}sdtPr')
        if pr is None:
            continue
        tag = pr.find(f'{{{_W}}}tag')
        if tag is not None and tag.get(f'{{{_W}}}val') == 'Recipient':
            out.append(sdt)
    return out


def fill_recipient(docx_path, name):
    """Fill the letterhead's bound Recipient control (conventions §28): set
    the core Category property and the cached text of every "Recipient"
    content control in the document, header, and footer parts, removing the
    placeholder state. The control itself is kept. Returns the number of
    controls filled."""
    filled = 0
    tmp = docx_path + '.recip'
    with zipfile.ZipFile(docx_path, 'r') as zin, \
            zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == 'docProps/core.xml':
                root = etree.fromstring(data)
                cat = root.find(f'{{{_CP}}}category')
                if cat is None:
                    cat = etree.SubElement(root, f'{{{_CP}}}category')
                cat.text = name
                data = etree.tostring(root, xml_declaration=True, encoding='UTF-8',
                                      standalone=True)
            elif re.match(r'word/(document|header\d*|footer\d*)\.xml$', item.filename):
                root = etree.fromstring(data)
                sdts = _recipient_sdts(root)
                for sdt in sdts:
                    pr = sdt.find(f'{{{_W}}}sdtPr')
                    for ph in pr.findall(f'{{{_W}}}showingPlcHdr'):
                        pr.remove(ph)
                    content = sdt.find(f'{{{_W}}}sdtContent')
                    if content is None:
                        continue
                    runs = list(content.iter(f'{{{_W}}}r'))
                    if runs:
                        run = runs[0]
                        for extra in runs[1:]:
                            extra.getparent().remove(extra)
                    else:
                        run = etree.SubElement(content, f'{{{_W}}}r')
                    rpr = run.find(f'{{{_W}}}rPr')
                    if rpr is not None:
                        for rs in rpr.findall(f'{{{_W}}}rStyle'):
                            if rs.get(f'{{{_W}}}val') == 'PlaceholderText':
                                rpr.remove(rs)
                        if len(rpr) == 0:
                            run.remove(rpr)
                    for child in list(run):
                        if child.tag != f'{{{_W}}}rPr':
                            run.remove(child)
                    t = etree.SubElement(run, f'{{{_W}}}t')
                    t.text = name
                    t.set(f'{{{_XML}}}space', 'preserve')
                    filled += 1
                if sdts:
                    data = etree.tostring(root, xml_declaration=True, encoding='UTF-8',
                                          standalone=True)
            zout.writestr(item, data)
    os.replace(tmp, docx_path)
    return filled


def unfilled_recipient_controls(docx_path):
    """Count Recipient controls still showing [Recipient]."""
    n = 0
    with zipfile.ZipFile(docx_path) as z:
        for name in z.namelist():
            if re.match(r'word/(document|header\d*|footer\d*)\.xml$', name):
                for sdt in _recipient_sdts(etree.fromstring(z.read(name))):
                    text = ''.join(t.text or '' for t in sdt.iter(f'{{{_W}}}t'))
                    if not text.strip() or text.strip() == '[Recipient]':
                        n += 1
    return n


def _expand_newlines_to_breaks(root):
    """A fill value with newlines (a multi-line {addressee} block) becomes
    text / <w:br/> / text inside the same run, so the address stacks the way
    a typed address does and keeps the run's formatting (9/14/2026)."""
    for t in list(root.iter(f'{{{_W}}}t')):
        if not t.text or '\n' not in t.text:
            continue
        parts = t.text.split('\n')
        t.text = parts[0]
        t.set(f'{{{_XML}}}space', 'preserve')
        prev = t
        for part in parts[1:]:
            br = etree.SubElement(t.getparent(), f'{{{_W}}}br')
            prev.addnext(br)
            nt = etree.SubElement(t.getparent(), f'{{{_W}}}t')
            nt.text = part
            nt.set(f'{{{_XML}}}space', 'preserve')
            br.addnext(nt)
            prev = nt


def remaining_placeholders(docx_path):
    """List {…} placeholders still present in document/header/footer parts
    (text cached inside property-bound controls is ignored — Word refreshes
    it from the Subject/Title properties on open)."""
    found = set()
    with zipfile.ZipFile(docx_path) as z:
        for name in z.namelist():
            if not re.match(r'word/(document|header\d*|footer\d*)\.xml$', name):
                continue
            xml = z.read(name).decode('utf-8', errors='replace')
            xml = re.sub(r'<w:sdt>(?:(?!</w:sdt>).)*?w:dataBinding.*?</w:sdt>', '', xml, flags=re.S)
            text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', xml))
            found.update(re.findall(r'\{[^{}\n]{1,40}\}', text))
    return sorted(found)


# ---------------------------------------------------------------------------
# Table rendering
# ---------------------------------------------------------------------------

_HEADER_FILL = "D9D9D9"


def _add_cell_borders(cell, sz="4", color="000000"):
    """Add full borders to a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    existing = tcPr.find(qn('w:tcBorders'))
    if existing is not None:
        tcPr.remove(existing)
    tcBorders = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), sz)
        b.set(qn('w:space'), '0')
        b.set(qn('w:color'), color)
        tcBorders.append(b)
    tcPr.append(tcBorders)


def _shade_cell(cell, fill=_HEADER_FILL):
    """Apply background shading to a cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    existing = tcPr.find(qn('w:shd'))
    if existing is not None:
        tcPr.remove(existing)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def _set_header_repeat(row):
    """Mark a row to repeat as a header on subsequent pages."""
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def _set_table_borders(table, sz="4", color="000000"):
    """Apply full grid borders to a table."""
    tbl = table._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl.insert(0, tblPr)
    existing = tblPr.find(qn('w:tblBorders'))
    if existing is not None:
        tblPr.remove(existing)
    tblBorders = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), sz)
        b.set(qn('w:space'), '0')
        b.set(qn('w:color'), color)
        tblBorders.append(b)
    tblPr.append(tblBorders)


def _format_table_cell_paragraph(para):
    """Every paragraph the script puts in a table cell: line spacing exactly
    15 pt, 3 pt before, 3 pt after, left-aligned — never justified, and never
    Body Text's 24 pt (conventions §21 as revised by §22; 9/22/2026).
    Applied only to tables built from markdown; a frame's caption table is
    not touched."""
    pPr = para._p.get_or_add_pPr()
    spacing = pPr.find(qn('w:spacing'))
    if spacing is None:
        spacing = OxmlElement('w:spacing')
        pPr.append(spacing)
    spacing.set(qn('w:before'), '60')
    spacing.set(qn('w:after'), '60')
    spacing.set(qn('w:line'), '300')
    spacing.set(qn('w:lineRule'), 'exact')
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        pPr.append(ind)
    ind.set(qn('w:firstLine'), '0')
    jc = pPr.find(qn('w:jc'))
    if jc is None:
        jc = OxmlElement('w:jc')
        pPr.append(jc)
    jc.set(qn('w:val'), 'left')
    # keep pPr children in schema order (spacing, ind, jc among them)
    order = ['w:pStyle', 'w:keepNext', 'w:keepLines', 'w:pageBreakBefore',
             'w:framePr', 'w:widowControl', 'w:numPr', 'w:suppressLineNumbers',
             'w:pBdr', 'w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku',
             'w:wordWrap', 'w:overflowPunct', 'w:topLinePunct', 'w:autoSpaceDE',
             'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd', 'w:snapToGrid',
             'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:mirrorIndents',
             'w:suppressOverlap', 'w:jc', 'w:textDirection', 'w:textAlignment',
             'w:textboxTightWrap', 'w:outlineLvl', 'w:divId', 'w:cnfStyle',
             'w:rPr', 'w:sectPr', 'w:pPrChange']
    rank = {qn(k): i for i, k in enumerate(order)}
    kids = list(pPr)
    kids.sort(key=lambda e: rank.get(e.tag, rank[qn('w:rPr')] - 0.5))
    for k in kids:
        pPr.remove(k)
    for k in kids:
        pPr.append(k)


def _space_before_after_table(para):
    """The first paragraph after a table takes 12 pt space before (conventions
    §26; 10/23/2026) — w:spacing w:before="240" set directly on the
    paragraph, its other spacing values left as the style gives them. Applies
    to every template, court and correspondence alike."""
    para.paragraph_format.space_before = Pt(12)


def build_table(doc, rows):
    """Render rows as a Word table with full borders and bolded header row."""
    if not rows:
        return
    n_cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=n_cols)
    try:
        table.style = doc.styles['Table Grid']
    except KeyError:
        pass

    _set_table_borders(table)

    for r_idx, row in enumerate(rows):
        for c_idx in range(n_cols):
            cell = table.rows[r_idx].cells[c_idx]
            cell.text = ''
            para = cell.paragraphs[0]
            cell_text = row[c_idx] if c_idx < len(row) else ''
            cell_runs = parse_inline(cell_text) if cell_text else []
            if not cell_runs and cell_text:
                cell_runs = [(postprocess(smart_quotes(cell_text)), False, False)]
            for text, is_bold, is_italic in cell_runs:
                if not text:
                    continue
                run = para.add_run(text)
                if r_idx == 0:
                    run.bold = True
                elif is_bold:
                    run.bold = True
                if is_italic:
                    run.italic = True
            for cp in cell.paragraphs:
                _format_table_cell_paragraph(cp)
            _add_cell_borders(cell)
            if r_idx == 0:
                _shade_cell(cell)
        if r_idx == 0:
            _set_header_repeat(table.rows[0])
    return table


# ---------------------------------------------------------------------------
# Reference document handling: support .dotx by rewriting the content type
# ---------------------------------------------------------------------------

def _normalize_reference_template(reference_path):
    """Rewrite .dotx content type so python-docx can open it as a .docx."""
    if not reference_path:
        return None
    if reference_path.lower().endswith('.docx'):
        return reference_path
    if not reference_path.lower().endswith('.dotx'):
        return reference_path

    tmp_path = reference_path + '.normalized.docx'
    template_ct = (
        b'application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml'
    )
    document_ct = (
        b'application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'
    )
    with zipfile.ZipFile(reference_path, 'r') as zin:
        with zipfile.ZipFile(tmp_path, 'w', zipfile.ZIP_DEFLATED) as zout:
            for item in zin.namelist():
                data = zin.read(item)
                if item == '[Content_Types].xml':
                    data = data.replace(template_ct, document_ct)
                zout.writestr(item, data)
    return tmp_path


# ---------------------------------------------------------------------------
# Document title detection
# ---------------------------------------------------------------------------

_TITLE_KEYWORDS = (
    'AGREEMENT', 'MEMORANDUM', 'MOTION', 'BRIEF', 'OPPOSITION', 'REPLY',
    'RESPONSE', 'ORDER', 'JUDGMENT', 'STIPULATION', 'DECLARATION',
    'NOTICE', 'COMPLAINT', 'ANSWER', 'PETITION', 'OBJECTION',
    'REPORT',
)


# Research-memo section headings that would otherwise match ANSWER / a
# keyword as a word (10/23/2026; "Short Answers" was styled as the
# document Title and every earlier heading demoted to Body Text).
_NOT_TITLE_RE = re.compile(r'^(SHORT ANSWERS?|QUESTIONS? PRESENTED)$')


def _looks_like_document_title(text):
    """Return True if text contains a document-title keyword as a whole word
    (ANSWER must not match "Short Answers"; NOTICE must not match "Privacy
    Notice and Consent" inside a longer heading only when it is a word)."""
    if not text:
        return False
    upper = text.upper()
    if _NOT_TITLE_RE.match(upper.strip()):
        return False
    return any(re.search(r'\b' + kw + r'\b', upper) for kw in _TITLE_KEYWORDS)


def apply_title_and_caption_logic(classified):
    """Find the document title H1; demote earlier headings to Body Text."""
    title_idx = None
    for i, (style, content) in enumerate(classified):
        if style == 'Heading 1' and _looks_like_document_title(content):
            title_idx = i
            break
    if title_idx is None:
        return classified

    out = []
    for i, (style, content) in enumerate(classified):
        if i < title_idx and style.startswith('Heading'):
            out.append(('Body Text', content))
        elif i == title_idx:
            out.append(('Title', content))
        else:
            out.append((style, content))
    return out


# ---------------------------------------------------------------------------
# Footer: centered page number on every page
# ---------------------------------------------------------------------------

def apply_footer_page_numbers(doc):
    """Set a centered PAGE field in the footer of every section."""
    for section in doc.sections:
        section.different_first_page_header_footer = False

        footer = section.footer
        for para in list(footer.paragraphs):
            p_el = para._element
            p_el.getparent().remove(p_el)
        para = footer.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        try:
            para.style = doc.styles['Footer']
        except KeyError:
            pass

        run = para.add_run()

        fldChar_begin = OxmlElement('w:fldChar')
        fldChar_begin.set(qn('w:fldCharType'), 'begin')
        run._element.append(fldChar_begin)

        instrText = OxmlElement('w:instrText')
        instrText.set(qn('xml:space'), 'preserve')
        instrText.text = 'PAGE'
        run._element.append(instrText)

        fldChar_end = OxmlElement('w:fldChar')
        fldChar_end.set(qn('w:fldCharType'), 'end')
        run._element.append(fldChar_end)

        _set_run_font(run.font, name='Times New Roman', size_pt=12, color=(0, 0, 0))


def _template_has_page_numbers(doc):
    """True when any footer OR header part of the reference already carries
    a PAGE field — firm court templates and case shells number in the footer
    (Case No. / – PAGE – / title); the letterheads, fax, and memo number in
    the continuation header. Either way the reference's own parts are kept,
    not rebuilt, and no footer is added."""
    for rel in doc.part.rels.values():
        if rel.reltype.endswith('/footer') or rel.reltype.endswith('/header'):
            xml = rel.target_part.blob.decode('utf-8', errors='replace')
            if re.search(r'instrText[^>]*>\s*PAGE\b', xml) or 'fldSimple w:instr=" PAGE' in xml:
                return True
    return False


def _relink_numbered_footer(doc):
    """Repair a case shell whose text section is not linked to its numbered
    footer (12/29/2026).

    A shell can carry a footer part with a PAGE field that no section uses;
    _template_has_page_numbers() finds the part, so no footer is added and
    the document prints without page numbers. This looks at the footer (and
    header) the LAST section actually uses, its own or one inherited from an
    earlier section. When neither has a PAGE field and an unused numbered
    footer part exists, the last section is linked to that part. The caption
    section is left alone: a cover page carries no number (conventions 16).
    Returns the part name linked, or None when nothing needed repair."""
    page = re.compile(r'instrText[^>]*>\s*PAGE\b|w:instr="\s*PAGE\b')
    rels = doc.part.rels

    def numbered(rid):
        return rid in rels and bool(page.search(
            rels[rid].target_part.blob.decode('utf-8', errors='replace')))

    sects = list(doc.element.body.iter(qn('w:sectPr')))
    if not sects:
        return None
    used, current = set(), {}
    for sect in sects:
        for kind in ('footer', 'header'):
            for ref in sect.findall(qn(f'w:{kind}Reference')):
                rid = ref.get(qn('r:id'))
                used.add(rid)
                if ref.get(qn('w:type'), 'default') == 'default':
                    current[kind] = rid
    if any(numbered(rid) for rid in current.values()):
        return None
    spare = [(str(rel.target_part.partname), rid)
             for rid, rel in rels.items()
             if rel.reltype.endswith('/footer') and rid not in used
             and numbered(rid)]
    if not spare:
        return None
    # Several spare footers: the highest-numbered part is the one the firm
    # templates use for the text section.
    spare.sort(key=lambda t: int((re.findall(r'(\d+)\.xml$', t[0]) or [0])[0]))
    name, rid = spare[-1]
    last = sects[-1]
    for ref in last.findall(qn('w:footerReference')):
        if ref.get(qn('w:type'), 'default') == 'default':
            ref.set(qn('r:id'), rid)
            break
    else:
        ref = OxmlElement('w:footerReference')
        ref.set(qn('w:type'), 'default')
        ref.set(qn('r:id'), rid)
        last.insert(0, ref)
    return name


# Deposition outlines (10/23/2026): Depo Outline.dotx and any outline
# built from it. Every question is a numbered outline heading (Heading 1-6,
# I. / A. / 1. / a. / i. / bullet); exhibit and document references use the
# shaded "Text" box style. The template's styles, fonts, header
# (Title control, {Date}, Page N), and section are kept exactly as found:
# no style rewrite, no font sweep, no footer, no title/caption logic.
_OUTLINE_NAME_RE = re.compile(r'depo(sition)?[\s_-]*outline', re.I)


def _is_outline_reference(reference_path):
    return bool(reference_path) and bool(
        _OUTLINE_NAME_RE.search(os.path.basename(reference_path)))


# Correspondence and internal templates (9/14/2026): letterheads, fax,
# memo, and any case letter built from one. These keep their own styles,
# headers, footers, and section properties (titlePg included) — the
# court-pleading defaults do not apply.
_CORRESPONDENCE_NAME_RE = re.compile(
    r'(letterhead|\bfax\b|memorandum|\bmemo\b|\bletter\b)', re.I)


def _is_correspondence_reference(reference_path, doc):
    """Filename says letterhead / fax / memorandum / letter, or the reference
    numbers pages in a header and binds no Case No./Title control (the shape
    of every letter built from a firm letterhead)."""
    if not reference_path:
        return False
    if _CORRESPONDENCE_NAME_RE.search(os.path.basename(reference_path)):
        return True
    header_page = False
    for rel in doc.part.rels.values():
        if rel.reltype.endswith('/header'):
            xml = rel.target_part.blob.decode('utf-8', errors='replace')
            if re.search(r'instrText[^>]*>\s*PAGE\b', xml):
                header_page = True
    if not header_page:
        return False
    body_xml = etree.tostring(doc.element.body, encoding='unicode')
    bound = re.search(r'w:dataBinding[^>]*xpath="[^"]*(?:subject|title)', body_xml, re.I)
    return bound is None


# Internal memos (10/23/2026): Memorandum.dotx and any memo built from
# it keep the template's own faces (plugin template: Times New Roman text,
# Arial banner and headings). No Times New Roman sweep of styles, numbering,
# or runs; styles the template lacks are created in the template's Normal font.
def _is_memo_reference(reference_path, doc=None):
    """Filename is Memorandum.dotx, or the reference's body carries the
    "Memorandum" banner plus the {Recipient} / TO: header block."""
    if not reference_path or not os.path.exists(reference_path):
        return False
    if os.path.basename(reference_path).lower() == 'memorandum.dotx':
        return True
    try:
        if doc is not None:
            xml = etree.tostring(doc.element.body, encoding='unicode')
        else:
            with zipfile.ZipFile(reference_path) as z:
                xml = z.read('word/document.xml').decode('utf-8', errors='replace')
    except Exception:
        return False
    text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', xml))
    return 'Memorandum' in text and (
        '{Recipient}' in text or re.search(r'\bTO:', text) is not None)


# ---------------------------------------------------------------------------
# Sections: cover page, preliminary matter (roman), memorandum (arabic from 1)
# ---------------------------------------------------------------------------

def _find_body_placeholder(body):
    """Return the paragraph element whose text is exactly {BODY}, or None."""
    for p in body.iter(qn('w:p')):
        text = ''.join(t.text or '' for t in p.iter(qn('w:t'))).strip()
        if text == '{BODY}':
            # climb out of a block-level content control, if any
            while p.getparent() is not body:
                p = p.getparent()
            return p
    return None


def _wrap_bare_run_sdts(body):
    """Wrap any body-level content control that holds bare runs in a paragraph.

    A caption's Title control saved as a body-level <w:sdt> whose sdtContent
    holds <w:r> runs with no enclosing <w:p> renders merged into the next
    paragraph (a case shell, 9/24/2026: the document title replaced the
    "Introduction" heading). Wrap it in a Title-style paragraph when the
    control carries the Title alias; otherwise use the style of the following
    paragraph. Yellow highlighting is a placeholder marker, so w:highlight is
    stripped from the control's properties and its runs. Prints a warning
    naming each fix.
    """
    fixed = []
    for sdt in list(body.findall(qn('w:sdt'))):
        content = sdt.find(qn('w:sdtContent'))
        if content is None:
            continue
        if content.find(qn('w:p')) is not None or content.find(qn('w:r')) is None:
            continue
        alias = None
        sdt_pr = sdt.find(qn('w:sdtPr'))
        if sdt_pr is not None:
            alias_el = sdt_pr.find(qn('w:alias'))
            if alias_el is not None:
                alias = alias_el.get(qn('w:val'))
        style = None
        if alias and alias.strip().lower() == 'title':
            style = 'Title'
        else:
            nxt = sdt.getnext()
            while nxt is not None and nxt.tag != qn('w:p'):
                nxt = nxt.getnext()
            if nxt is not None and nxt.find(qn('w:pPr')) is not None:
                ps = nxt.find(qn('w:pPr')).find(qn('w:pStyle'))
                if ps is not None:
                    style = ps.get(qn('w:val'))
        for hl in list(sdt.iter(qn('w:highlight'))):
            hl.getparent().remove(hl)
        para = OxmlElement('w:p')
        if style:
            ppr = OxmlElement('w:pPr')
            pstyle = OxmlElement('w:pStyle')
            pstyle.set(qn('w:val'), style)
            ppr.append(pstyle)
            para.append(ppr)
        sdt.addprevious(para)
        para.append(sdt)
        fixed.append(f"{alias or 'unnamed'} control -> {style or 'Normal'} paragraph")
    if fixed:
        print("Warning: body-level content control(s) holding bare runs were "
              "wrapped in a paragraph (would otherwise merge into the next "
              "paragraph): " + '; '.join(fixed) + ". Fix the shell itself "
              "(word-document-conventions.md §14).")
    return fixed


def _clone_sectpr(final_sectpr):
    sp = copy.deepcopy(final_sectpr)
    for tag in ('w:titlePg', 'w:type'):
        el = sp.find(qn(tag))
        if el is not None:
            sp.remove(el)
    return sp


def _set_pgnumtype(sectpr, fmt=None, start=None):
    pnt = sectpr.find(qn('w:pgNumType'))
    if pnt is None:
        pnt = OxmlElement('w:pgNumType')
        cols = sectpr.find(qn('w:cols'))
        if cols is not None:
            cols.addprevious(pnt)
        else:
            sectpr.append(pnt)
    for attr, val in (('w:fmt', fmt), ('w:start', start)):
        if val:
            pnt.set(qn(attr), str(val))
        elif qn(attr) in pnt.attrib:
            del pnt.attrib[qn(attr)]


def _end_section_before(para_el, sectpr):
    """Insert an empty paragraph carrying sectpr immediately before para_el,
    which closes the section that precedes para_el."""
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    pPr.append(sectpr)
    p.append(pPr)
    para_el.addprevious(p)
    return p


def _point_first_header_at_default(sectpr):
    """titlePg switches a section to its first-page header. On pleading paper
    the line numbers live in the header, and a template's first-page header
    can be a different (legacy) part, so point the `first` headerReference at
    the default header: only the footer changes on the cover (conventions,
    cover pages). With no default header in the section, drop the `first`
    reference so the page inherits what it had."""
    default = first = None
    for ref in sectpr.findall(qn('w:headerReference')):
        if ref.get(qn('w:type')) == 'default':
            default = ref
        elif ref.get(qn('w:type')) == 'first':
            first = ref
    if default is None:
        if first is not None:
            sectpr.remove(first)
        return
    if first is None:
        first = OxmlElement('w:headerReference')
        first.set(qn('w:type'), 'first')
        default.addnext(first)
    first.set(qn('r:id'), default.get(qn('r:id')))


def apply_cover_to_frame(doc):
    """--cover-page on a frame that already carries its own sections (CA
    Pleading: caption / notice / TOC-TOA / memorandum). The caption section
    becomes the cover: standard header kept, first-page footer with no PAGE
    field, and numbering begins at 1 (in the next section's own format) on
    the page after the cover."""
    sections = doc.sections
    if len(sections) < 2:
        return False
    _point_first_header_at_default(sections[0]._sectPr)
    _ensure_unnumbered_first_footer(doc, sections[0])
    nxt = sections[1]._sectPr
    # the caption stands alone: the next section starts on a new page even
    # where the template runs it on from the caption (a continuous break)
    typ = nxt.find(qn('w:type'))
    if typ is not None and typ.get(qn('w:val')) == 'continuous':
        nxt.remove(typ)
    pnt = nxt.find(qn('w:pgNumType'))
    fmt = pnt.get(qn('w:fmt')) if pnt is not None else None
    _set_pgnumtype(nxt, fmt=fmt, start=1)
    return True


def _ensure_unnumbered_first_footer(doc, section):
    """Give `section` a first-page footer with no PAGE field (Case No. and
    title lines kept). Uses the template's own first-page footer when one
    exists; otherwise clones the default footer and strips the field."""
    section.different_first_page_header_footer = True
    first = section.first_page_footer
    if not first.is_linked_to_previous:
        xml = first._element
        if not re.search(r'PAGE', etree.tostring(xml).decode('utf-8')):
            return
    first.is_linked_to_previous = False
    src = section.footer._element
    dst = first._element
    for child in list(dst):
        dst.remove(child)
    for child in src:
        dst.append(copy.deepcopy(child))
    # strip PAGE field runs (begin..end) and the dash runs around them
    for p in dst.iter(qn('w:p')):
        # every run in the paragraph, including runs inside a content control
        # (Pleading.dotx keeps its PAGE field in a "Page Numbers" control)
        runs = list(p.iter(qn('w:r')))
        drop, inside = [], False
        for r in runs:
            fc = r.find(qn('w:fldChar'))
            if fc is not None and fc.get(qn('w:fldCharType')) == 'begin':
                inside = True
            if inside:
                drop.append(r)
            if fc is not None and fc.get(qn('w:fldCharType')) == 'end':
                inside = False
        if drop:
            i0, i1 = runs.index(drop[0]), runs.index(drop[-1])
            for r in runs[max(0, i0 - 2):i0] + runs[i1 + 1:i1 + 2]:
                t = ''.join(x.text or '' for x in r.iter(qn('w:t'))).strip()
                if t in ('–', '-', ''):
                    drop.append(r)
            for r in drop:
                r.getparent().remove(r)


def apply_sections(doc, body_first_el, cover_break_el, prelim_break_el, memo_break_el):
    """Lay out the sections per the firm pagination rule (9/3/2026):
    - cover (caption only, no text): no page number; numbering begins on the
      next page (cover_break_el = first element of the page after the cover)
    - preliminary matter (notice of motion, TOC, TOA): lowercase roman from i
    - memorandum: arabic, restarting at 1
    Every page that carries text is numbered, so titlePg is removed from the
    body section unless the cover break asks for it."""
    body = doc.element.body
    final = body.find(qn('w:sectPr'))
    if final is None:
        return
    # preliminary matter = everything between the cover (or the top of the
    # body) and the memorandum title; empty when the memorandum comes first
    prelim_start = cover_break_el if cover_break_el is not None else body_first_el
    has_prelim = memo_break_el is not None and prelim_start is not memo_break_el
    if memo_break_el is not None and has_prelim:
        sp = _clone_sectpr(final)
        _set_pgnumtype(sp, fmt='lowerRoman', start=1)
        _end_section_before(memo_break_el, sp)
        _set_pgnumtype(final, fmt=None, start=1)
    tp = final.find(qn('w:titlePg'))
    if tp is not None:
        final.remove(tp)
    if cover_break_el is not None:
        sp = _clone_sectpr(final)
        _set_pgnumtype(sp, fmt=None, start=None)
        tp = OxmlElement('w:titlePg')
        cols = sp.find(qn('w:cols'))
        if cols is not None:
            cols.addprevious(tp)
        else:
            sp.append(tp)
        _point_first_header_at_default(sp)
        _end_section_before(cover_break_el, sp)
        _ensure_unnumbered_first_footer(doc, doc.sections[0])
        # numbering begins on the first page after the cover, which always
        # starts with a nextPage break, never a continuous one (conventions §37)
        nxt = doc.sections[1]._sectPr
        typ = nxt.find(qn('w:type'))
        if typ is not None and typ.get(qn('w:val')) == 'continuous':
            nxt.remove(typ)
        if memo_break_el is not None and has_prelim:
            _set_pgnumtype(nxt, fmt='lowerRoman', start=1)
        else:
            _set_pgnumtype(nxt, fmt=None, start=1)


# ---------------------------------------------------------------------------
# {BODY} page break and signature-block Keep with next (conventions §§40, 41)
# ---------------------------------------------------------------------------

def _set_ppr_flag(p_el, tag, val=None):
    """Set an on/off paragraph property (w:keepNext, w:pageBreakBefore) on a
    paragraph element in schema order; val='0' turns it off explicitly."""
    pPr = p_el.find(qn('w:pPr'))
    if pPr is None:
        pPr = OxmlElement('w:pPr')
        p_el.insert(0, pPr)
    el = pPr.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        order = ['w:pStyle', 'w:keepNext', 'w:keepLines', 'w:pageBreakBefore']
        idx = order.index(tag)
        before = [pPr.find(qn(t)) for t in order[:idx + 1]]
        before = [b for b in before if b is not None]
        if before:
            before[-1].addnext(el)
        else:
            pPr.insert(0, el)
    if val is None:
        if qn('w:val') in el.attrib:
            del el.attrib[qn('w:val')]
    else:
        el.set(qn('w:val'), val)
    return el


def _has_page_break_before(p_el):
    pPr = p_el.find(qn('w:pPr')) if p_el is not None else None
    el = pPr.find(qn('w:pageBreakBefore')) if pPr is not None else None
    return el is not None and el.get(qn('w:val')) not in ('0', 'false')


_ATTORNEYS_FOR_RE = re.compile(r'^\s*(Attorneys|Counsel)\s+for\b')


_SIGNATURE_START_RE = re.compile(
    r'^\s*(Dated\b|DATED\b|Respectfully submitted|I declare under penalty|/s/|By:)')


def _keep_last_body_with_signature(last_el):
    """Keep with next on the last converted body paragraph when the frame's
    signature section (or a declaration's jurat) follows it, so the signature
    block never starts a page alone (conventions §47, 12/4/2026)."""
    if last_el is None or last_el.tag != qn('w:p'):
        return False
    nxt = last_el.getnext()
    while nxt is not None:
        if nxt.tag == qn('w:p'):
            text = ''.join(t.text or '' for t in nxt.iter(qn('w:t'))).strip()
            if text:
                if _SIGNATURE_START_RE.match(text):
                    _set_ppr_flag(last_el, 'w:keepNext')
                    return True
                return False
        elif nxt.tag == qn('w:tbl'):
            return False
        nxt = nxt.getnext()
    return False


def conform_signature_blocks(body):
    """Signature blocks kept from a court frame (conventions §40): the
    "Attorneys for ..." / "Counsel for ..." line under a block has Keep with
    next off, set on the paragraph, and the line above it keeps with next, so
    a page break can fall between blocks but never inside one. Only blocks
    after a "/s/" signature line are touched (not the cover-page counsel
    block). Returns the number of lines set."""
    paras = [p for p in body.iter(qn('w:p'))
             if not any(a.tag in (qn('w:tbl'), qn('w:txbxContent'))
                        for a in p.iterancestors())]
    texts = [''.join(t.text or '' for t in p.iter(qn('w:t'))) for p in paras]
    seen_sig, n = False, 0
    for i, t in enumerate(texts):
        if '/s/' in t:
            seen_sig = True
        elif seen_sig and _ATTORNEYS_FOR_RE.match(t):
            _set_ppr_flag(paras[i], 'w:keepNext', '0')
            j = i - 1
            while j >= 0 and not texts[j].strip():
                j -= 1
            if j >= 0:
                _set_ppr_flag(paras[j], 'w:keepNext')
            n += 1
    return n


# ---------------------------------------------------------------------------
# Paragraph builder: handles inline text + footnote references
# ---------------------------------------------------------------------------

def _add_runs_with_fns(para, content):
    """Add text runs to para, inserting Word footnote refs at placeholders."""
    parts = _FN_RE.split(content)
    for idx, part in enumerate(parts):
        if idx % 2 == 0:
            runs = parse_inline(part)
            if not runs and part:
                runs = [(postprocess(smart_quotes(part)), False, False)]
            # The inline parser strips a segment's leading whitespace, so the
            # space between a footnote marker and the next word was lost
            # ("count.[^1] The" came out "count.1The"). Restore it as its own
            # plain run, so it is never italic or bold (12/4/2026).
            if idx > 0 and part[:1].isspace() and runs \
                    and not runs[0][0][:1].isspace():
                runs.insert(0, (' ', False, False))
            for text, is_bold, is_italic in runs:
                if not text:
                    continue
                run = para.add_run(text)
                if is_bold:
                    run.bold = True
                if is_italic:
                    run.italic = True
        else:
            _fn_ref_run(para, int(part))


# ---------------------------------------------------------------------------
# Document generation
# ---------------------------------------------------------------------------

def build_docx(classified, output_path, reference_path=None, footnotes_dict=None,
               single_section=False, cover_page=False, correspondence=None,
               outline=False, memo=None, court_spacing='exact'):
    """Build a Word document from classified lines.

    outline: a deposition outline (Depo Outline.dotx). The reference's styles,
    header, and section are kept exactly as found; nothing is restyled, no
    footer is added, and no section breaks are inserted.

    memo (None = auto-detect from the reference): an internal memo built from
    Memorandum.dotx is correspondence whose fonts are also kept — no Times New
    Roman sweep; new styles are created in the template's Normal font.

    Title detection (apply_title_and_caption_logic) runs here, only for court
    documents: correspondence and internal frames carry their own banner and
    never need a Title paragraph (10/23/2026).

    correspondence (None = auto-detect from the reference): a letterhead,
    fax, memo, or case letter keeps its own Body Text / Heading / list style
    definitions (font sweep only), gets no footer, and keeps every sectPr
    exactly as found — titlePg and header references included — so the
    continuation header stays off page 1 (9/14/2026).

    Reference templates: if the reference body contains a paragraph whose text
    is exactly {BODY}, the template is used as a FRAME — everything before and
    after {BODY} (caption, notice text, signature block, jurat) is kept and the
    converted markdown replaces the placeholder. Without {BODY} the body is
    cleared and only the styles, section properties, and footers survive.

    Footers: a reference whose footers already carry a PAGE field (firm
    templates, case shells) keeps them; otherwise a centered PAGE footer is
    added to every section.

    Sections (unless single_section): a title "Memorandum of Points and
    Authorities" (or <!-- section: memorandum -->) starts the memorandum;
    anything before it is preliminary matter numbered i, ii, ...; the
    memorandum restarts at 1. cover_page (or <!-- section: cover --> in the
    markdown) makes the caption a caption-only cover with no page number.

    If footnotes_dict is provided ({int: str}), footnote references in the
    body are wired to proper Word footnotes via zip-level injection.
    """

    normalized_ref = _normalize_reference_template(reference_path)

    anchor = None
    if normalized_ref and os.path.exists(normalized_ref):
        doc = Document(normalized_ref)
        body = doc.element.body
        anchor = _find_body_placeholder(body)
        if anchor is not None:
            _wrap_bare_run_sdts(body)
        if anchor is None:
            for child in list(body):
                if child.tag.endswith('}sectPr'):
                    continue
                body.remove(child)
    else:
        doc = Document()
        body = doc.element.body

    if outline:
        print("Deposition outline reference: template styles, header, and "
              "section kept as found (no restyling, no font sweep).")
        correspondence = False
        memo = False
        single_section = True
        cover_page = False
    else:
        if memo is None:
            memo = _is_memo_reference(reference_path, doc)
        if memo:
            correspondence = True
        elif correspondence is None:
            correspondence = _is_correspondence_reference(reference_path, doc)
    if memo:
        print("Memo reference: template fonts kept (no Times New Roman sweep).")
    elif correspondence:
        print("Correspondence reference: template styles, headers, footers, "
              "and sections kept as found (font sweep only; no footer added).")
        single_section = True
        cover_page = False

    if not outline and not correspondence:
        classified = apply_title_and_caption_logic(classified)

    # Court-paper line spacing is a firm setting (firm-settings.md,
    # word.court_line_spacing; conventions §43): exact (default) keeps
    # the house spacing below; double sets every exactly-24-pt style to Word's
    # "Double" on papers without line numbers; template leaves the paragraph
    # spacing of the firm's own court templates as found.
    court_doc = not outline and not correspondence and not memo
    if not outline:
        keep_template = court_doc and court_spacing == 'template'
        if keep_template and _is_lined_reference(doc, reference_path):
            # Line-numbered pleading paper stays on the exactly-24 pt grid
            # under every setting, so each line sits beside its number.
            keep_template = False
            print('Court spacing: template is not applied to line-numbered '
                  'pleading paper; exactly 24 pt kept.')
        ensure_styles(doc, fonts_only=bool(correspondence) or keep_template,
                      keep_fonts=bool(memo), court_template=keep_template,
                      unlined_court=court_doc
                      and not _is_lined_reference(doc, reference_path),
                      lined_court=court_doc
                      and _is_lined_reference(doc, reference_path))
        if keep_template:
            print("Court spacing: template (the reference's own paragraph "
                  "spacing kept; fonts swept).")
        elif court_doc and court_spacing == 'double':
            if _is_lined_reference(doc, reference_path):
                print("Court spacing: double is not applied to line-numbered "
                      "pleading paper; exactly 24 pt kept.")
            else:
                n = _double_space_styles(doc)
                print(f'Court spacing: double ({n} style(s) changed from '
                      'exactly 24 pt to Word "Double").')
        ensure_list_numbering(doc)
    if court_doc:
        relinked = _relink_numbered_footer(doc)
        if relinked:
            print(f'Page numbers: the reference had a numbered footer '
                  f'({relinked}) that its text section did not use; linked '
                  'it. Fix the case shell too, and check the page numbers.')
    if not outline and not correspondence and not _template_has_page_numbers(doc):
        apply_footer_page_numbers(doc)

    # Numbered items ("1.") take the template's Numbered Paragraph style in
    # court documents (pleadings, declarations, orders, discovery, case
    # shells); memos, letters, outlines, and templates without that style
    # keep Numbered List (11/3/2026; conventions §5, §23).
    numbered_item_style = 'Numbered List'
    if not outline and not correspondence and not memo:
        names = {st.name for st in doc.styles}
        for cand in ('Numbered Paragraph', 'Numbered Paragraph AET'):
            if cand in names:
                numbered_item_style = cand
                break
    classified = [(numbered_item_style if st == 'Numbered Item' else st, c)
                  for st, c in classified]
    if numbered_item_style != 'Numbered List':
        print(f'Numbered items ("1.") -> {numbered_item_style}; "1)" -> Numbered List')

    prev_was_blockquote = False
    prev_was_table = False
    list_prev = None       # style of the list block in progress
    list_nums = {}         # style -> (numId, ilvl) of its current list
    missing_styles = set()
    first_el = None
    last_el = None
    cover_break = prelim_break = memo_break = None
    pending_marker = None

    def _place(el):
        """Move a freshly appended element to the {BODY} anchor (frame mode)."""
        if anchor is not None:
            anchor.addprevious(el)
        return el

    for style_name, content in classified:
        if style_name == 'empty':
            continue

        if style_name == 'Section':
            pending_marker = content
            continue

        if style_name == 'Table':
            table = build_table(doc, content)
            el = _place(table._tbl)
            prev_was_table = True
            list_prev = None
        elif style_name == 'Signature Line':
            list_prev = None
            para = add_signature_line(doc, content)
            if prev_was_table:
                _space_before_after_table(para)
                prev_was_table = False
            el = _place(para._p)
        else:
            actual_style = style_name
            if style_name == 'Body Text' and prev_was_blockquote:
                actual_style = 'Flush Body Text'

            if style_name == 'Block Quote':
                prev_was_blockquote = True
            elif style_name != 'empty':
                prev_was_blockquote = False

            try:
                para = doc.add_paragraph(style=actual_style)
            except KeyError:
                missing_styles.add(actual_style)
                para = doc.add_paragraph(style='Normal')

            if prev_was_table:
                _space_before_after_table(para)
                prev_was_table = False
            _add_runs_with_fns(para, content)
            el = _place(para._p)

            # A numbered or lettered list that starts again at 1 or a. gets
            # its own numbering instance, so Word restarts it instead of
            # continuing the list before it. A list resumed at a later number
            # (after a block quote or table) continues. Numbered Paragraph
            # numbers continuously and is never restarted (12/4/2026).
            if actual_style in _RESTARTING_LISTS and not outline:
                typed = getattr(content, 'num', None)
                if list_prev != actual_style or typed == 1:
                    if typed in (None, 1):
                        list_nums[actual_style] = _restart_list(doc, actual_style)
                if list_nums.get(actual_style):
                    _set_paragraph_list(para, *list_nums[actual_style])
                list_prev = actual_style
            else:
                list_prev = None

            if style_name in ('Title', 'Heading 1') and memo_break is None \
                    and _MEMORANDUM_TITLE_RE.match(content or ''):
                memo_break = el

        if first_el is None:
            first_el = el
        last_el = el
        if pending_marker == 'cover' and cover_break is None:
            cover_break = el
        elif pending_marker == 'preliminary' and prelim_break is None:
            prelim_break = el
        elif pending_marker == 'memorandum' and memo_break is None:
            memo_break = el
        pending_marker = None

    if anchor is not None:
        if cover_page and cover_break is None:
            # the frame's caption becomes the cover; numbering starts with the body
            cover_break = first_el
        # A page break on the {BODY} placeholder belongs to the first body
        # paragraph and to no other (conventions §41).
        if anchor.tag == qn('w:p') and _has_page_break_before(anchor) \
                and first_el is not None and first_el.tag == qn('w:p'):
            _set_ppr_flag(first_el, 'w:pageBreakBefore')
            print("Page break before {BODY} kept on the first body paragraph.")
        anchor.getparent().remove(anchor)
        if not outline and not correspondence:
            conform_signature_blocks(body)
            if _keep_last_body_with_signature(last_el):
                print("Last body paragraph kept with the signature section "
                      "(conventions §47).")

    # A frame that already carries its own sections (CA Pleading: caption /
    # notice / TOC-TOA / memorandum) is laid out by the template; the body
    # lands inside the memorandum section and no breaks are added.
    frame_has_sections = anchor is not None and any(
        p.find(qn('w:pPr')) is not None and p.find(qn('w:pPr')).find(qn('w:sectPr')) is not None
        for p in body.iter(qn('w:p')))
    if not single_section and not frame_has_sections \
            and (memo_break is not None or cover_break is not None):
        apply_sections(doc, first_el, cover_break, prelim_break, memo_break)
    elif frame_has_sections and cover_page and not single_section \
            and apply_cover_to_frame(doc):
        print("Cover page: the frame's caption section carries no page number; "
              "numbering begins on the next page.")
    elif frame_has_sections and (memo_break is not None or cover_break is not None):
        print("Note: reference already has its own sections; no page-number "
              "sections were added (use the template's structure).")

    doc.save(output_path)

    # Inject footnotes after save so zip manipulation sees the complete file.
    if footnotes_dict:
        inject_footnotes_zip(output_path, footnotes_dict)

    if normalized_ref and normalized_ref != reference_path \
            and os.path.exists(normalized_ref):
        try:
            os.remove(normalized_ref)
        except OSError:
            pass

    if missing_styles:
        print(f"Warning: These styles were not found and 'Normal' was used: "
              f"{', '.join(sorted(missing_styles))}")

    return output_path




# ---------------------------------------------------------------------------
# Shell document properties (Subject = case number, Title = title fragment)
# ---------------------------------------------------------------------------

_BOUND_CONTROL_RE = re.compile(
    r'<w:sdt>.*?</w:sdt>', re.S)


def _bound_controls(docx_path):
    """Return {'subject': n, 'title': n} counts of content controls in the
    document, header, and footer parts that are data-bound to the core
    Subject / Title properties (xpath ending in ns0:subject / ns0:title)."""
    counts = {'subject': 0, 'title': 0}
    with zipfile.ZipFile(docx_path) as z:
        for name in z.namelist():
            if not re.match(r'word/(document|header\d*|footer\d*)\.xml$', name):
                continue
            xml = z.read(name).decode('utf-8', errors='replace')
            for sdt in _BOUND_CONTROL_RE.findall(xml):
                if 'w:dataBinding' not in sdt:
                    continue
                if re.search(r'xpath="[^"]*ns0:subject', sdt):
                    counts['subject'] += 1
                elif re.search(r'xpath="[^"]*ns0:title', sdt):
                    counts['title'] += 1
    return counts


def _placeholder_like(value):
    v = (value or '').strip()
    return (not v) or '{' in v or '[' in v


def apply_shell_properties(output_path, case_no=None, title=None):
    """Write --case-no / --title into the core Subject / Title properties and
    fail loudly if the output carries bound Case No. / Title controls whose
    property would be left empty or still bracketed."""
    doc = Document(output_path)
    if case_no is not None:
        doc.core_properties.subject = case_no
    if title is not None:
        doc.core_properties.title = title
    doc.save(output_path)

    counts = _bound_controls(output_path)
    problems = []
    if counts['subject'] and _placeholder_like(doc.core_properties.subject):
        problems.append(
            f"{counts['subject']} 'Case No.' control(s) are bound to the Subject "
            f"property, but Subject is {doc.core_properties.subject!r}. "
            "Pass --case-no <lead case number>.")
    if counts['title'] and _placeholder_like(doc.core_properties.title):
        problems.append(
            f"{counts['title']} 'Title' control(s) are bound to the Title property, "
            f"but Title is {doc.core_properties.title!r}. "
            "Pass --title <declarant / relief requested / motion title>.")
    if problems:
        sys.exit("Error: shell document properties not set — Word will render "
                 "the placeholder or a blank field on open.\n  " +
                 "\n  ".join(problems))
    return counts


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def convert(input_path, output_path, reference_path=None,
            strip_outline_numbers=True, case_no=None, title=None,
            fills=None, single_section=False, cover_page=False,
            correspondence=None, outline=None, recipient=None,
            court_spacing='exact'):
    """Full conversion pipeline: read markdown, process, write docx."""
    if outline is None:
        outline = _is_outline_reference(reference_path)
    with open(input_path, 'r', encoding='utf-8') as f:
        raw = f.read()

    if '\x00' in raw:
        raw = raw.replace('\x00', '')

    processed = preprocess(raw)

    # Extract [^n]: footnote definitions, then replace inline [^n] refs
    # with placeholders so the line classifier and mistune do not consume them.
    processed, footnotes_dict = extract_footnotes(processed)
    processed = mark_fn_refs(processed)

    classified = classify_lines(
        processed, strip_outline_numbers=strip_outline_numbers,
        outline=outline
    )
    # Title detection now happens in build_docx, after the reference is
    # classified: court documents only (10/23/2026).
    memo = (not outline) and _is_memo_reference(reference_path)
    build_docx(classified, output_path, reference_path,
               footnotes_dict=footnotes_dict if footnotes_dict else None,
               single_section=single_section, cover_page=cover_page,
               correspondence=correspondence, outline=outline, memo=memo,
               court_spacing=court_spacing)

    # Shell properties: set Subject/Title and refuse to leave a bound control
    # pointing at an empty or bracketed property.
    counts = apply_shell_properties(output_path, case_no=case_no, title=title)
    if counts['subject'] or counts['title']:
        print(f"Shell properties: Subject={case_no!r} Title={title!r} "
              f"({counts['subject']} Case No. control(s), {counts['title']} Title control(s))")

    # Rule B: Times New Roman in styles and numbering (heading numbers); the
    # theme fonts too when the reference is a court template or case shell
    # (bound Case No./Title controls) — letterheads keep their branded theme.
    # Memos (Memorandum.dotx) keep the template's own fonts: no sweep.
    court = bool(counts['subject'] or counts['title']) and not outline
    swept = 0 if (outline or memo) else sweep_package_fonts(output_path, theme=court)
    if swept:
        print(f"Font sweep: {swept} Equity/odd face reference(s) -> Times New Roman")

    if fills:
        done = fill_placeholders(output_path, fills)
        print("Filled: " + ", ".join(f"{k} x{v}" for k, v in done.items()))

    if recipient:
        n = fill_recipient(output_path, recipient)
        if n:
            print(f"Recipient: {recipient!r} -> {n} Recipient control(s) and core Category")
        else:
            print("Warning: --recipient given, but the reference has no Recipient "
                  "control (core Category set anyway).")
    open_recipients = unfilled_recipient_controls(output_path)
    if open_recipients:
        print(f"Warning: {open_recipients} Recipient control(s) still read [Recipient] "
              "- pass --recipient \"<addressee>\" (conventions §28).")

    dated_set = conform_cover_and_dated_lines(output_path)
    check_signature_underscores(output_path, skip=dated_set)
    left = remaining_placeholders(output_path)
    if left:
        print("Placeholders still open: " + ", ".join(left))

    print(f"Converted: {input_path} -> {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description='Convert legal markdown to styled Word document')
    parser.add_argument('input', help='Path to input .md file')
    parser.add_argument('output', help='Path to output .docx file')
    parser.add_argument('--reference', '-r', default=None,
                        help='Path to reference .docx or .dotx for style definitions. '
                             'A template or shell whose body contains a {BODY} '
                             'paragraph is used as a frame (caption and signature '
                             'block kept; the converted body replaces {BODY}).')
    parser.add_argument(
        '--keep-numbering', action='store_true',
        help="Preserve hard-coded outline numbers in heading text."
    )
    parser.add_argument('--case-no', default=None,
                        help='Lead case number -> core Subject property '
                             '(fills every bound "Case No." control)')
    parser.add_argument('--title', default=None,
                        help='Variable title fragment (declarant, relief requested, '
                             'motion title) -> core Title property '
                             '(fills every bound "Title" control)')
    parser.add_argument('--fill', action='append', default=[], metavar='KEY=VALUE',
                        help='Fill a {Placeholder} in the frame, e.g. '
                             '--fill "{Hearing Date}=March 3, 2027" (repeatable; '
                             'document, header, and footer parts)')
    parser.add_argument('--single-section', action='store_true',
                        help='Do not insert section breaks for preliminary matter '
                             '(roman numerals) or a cover page; keep the reference '
                             'section layout as is.')
    parser.add_argument('--cover-page', action='store_true',
                        help='The frame caption stands alone on page 1 with no page '
                             'number; numbering (i or 1) begins on the next page.')
    parser.add_argument('--correspondence', dest='correspondence',
                        action='store_true', default=None,
                        help='Treat the reference as a letterhead / fax / memo: keep '
                             'its styles, headers, footers, and sections as found. '
                             'Auto-detected from the filename (Letterhead, Fax, '
                             'Memorandum, Letter) or a header-numbered frame with no '
                             'bound Case No./Title control.')
    parser.add_argument('--no-correspondence', dest='correspondence',
                        action='store_false',
                        help='Force court-pleading handling even for a reference '
                             'the auto-detection calls correspondence.')
    parser.add_argument('--outline', dest='outline', action='store_true',
                        default=None,
                        help='Deposition outline: headings 1-6, "> " lines in the '
                             'shaded Text box style, template styles kept as found. '
                             'Auto-detected from a reference named "Depo Outline".')
    parser.add_argument('--no-outline', dest='outline', action='store_false',
                        help='Force ordinary handling for a reference whose name '
                             'says Depo Outline.')
    parser.add_argument('--recipient', default=None, metavar='NAME',
                        help='Letterheads: fill the continuation-header Recipient '
                             'control and the core Category property with the '
                             'addressee, e.g. --recipient "Mr. James Reed" '
                             '(conventions §28).')
    parser.add_argument('--court-spacing', default='exact',
                        choices=('exact', 'double', 'template'),
                        help='Court papers only; pass the firm setting '
                             'word.court_line_spacing. exact (default): '
                             'house spacing, text at exactly 24 pt. double: '
                             'every exactly-24-pt style becomes Word "Double" '
                             '(never on line-numbered pleading paper). '
                             'template: keep the paragraph spacing of the '
                             "firm's own template as found; a style it lacks "
                             'takes the template spacing (never on '
                             'line-numbered pleading paper; conventions §43).')
    args = parser.parse_args()

    if not os.path.exists(args.input):
        sys.exit(f"Error: Input file not found: {args.input}")

    fills = {}
    for item in args.fill:
        if '=' not in item:
            sys.exit(f"Error: --fill expects KEY=VALUE, got {item!r}")
        k, v = item.split('=', 1)
        # a literal backslash-n in a shell argument is a line break
        # (multi-line {addressee} blocks render as <w:br/>)
        fills[k.strip()] = v.replace('\\n', '\n')

    convert(
        args.input, args.output, args.reference,
        strip_outline_numbers=not args.keep_numbering,
        case_no=args.case_no, title=args.title,
        fills=fills or None, single_section=args.single_section,
        cover_page=args.cover_page, correspondence=args.correspondence,
        outline=args.outline, recipient=args.recipient,
        court_spacing=args.court_spacing,
    )



if __name__ == '__main__':
    main()
