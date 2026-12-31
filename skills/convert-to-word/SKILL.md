---
name: convert-to-word
description: Convert markdown text to properly formatted Word documents with legal document styles. MANDATORY TRIGGERS — convert markdown to word, convert to docx, format for word, paste to word, markdown to word, format markdown, create word document from markdown, md to docx. Use whenever Claude has generated markdown text (such as a brief section, motion, memo, letter, or any legal document) and the user wants it as a Word document, or when the user provides markdown and asks for a .docx. Also use when the user says "format this for Word," "make a Word doc," "convert this to Word," or references the old paste-and-format macro. This skill replaces the VBA PasteAndFormatMarkdown macro.
---

# Markdown-to-Word Conversion

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`.

Convert legal markdown to styled .docx files using Python (`mistune` + `python-docx`). This replaces the VBA PasteAndFormatMarkdown macro with a proper markdown parser that correctly handles inline formatting without crashing on legal citation patterns.

## Read First

Before any conversion or other Word-document work, read `references/word-document-conventions.md` in this skill's folder (firm formatting rules, letterhead-template gotchas, tracked-change editing) and, if it exists, `_system/word-conventions-pending.md` (rules announced since this plugin was built).

## When to Use

- User asks to convert markdown to a Word document
- User asks to "format this for Word" or "make a Word doc"
- Claude has drafted legal text in markdown and needs to deliver it as .docx
- User references the old VBA paste-and-format macro

## Quick Start

```bash
# Install dependencies (once per session)
pip install mistune python-docx --break-system-packages -q

# Convert markdown file to Word
python {SKILL_DIR}/scripts/md2docx.py input.md output.docx
```

## Workflow

### Step 1: Install dependencies

```bash
pip install mistune python-docx --break-system-packages -q
```

### Step 2: Save the markdown to a file

Write the markdown text to a `.md` file in the working directory. If the user has pasted the markdown in chat, save it. If Claude has generated it (e.g., a brief section), save that.

**Markdown-first workflow.** Draft in markdown and give the user the markdown for feedback first; convert to `.docx` only after feedback, or when the user asks for Word directly. Do not convert in the same pass as the first draft.

### Step 3: Run the conversion

```bash
python {SKILL_DIR}/scripts/md2docx.py input.md document.docx
```

Replace `{SKILL_DIR}` with the path of **this plugin's** copy of the skill (the directory the skill invocation reports). Do not `find` for `md2docx.py` and take the first hit — stale standalone duplicates of this script have existed outside the plugin and produce wrong styles.

**Court papers: pass the firm's line-spacing setting.** When the reference is a court template or case shell, read `word.court_line_spacing` in `_system/firm-settings.md` and pass it as `--court-spacing exact`, `--court-spacing double`, or `--court-spacing template` (conventions §43). With no key or no firm settings file, the value is `exact`, the script's default, and the flag can be left off.

### Step 3A: Court papers — look at every page before delivering

For a pleading, motion, brief, declaration, proposed order, discovery paper, or notice, check the layout by eye before delivering it (conventions §46). Convert the `.docx` to PDF (`soffice --headless --convert-to pdf --outdir <tmpdir> document.docx`), turn the pages into images (`pdftoppm -r 60 -png`) or read the PDF's pages directly, and look at every page. A long paper is still checked page by page, not sampled. Check:

- **Headings:** none alone at the foot of a page; even space before and after; no typed number beside an automatic one.
- **Signature blocks and certificates:** not split across pages; not alone on a page with no text above them; signature lines are rules, not underscores.
- **Tables:** borders complete; the header row repeats on a second page; no row cut off; even space above and below.
- **Lists:** bullets, numbers, and letters print; a new list starts at 1 or a.; numbered paragraphs run continuously.
- **Stray spaces and marks:** no double spaces, empty paragraphs, literal asterisks or pound signs, or open `{…}` placeholders.
- **Page breaks:** no blank page; no page holding only a line or two; each section starts where the template puts it.

Fix what is wrong, in the `.docx` or in the markdown followed by a new conversion, and look again. Say in the reply that the pages were checked, and name anything that could not be fixed. LibreOffice cannot lay out the line-numbered California templates faithfully: for those, check what the rendering does show (lists, tables, stray marks, placeholders), check spacing and page breaks in the XML, and tell the user the layout was not checked on pleading paper and should be looked at in Word. If no PDF converter is available, say the page check was not run. A letter or memo longer than one page gets the same look.

### Step 4: Deliver the file

Deliver the `.docx` with the session's file-delivery tool and, when a case folder is connected, save it beside its source in the case folder.

### Step 5: The docx-canonical rule — archive the .md, edit only the .docx

This rule is stated once, here; other skills and commands point to it. Once the `.docx` exists, it is the sole working version. **Move the source `.md` into an `_archive/` subfolder of the folder where the `.docx` lives** (create it on first use; keep the filename; `mv` works on the connected folder). Never delete the `.md` (9/10/2026), and never leave `.md` and `.docx` side by side in the working folder, which invites divergence. Make all later edits directly in the `.docx`; never re-run this conversion over a reviewed document absent the user's explicit instruction, because attorney edits made in Word exist only in the `.docx` and regeneration destroys them — the archived `.md` is a record of the draft as converted, not a source to rebuild from. For a brief, it is also the "before" that `/bartlebot:learn mine` compares with the filed version to build the firm's style exemplars. If a rebuild is unavoidable (e.g., corruption), extract the current `.docx` text, show the user what would change, and wait for approval first.

### Optional: Reference document

If the user has a Word template with custom styles, use the `--reference` flag. Both `.docx` and `.dotx` (Word template) files are supported:

```bash
python {SKILL_DIR}/scripts/md2docx.py input.md output.docx --reference /path/to/template.docx
python {SKILL_DIR}/scripts/md2docx.py input.md output.docx --reference /path/to/Memorandum.dotx
```

The reference document's style definitions (fonts, spacing, indentation) will be used in the output. For `.dotx` files, the script transparently rewrites the OOXML content type so python-docx can read the template. Without a reference doc, the script creates default legal document styles (12pt Times New Roman, justified, standard spacing).

### Optional: Keep hard-coded outline numbers

By default, leading outline markers in heading text (e.g., `# I. MOVING PAPERS`, `## A.1 — Summary`) are stripped so Word's heading styles can supply outline numbering on their own. If your reference document does *not* use numbered heading styles and you want the literal numbers to appear in the heading text, pass `--keep-numbering`:

```bash
python {SKILL_DIR}/scripts/md2docx.py input.md output.docx --keep-numbering
```

### Case shells and court templates: `--case-no` and `--title`

When `--reference` is a case shell or one of the court templates — firm copy in `_system/templates/` first, plugin second (conventions §15, template lookup) — (`CA Pleading.dotx`, `CA Declaration.dotx`, `CA Proposed Order.dotx`, `Pleading.dotx`, `Declaration.dotx`, `Proposed Order.dotx` — the `CA` set is California's line-numbered pleading paper; the unlined set serves every other court, per the word-templates selection rule; the two answer templates, `Answer.dotx` and `Answer - Texas.dotx`, are edited in place and are not conversion references: an answer is drafted in the template, not converted from markdown, conventions §42), the case number and document title are content controls data-bound to the core `Subject` and `Title` properties (see `references/word-document-conventions.md` §14). Set them on the command line — the script writes the properties after the transplant and **refuses to produce the file** if any bound control would be left pointing at an empty or bracketed property:

```bash
python {SKILL_DIR}/scripts/md2docx.py declaration.md "Declaration of Jane Doe.docx" \
    --reference "<case>/templates/Case-Declaration-Shell.docx" \
    --case-no 1:26-cv-00001 --title "Jane Doe"
```

`--title` takes only the variable fragment (declarant name, relief requested, motion title), never the whole title. Consolidated cases: pass the lead number only. Never edit the control text itself — Word overwrites it from the property on open.

### Frames: `{BODY}`, `--fill`, and the template set (v4.0.0)

Every plugin template in `references/templates/` — and every case shell created from one — contains a paragraph whose text is exactly `{BODY}`. When the `--reference` file has one, the script keeps the whole frame (caption, standing intro text, definitions, signature block, jurat, certificate of service) and drops the converted markdown in at `{BODY}`. Footers that already carry a PAGE field are kept exactly as they are. A reference without `{BODY}` still gets the old behavior (body cleared, styles and section properties kept).

Fill every other placeholder from the command line — the script replaces `{…}` text in document, header, and footer parts, run by run, so formatting survives:

```bash
python {SKILL_DIR}/scripts/md2docx.py body.md "Motion to Compel.docx" \
    --reference "<BartleBot folder>/_system/templates/CA Pleading.dotx" \
    --case-no 1:26-cv-00001 --title "Compel Further Responses" \
    --fill "{County}=Los Angeles" --fill "{Hearing Date}=March 3, 2027" \
    --fill "{Hearing Time}=9:00 a.m." --fill "{Department}=12" --fill "{Judge}=Hon. A. Judge" \
    --fill "{Signing Date}=September 8, 2026"
```

The script ends by listing any placeholder still open (`Placeholders still open: {Trial Date}`) — resolve every one before delivery. Where `{BODY}` sits in each template, and the full template list (court, discovery, letterhead, memo), is in `references/word-document-conventions.md` §15.

### Letters, faxes, and memos: correspondence references

A letterhead (an attorney's `<Initials> Letterhead.dotx` in `_system/templates/`, or the plugin's generic `Letterhead.dotx`), `Fax.dotx`, `Memorandum.dotx`, or a case letter built from one is a **correspondence reference** (conventions §15). The script detects it from the filename, or from a frame that numbers pages in its header and binds no Case No./Title control; `--correspondence` and `--no-correspondence` override the detection. For these the script keeps the template's own `Body Text`, `Heading 1–3`, and list styles (font sweep only — no 24 pt / 0.5" pleading spacing), adds no footer, and keeps every section's properties as found, `titlePg` included, so the continuation header stays off page 1. A multi-line address goes in as one fill with `\n` between the lines:

```bash
python {SKILL_DIR}/scripts/md2docx.py letter.md "2026-09-15_Client-Update.docx" \
    --reference "<BartleBot folder>/_system/templates/JQS Letterhead.dotx" \
    --fill "{METHOD}=EMAIL" \
    --fill "{addressee}=Jane Doe\n123 Main Street\nHouston, Texas 77002" \
    --fill "{subject}=Doe v. Example — Status" --fill "{Name}=Ms. Doe"
```

The letter date is not a `--fill`: the letterheads carry a bound "Publish Date" content control in the body and the continuation header (no `{Date}` token). After conversion, fill the control — custom XML `CoverPageProperties/PublishDate` plus the cached text of every "Publish Date" `w:sdt` in the document and header parts — exactly as conventions §24 describes, never by replacing the control with plain text. Then run the §24 finalization check: extract the text of every page, body and headers, and confirm one date appears throughout before delivering.

Fill the continuation header's Recipient control with `--recipient "<addressee>"` (conventions §28): the script sets the core Category property and the cached text of every "Recipient" control and clears the placeholder state, keeping the control. Use the name on the first line of the addressee block (or a short collective name such as "Counsel of Record"). If a letterhead conversion runs without `--recipient`, the script warns that the control still reads `[Recipient]`. The §24 finalization check also confirms no `[Recipient]` remains.

**Copies (cc:).** Before converting a letter or memo, ask who gets a copy, unless the user has said or the template names its copy recipients (a firm's own closing letter, for example). Fill the template's `{cc}` with the names: `--fill "{cc}=Jane Roe; John Smith"`. If no one gets a copy, pass an empty fill, `--fill "{cc}="`: the script removes the cc: line instead of leaving an empty label (conventions §44).

Section titles in a letter or memo are `## ` headings, never bold body text — `**1. Title**` renders as literal asterisks in the frame, and Heading 2 in the letterheads is auto-numbered "1., 2., …" (see Firm Style Requirements § 5).

### Pagination: preliminary matter, memorandum, cover page

Per conventions §16, a pleading with a notice of motion and/or TOC/TOA before the Memorandum of Points and Authorities numbers that preliminary matter i, ii, … and restarts at 1 on the memorandum's first page; a caption-only cover page carries no number. The script does this on its own:

- a `# Memorandum of Points and Authorities` title (or a `<!-- section: memorandum -->` line) starts the memorandum; everything converted before it is preliminary matter and gets lowercase roman numerals;
- `--cover-page` makes the frame's caption a caption-only cover with no page number (numbering starts on the next page); when the markdown carries its own caption, put `<!-- section: cover -->` on its own line right after it;
- `--single-section` turns all of this off and keeps the reference's section layout as is.

`CA Pleading.dotx` already carries its four sections (caption, notice, TOC/TOA, memorandum) in the right formats, so a body converted into it needs nothing extra. Its caption page is an unnumbered cover as shipped, and the notice starts on the next page, numbered from i (conventions §37); `--cover-page` changes nothing there and is still needed for a case shell or an older copy of the template whose notice runs on from a numbered caption page. `Pleading.dotx` is single-section and numbered from page 1 — the sections appear only when the markdown has preliminary matter. Always check the exported PDF's page numbers before filing.

### Signature lines

Write a signature line in markdown as 10 or more underscores alone on a line (`____________________`), or with a label (`Dated: ____________`). The script renders it per conventions §§4 and 18 — a paragraph at exactly 15 pt whose line is a single underlined tab to a fixed stop (declarant line from the 3.5" indent to the 6.25" stop, conventions §39; `Dated:` line 3.0" long) — and never leaves underscore characters in a signature block. Put the signer's name on the next line as ordinary text. When a `{BODY}` placeholder carries a page break before it, the script keeps the break on the first converted paragraph only (conventions §41), and it sets Keep with next on the frame's "Attorneys for" lines per conventions §40. If underscores do survive in a `Signature`-styled or `Dated:`/`By:` paragraph, the script prints a warning; fix the markdown rather than the .docx.

## Markdown Conventions

The script handles these conversions, which Claude should use when generating markdown for legal documents:

### Paragraph Styles

| Markdown | Word Style |
|---|---|
| `# Heading` | Heading 1 |
| `## Heading` | Heading 2 |
| `### Heading` | Heading 3 |
| `#### Heading` | Heading 4 |
| `##### Heading` or `###### Heading` | Heading 5 |
| `> quoted text` | Block Quote |
| First paragraph after block quote | Flush Body Text |
| `* item` or `- item` | Bulleted List |
| `1. item` | Numbered Paragraph in court documents (pleadings, declarations, proposed orders, discovery, case shells — any non-correspondence reference with a `Numbered Paragraph` or `Numbered Paragraph AET` style); Numbered List in memos, letters, and documents built without a reference (conventions §31) |
| `1) item` | Numbered List everywhere — use it for a short enumerated list inside a court document (conventions §31) |
| `a. item` or `A. item` | ABC List |
| Markdown table | Word table (see Tables below) |
| `[text](path)`, `[[path\|text]]`, `[[path]]` | Plain text only — no hyperlinks (conventions §32); `![[embed]]` is dropped |
| Everything else | Body Text |

### Tables

GitHub-style markdown tables are rendered as Word tables with full grid borders, a bolded header row shaded light gray (`#D9D9D9`), and the header row marked to repeat across page breaks. Every cell paragraph is set to line spacing exactly 15 pt, 3 pt before, 3 pt after, left-aligned — never justified and never Body Text's 24 pt (conventions §§21–22). Section signs and pilcrows are followed by a non-breaking space on conversion (§22). A frame's caption table is not touched.

```markdown
| Motion | Filed | Notes |
|---|---|---|
| Motion to Remand | 04/07/2023 | Granted 05/08/2023 |
| Motion to Dismiss SAC | 11/20/2023 | 7 of 10 claims survived |
```

Notes:
- Inline formatting (`**bold**`, `*italic*`) inside cells is preserved.
- Empty cells render as empty.
- If a row has only blank cells, it is skipped (handles editing artifacts).
- The first row is always treated as the header and bolded/shaded.


### Footnotes

Markdown footnotes are converted to proper Word footnotes with superscripted reference markers in the body text.

**Syntax:**

```markdown
This claim is well-established.[^1] Courts have consistently held the same.[^2]

[^1]: *Wal-Mart Stores, Inc. v. Dukes*, 564 U.S. 338, 351 (2011).
[^2]: *Comcast Corp. v. Behrend*, 569 U.S. 27, 33 (2013).
```

- Inline reference: `[^n]` where *n* is any integer
- Definition: `[^n]: footnote text` on its own line (can appear anywhere in the document)
- Footnote text supports inline bold (`**text**`) and italic (`*text*`)
- Word styles used: `FootnoteReference` (marker run) and `FootnoteText` (footnote paragraph)
- Footnote markers are explicitly superscripted via `w:vertAlign` regardless of whether
  the reference template defines the `FootnoteReference` style
- The space between the footnote number and footnote text is always a **separate unstyled run**
  so Word cannot drop it when the first word of the footnote is italic or bold

**Implementation note:** `python-docx`'s `Part.relate_to()` API does not reliably
update `[Content_Types].xml` or `word/_rels/document.xml.rels`. Footnotes are
therefore injected at the zip level after `doc.save()` via `inject_footnotes_zip()`.
Do not attempt to use the python-docx footnote API.

### Heading Outline Numbering

**Important:** Do not type outline numbers into headings. Let the Word document's heading styles supply outline numbering.

The script automatically strips a leading outline marker from heading text before applying the Word style, so the destination Word styles (Heading 1/2/3 etc., typically with their own numbered outline) won't double-number the headings.

| Markdown Heading | Heading Text Used |
|---|---|
| `# I. MOVING PAPERS` | `MOVING PAPERS` |
| `## A. Introductory Information` | `Introductory Information` |
| `### A.1 — Summary` | `Summary` |
| `### F.3 — Cy Pres Distribution` | `Cy Pres Distribution` |
| `## (a) Subsection` | `Subsection` |
| `### 1. First Item` | `First Item` |
| `# Joint Conferral Document` | `Joint Conferral Document` (no marker — kept as is) |

Recognized outline-marker forms:

- Bracketed/parenthesized: `(a)`, `(1)`, `(i)`, `[A]`, `[1]`
- Single-level with terminating period: `I.`, `A.`, `1.`
- Multi-level dotted: `A.1`, `1.1`, `A.1.a`, `1.1.1`, `B.4(a)`

The marker is stripped only when followed by whitespace and then a separator (em/en dash, hyphen, colon), an uppercase letter, or an open paren — typical title-case heading text. To minimize false positives, headings that legitimately begin with a number but are not outline markers (e.g., `1984 in Review`, `Section 5`, `A.A. Milne`) are preserved.

To override and keep the literal markers in the heading text, pass `--keep-numbering` on the command line.

### Inline Formatting

Standard markdown: `*italic*`, `**bold**`, `***bold italic***`. The script uses a proper parser (mistune) that correctly pairs delimiters even with multiple spans per paragraph.

### Special Characters

| Markdown | Output | Use |
|---|---|---|
| `---` | em dash (—) | Mid-sentence breaks |
| `--` | en dash (–) | Number ranges: `173--243` → `173–243` |
| `{P}` | ¶ (pilcrow) | Paragraph citations |
| `{S}` | § (section) | Section citations |
| `"text"` | "text" (smart quotes) | Automatic curly quote conversion |

### Legal-Specific Patterns (Preserved As-Is)

| Pattern | Example | Handling |
|---|---|---|
| `*` + digit | `*7`, `*11` | Westlaw pinpoint — NOT italic |
| `{__}` | `Section {__}` | Cross-reference blank — NOT bold |
| `___` (3+ underscores) | `___ F.R.D. ___` | Citation blank — NOT bold/italic |
| `¶¶` or `§§` | `TAC ¶¶ 49–50` | Plural markers — preserved as two characters |

## Architecture

The script works in four phases:

1. **Read**: Open the input markdown and strip any NULL-byte padding (some Dropbox-saved files contain trailing NULL bytes that crash lxml/python-docx).

2. **Pre-process**: Escape legal patterns (`*7` → placeholder, `___` → placeholder, `{__}` → placeholder), then convert shorthand (`{P}` → ¶, `---` → —, `--` → –). Smart-quote conversion happens during inline parsing.

3. **Parse**: Classify each line by paragraph type (heading, list, blockquote, table, body text). Markdown tables are detected as multi-line blocks. For headings, strip any leading outline marker so Word styles supply the numbering. Then use mistune's inline parser to identify bold/italic spans within each line.

4. **Generate**: Build the .docx with python-docx. If a `.dotx` template is supplied as `--reference`, the content type is rewritten on the fly so python-docx can read it. Apply the correct Word style to each paragraph and apply inline runs (bold/italic) from the mistune inline parser.

## Firm Style Requirements (house style)

Apply these defaults to **every** Word document produced by this skill, regardless of the input markdown or reference template. The script handles what follows automatically; the firm's manual conventions (footers, signature blocks, list styles, small caps, letterhead) are in `references/word-document-conventions.md`.

All firm style requirements below are applied **automatically** by `ensure_styles()` in `md2docx.py`. No post-processing required.

### 1. Heading style mapping (with caption detection)

The script applies these styles:

| Markdown | Word style | When |
|---|---|---|
| First `#` heading matching a document-title pattern (AGREEMENT, MEMORANDUM, MOTION, BRIEF, etc.) | **Title** | The document name |
| `#` headings *before* the document title | **Body Text** | Legal captions (court name, parties, case number) — assumed to be hand-replaced later with pre-formatted captions |
| `#` headings *after* the document title | **Heading 1** | Main section headings |
| `##` | **Heading 2** | Sections (auto-numbered "1.", "2." if multi-level list configured) |
| `###`, `####`, ... | **Heading 3, 4, ...** | Numbered paragraphs (auto-numbered "1.1", "1.1.1" if multi-level list configured) |

**Title-keyword detection:** AGREEMENT, MEMORANDUM, MOTION, BRIEF, OPPOSITION, REPLY, RESPONSE, ORDER, JUDGMENT, STIPULATION, DECLARATION, NOTICE, COMPLAINT, ANSWER, PETITION, OBJECTION. Match is case-insensitive substring against the heading text.

**Fallback:** If no `#` heading matches the title pattern, the script leaves all H1s as Heading 1 (no Title assignment). Use the title-keyword convention in your markdown to trigger Title styling.

**Legal captions:** Court name, county, parties, "v.", case number, judge — the attorney pastes these in with the firm's pre-formatted caption block. Any caption material in the source markdown above the document title is demoted to Body Text.

### 2. Default font: Times New Roman 12pt black

Every run, every paragraph, every style — Times New Roman, 12 point, black. This includes all heading levels (Title, Heading 1–5), Body Text, all list styles, Block Quote, and table cells. After saving, the script also sweeps `styles.xml` and `numbering.xml` (heading and outline numbers take their font from the numbering definition) for any Equity face and replaces it with Times New Roman; when the reference is a court template or case shell it points the theme's major/minor fonts at Times New Roman too, so theme-referenced runs resolve correctly. Letterheads keep their branded theme (the firm name boxes are Concourse). The `Table of Authorities` and `TOA Heading` styles are set left-aligned (conventions §17).

### 3. Body Text spacing

- Line spacing: **exactly 24 pt** (double-spaced for 12 pt text; rule is EXACTLY, not multiple, so the line height never drifts)
- Space before: 0 pt
- Space after: 0 pt
- First-line indent: 0.5"
- Alignment: justified

Block Quote and list styles use the same 24 pt exact line spacing for consistency. Correspondence references (letterheads, fax, memo) keep their own Body Text, heading, and list definitions — the pleading spacing above is not applied to them.

Exactly 24 pt is the default, not a rule for every firm. A firm sets `word.court_line_spacing` in its firm settings to `double` (every style at exactly 24 pt becomes Word's "Double," on papers without line numbers) or to `template` (the converter keeps the paragraph spacing of the firm's own court templates, on papers without line numbers; line-numbered pleading paper stays at exactly 24 pt under every setting). Pass the setting with `--court-spacing` (Step 3; conventions §43).

### 4. Footer: centered page number

A document generated without a reference, or from a reference whose footers carry no page number, gets a centered page number in the footer of each section. The script writes a `PAGE` field (so Word renders the actual page number, not a static "1"). Footer font is Times New Roman 12 pt black to match the body.

If the `--reference` template's footers already contain a PAGE field — every firm template and case shell does (Case No. / – PAGE – / small-caps title) — the script leaves them untouched. When a case shell has a numbered footer that its text section does not use, the script links that footer and prints a note; fix the shell itself as well (word-templates, step 4). A PAGE field in a header counts too (the letterheads, fax, and memo number in the continuation header), and a correspondence reference never gets a footer.

### 5. Never hard-code section numbers — correspondence and client letters included

Every firm template, **including the correspondence/client-letter template**, supplies section numbering through Word's heading styles. Never type a section number into the source markdown. Make each section title a real markdown heading with clean text (`## We Have Reached a Settlement`), never a bold body-text label with a typed number (`**1. We Have Reached a Settlement**`).

This applies even when mimicking the format of a prior draft. Some older client-update draft `.md` files (e.g., the Prime client update) contain hard-coded bold numbers in their section labels. Do **not** carry that pattern forward — convert those sections to plain `##` headings.

**Why:** The attorney applies the firm's numbered heading styles in the template. If numbers are typed into the text, every section move or insertion forces a manual renumber, and pasting hard-coded numbers under an auto-numbering style double-numbers them ("1. 1. ..."). Style-driven numbering exists precisely so sections can be reordered without retyping.

**Right:** `## What Happens Next`  **Wrong:** `**4. What Happens Next**`

## Known Behaviors

### Quotation marks beside bold and italic text

Each bold or italic span is smart-quoted by itself, so a mark that began the text after a span once came out as an opening mark (`*Smith*'s`, `"*clear*"`, `"**Defined Term**"`). The script now pairs a mark that begins a run by the character before it in the line (12/4/2026). If a quotation mark still curls the wrong way after conversion, fix it in the `.docx` and report the markdown that produced it.

### Lists

Bulleted List, Numbered List, and ABC List get a list definition when the reference's style has none, so bullets, numbers, and letters always print. A numbered or lettered list that starts again at 1 or a. in the markdown restarts in Word; a list resumed at a later number, after a block quote or a table, continues. In court papers `1.` is a Numbered Paragraph, which numbers continuously through the document and never restarts; write `1)` for a short list that should restart (conventions §31, §45).

### Footnote markers

A space typed after a footnote marker (`count.[^1] The next sentence`) is kept (12/4/2026); earlier versions closed it up.

### Signature blocks and missing letter styles

In a court frame, the last converted paragraph is set Keep with next when the signature section follows it, so the block never starts a page alone (conventions §47). In a letter, fax, or memo, a style the template lacks is built from the template's own Normal or Body Text, never from the pleading values (conventions §48).

### `--reference` templates without Heading 3 / Heading 4 styles

If a `--reference` template (e.g., the firm's older Settlement Agreement templates) does not define Heading 3 or Heading 4 styles, the converter falls back to "Normal" for those headings and logs a warning. Either run without `--reference` so the script creates default heading styles, or use a template that defines all heading levels.

## Verification After Conversion

Sample a few paragraphs from different sections of the output `.docx` to confirm:

- Style applied matches intent (Title, Heading 1-5, Body Text, ABC List, etc.)
- Font is Times New Roman 12pt black; `grep -c Equity` over every part of the package is 0
- Quote pairs read correctly (left/right curly quotes)
- Lists print their bullets, numbers, and letters, and each new list starts at 1 or a.
- Court papers: every page looked at (Step 3A)
- For multi-level outline numbering, open the file in Word and confirm numbering renders as expected
- No `{…}` placeholder left open (the script lists them); Subject and Title populated when the reference has bound controls
- Page numbers in the exported PDF follow conventions §16 (cover unnumbered if any, preliminary matter i, ii, …, memorandum from 1; otherwise numbered from page 1)
- No underscore signature lines (conventions §18)
