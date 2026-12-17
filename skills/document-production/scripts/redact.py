#!/usr/bin/env python3
"""Propose, preview, apply, and verify redactions.

Usage:
  python3 -I -B redact.py <production.json> propose <batch.json>
  python3 -I -B redact.py <production.json> find-identifiers
  python3 -I -B redact.py <production.json> preview
  python3 -I -B redact.py <production.json> apply
  python3 -I -B redact.py <production.json> verify

Claude proposes; the attorney approves or rejects each redaction on the
Redactions tab of the decision sheet (decide.py); only approved redactions
are ever applied.

propose          Records proposed redactions. An entry names the document,
                 the page, the reason (one of the settings' redaction
                 reasons), and either the exact words to cover or an area of
                 the page. Every place the words appear on that page becomes
                 its own numbered redaction, so the attorney can approve one
                 and reject another.
find-identifiers Proposes a redaction for each Social Security number,
                 payment-card number, or account number found in the text of
                 documents that are, or may be, produced.
preview          Writes redaction-preview.pdf: each page with a proposed or
                 approved redaction, each one outlined (red: proposed; green:
                 approved; gray: rejected) and numbered. Nothing is covered
                 yet, so the attorney can see what would be.
apply            For each document the attorney decided to Redact, builds a
                 redacted PDF under redacted/. A page that carries a
                 redaction is turned into a picture, the redactions are
                 painted on the picture, and the page in the new file is that
                 picture with a fresh text layer read from it by OCR. The
                 words under a redaction are therefore not in the new file in
                 any form. Other pages are copied as they are. The new
                 file carries none of
                 the original's document properties, bookmarks, or
                 attachments. Also writes redacted-pages.pdf: every redacted
                 page as it will be produced, for the attorney to look at.
verify           Checks every applied redaction in the built file: the
                 covered words are not in the page's text (by two different
                 text extractors), and the area is solid. Anything that fails
                 is listed, and the gate will not pass until it is resolved.

A batch:
  {"entries": [{"doc": "DOC-000009", "page": 1, "words": "123-45-6789",
     "reason": "Personal identifier"},
    {"doc": "DOC-000010", "page": 1, "area": [0.10, 0.30, 0.90, 0.45],
     "reason": "Privilege"}]}
An area is left, top, right, bottom as fractions of the page (0 to 1).

Limits. Words are located from the text layer or, for a scan or an image,
from OCR; a word OCR misread will not be found by its correct spelling, so
use an area for handwriting and poor scans. A redacted page's text is OCR
text, a little less accurate than the original. Spreadsheets and other
native files cannot be redacted here. The attorney looks at every redacted
page before sign-off; the checks do not replace that.

Needs pdftotext and pdftoppm (poppler), Tesseract with pytesseract, Pillow,
and pypdf.
"""
import collections
import io
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prodlib
from prodlib import prlib
import gate

DPI = 200
FONT = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'C:/Windows/Fonts/arialbd.ttf',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']


class Doc:
    """One document's file, for locating words and making page pictures."""

    def __init__(self, pd, docid):
        self.pd, self.id = pd, docid
        self.fn, self.f = pd.docs()[docid]
        if not self.f.get('key'):
            prlib.die('%s cannot be redacted by this script: %s' % (docid, self.f.get('unread') or 'it has no pages the script can read'))
        self.is_image = self.f.get('kind') == 'image'
        self.data = pd.rv.read_doc(self.fn)
        self.pages = int(self.f['pages'])
        self.pdf = pd.work('tmp', 'redact-%s.pdf' % docid)
        os.makedirs(pd.work('tmp'), exist_ok=True)
        if not self.is_image:
            with open(self.pdf, 'wb') as fh:
                fh.write(self.data)

    def image(self, page, dpi=DPI):
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        if self.is_image:
            im = Image.open(io.BytesIO(self.data))
            if page > 1:
                im.seek(page - 1)
            return im.convert('RGB')
        out = self.pd.work('tmp', 'redact-page')
        subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', '-singlefile', self.pdf, out], check=True, capture_output=True, timeout=180)
        return Image.open(out + '.png').convert('RGB')

    def words(self, page):
        """The words on a page with their places, as fractions of the page: [(text, x0, y0, x1, y1)], and where they came from."""
        if not self.is_image and len(prlib.norm(self.pd.rv.layer_pages(self.fn)[page - 1])) >= int(self.pd.rv.cfg['ocr_min_chars']):
            x = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), self.pdf, '-'], capture_output=True, text=True, timeout=120).stdout
            m = re.search(r'<page width="([\d.]+)" height="([\d.]+)"', x)
            if m:
                w, h = float(m.group(1)), float(m.group(2))
                import html
                return [(html.unescape(t), float(a) / w, float(b) / h, float(c) / w, float(d) / h)
                        for a, b, c, d, t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', x)], 'layer'
        import pytesseract
        from PIL import Image, ImageOps, ImageStat
        g = self.image(page).convert('L')
        if ImageStat.Stat(g).mean[0] < 110:
            g = ImageOps.invert(g)
        if max(g.size) < 1800:
            g = g.resize((g.size[0] * 2, g.size[1] * 2), Image.LANCZOS)
        d = pytesseract.image_to_data(g, lang=self.pd.rv.cfg['ocr_language'], output_type=pytesseract.Output.DICT)
        W, H = g.size
        return [(t, d['left'][i] / W, d['top'][i] / H, (d['left'][i] + d['width'][i]) / W, (d['top'][i] + d['height'][i]) / H)
                for i, t in enumerate(d['text']) if t.strip() and float(d['conf'][i]) >= 0], 'ocr'


def locate(words, rx):
    """Every match of a pattern in a page's words: [(matched text, rectangles, one per line)]."""
    text, spans = '', []
    for i, w in enumerate(words):
        spans.append((len(text), len(text) + len(w[0]), i))
        text += w[0] + ' '
    out = []
    for m in rx.finditer(text):
        hit = [i for a, b, i in spans if a < m.end() and b > m.start()]
        if not hit:
            continue
        lines = []
        for i in hit:
            _, x0, y0, x1, y1 = words[i]
            if lines and abs((y0 + y1) / 2 - (lines[-1][1] + lines[-1][3]) / 2) < 0.6 * (y1 - y0):
                l = lines[-1]
                lines[-1] = [min(l[0], x0), min(l[1], y0), max(l[2], x1), max(l[3], y1)]
            else:
                lines.append([x0, y0, x1, y1])
        out.append((' '.join(words[i][0] for i in hit), [[round(v, 5) for v in l] for l in lines]))
    return out


def phrase_rx(words):
    return re.compile(r'\s+'.join(re.escape(w) for w in prlib.norm(words).split()), re.I)


ID_RX = {'ssn': ('Social Security number', re.compile(r'(?<![\d-])\d{3}[- ]\d{2}[- ]\d{4}(?![\d-])')),
         'card': ('payment-card number', re.compile(r'(?<!\d)(?:\d[ -]?){12,15}\d(?!\d)')),
         'account': ('account number', re.compile(r'(?i)(?<=\b)(?:account|acct|routing)\b[^\n]{0,25}?(?:no\.?|number|#)?[:\s#]*(\d[\d -]{5,}\d)'))}


def next_id(red):
    nums = [int(r['id'].split('-')[1]) for rs in red.values() for r in rs]
    return max(nums, default=0) + 1


def add(red, docid, page, reason, words, rects, source, n):
    for r in red.get(docid, []):
        if r['page'] == page and r['rects'] == rects:
            return n, False
    red.setdefault(docid, []).append({'id': 'R-%04d' % n, 'page': page, 'reason': reason, 'words': words, 'rects': rects, 'source': source,
                                      'status': 'proposed', 'proposed_by': 'Claude'})
    return n + 1, True


def propose(pd, path):
    red = pd.redactions()
    n, made, missing, cache = next_id(red), 0, [], {}
    for e in json.load(open(path, encoding='utf-8'))['entries']:
        d, page, reason = pd.find(e['doc']), int(e['page']), e.get('reason', '')
        if reason not in pd.cfg['redaction_reasons']:
            prlib.die('%s: reason "%s" is not one of the settings\' redaction reasons (%s). Nothing was saved.' % (d, reason, ', '.join(pd.cfg['redaction_reasons'])))
        doc = cache.setdefault(d, Doc(pd, d))
        if not 1 <= page <= doc.pages:
            prlib.die('%s has no page %d. Nothing was saved.' % (d, page))
        if e.get('area'):
            a = [float(v) for v in e['area']]
            if len(a) != 4 or not (0 <= a[0] < a[2] <= 1 and 0 <= a[1] < a[3] <= 1):
                prlib.die('%s: an area is left, top, right, bottom as fractions between 0 and 1. Nothing was saved.' % d)
            n, new = add(red, d, page, reason, '', [a], 'area', n)
            made += new
            continue
        words, source = doc.words(page)
        hits = locate(words, phrase_rx(e['words']))
        if not hits:
            missing.append('%s p. %d: "%s"' % (d, page, e['words'][:50]))
        for text, rects in hits:
            n, new = add(red, d, page, reason, text, rects, source, n)
            made += new
    pd.save_redactions(red)
    print('Redactions proposed: %d. None is applied until the attorney approves it on the decision sheet.' % made)
    if missing:
        print('NOT FOUND on the page (check the spelling against the page, or give an area): ' + '; '.join(missing))


def find_identifiers(pd):
    red, docs = pd.redactions(), pd.docs()
    n, made, per = next_id(red), 0, collections.Counter()
    for d in sorted(docs):
        fn, f = docs[d]
        if not f.get('key') or pd.action(d) in ('Withhold', 'Not Responsive'):
            continue
        doc = None
        for page, text in enumerate(pd.rv.pages(fn), 1):
            if not gate.identifiers(text, pd.cfg['identifier_kinds']):
                continue
            doc = doc or Doc(pd, d)
            words, source = doc.words(page)
            for kind in pd.cfg['identifier_kinds']:
                label, rx = ID_RX[kind]
                for text_hit, rects in locate(words, rx):
                    if kind == 'card' and not gate.luhn(re.sub(r'\D', '', text_hit)):
                        continue
                    n, new = add(red, d, page, 'Personal identifier', text_hit, rects, source, n)
                    made += new
                    per[label] += new
    pd.save_redactions(red)
    print('Identifier redactions proposed: %d %s. Each needs the attorney\'s approval.' % (made, dict(per)))


def font(size):
    from PIL import ImageFont
    for path in FONT:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def preview(pd):
    from PIL import ImageDraw
    red = pd.redactions()
    colors = {'proposed': (220, 0, 0), 'approved': (0, 140, 0), 'rejected': (150, 150, 150)}
    sheets = []
    for d in sorted(red):
        doc = Doc(pd, d)
        for page in sorted({r['page'] for r in red[d]}):
            im = doc.image(page, 110)
            dr = ImageDraw.Draw(im)
            W, H = im.size
            top = 26  # the caption goes above the page, never over it
            for r in [r for r in red[d] if r['page'] == page]:
                c = colors[r['status']]
                for x0, y0, x1, y1 in r['rects']:
                    dr.rectangle([x0 * W - 3, y0 * H - 3, x1 * W + 3, y1 * H + 3], outline=c, width=3)
                x0, y0 = r['rects'][0][0] * W, r['rects'][0][1] * H
                dr.text((max(2, x0 - 3), max(2, y0 - 22)), '%s %s' % (r['id'], r['status']), fill=c, font=font(15))
            from PIL import Image
            framed = Image.new('RGB', (max(W, 640), H + top), (255, 255, 255))
            framed.paste(im, (0, top))
            cap = ImageDraw.Draw(framed)
            cap.rectangle([0, 0, framed.size[0], top - 2], fill=(255, 255, 200))
            cap.text((6, 3), '%s, page %d of %d. PREVIEW ONLY: nothing is covered yet.' % (d, page, doc.pages), fill=(0, 0, 0), font=font(15))
            sheets.append(framed)
    if not sheets:
        print('No redactions are proposed.')
        return
    out = pd.work('redaction-preview.pdf')
    sheets[0].save(out, 'PDF', save_all=True, append_images=sheets[1:], resolution=110)
    print('Saved redaction-preview.pdf (%d pages, %d redactions)' % (len(sheets), sum(len(v) for v in red.values())))


def painted(im, recs):
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    W, H = im.size
    for r in recs:
        label = 'REDACTED: ' + r['reason']
        for k, (x0, y0, x1, y1) in enumerate(r['rects']):
            box = [int(x0 * W) - 4, int(y0 * H) - 4, int(x1 * W) + 4, int(y1 * H) + 4]
            dr.rectangle(box, fill=(0, 0, 0))
            size = max(10, min(30, int((box[3] - box[1]) * 0.6)))
            fnt = font(size)
            tw = dr.textlength(label, font=fnt)
            if k == 0 and tw + 8 < box[2] - box[0]:
                dr.text((box[0] + 4, box[1] + ((box[3] - box[1]) - size) / 2 - 1), label, fill=(255, 255, 255), font=fnt)
    return im


def page_pdf(pd, im):
    """A one-page PDF of a picture with a text layer read from that picture."""
    import pytesseract
    im.info['dpi'] = (DPI, DPI)
    return pytesseract.image_to_pdf_or_hocr(im, extension='pdf', lang=pd.rv.cfg['ocr_language'], config='--dpi %d' % DPI)


def apply(pd):
    from pypdf import PdfReader, PdfWriter
    red = pd.redactions()
    os.makedirs(pd.work('redacted'), exist_ok=True)
    built, skipped, review = 0, [], PdfWriter()
    for d in pd.doc_ids():
        if pd.action(d) != 'Redact':
            continue
        recs = red.get(d, [])
        ok = [r for r in recs if r['status'] == 'approved' and r.get('approved_by') in pd.cfg['attorneys']]
        if not ok or any(r['status'] == 'proposed' for r in recs):
            skipped.append('%s (%s)' % (d, 'no approved redaction' if not ok else 'a proposed redaction is still undecided'))
            continue
        doc = Doc(pd, d)
        w = PdfWriter()
        src = None if doc.is_image else PdfReader(io.BytesIO(doc.data))
        for page in range(1, doc.pages + 1):
            mine = [r for r in ok if r['page'] == page]
            if mine or doc.is_image:
                im = doc.image(page)
                one = PdfReader(io.BytesIO(page_pdf(pd, painted(im, mine) if mine else im))).pages[0]
                w.add_page(one)
                if mine:
                    review.add_page(one)
            else:
                w.add_page(src.pages[page - 1])   # copied as it is; the gate reports comments and attachments the search cannot read
        w.add_metadata({'/Producer': 'redacted copy'})
        out = pd.work('redacted', d + '.pdf')
        with open(out, 'wb') as fh:
            w.write(fh)
        for r in recs:
            if r in ok:
                r['applied'], r['verified'] = True, False
        built += 1
    pd.save_redactions(red)
    if len(review.pages):
        with open(pd.work('redacted-pages.pdf'), 'wb') as fh:
            review.write(fh)
    print('Redacted files built: %d (in redacted/). Redacted pages for the attorney to look at: redacted-pages.pdf (%d pages).' % (built, len(review.pages)))
    if skipped:
        print('Not built: ' + '; '.join(skipped))
    print('Run "verify" next.')


def pdf_pages(path):
    """The text of a built PDF, page by page, by two extractors."""
    a = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, timeout=180).stdout.split('\f')
    from pypdf import PdfReader
    b = [(p.extract_text() or '') for p in PdfReader(path).pages]
    return [prlib.norm(a[i] if i < len(a) else '') + ' ' + prlib.norm(b[i]) for i in range(len(b))]


def verify(pd):
    from PIL import Image
    red = pd.redactions()
    bad, n = [], 0
    for d in sorted(red):
        recs = [r for r in red[d] if r.get('applied')]
        if not recs:
            continue
        path = pd.work('redacted', d + '.pdf')
        if not os.path.exists(path):
            bad += [(r['id'], d, 'the redacted file is missing') for r in recs]
            continue
        texts = pdf_pages(path)
        for r in recs:
            n += 1
            problems = []
            if r['words'] and phrase_rx(r['words']).search(texts[r['page'] - 1]):
                problems.append('the covered words are still in the page\'s text (another place on the page, or a failed redaction)')
            out = pd.work('tmp', 'verify-page')
            subprocess.run(['pdftoppm', '-r', '100', '-f', str(r['page']), '-l', str(r['page']), '-png', '-singlefile', path, out], check=True, capture_output=True, timeout=180)
            g = Image.open(out + '.png').convert('L')
            W, H = g.size
            for x0, y0, x1, y1 in r['rects']:
                px = g.crop((int(x0 * W), int(y0 * H), max(int(x0 * W) + 1, int(x1 * W)), max(int(y0 * H) + 1, int(y1 * H)))).tobytes()
                if px and sum(1 for v in px if v < 70) / len(px) < 0.55:
                    problems.append('the area is not solid in the built page')
            r['verified'] = not problems
            if problems:
                bad += [(r['id'], d, p) for p in problems]
    pd.save_redactions(red)
    print('Redactions checked in the built files: %d | failed: %d' % (n, len({b[0] for b in bad})))
    for rid, d, p in bad:
        print('   %s (%s): %s' % (rid, d, p))
    if bad:
        print('The gate will not pass until these are resolved. If the words appear a second time on the page, propose that place too, or have the attorney clear it.')
        sys.exit(1)
    if n:
        print('The attorney still looks at every page in redacted-pages.pdf before sign-off.')


def main():
    pd, args = prodlib.open_production()
    cmd = args[0] if args else ''
    if cmd == 'propose' and len(args) > 1:
        propose(pd, args[1])
    elif cmd in ('find-identifiers', 'preview', 'apply', 'verify'):
        {'find-identifiers': find_identifiers, 'preview': preview, 'apply': apply, 'verify': verify}[cmd](pd)
    else:
        prlib.die('give a command: propose <batch.json>, find-identifiers, preview, apply, or verify')


if __name__ == '__main__':
    main()
