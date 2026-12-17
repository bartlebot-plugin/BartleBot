#!/usr/bin/env python3
"""Inventory the native files in a briefcase and match each to its PDF.

Usage:  python3 -I -B natives.py <review.json> [--show <Bates or Doc Id> [--find <word>]]

Without --show: lists every native file with its type, size, and hash, matches
it to a PDF by file name, describes what it holds (sheet names, size, and
header row for a spreadsheet; container, version, and tag count for a tag
manager export; the first line of a text file), groups identical files, and
lists slip sheets that have no native file. Values that look like personal
data (email addresses, long digit strings) are masked. Output: natives.json.

With --show: prints the cells of one native spreadsheet, each with its cell
address and untruncated; with --find, only the cells containing that word.
Patient-level files are for structure only: read the header row and the row
count, and do not copy values into the log.
"""
import collections
import hashlib
import io
import json
import os
import re
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib

warnings.filterwarnings('ignore')


def mask(v):
    s = str(v).strip().replace('\n', ' ')
    if '@' in s or re.search(r'\d{7,}', s):
        return '#'
    return prlib.ILLEGAL.sub('', s)[:24]


def sheets(raw, ext):
    """[(sheet name, rows, columns, row iterator)] for .xlsx/.xlsm (openpyxl) or .xls (xlrd)."""
    if ext == '.xls':
        import xlrd
        wb = xlrd.open_workbook(file_contents=raw)
        return [(s.name, s.nrows, s.ncols, [s.row_values(i) for i in range(s.nrows)]) for s in wb.sheets()]
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    return [(ws.title, ws.max_row, ws.max_column, ws.iter_rows(values_only=True)) for ws in wb.worksheets]


def describe(raw, ext):
    if ext in ('.xlsx', '.xlsm', '.xls'):
        parts, all_s = [], sheets(raw, ext)
        for name, nr, nc, rows in all_s[:4]:
            head = []
            for i, row in enumerate(rows):
                c = [mask(v) for v in row if v not in (None, '')]
                if len(c) >= 2 or i >= 11:
                    head = c[:9]
                    break
            parts.append('%s [%s rows x %s columns]: %s' % (name[:18], nr, nc, ' | '.join(head)))
        return '%d sheets; ' % len(all_s) + ' ;; '.join(parts)
    if ext == '.json':
        j = json.loads(raw.decode('utf-8', 'ignore'))
        cv = j.get('containerVersion') if isinstance(j, dict) else None
        if cv:
            c = cv.get('container', {})
            return 'Tag manager export: container %s "%s", version %s; %d tags, %d triggers, %d variables; exported %s' % (
                c.get('publicId'), c.get('name'), cv.get('containerVersionId'), len(cv.get('tag', [])),
                len(cv.get('trigger', [])), len(cv.get('variable', [])), j.get('exportTime'))
        return 'JSON; top level: ' + (', '.join(list(j)[:8]) if isinstance(j, dict) else '%s of %d' % (type(j).__name__, len(j)))
    t = raw[:20000].decode('utf-8', 'ignore')
    if ext in ('.htm', '.html'):
        t = re.sub(r'(?is)<(style|script)[^>]*>.*?</\1>|<[^>]+>', ' ', t)
    return prlib.norm(prlib.ILLEGAL.sub('', t))[:160]


def main():
    rv, args = prlib.open_review()
    ix, src = rv.index(), rv.source()
    folder = rv.cfg['native_folder'].strip('/') + '/'
    nat = [n for n in src.names() if n.startswith(folder)]
    by_stem = collections.defaultdict(list)
    for fn in rv.docs():
        by_stem[ix[fn]['stem']].append(fn)

    if '--show' in args:
        fn = rv.find(args[args.index('--show') + 1])
        word = args[args.index('--find') + 1].lower() if '--find' in args else None
        hit = [n for n in nat if os.path.splitext(os.path.basename(n))[0] == ix[fn]['stem']]
        if not hit:
            prlib.die('no native file matches ' + rv.label(fn))
        ext = os.path.splitext(hit[0])[1].lower()
        from openpyxl.utils import get_column_letter
        for name, nr, nc, rows in sheets(src.read(hit[0]), ext):
            print('== sheet %s (%s rows x %s columns)' % (name, nr, nc))
            for i, row in enumerate(rows, 1):
                for j, v in enumerate(row, 1):
                    if v not in (None, '') and (word is None or word in str(v).lower()):
                        print('%s%d: %s' % (get_column_letter(j), i, prlib.ILLEGAL.sub('', str(v))))
        return

    coding = rv.coding()
    inv = []
    for n in nat:
        stem, ext = os.path.splitext(os.path.basename(n))
        raw = src.read(n)
        pdf = by_stem.get(stem, [])
        d = {'native': n, 'ext': ext.lower(), 'size': len(raw), 'md5': hashlib.md5(raw).hexdigest(),
             'pdf': pdf[0] if len(pdf) == 1 else None, 'label': rv.label(pdf[0]) if len(pdf) == 1 else '',
             'code': rv.code_of(pdf[0], coding) if len(pdf) == 1 else '?'}
        try:
            d['holds'] = describe(raw, d['ext'])
        except Exception as e:
            d['holds'] = 'could not be opened (%s); try another library before coding it unread' % type(e).__name__
        inv.append(d)
    json.dump(inv, open(rv.work('natives.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    groups = collections.defaultdict(list)
    for d in inv:
        groups[d['md5']].append(d)
    same = [g for g in groups.values() if len(g) > 1]
    have = {d['pdf'] for d in inv if d['pdf']}
    orphans = [fn for fn in rv.docs() if ix[fn].get('slip') and fn not in have]
    print('Native files: %d | types: %s' % (len(inv), dict(collections.Counter(d['ext'] for d in inv))))
    print('Matched to a PDF by file name: %d | not matched: %d' % (sum(1 for d in inv if d['pdf']), sum(1 for d in inv if not d['pdf'])))
    print('Different files: %d | files that are identical to another: %d in %d groups' % (len(groups), sum(map(len, same)), len(same)))
    print('Could not be opened: %d' % sum(1 for d in inv if d['holds'].startswith('could not')))
    print('Slip sheets with no native file (ask for the document): %d %s' % (len(orphans), [rv.label(f) for f in orphans][:12]))
    print('Natives whose PDF is not flagged as a slip sheet: %d' % sum(1 for d in inv if d['pdf'] and not ix[d['pdf']].get('slip')))
    print('Saved natives.json')


if __name__ == '__main__':
    main()
