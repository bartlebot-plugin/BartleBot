#!/usr/bin/env python3
"""Read the pages that have no text layer: scans, photographs, screenshots.

Usage:  python3 -I -B ocr.py <review.json> [--seconds 140] [--psm 3] [--redo <doc>] [--report]

For every indexed document, each page whose text layer holds fewer than
ocr_min_chars characters (40 unless the settings say otherwise) is turned into
an image and read by Tesseract. An image file (a screenshot, a photograph) is
read the same way. The text is saved under <work_dir>/ocr/; the PDFs and
images themselves are never changed. From then on the other scripts search
and quote-check that text as they do a text layer.

OCR text is machine-read and is wrong more often than a text layer. So:
- The script records Tesseract's confidence for each page and lists the
  pages it read poorly. Read those from the image, not from the text.
- logbook.py marks every quotation checked against OCR text "confirm
  against the image". A quotation, date, or figure that matters is always
  confirmed from the page image before anyone relies on it.
- Screenshots of text messages come out with the words but without who
  said what: the bubbles' sides and colors are lost. Read the image.

A dark screenshot (light text on black) is inverted before reading, and a
small image is enlarged. --psm sets Tesseract's page-layout mode (3, the
default, finds the layout itself; 6 treats the page as one block; 11 looks
for scattered text). --redo reads one document again, for trying another mode.
The run stops after --seconds and can be repeated until nothing remains.

Needs the Tesseract program and the pytesseract and Pillow Python packages;
pdftoppm (poppler) for PDF pages.
"""
import collections
import io
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib

POOR = 70  # mean word confidence below this: read the page from the image


def page_image(rv, src, f, page, cache):
    """One page as a PIL image."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    if f.get('kind') == 'image':
        im = Image.open(io.BytesIO(rv.read_doc(f['fn'])))
        if page > 1:
            im.seek(page - 1)
        return im.convert('RGB')
    pdf = rv.work('tmp', 'ocr.pdf')
    if cache.get('fn') != f['fn']:
        with open(pdf, 'wb') as fh:
            fh.write(rv.read_doc(f['fn']))
        cache['fn'] = f['fn']
    out = rv.work('tmp', 'ocr-page')
    subprocess.run(['pdftoppm', '-r', '300', '-f', str(page), '-l', str(page), '-png', '-singlefile', pdf, out], check=True, capture_output=True, timeout=120)
    return Image.open(out + '.png').convert('RGB')


def read(im, lang, psm):
    """Tesseract's text for one image, with its mean word confidence."""
    import pytesseract
    from PIL import Image, ImageOps, ImageStat
    g = im.convert('L')
    inverted = ImageStat.Stat(g).mean[0] < 110  # light text on a dark background
    if inverted:
        g = ImageOps.invert(g)
    if max(g.size) < 1800:
        g = g.resize((g.size[0] * 2, g.size[1] * 2), Image.LANCZOS)
    d = pytesseract.image_to_data(g, lang=lang, config='--psm %d' % psm, output_type=pytesseract.Output.DICT)
    lines, confs, last = collections.OrderedDict(), [], None
    for i, w in enumerate(d['text']):
        if not w.strip() or float(d['conf'][i]) < 0:
            continue
        k = (d['block_num'][i], d['par_num'][i], d['line_num'][i])
        lines.setdefault(k, []).append(w)
        confs.append(float(d['conf'][i]))
    out = []
    for k, words in lines.items():
        if last is not None and k[:2] != last[:2]:
            out.append('')
        out.append(' '.join(words))
        last = k
    return {'text': '\n'.join(out), 'conf': round(sum(confs) / len(confs)) if confs else 0, 'words': len(confs), 'psm': psm, 'inverted': inverted}


def main():
    rv, args = prlib.open_review()
    budget = int(args[args.index('--seconds') + 1]) if '--seconds' in args else 140
    psm = int(args[args.index('--psm') + 1]) if '--psm' in args else 3
    redo = rv.find(args[args.index('--redo') + 1]) if '--redo' in args else None
    floor = int(rv.cfg['ocr_min_chars'])
    ix, t0, cache = rv.index(), time.time(), {}
    os.makedirs(rv.work('ocr'), exist_ok=True)
    os.makedirs(rv.work('tmp'), exist_ok=True)
    src = rv.source()
    if '--report' not in args:
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
        except Exception:
            prlib.die('OCR needs the Tesseract program and the pytesseract package; neither a text layer nor OCR text exists for the pages listed by inventory.py')
    did = left = 0
    for fn in sorted(rv.docs(), key=prlib.natural):
        f = ix[fn]
        raw = json.load(open(rv.work('text', f['key'] + '.json'), encoding='utf-8'))
        path = rv.work('ocr', f['key'] + '.json')
        got = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
        if fn == redo:
            got = {}
        want = [n for n, p in enumerate(raw, 1) if len(prlib.norm(p)) < floor and str(n) not in got]
        for n in want:
            if '--report' in args or time.time() - t0 > budget:
                left += 1
                continue
            try:
                got[str(n)] = read(page_image(rv, src, f, n, cache), rv.cfg['ocr_language'], psm)
            except Exception as e:  # a page that cannot be turned into an image: record it and go on
                got[str(n)] = {'text': '', 'conf': 0, 'words': 0, 'psm': psm, 'inverted': False, 'error': type(e).__name__}
            did += 1
        if got:
            json.dump(got, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
            f['ocr_pages'] = sorted(int(n) for n in got)
            f['ocr_poor'] = sorted(int(n) for n, p in got.items() if p['words'] and p['conf'] < POOR)
            f['ocr_empty'] = sorted(int(n) for n, p in got.items() if not p['words'])
            pages = rv.pages(fn)
            body = prlib.strip_stamps(rv, ' '.join(pages))
            f['chars'], f['words'] = len(' '.join(pages)), len(re.findall(r'[A-Za-z]{3,}', body))
            f['email_text'] = prlib.is_email_text(pages[0] if pages else '')
            f.pop('kw', None)  # keyword counts are redone by the next inventory.py run
    rv.save_index()
    docs = [f for f in ix.values() if f.get('ocr_pages')]
    print('Pages read this run: %d | pages still to read: %d | %.0f seconds' % (did, left, time.time() - t0))
    if left:
        print('Run the same command again to continue.')
    print('Documents with OCR text: %d (%d pages) | pages read poorly (confidence under %d): %d | pages where nothing was found: %d'
          % (len(docs), sum(len(f['ocr_pages']) for f in docs), POOR, sum(len(f.get('ocr_poor', [])) for f in docs), sum(len(f.get('ocr_empty', [])) for f in docs)))
    for head, key in (('Read these from the image (poor OCR)', 'ocr_poor'), ('Nothing found: blank, a photograph, or handwriting; look at the image', 'ocr_empty')):
        items = ['%s p. %s' % (rv.label(f['fn']), ', '.join(map(str, f[key]))) for f in docs if f.get(key)]
        if items:
            print('%s: %s%s' % (head, '; '.join(items[:40]), ' ...' if len(items) > 40 else ''))
    if did:
        print('Run inventory.py again to refresh the keyword counts.')


if __name__ == '__main__':
    main()
