#!/usr/bin/env python3
"""The gate: checks that must all pass before a production may be built.

Usage:  python3 -I -B gate.py <production.json>

The purpose is to keep a privileged or unreviewed document from being
produced by mistake. The script checks the attorney's recorded decisions
against the review's flags, the counsel list, the documents' own text, the
families, and the duplicates. It prints every failure with the document
numbers, writes gate-report.md and gate-report.json in the production's
working folder, and exits with an error when any check fails.

An issue the attorney has resolved is not raised again. A clearance covers
the issues the gate had shown for that document when the attorney cleared
it; every later run leaves those alone and reports only what is new.

There is no option that skips a check. A document the gate stops is cleared
only by the attorney, one number at a time, by typing the reason in the
decision sheet. When that is recorded, the script stores the clearance
(attorney, date, reason) and writes the number under "Cleared for
production" in the rulings file. The gate requires both to be present.

The checks:
 1. Every document has a decision recorded for a named attorney.
 2. Nothing to be produced was flagged possibly privileged, carries a
    privilege caution, or was set aside by the counsel screen.
 3. No message to be produced is to or from counsel (header fields).
 4. No document to be produced contains counsel's names or addresses, or a
    privilege term, in its text. This is the check that catches counsel's
    words quoted or forwarded inside another message.
 5. Every family with a produced member is complete, or each missing member
    is withheld or has the attorney's reason for leaving it out.
 6. Every document to be redacted has redactions the attorney approved, and
    none left undecided.
 7. Every withheld document has what the privilege log needs.
 8. No document to be produced is a duplicate of one that is withheld or
    restricted.
 9. Every document to be produced could actually be searched. A file the
    scripts cannot read, an image in which OCR found nothing, or a PDF that
    carries comments or attached files, was not fully checked by 4 and
    needs the attorney's own look.
10. No document to be produced shows a personal identifier in its text: a
    Social Security number, a payment-card number, or an account number
    (the kinds are listed in the settings). The report gives the kind and
    the page, never the number.

Approved passages. The attorney may approve the exact words of a standard
passage, such as a confidentiality footer that uses a privilege term. Check 4
ignores exactly those words wherever they appear and nothing else; the
report lists the documents in which a passage was ignored. A bare term
cannot be approved: a passage has a minimum length.

What the gate cannot see: handwriting; words inside a photograph that OCR
missed or misread; privilege that depends on context rather than on names or
terms. It narrows the risk. It does not certify a production.

For a document to be redacted, checks 4 and 10 search the redacted file
once redact.py has built it, and check 6 requires every approved redaction
to be applied and verified. The build step runs the text checks once more on
the stamped files.
"""
import collections
import datetime
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prodlib
from prodlib import prlib


def term_rx(terms):
    """One pattern for all terms; a space or hyphen inside a term matches any run of spaces, hyphens, or dashes."""
    parts = [r'[\s\-‐-―]*'.join(re.escape(w) for w in re.split(r'[\s\-]+', t) if w) for t in terms]
    return re.compile('|'.join('(?:%s)' % p for p in parts if p), re.I) if parts else None


def luhn(digits):
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def identifiers(text, kinds):
    """The kinds of personal identifier that appear in a text (never the values)."""
    found = set()
    if 'ssn' in kinds and re.search(r'(?<![\d-])\d{3}[- ]\d{2}[- ]\d{4}(?![\d-])', text):
        found.add('Social Security number')
    if 'card' in kinds and any(luhn(re.sub(r'\D', '', m)) for m in re.findall(r'(?<!\d)(?:\d[ -]?){12,15}\d(?!\d)', text)):
        found.add('payment-card number')
    if 'account' in kinds and re.search(r'(?i)\b(?:account|acct|routing)\b[^\n]{0,25}?(?:no\.?|number|#)?[:\s#]*\d[\d -]{5,}\d', text):
        found.add('account number')
    return sorted(found)


def without_passages(pd, flat):
    """A page's text with the attorney's approved passages taken out. Returns (text, how many were taken out)."""
    n = 0
    for p in pd.passages():
        rx = re.compile(r'\s+'.join(re.escape(w) for w in prlib.norm(p['text']).split()), re.I)
        flat, k = rx.subn(' ', flat)
        n += k
    return flat, n


def hidden_content(pd, docid):
    """Comments, form entries aside, and attached files inside a PDF: content a text search does not see. '' when there is none."""
    fn, f = pd.docs()[docid]
    if not f.get('key') or f.get('kind') in ('image', 'message'):
        return ''
    try:
        import io
        from pypdf import PdfReader
        r = PdfReader(io.BytesIO(pd.rv.read_doc(fn)))
        notes = 0
        for page in r.pages:
            for a in page.get('/Annots') or []:
                a = a.get_object()
                if a.get('/Subtype') in ('/Text', '/FreeText', '/FileAttachment', '/Sound') or (a.get('/Subtype') not in ('/Link', '/Widget', '/Popup') and a.get('/Contents')):
                    notes += 1
        files = len(r.attachments or {})
    except Exception:
        return ''
    parts = (['%d comment(s) or note(s)' % notes] if notes else []) + (['%d file(s) attached inside the PDF' % files] if files else [])
    return ' and '.join(parts)


def run(pd):
    docs, rows, dec = pd.docs(), pd.review_rows(), pd.decisions()
    listed = pd.cleared_in_rulings()
    cl_any = lambda d: pd.cleared(d, listed)   # for asking whether a restricted document has been cleared at all
    resolved = []
    act = {d: pd.action(d) for d in docs}
    prod = sorted(d for d in docs if act[d] in prodlib.PRODUCED)
    checks = []

    def add(n, title, items, notes=()):
        still = [i for i in items if not (n in prodlib.CLEARABLE and pd.cleared(i[0], listed, (n, i[1])))]
        done = sorted({i[0] for i in items if i not in still})
        resolved.extend(done)
        checks.append({'n': n, 'title': title, 'ok': not still, 'items': [list(i) for i in still],
                       'notes': list(notes) + (['Already resolved by the attorney and not raised again: ' + ', '.join(done)] if done else [])})

    # 1
    bad = []
    for d in sorted(docs):
        k = pd.decision(d)
        if not k:
            bad.append((d, 'no decision'))
        elif k.get('attorney') not in pd.cfg['attorneys']:
            bad.append((d, 'decided by "%s", who is not an attorney named in the settings' % k.get('attorney', '')))
    add(1, 'Every document has an attorney\'s decision', bad)

    # 2
    bad = []
    for d in prod:
        marks = pd.marks(d, rows)
        if docs[d][1].get('aside'):
            bad.append((d, 'set aside unread by the counsel screen; it cannot be produced'))
        elif marks:
            bad.append((d, '; '.join(marks)))
    add(2, 'Nothing restricted by the review is produced without clearance', bad)

    # 3
    counsel = pd.counsel_terms()
    bad = []
    for d in prod:
        m = docs[d][1].get('msg')
        if m:
            hay = ' '.join(m.get(k) or '' for k in ('from', 'to', 'cc', 'bcc')).lower()
            hit = [t for t in counsel if t in hay]
            if hit:
                bad.append((d, 'a message to or from counsel (%s)' % ', '.join(hit)))
    add(3, 'No message to or from counsel is produced', bad, [] if counsel else ['The counsel list is empty. Ask the attorney for counsel\'s names, addresses, and domains.'])

    # 4
    rx_c, rx_p = term_rx(counsel), term_rx(pd.privilege_terms())
    bad, pending, ignored = [], [], []
    for d in prod:
        fn, f = docs[d]
        if not f.get('key'):
            continue
        where = collections.OrderedDict()
        pages, built = pd.produced_pages(d)
        for n, page in enumerate(pages, 1):
            flat, took = without_passages(pd, prlib.norm(page))
            if took:
                ignored.append(d)
            for kind, rx in (('counsel', rx_c), ('privilege term', rx_p)):
                for hit in (rx.findall(flat) if rx else []):
                    where.setdefault('%s "%s"' % (kind, prlib.norm(hit).lower()), []).append(n)
        for k, v in where.items():   # one issue for each name or term, so that clearing one does not hide another found later
            (pending if act[d] == 'Redact' and not built else bad).append((d, '%s on p. %s%s' % (k, ', '.join(map(str, sorted(set(v)))), ' (in the redacted file)' if built else '')))
    add(4, 'No produced document names counsel or uses a privilege term in its text', bad,
        ['To be redacted; this is searched again in the redacted file once it is built: %s (%s)' % (d, t) for d, t in pending]
        + (['An approved passage was ignored in: ' + ', '.join(sorted(set(ignored)))] if ignored else []))

    # 5
    bad = []
    for head, members in sorted(pd.families().items()):
        group = [head] + members
        if not any(act.get(m) in prodlib.PRODUCED for m in group):
            continue
        for m in group:
            if act.get(m) in prodlib.PRODUCED or act.get(m) == 'Withhold' or (dec.get(m) or {}).get('left_out'):
                continue
            what = 'it is the covering email of a family whose attachment is being produced' if m == head else 'the email it was attached to (%s) is being produced' % head
            bad.append((m, '%s, but this document is "%s"; produce it, withhold it, or give your reason for leaving it out' % (what, act.get(m) or 'undecided')))
    add(5, 'Every produced family is complete or explained', bad)

    # 6
    path = pd.work('redactions.json')
    red = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    bad = []
    for d in sorted(docs):
        recs = red.get(d, [])
        ok = [r for r in recs if r.get('status') == 'approved' and r.get('approved_by') in pd.cfg['attorneys']]
        open_ = [r for r in recs if r.get('status') == 'proposed']
        if act[d] == 'Redact' and not ok:
            bad.append((d, 'to be redacted, but no redaction has the attorney\'s approval'))
        if act[d] in prodlib.PRODUCED and open_:
            bad.append((d, '%d proposed redaction(s) neither approved nor rejected' % len(open_)))
        if act[d] == 'Produce' and ok:
            bad.append((d, 'has approved redactions but is to be produced without redaction'))
        if act[d] == 'Redact' and ok and not open_:
            if not all(r.get('applied') for r in ok) or not os.path.exists(pd.work('redacted', d + '.pdf')):
                bad.append((d, 'approved redactions have not been applied yet (redact.py apply)'))
            elif not all(r.get('verified') for r in ok):
                bad.append((d, 'a redaction has not passed verification (redact.py verify)'))
    add(6, 'Redactions are approved and none is left undecided', bad)

    # 7
    bad = []
    for d in sorted(docs):
        k = pd.decision(d)
        if act[d] == 'Withhold' and not (k.get('privilege') and (k.get('priv_description') or k.get('excused'))):
            bad.append((d, 'withheld without a privilege type and a description or excused category'))
        if act[d] == 'Redact' and any((r.get('reason') or '').lower().startswith('privilege') and r.get('status') == 'approved' for r in red.get(d, [])) and not k.get('privilege'):
            bad.append((d, 'redacted for privilege, but the decision names no privilege type'))
    add(7, 'Every withheld document has what the privilege log needs', bad)

    # 8
    groups = collections.defaultdict(set)
    for d, (fn, f) in docs.items():
        if f.get('sha256'):
            groups['file ' + f['sha256']].add(d)
        mid = (f.get('msg') or {}).get('message_id')
        if mid:
            groups['message ' + mid].add(d)
    bad = []
    for key, g in groups.items():
        if len(g) < 2:
            continue
        held = sorted(d for d in g if act[d] == 'Withhold' or docs[d][1].get('aside') or (pd.marks(d, rows) and not cl_any(d)))
        for d in sorted(g):
            if held and act[d] in prodlib.PRODUCED and d not in held:
                bad.append((d, 'the same %s as %s, which is withheld or restricted' % (key.split()[0], ', '.join(held))))
    add(8, 'No produced document duplicates a withheld or restricted one', sorted(set(bad)))

    # 9
    bad, notes = [], []
    for d in prod:
        fn, f = docs[d]
        hidden = hidden_content(pd, d)
        if hidden:
            bad.append((d, 'it carries %s, which the text search cannot read; look at them, or withhold the document' % hidden))
        if not f.get('key'):
            bad.append((d, 'the scripts cannot read this file (%s), so its contents were not searched' % (f.get('unread') or f.get('error') or 'no text')))
        elif not pd.text(fn).strip():
            bad.append((d, 'no text was found in it (a photograph, handwriting, or a blank page), so it was not searched'))
        elif f.get('ocr_poor'):
            notes.append('%s: OCR read p. %s poorly; the search may have missed words there' % (d, ', '.join(map(str, f['ocr_poor']))))
    add(9, 'Every produced document could be searched', bad, notes)

    # 10
    kinds = pd.cfg['identifier_kinds']
    bad, pending = [], []
    for d in prod:
        fn, f = docs[d]
        if not f.get('key'):
            continue
        where = collections.OrderedDict()
        pages, built = pd.produced_pages(d)
        for n, page in enumerate(pages, 1):
            for kind in identifiers(page, kinds):
                where.setdefault(kind, []).append(n)
        for k, v in where.items():
            (pending if act[d] == 'Redact' and not built else bad).append((d, '%s on p. %s%s' % (k, ', '.join(map(str, v)), ' (in the redacted file)' if built else '')))
    add(10, 'No produced document shows a personal identifier', bad,
        ['To be redacted; this is searched again in the redacted file once it is built: %s (%s)' % (d, t) for d, t in pending]
        + ([] if kinds else ['No kinds of identifier are listed in the settings, so nothing was looked for.']))

    return checks, prod, act


def main():
    pd, args = prodlib.open_production()
    checks, prod, act = run(pd)
    passed = all(c['ok'] for c in checks)
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    dpath = pd.work('decisions.json')
    digest = hashlib.sha256(open(dpath, 'rb').read()).hexdigest() if os.path.exists(dpath) else ''
    counts = collections.Counter(a or 'UNDECIDED' for a in act.values())
    lines = ['# Gate report: %s' % pd.cfg.get('name', ''), '', '*%s. %s*' % (now, 'ALL CHECKS PASSED' if passed else 'STOPPED: one or more checks failed'), '',
             'Documents: %d. %s. To be produced: %d.' % (len(act), '; '.join('%s %d' % kv for kv in sorted(counts.items())), len(prod)), '']
    print('GATE %s | documents %d | %s' % ('PASSED' if passed else 'STOPPED', len(act), dict(counts)))
    for c in checks:
        print('%s  %d. %s%s' % ('pass' if c['ok'] else 'FAIL', c['n'], c['title'], '' if c['ok'] else ' (%d)' % len(c['items'])))
        lines.append('## %d. %s: %s' % (c['n'], c['title'], 'pass' if c['ok'] else 'FAIL (%d)' % len(c['items'])))
        for d, why in c['items']:
            print('        %s: %s' % (d, why))
            lines.append('- %s: %s' % (d, why))
        for n in c['notes']:
            print('      note: ' + n)
            lines.append('- Note: ' + n)
        lines.append('')
    lines += ['## What these checks cannot see', '',
              'Handwriting; words inside a photograph that OCR missed or misread; privilege that depends on context rather than on names or terms. '
              'The gate narrows the risk of producing a privileged document by mistake. It does not certify the production.', '']
    open(pd.work('gate-report.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    json.dump({'time': now, 'passed': passed, 'decisions_sha256': digest, 'to_produce': prod, 'checks': checks},
              open(pd.work('gate-report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    if not passed:
        print('Nothing may be built. The attorney resolves each item in the decision sheet: change the decision, or clear the document with a reason.')
        sys.exit(1)
    print('The pre-build checks passed. The build step repeats the text checks on the stamped files.')


if __name__ == '__main__':
    main()
