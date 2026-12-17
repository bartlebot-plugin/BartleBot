#!/usr/bin/env python3
"""Give every file in a folder-mode review a control number, and keep it.

Usage:  python3 -I -B register.py <review.json> [--list]

Folder mode only. A set that did not come from a review platform has no
document IDs, and often no Bates numbers. This script assigns each file a
control number (DOC-000001, DOC-000002, ...; the prefix and width come from
the settings) and records it in <work_dir>/register.json against the file's
SHA-256 fingerprint. inventory.py runs it automatically; run it alone to see
the register or after files are added.

The numbers are stable:
- A file that is renamed or moved keeps its number (same fingerprint).
- A new file gets the next number; numbers are never reused.
- A file that disappears, or whose contents change, is marked "missing" and
  its number is retired. Changed contents get a new number, because a log row
  written about the old contents no longer describes the file.
- Two files with the same fingerprint are exact duplicates. Each keeps its own
  number (every file received is accounted for), and the later one is marked
  as a duplicate of the earlier.

Email. messages.py opens the email files first. Each message is then a
document, and its attachments are numbered right after it, in sequence, with
the message's number recorded as their parent. A mailbox file (.pst) is a
container: it has no number of its own and is listed at the foot of
register.csv with a count of what came out of it. Convert before numbering:
an attachment extracted after its message was numbered gets the next free
number, which will not sit beside its parent's.

Nothing in the source folder is renamed, moved, or changed. The register is
also written as register.csv for the attorney.
"""
import csv
import datetime
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def load(rv):
    path = rv.work('register.json')
    if os.path.exists(path):
        return json.load(open(path, encoding='utf-8'))
    return {'prefix': rv.cfg['control_prefix'], 'digits': int(rv.cfg['control_digits']), 'next': 1, 'entries': []}


def update(rv, quiet=False):
    """Bring the register up to date with the source folder. Returns {path: entry} for the files present."""
    if not rv.folder_mode:
        prlib.die('register.py is for folder mode ("mode": "folder" in the settings file)')
    reg = load(rv)
    before = json.dumps(reg, sort_keys=True)
    its = rv.items()
    src, names = its.src, list(its.names)
    today = datetime.date.today().isoformat()
    by_path = {e['path']: e for e in reg['entries'] if e['status'] == 'present'}

    hashes, stats = {}, {}
    for n in names:
        stats[n] = its.stat(n)
        e = by_path.get(n)
        same = e and stats[n][1] and (e.get('size'), e.get('mtime')) == stats[n]  # unchanged size and date: no need to read it again
        hashes[n] = e['sha256'] if same else its.sha256(n)

    matched, new, moved, changed = {}, [], [], []
    for n in names:  # 1. same path, same contents
        e = by_path.get(n)
        if e and e['sha256'] == hashes[n]:
            matched[n] = e
    free = [e for e in reg['entries'] if id(e) not in {id(x) for x in matched.values()}]
    for n in names:  # 2. same contents under a new name or folder
        if n in matched:
            continue
        hit = [e for e in free if e['sha256'] == hashes[n] and (e['path'] not in names or e['path'] == n)]  # moved, or a missing file that came back
        if hit:
            e = hit[0]
            free.remove(e)
            if e['path'] != n:
                e.setdefault('was', []).append(e['path'])
                moved.append(e['id'])
            e['path'] = n
            matched[n] = e
    for n in names:  # 3. a file not seen before
        if n in matched:
            continue
        if n in by_path:
            changed.append(by_path[n]['id'])
        e = {'id': '%s%0*d' % (reg['prefix'], reg['digits'], reg['next']), 'sha256': hashes[n], 'path': n, 'first_seen': today}
        reg['next'] += 1
        reg['entries'].append(e)
        matched[n] = e
        new.append(e['id'])
    present = {id(e) for e in matched.values()}
    first = {}
    for e in reg['entries']:
        if id(e) in present:
            e['status'] = 'present'
            e['size'], e['mtime'] = stats[e['path']]
            e['dup_of'] = first.get(e['sha256'], '')
            first.setdefault(e['sha256'], e['id'])
            top = (its.info.get(e['path']) or {}).get('top')
            e['parent'] = matched[top]['id'] if top and top in matched else ''
        else:
            e['status'] = 'missing'
    reg['containers'] = [{'path': p, 'items': n} for p, n in its.containers]
    if json.dumps(reg, sort_keys=True) != before:
        path = rv.work('register.json')
        if os.path.exists(path):
            os.makedirs(rv.work('backups'), exist_ok=True)
            shutil.copy2(path, rv.work('backups', 'register_%s.json' % datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')))
        json.dump(reg, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        with open(rv.work('register.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['Document No.', 'File', 'Status', 'Parent (the email it was attached to)', 'Exact duplicate of', 'Bytes', 'First registered', 'Earlier names', 'SHA-256'])
            for e in reg['entries']:
                w.writerow([e['id'], e['path'], e['status'], e.get('parent', ''), e.get('dup_of', ''), e.get('size', ''), e['first_seen'], '; '.join(e.get('was', [])), e['sha256']])
            for c in reg['containers']:
                w.writerow(['', c['path'], 'container: %d items came out of it, each numbered above' % c['items'], '', '', '', '', '', ''])
    if not quiet:
        here = [e for e in reg['entries'] if e['status'] == 'present']
        print('Register: %d documents present | new this run: %d | renamed or moved: %d | missing (numbers retired): %d | exact duplicates: %d'
              % (len(here), len(new), len(moved), sum(1 for e in reg['entries'] if e['status'] == 'missing'), sum(1 for e in here if e.get('dup_of'))))
        if changed:
            print('Contents changed since the last run, so a new number was given and the old one retired: ' + ', '.join(changed))
            print('A log row under a retired number describes the old contents; tell the attorney.')
    return {e['path']: e for e in reg['entries'] if e['status'] == 'present'}


def main():
    rv, args = prlib.open_review()
    here = update(rv)
    if '--list' in args:
        for e in sorted(here.values(), key=lambda e: e['id']):
            print('%s  %s%s' % (e['id'], e['path'], '  (exact duplicate of %s)' % e['dup_of'] if e.get('dup_of') else ''))
    print('Saved register.json and register.csv in the working folder.')


if __name__ == '__main__':
    main()
