#!/usr/bin/env python3
"""Keep titles short enough to read in the platform's one-line list view.

Usage:
  python3 -I -B titles.py <review.json> check
  python3 -I -B titles.py <review.json> rules [--apply]
  python3 -I -B titles.py <review.json> apply <titles.txt>

check  Lists titles over the cap (settings: title_cap, 80 by default), titles
       that start with a date, and titles that still carry a working marker.
rules  Shortens over-length titles by rule: drops working markers, a trailing
       detail clause after a semicolon, cc lists, copy markers such as
       "(earlier point)", organization names after a person, and long
       recipient lists. It never cuts words mid-phrase. A title of a document
       coded yes is left for hand rewriting whenever the rule would cut the
       clause that says why the document matters. Without --apply it only
       reports.
apply  Applies hand-written titles from a text file, one per line:
           <Bates number or document ID>|<new title>
       Each is checked first: within the cap, no braces, and every phrase in
       double quotation marks must appear word for word in the old title.
       Nothing is saved if any line fails.

The earlier title is kept in the data file as title_full. A title states the
type of document, the sender and first recipient, and the substance or the
key quoted words. It does not begin with the date.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib

MARK = re.compile(r'\s*\((?:thread pass; )?title built from the header by script\)')
COPY = re.compile(r'\s*\((?:earlier point|later point|final point|thread copy|duplicate|fullest copy|printout|'
                  r'attach(?:ed|ment) to [A-Z_-]+ ?\d+|\d+ (?:pages|slides)|(?:one|two|three|four|five|six|seven|eight|nine|ten) pages)\)')
KEEP = re.compile(r'(?i)unsigned|signed|draft|executed|redact|native|not read|blank|partly|undated')


def balanced(t, i):
    s = t[:i]
    return s.count('(') == s.count(')') and s.count('"') % 2 == 0


def parties_end(t):
    m = re.search(r': | – ', t[8:]) if re.match(r'Email|Chat|Calendar|Memo|Letter', t) else None
    return 8 + m.start() if m else 0


def by_rule(t, cap):
    """(shortened title, steps taken)."""
    steps = []
    t = MARK.sub('', t).strip()

    def step(name, new):
        nonlocal t
        if len(t) > cap and new != t:
            t = new.strip()
            steps.append(name)

    cut = next((m.start() for m in re.finditer('; ', t) if m.start() > 25 and balanced(t, m.start())), None)
    step('clause', t[:cut] if cut else t)
    e = parties_end(t)
    step('cc', re.sub(r',? cc [^:–"]+?(?=:| –)', '', t[:e + 2]) + t[e + 2:] if e and ' cc ' in t[:e] else t)
    step('copy', COPY.sub('', t))
    e = parties_end(t)
    step('org', re.sub(r' \([^()]{2,30}\)', '', t[:e]) + t[e:] if e else t)
    e = parties_end(t)
    m = re.search(r' to ([^,:–]+), [^:–]+$', t[:e]) if e else None
    step('et al.', t[:m.start()] + ' to ' + m.group(1).strip() + ' et al.' + t[e:] if m else t)
    step('re', re.sub(r'(["“]| – )(?:(?:RE|Re|FW|Fw|FWD|Fwd): ?)+', r'\1', t))
    while len(t) > cap:
        m = re.search(r'\s*\(([^()]*)\)$', t)
        if not m or KEEP.search(m.group(1)):
            break
        t = t[:m.start()].strip()
        steps.append('detail')
    return t, steps


def main():
    rv, args = prlib.open_review()
    cmd = args[0] if args else ''
    rows, cap = rv.rows(), int(rv.cfg['title_cap'])
    lab = lambda r: r['bates'].split('–')[0]
    if cmd == 'check':
        over = [r for r in rows if len(r['title']) > cap]
        dated = [r for r in rows if re.match(r'\d{4}-\d\d|\d{1,2}/\d{1,2}/\d{2,4}', r['title'])]
        marked = [r for r in rows if MARK.search(r['title']) or '{' in r['title']]
        print('Titles: %d | longest %d | over %d characters: %d (%d coded %s) | starting with a date: %d | with a working marker or braces: %d'
              % (len(rows), max((len(r['title']) for r in rows), default=0), cap, len(over), sum(1 for r in over if r['hot'] == rv.YES), rv.YES, len(dated), len(marked)))
        for r in over[:15]:
            print('  %d | %s | %s' % (len(r['title']), lab(r), r['title'][:110]))
    elif cmd == 'rules':
        fixed, hand = [], []
        for r in rows:
            if len(r['title']) <= cap and not MARK.search(r['title']):
                continue
            new, steps = by_rule(r['title'], cap)
            lost = r['hot'] == rv.YES and ('clause' in steps or 'detail' in steps)
            (fixed if len(new) <= cap and not lost and '{' not in new else hand).append((r, new))
        print('Shortened by rule: %d | left for hand rewriting: %d (%d coded %s)' % (len(fixed), len(hand), sum(1 for r, _ in hand if r['hot'] == rv.YES), rv.YES))
        if '--apply' in args:
            for r, new in fixed:
                r.setdefault('title_full', r['title'])
                r['title'] = new
            rv.save_rows(rows, 'titles-by-rule')
            print('Saved. The earlier titles are in title_full.')
        for r, _ in hand:
            print('%s|%s' % (lab(r), r['title']))
    elif cmd == 'apply' and len(args) > 1:
        by = {}
        for r in rows:
            by.setdefault(lab(r), []).append(r)
            by[r['docid'].lower()] = [r]
        todo, bad = [], 0
        for n, ln in enumerate(open(args[1], encoding='utf-8'), 1):
            if not ln.strip():
                continue
            ref, _, new = ln.rstrip('\n').partition('|')
            new, hit, why = new.strip(), by.get(ref.strip()) or by.get(ref.strip().lower()) or [], []
            if len(hit) != 1:
                why.append('%s matches %d rows (use the document ID)' % (ref, len(hit)))
            else:
                old = hit[0].get('title_full') or hit[0]['title']
                why += ['over %d characters (%d)' % (cap, len(new))] if len(new) > cap else []
                why += ['braces'] if '{' in new else []
                why += ['unbalanced quotation marks'] if new.count('"') % 2 else []
                why += ['quoted words not in the old title: "%s"' % q for q in re.findall(r'"([^"]+)"', new) if q not in old and q.rstrip(',.') not in old]
            if why:
                bad += 1
                print('line %d: %s' % (n, '; '.join(why)))
            else:
                todo.append((hit[0], new))
        if bad:
            prlib.die('%d lines failed; nothing was saved' % bad)
        for r, new in todo:
            if new != r['title']:
                r.setdefault('title_full', r['title'])
                r['title'] = new
        rv.save_rows(rows, 'titles-by-hand')
        print('Applied %d titles. The earlier titles are in title_full.' % len(todo))
    else:
        prlib.die('give a command: check, rules [--apply], or apply <titles.txt>')


if __name__ == '__main__':
    main()
