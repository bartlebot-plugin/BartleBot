#!/usr/bin/env python3
"""Pull pages and page images for reading, and save clean copies.

Usage:
  python3 -I -B pages.py <review.json> pull <out.pdf> "<doc>:1,2" "<doc>" ...
  python3 -I -B pages.py <review.json> sheet <out.png> <doc> <doc> ... [--dpi 60]
  python3 -I -B pages.py <review.json> sheet <out.png> --all-pages <doc> [--dpi 100]
  python3 -I -B pages.py <review.json> crop <out.png> <doc> <page> [--dpi 300] [--box 0,0.5,1,1]
  python3 -I -B pages.py <review.json> clean <doc> <doc> ...

<doc> is a Bates number, a document ID, or a file name. Output goes to
<work_dir>/image-checks/ unless a folder is given.

pull   One PDF holding the named pages (all pages when none are named), to
       stage and read. Use it for signature pages, dates, figures, and any
       quotation before it is charted.
sheet  A contact sheet: the first page of each document, nine to a sheet,
       each labeled with its Bates number; or every page of one document.
       Enough to tell what an image-only document is, not to read figures.
crop   One page, or a part of it, at high resolution. --box gives the part
       as fractions of the page: left, top, right, bottom.
clean  Copies the clean PDF (from the briefcase without ID stamps, when the
       settings name one) into the case's key-documents folder under its
       Bates number. A file that is already there is left alone.

A clean copy is matched by the Bates number printed on its first page, never
by file name alone: names differ between two exports of the same set.
"""
import io
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def opt(args, name, default):
    return args[args.index(name) + 1] if name in args else default


def positional(args, flags=('--dpi', '--box', '--all-pages')):
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif a in flags:
            skip = a != '--all-pages'
        else:
            out.append(a)
    return out


class Clean:
    """Finds a document's bytes in the clean briefcase and confirms the match by Bates number."""

    def __init__(self, rv):
        self.rv, self.src = rv, rv.source(clean=True)
        self.same = not rv.cfg.get('clean_briefcase')
        self.names = set(self.src.names())
        self.map_path = rv.work('clean_map.json')
        self.map = json.load(open(self.map_path)) if os.path.exists(self.map_path) else {}

    def first_bates(self, raw):
        from pypdf import PdfReader
        try:
            return self.rv.bates_all(PdfReader(io.BytesIO(raw)).pages[0].extract_text() or '')
        except Exception:
            return []

    def read(self, fn):
        if self.same:
            return self.src.read(fn)
        want = tuple(self.rv.index()[fn].get('bates') or ())
        name = self.map.get(fn)
        if not name:
            if fn in self.names and (not want or want in self.first_bates(self.src.read(fn))):
                name = fn
            elif want:
                folder = self.rv.cfg['pdf_folder'].strip('/') + '/'
                for n in sorted(self.names):
                    if n.startswith(folder) and n.lower().endswith('.pdf') and want in self.first_bates(self.src.read(n)):
                        name = n
                        break
            if not name and fn in self.names:
                name = fn
                print('NOTE: %s matched by file name only; no Bates number could be read from its first page' % self.rv.label(fn))
            if not name:
                prlib.die('no clean copy found for ' + self.rv.label(fn))
            self.map[fn] = name
            json.dump(self.map, open(self.map_path, 'w'), indent=0)
        return self.src.read(name)


def render(pdf_bytes, page, dpi, tmp):
    """One page as a PIL image, by pdftoppm."""
    from PIL import Image
    with open(tmp + '.pdf', 'wb') as fh:
        fh.write(pdf_bytes)
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), '-png', '-singlefile', tmp + '.pdf', tmp], check=True, timeout=120)
    return Image.open(tmp + '.png').convert('RGB')


def main():
    rv, args = prlib.open_review()
    if not args:
        prlib.die('give a command: pull, sheet, crop, or clean')
    cmd, rest = args[0], args[1:]
    os.makedirs(rv.work('image-checks'), exist_ok=True)
    os.makedirs(rv.work('tmp'), exist_ok=True)
    out_path = lambda name: name if os.path.dirname(name) else rv.work('image-checks', name)
    clean, ix, tmp = Clean(rv), rv.index(), rv.work('tmp', 'page')
    pos = positional(rest)

    if cmd == 'pull':
        from pypdf import PdfReader, PdfWriter
        w = PdfWriter()
        for spec in pos[1:]:
            ref, _, pg = spec.rpartition(':') if ':' in spec and spec.rsplit(':', 1)[1].replace(',', '').isdigit() else (spec, '', '')
            fn = rv.find(ref)
            rd = PdfReader(io.BytesIO(clean.read(fn)))
            want = [int(x) for x in pg.split(',')] if pg else range(1, len(rd.pages) + 1)
            for i in want:
                if 1 <= i <= len(rd.pages):
                    w.add_page(rd.pages[i - 1])
            print('%s: %s of %d pages' % (rv.label(fn), pg or 'all', len(rd.pages)))
        w.write(out_path(pos[0]))
        print('Saved %s (%d pages)' % (out_path(pos[0]), len(w.pages)))
    elif cmd == 'sheet':
        from PIL import Image, ImageDraw
        dpi = int(opt(rest, '--dpi', 100 if '--all-pages' in rest else 60))
        if '--all-pages' in rest:
            fn = rv.find(pos[1])
            raw = clean.read(fn)
            cells = [(raw, i, '%s p. %d' % (rv.label(fn), i)) for i in range(1, int(ix[fn]['pages']) + 1)]
        else:
            cells = []
            for ref in pos[1:]:
                fn = rv.find(ref)
                cells.append((clean.read(fn), 1, '%s (%s pp)' % (rv.label(fn), ix[fn]['pages'])))
        ims = [(render(raw, pg, dpi, tmp), label) for raw, pg, label in cells]
        cw, ch = max(i.width for i, _ in ims), max(i.height for i, _ in ims) + 16
        per, base = 9, os.path.splitext(out_path(pos[0]))[0]
        for s in range(0, len(ims), per):
            part = ims[s:s + per]
            sheet = Image.new('RGB', (cw * 3, ch * ((len(part) + 2) // 3)), 'white')
            d = ImageDraw.Draw(sheet)
            for k, (im, label) in enumerate(part):
                x, y = (k % 3) * cw, (k // 3) * ch
                d.text((x + 4, y + 2), label, fill='black')
                sheet.paste(im, (x, y + 16))
            name = '%s%s.png' % (base, '' if len(ims) <= per else '_%02d' % (s // per + 1))
            sheet.save(name)
            print('Saved ' + name)
    elif cmd == 'crop':
        fn, page = rv.find(pos[1]), int(pos[2])
        im = render(clean.read(fn), page, int(opt(rest, '--dpi', 300)), tmp)
        if '--box' in rest:  # fractions of the rendered page, measured from its real pixel size
            l, t, r, b = [float(x) for x in opt(rest, '--box', '0,0,1,1').split(',')]
            im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
        im.save(out_path(pos[0]))
        print('Saved %s (%d x %d pixels) from %s p. %d' % (out_path(pos[0]), im.width, im.height, rv.label(fn), page))
    elif cmd == 'clean':
        dest = rv.case(rv.cfg.get('key_documents_folder') or rv.cfg['clean_copies'])
        os.makedirs(dest, exist_ok=True)
        for ref in pos:
            fn = rv.find(ref)
            name = os.path.join(dest, (rv.label(fn) or ix[fn]['stem']) + '.pdf')
            if os.path.exists(name):
                print('already there: ' + os.path.basename(name))
                continue
            with open(name, 'wb') as fh:
                fh.write(clean.read(fn))
            print('saved clean copy: ' + os.path.basename(name))
    else:
        prlib.die('unknown command: ' + cmd)


if __name__ == '__main__':
    main()
