#!/usr/bin/env python3
"""Make approved changes to a case's chronology file, safely.

Usage:  python3 -I -B chron.py <review.json> <changes.json> [--apply]

Without --apply the script only reports what it would do. With --apply it
first saves the current file to the case's _archive/ folder, then makes the
changes. Use it only for rows the attorney has approved.

changes.json:
  {"label": "batch-7",
   "changes": [
     {"do": "append", "row": "| 2021-03-04 |", "column": 2, "text": " Added sentence."},
     {"do": "insert_after", "row": "| 2021-03-04 |", "new_row": "| 2021-03-09 | ... | ... | ... | ... |"},
     {"do": "insert_before", "row": "| 2021-03-04 |", "new_row": "| ... |"},
     {"do": "replace", "row": "| 2021-03-04 |", "old": "exact words", "new": "new words"},
     {"do": "log", "text": "- 2021-01-01: Per the attorney, added ..."}]}

"row" is the start of the table row to change. It must match exactly one
row, or nothing is changed: the file is not strictly sorted by date, so a row
is placed by naming its neighbor, not by computing a position. "column"
counts from 1 (the date column). A changed or new row must keep the table's
number of columns. "log" adds a line at the top of the file's Update Log.
"""
import datetime
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def main():
    rv, args = prlib.open_review()
    if not args:
        prlib.die('give the changes file')
    spec = json.load(open(args[0], encoding='utf-8'))
    path = rv.case(rv.cfg['chronology'])
    L = open(path, encoding='utf-8').read().split('\n')
    width = max((l.count('|') for l in L if l.startswith('| ')), key=[l.count('|') for l in L if l.startswith('| ')].count)

    def one(start):
        hits = [i for i, l in enumerate(L) if l.startswith(start)]
        if len(hits) != 1:
            prlib.die('"%s" matches %d rows; it must match exactly one. Nothing was changed.' % (start, len(hits)))
        return hits[0]

    def cols_ok(row, what):
        if row.count('|') != width:
            prlib.die('%s would have %d column separators; the table has %d. Nothing was changed.' % (what, row.count('|'), width))

    done = []
    for c in spec['changes']:
        do = c['do']
        if do == 'log':
            heads = [i for i, l in enumerate(L) if re.match(r'#{2,3} Update Log', l)]
            if not heads:
                prlib.die('the file has no Update Log heading. Nothing was changed.')
            L.insert(heads[0] + 1, c['text']) if L[heads[0] + 1].strip() else L.insert(heads[0] + 2, c['text'])
            done.append('log entry added')
            continue
        i = one(c['row'])
        if do == 'append':
            cells = L[i].split('|')
            k = int(c['column'])
            cells[k] = cells[k].rstrip() + c['text'].rstrip() + ' '
            L[i] = '|'.join(cells)
            cols_ok(L[i], 'the changed row')
            done.append('appended to column %d of %s' % (k, c['row']))
        elif do == 'replace':
            if L[i].count(c['old']) != 1:
                prlib.die('the words to replace appear %d times in row %s. Nothing was changed.' % (L[i].count(c['old']), c['row']))
            L[i] = L[i].replace(c['old'], c['new'])
            cols_ok(L[i], 'the changed row')
            done.append('replaced words in ' + c['row'])
        elif do in ('insert_after', 'insert_before'):
            cols_ok(c['new_row'], 'the new row')
            L.insert(i + 1 if do == 'insert_after' else i, c['new_row'])
            done.append('new row %s %s' % ('after' if do == 'insert_after' else 'before', c['row']))
        else:
            prlib.die('unknown change: %s. Nothing was changed.' % do)
    for d in done:
        print(('DONE: ' if '--apply' in args else 'WOULD: ') + d)
    if '--apply' not in args:
        print('Nothing was changed. Run again with --apply after the attorney approves.')
        return
    arch = rv.case('_archive')
    os.makedirs(arch, exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]
    label = re.sub(r'[^A-Za-z0-9-]+', '-', spec.get('label', 'update'))
    backup = os.path.join(arch, '%s_before-%s_%s.md' % (base, label, datetime.date.today().isoformat()))
    if not os.path.exists(backup):
        shutil.copy2(path, backup)
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print('Saved. Prior version: _archive/' + os.path.basename(backup))


if __name__ == '__main__':
    main()
