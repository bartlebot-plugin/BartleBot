#!/usr/bin/env python3
"""Search the text layers of the whole set.

Usage:
  python3 -I -B search.py <review.json> find "<phrase>" ["<phrase>" ...]
  python3 -I -B search.py <review.json> recheck [--batches "A,B"] [--top 60] [--with-duplicates]
  python3 -I -B search.py <review.json> pages <Bates or Doc Id>
  python3 -I -B search.py <review.json> show <Bates or Doc Id> [<page> ...]
  python3 -I -B search.py <review.json> rank [--top 40]

find     Every document whose text contains the phrase (spacing and case
         ignored), reviewed or not, with its pages, date, and coding. Run it
         on a document's most distinctive phrase BEFORE coding any copy yes,
         so the fullest copy is chosen once.
recheck  Re-screens documents coded no for the settings' keywords, highest
         score first. A screen, not a re-read.
pages    For one long document, the pages on which each keyword appears.
show     The text layer of one document, or of the named pages.
rank     Unreviewed documents ordered by keyword hits per page.

The text layer misses handwriting, misreads dates and figures in tables, and
is empty for image pages. Confirm from the page image before charting.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def arg(args, name, default):
    return args[args.index(name) + 1] if name in args else default


def main():
    rv, args = prlib.open_review()
    if not args:
        prlib.die('give a command: find, recheck, pages, show, or rank')
    cmd, rest = args[0], args[1:]
    ix, coding = rv.index(), rv.coding()
    kws = {k: re.compile(v, re.I) for k, v in rv.cfg['keywords'].items()}
    row = lambda fn: coding.get((ix[fn].get('docid') or '').lower())

    if cmd == 'find':
        for ph in rest:
            q = prlib.norm(ph).lower()
            print('== ' + ph)
            hits = [fn for fn in rv.docs() if q in rv.text(fn).lower()]
            for fn in sorted(hits, key=lambda f: ix[f].get('date') or ''):
                r = row(fn)
                print('   %s | %s pages | %s | %s%s' % (rv.label(fn), ix[fn]['pages'], ix[fn].get('date') or 'no date',
                                                    r['hot'] if r else 'UNREVIEWED', (' | ' + r.get('batch', '')) if r else ''))
            print('   %d documents' % len(hits))
    elif cmd == 'recheck':
        if not kws:
            prlib.die('the settings file has no keywords')
        batches = set(x.strip() for x in arg(rest, '--batches', '').split(',') if x.strip())
        out = []
        for fn in rv.docs():
            r = row(fn)
            if not r or r['hot'] == rv.YES or (batches and r.get('batch') not in batches) or ('--with-duplicates' not in rest and (r.get('basis') or '').startswith('Duplicate')):
                continue
            c = {k: len(rx.findall(rv.text(fn))) for k, rx in kws.items()}
            if sum(c.values()):
                out.append((sum(min(v, 5) for v in c.values()), fn, c, r))
        out.sort(key=lambda x: -x[0])
        print('%d documents coded %s contain a keyword' % (len(out), rv.NO))
        for s, fn, c, r in out[:int(arg(rest, '--top', 60))]:
            print('%d | %s | %s pp | %s | %s || %s' % (s, rv.label(fn), ix[fn]['pages'], r.get('batch', ''),
                                                    ' '.join('%s %d' % kv for kv in c.items() if kv[1]), (r.get('basis') or '')[:100]))
    elif cmd == 'pages':
        fn = rv.find(rest[0])
        pg = rv.pages(fn)
        print('%s | %d pages' % (rv.label(fn), len(pg)))
        for k, rx in kws.items():
            hit = [str(i) for i, p in enumerate(pg, 1) if rx.search(p)]
            if hit:
                print('  %s: pages %s' % (k, ', '.join(hit)))
    elif cmd == 'show':
        fn = rv.find(rest[0])
        pg = rv.pages(fn)
        for i in ([int(x) for x in rest[1:]] or range(1, len(pg) + 1)):
            print('---- %s, page %d of %d ----\n%s' % (rv.label(fn), i, len(pg), rv.id_rx.sub('', pg[i - 1]).rstrip()))
    elif cmd == 'rank':
        out = []
        for fn in rv.docs():
            if row(fn):
                continue
            c = ix[fn].get('kw') or {}
            out.append((sum(c.values()) / max(1, ix[fn]['pages']), fn, c))
        out.sort(key=lambda x: -x[0])
        print('%d unreviewed documents' % len(out))
        for s, fn, c in out[:int(arg(rest, '--top', 40))]:
            print('%.1f per page | %s | %s pp | %s | %s' % (s, rv.label(fn), ix[fn]['pages'], ix[fn].get('date') or 'no date',
                                                           ' '.join('%s %d' % kv for kv in c.items() if kv[1])))
    else:
        prlib.die('unknown command: ' + cmd)


if __name__ == '__main__':
    main()
