#!/usr/bin/env python3
"""Build email families and check that each family is coded consistently.

Usage:  python3 -I -B families.py <review.json> [--check]

A family is an email and the documents produced right after it. The script
sorts the set by Bates number; an email starts a family (by file extension, or
by a From/To/Subject header at the top of its text); the documents that follow
without a gap in the Bates numbers, up to the next email, are its members. It
then reads the email's Attachments line and counts the names on it. A member
beyond that count is marked "over": it may be a separate document that merely
follows in the production. Text layers garble that line, so read it from the
page image when the count matters. Output: families.json.

With --check it lists every family whose coding is mixed: a parent coded yes
with a member that is not (logos, signature graphics, blank pages, and other
exempt items aside), and a member coded yes under a parent that is not. Each
one must be resolved or explained; the script changes nothing.

In folder mode the families are the ones messages.py recorded when it took
each attachment out of its message; nothing is inferred. A folder-mode set
with no email files and no Bates numbers has no family data at all. The
script then says so and reports no families; it does not guess.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def attachments_line(pages):
    t = '\n'.join(pages[:2])
    m = re.search(r'Attachments?:\s*(.+?)(?:\n\s*\n|\n\s*[A-Z][a-z]+:|\Z)', t, re.S)
    return prlib.norm(m.group(1)) if m else ''


def count_names(line):
    parts = re.split(r'Inline-Images?:', line)
    named = len([x for x in parts[0].split(';') if re.search(r'[A-Za-z0-9]{3}', x)])
    inline = len([x for x in parts[1].split(';') if x.strip()]) if len(parts) > 1 else 0
    return named, inline


def build_from_parents(rv):
    """Folder mode: families as messages.py recorded them when it took the attachments out of each message."""
    ix = rv.index()
    by_id = {f['docid']: fn for fn, f in ix.items() if f.get('docid')}
    kids = collections.defaultdict(list)
    for fn, f in ix.items():
        if f.get('parent') and f['parent'] in by_id:
            kids[f['parent']].append(fn)
    fams = []
    for top in sorted(kids):
        members = sorted(kids[top], key=lambda fn: ix[fn]['docid'])
        fams.append({'parent': by_id[top], 'parent_label': top, 'attachments_line': 'recorded from the email file', 'named': len(members), 'inline': 0,
                     'members': [{'fn': m, 'label': ix[m]['docid'], 'over': False} for m in members]})
    return fams


def build(rv):
    ix = rv.index()
    docs = rv.by_bates()
    fams, i = [], 0
    while i < len(docs):
        fn = docs[i]
        if not ix[fn].get('email'):
            i += 1
            continue
        line = attachments_line(rv.pages(fn))
        named, inline = count_names(line) if line else (None, None)
        members, cur, j = [], fn, i + 1
        while j < len(docs):
            nx = docs[j]
            contiguous = ix[nx]['bates'][0] == ix[cur]['bates'][0] and ix[cur]['bates'][1] + int(ix[cur]['pages']) == ix[nx]['bates'][1]
            if not contiguous or ix[nx].get('email'):
                break
            members.append(nx)
            cur = nx
            j += 1
        if members:
            fams.append({'parent': fn, 'parent_label': rv.label(fn), 'attachments_line': line[:300], 'named': named, 'inline': inline,
                         'members': [{'fn': m, 'label': rv.label(m), 'over': bool(line) and k >= (named or 0) + (inline or 0)}
                                     for k, m in enumerate(members)]})
        i = j if members else i + 1
    return fams


def main():
    rv, args = prlib.open_review()
    fams = build_from_parents(rv) if rv.folder_mode and any(f.get('parent') for f in rv.index().values()) else build(rv)
    if rv.folder_mode and not fams and not rv.by_bates():
        print('No family data: this set has no Bates numbers, so the order of the documents says nothing about which file was attached to which email.')
        print('Do not infer families from file names. Ask how the files were collected, or convert the email files so that each attachment is tied to its message.')
    json.dump(fams, open(rv.work('families.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    n = sum(len(f['members']) for f in fams)
    print('Families: %d | members: %d | members beyond the Attachments count ("over"): %d | emails with no Attachments line: %d'
          % (len(fams), n, sum(1 for f in fams for m in f['members'] if m['over']), sum(1 for f in fams if not f['attachments_line'])))
    if '--check' not in args:
        return
    coding, ix = rv.coding(), rv.index()
    exempt = re.compile(rv.cfg['family_exempt'])
    row = lambda fn: coding.get((ix[fn].get('docid') or '').lower())
    a, b = [], []
    for f in fams:
        p = row(f['parent'])
        for m in f['members']:
            r = row(m['fn'])
            if not p or not r:
                continue
            if p['hot'] == rv.YES and r['hot'] != rv.YES and not exempt.search(r.get('title', '') + ' ' + r.get('typ', '')):
                a.append((f, m, p, r))
            if p['hot'] != rv.YES and r['hot'] == rv.YES:
                b.append((f, m, p, r))
    for head, items in (('Parent coded %s, member not (exempt items aside)' % rv.YES, a), ('Member coded %s, parent not' % rv.YES, b)):
        print('\n== %s: %d' % (head, len(items)))
        last = None
        for f, m, p, r in items:
            if f['parent'] != last:
                print('%s [%s] %s | Attachments line names %s, inline %s; members %d' % (f['parent_label'], p['hot'], p.get('title', '')[:60], f['named'], f['inline'], len(f['members'])))
                last = f['parent']
            print('    %s [%s]%s %s || %s' % (m['label'], r['hot'], ' OVER' if m['over'] else '', r.get('title', '')[:55], (r.get('basis') or '')[:90]))
    unrev = sum(1 for f in fams for m in [f['parent']] + [x['fn'] for x in f['members']] if not row(m))
    print('\nDocuments in families not yet in the log: %d' % unrev)


if __name__ == '__main__':
    main()
