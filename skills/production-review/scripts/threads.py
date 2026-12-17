#!/usr/bin/env python3
"""Group copies of the same email thread or document across the whole set.

Usage:  python3 -I -B threads.py <review.json> [--new <thread number>] [--md]

Two documents are grouped when they share at least half of the smaller one's
text. Text is compared in six-word runs, after Bates stamps, document IDs,
and the settings' boilerplate are removed; runs that appear in more than
about one document in twenty are treated as boilerplate and ignored. The
script also lists near-duplicates (each holds 85% of the other) and
containment (90% of the shorter is in the longer).

This tells you what to read together. It does not decide what is a duplicate:
scanning noise lowers the match, and form documents built on one template
group together although each is its own document. Read before coding.

Output: threads.json; with --md also THREADS.md. With --new N it prints, for
each unreviewed copy in thread N, only the lines not found in the copies
already reviewed, which is the fastest way to see what a copy adds.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def tokens(rv, s):
    return re.findall(r'[a-z0-9]+', prlib.strip_stamps(rv, s).lower())


def runs(t, n=6):
    return {hash(tuple(t[i:i + n])) for i in range(max(0, len(t) - n + 1))}


def build(rv):
    ix, coding = rv.index(), rv.coding()
    docs = rv.docs()
    raw = {fn: runs(tokens(rv, ' '.join(rv.pages(fn)))) for fn in docs}
    df = collections.Counter(h for s in raw.values() for h in s)
    cap = max(20, round(0.055 * len(docs)))
    S = {fn: {h for h in s if df[h] <= cap} for fn, s in raw.items()}
    inv = collections.defaultdict(list)
    for fn, s in S.items():
        for h in s:
            inv[h].append(fn)
    par = {fn: fn for fn in docs}

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    near, inside = [], []
    for fn, s in S.items():
        if len(s) < 30:
            continue
        shared = collections.Counter(o for h in s for o in inv[h] if o != fn)
        for o, k in shared.items():
            if len(S[o]) < 30:
                continue
            a, b = k / len(s), k / len(S[o])
            if k / min(len(s), len(S[o])) >= 0.5:
                par[find(fn)] = find(o)
            if fn < o and a >= 0.85 and b >= 0.85:
                near.append((fn, o))
            elif a >= 0.9 and b < 0.85:
                inside.append((fn, o))
    groups = collections.defaultdict(list)
    for fn in docs:
        groups[find(fn)].append(fn)
    out = []
    for g in groups.values():
        g = sorted(g, key=lambda x: -len(S[x]))
        codes = [rv.code_of(x, coding) for x in g]
        out.append({'lead': rv.label(g[0]), 'copies': len(g), 'unreviewed': codes.count('UNREVIEWED'),
                    'kept': [rv.label(x) for x, c in zip(g, codes) if c == rv.YES],
                    'docs': [{'fn': x, 'label': rv.label(x), 'pages': ix[x]['pages'], 'date': ix[x].get('date', ''), 'code': c,
                              'size': len(S[x])} for x, c in zip(g, codes)]})
    out.sort(key=lambda t: (-t['copies'], t['lead']))
    too_small = sum(1 for s in S.values() if len(s) < 30)
    return out, near, inside, too_small


def main():
    rv, args = prlib.open_review()
    if '--new' in args:
        T = json.load(open(rv.work('threads.json'), encoding='utf-8'))['threads']
        t = T[int(args[args.index('--new') + 1])]
        four = lambda w: {tuple(w[i:i + 4]) for i in range(max(0, len(w) - 3))}
        base = set()
        for c in t['docs']:
            if c['code'] != 'UNREVIEWED':
                base |= four(tokens(rv, ' '.join(rv.pages(c['fn']))))
        print('Thread led by %s | copies %d | coded %s: %s' % (t['lead'], t['copies'], rv.YES, t['kept']))
        for c in t['docs']:
            if c['code'] != 'UNREVIEWED':
                continue
            new = []
            for p in rv.pages(c['fn']):
                for ln in p.splitlines():
                    w = tokens(rv, ln)
                    if len(w) < 5 or re.match(r'(?i)^\s*(from|to|cc|sent|date|subject|importance|attachments)\s*:', ln):
                        continue
                    s = four(w)
                    if s and len(s - base) / len(s) > 0.6:
                        new.append(ln.strip())
            print(' - %s | %s pages | %s | %d new lines: %s' % (c['label'], c['pages'], c['date'] or 'no date', len(new), ' / '.join(new)[:700]))
        return
    out, near, inside, small = build(rv)
    lab = rv.label
    json.dump({'threads': out, 'near_duplicates': [[lab(a), lab(b)] for a, b in near], 'contained': [[lab(a), lab(b)] for a, b in inside]},
              open(rv.work('threads.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    multi = [t for t in out if t['copies'] > 1]
    print('Documents: %d | groups: %d | groups with more than one copy: %d (%d documents) | single documents: %d'
          % (sum(t['copies'] for t in out), len(out), len(multi), sum(t['copies'] for t in multi), len(out) - len(multi)))
    print('Near-duplicate pairs: %d | shorter document contained in a longer one: %d | too little text to compare: %d' % (len(near), len(inside), small))
    print('Groups with more than one copy coded %s: %d | groups with unreviewed copies: %d'
          % (rv.YES, sum(1 for t in multi if len(t['kept']) > 1), sum(1 for t in out if t['unreviewed'])))
    for i, t in enumerate(out[:8]):
        print('  %d: %s | %d copies | %s: %s' % (i, t['lead'], t['copies'], rv.YES, t['kept'][:4]))
    if '--md' in args:
        L = ['# Thread groups', '', 'Built by `threads.py`. A group is a set of documents that share at least half of their text, ignoring boilerplate. Codes are from the log as of this run.', '']
        for i, t in enumerate(out):
            if t['copies'] < 2:
                continue
            L += ['## %d. %s (%d copies; %d not yet reviewed)' % (i, t['lead'], t['copies'], t['unreviewed']), '']
            L += ['- %s | %s pp | %s | %s' % (c['label'], c['pages'], c['date'] or 'no date', c['code']) for c in t['docs']] + ['']
        open(rv.work('THREADS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
        print('Saved THREADS.md')


if __name__ == '__main__':
    main()
