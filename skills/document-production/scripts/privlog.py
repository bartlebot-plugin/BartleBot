#!/usr/bin/env python3
"""Build the privilege log from the attorney's recorded decisions.

Usage:  python3 -I -B privlog.py <production.json>

Writes privilege-log.xlsx in the production's working folder. Nothing in it
comes from Claude's reading of a withheld document: the parties and dates
come from the email's own header fields (or, for a loose file, from what the
review logged), and the privilege type and description are the ones the
attorney approved in the decision sheet.

Tabs:
  Privilege Log        One row per withheld document, numbered PRIV-0001 and
                       up, in document order: date, author, recipients,
                       document type, privilege asserted, description. An
                       attachment is logged with its email's parties and
                       date, and says which entry it was attached to.
  Excused Categories   Documents the attorney marked as excused from
                       itemized logging, counted by category.
  Redacted, Not Logged Documents produced with privilege redactions. They
                       are listed for the attorney and are not itemized,
                       because the reason is printed on the redaction itself.
                       Set "log_redactions": true in the settings to itemize
                       them in the log instead.
  Key (Not for Service) Each log number beside the review's document number.
                       This tab is work product. Delete it, or send only the
                       first tabs, before the log is served.

The attorney reads and edits every description before the log is served.
"""
import collections
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prodlib
from prodlib import prlib


def parties(pd, d, docs, rows):
    """(date, author, recipients, type, note) for a document, from its own header fields or its parent email's."""
    fn, f = docs[d]
    m, note = f.get('msg'), ''
    kind = 'Email' if m else ('Email attachment' if f.get('parent') else ((rows.get(d) or {}).get('typ') or 'Document'))
    if not m and f.get('parent') and f['parent'] in docs:
        m, note = docs[f['parent']][1].get('msg'), 'parent'
    r = rows.get(d) or {}
    if m:
        local = prlib.local_time(pd.rv, m.get('sent_utc', ''))[:10]   # the date in the review's stated time zone
        when = datetime.datetime.strptime(local, '%Y-%m-%d').strftime('%m/%d/%Y') if local else ''
        rec = '; '.join(x for x in (m.get('to', ''), ('CC: ' + m['cc']) if m.get('cc') else '') if x)
        return when, m.get('from', ''), rec, kind, note
    when = r.get('mdate', '')
    when = datetime.datetime.strptime(when, '%Y-%m-%d').strftime('%m/%d/%Y') if when else 'Undated'
    return when, r.get('author') or '', r.get('rec') or '', kind, note


def main():
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    pd, args = prodlib.open_production()
    docs, rows, red = pd.docs(), pd.review_rows(), pd.redactions()
    fam = pd.families()
    head_of = {m: h for h, ms in fam.items() for m in ms}
    held = [d for d in sorted(docs, key=lambda d: (head_of.get(d, d), d != head_of.get(d, d), d)) if pd.action(d) == 'Withhold']
    priv_red = [d for d in sorted(docs) if pd.action(d) == 'Redact' and any(r['status'] == 'approved' and r['reason'].lower().startswith('privilege') for r in red.get(d, []))]
    itemize = held + (priv_red if pd.cfg.get('log_redactions') else [])
    logged = [d for d in itemize if not pd.decision(d).get('excused')]
    number = {d: 'PRIV-%04d' % n for n, d in enumerate(logged, 1)}
    wb = openpyxl.Workbook()
    wrap, bold, gray = Alignment(wrap_text=True, vertical='top'), Font(bold=True), PatternFill('solid', fgColor='EDEDED')

    def tab(ws, heads, lines):
        ws.append([h for h, _ in heads])
        for j, (_, w) in enumerate(heads, 1):
            ws.cell(1, j).font, ws.cell(1, j).fill, ws.cell(1, j).alignment = bold, gray, wrap
            ws.column_dimensions[get_column_letter(j)].width = w
        for line in lines:
            ws.append([prlib.ILLEGAL.sub('', '' if v is None else str(v)) for v in line])
            for j in range(1, len(heads) + 1):
                ws.cell(ws.max_row, j).alignment = wrap
        ws.freeze_panes = 'A2'

    lines = []
    for d in logged:
        k = pd.decision(d)
        when, author, rec, kind, note = parties(pd, d, docs, rows)
        desc = k.get('priv_description') or 'Portion redacted as privileged'
        if note == 'parent' and head_of.get(d) in number:
            desc += ' (attached to %s; the parties and date shown are the email\'s)' % number[head_of[d]]
        lines.append([number[d], when, author, rec, kind, k.get('privilege', ''), desc, 'Redacted' if pd.action(d) == 'Redact' else 'Withheld'])
    ws = wb.active
    ws.title = 'Privilege Log'
    tab(ws, [('No.', 11), ('Date', 12), ('Author / From', 30), ('Recipients', 36), ('Document Type', 18), ('Privilege Asserted', 18), ('Description', 54), ('Treatment', 12)], lines)
    exc = collections.Counter(pd.decision(d)['excused'] for d in itemize if pd.decision(d).get('excused'))
    tab(wb.create_sheet('Excused Categories'), [('Category Excused From Itemized Logging', 60), ('Documents', 12)], sorted(exc.items()))
    tab(wb.create_sheet('Redacted, Not Logged'), [('Document No. (Review)', 18), ('Privilege', 18), ('Privilege Redactions', 12)],
        [] if pd.cfg.get('log_redactions') else [[d, pd.decision(d).get('privilege', ''), sum(1 for r in red.get(d, []) if r['status'] == 'approved' and r['reason'].lower().startswith('privilege'))] for d in priv_red])
    tab(wb.create_sheet('Key (Not for Service)'), [('Log No.', 11), ('Document No. (Review)', 18), ('Decided By', 18), ('Date Decided', 12)],
        [[number[d], d, pd.decision(d).get('attorney', ''), pd.decision(d).get('date', '')] for d in logged])
    out = pd.work('privilege-log.xlsx')
    wb.save(out)
    blank = [number[d] for d in logged if not parties(pd, d, docs, rows)[1]]
    print('Saved privilege-log.xlsx: %d entries | excused, by category: %s | produced with privilege redactions and not itemized: %d'
          % (len(logged), dict(exc) or 'none', 0 if pd.cfg.get('log_redactions') else len(priv_red)))
    if blank:
        print('No author is known for: %s. The attorney fills these in.' % ', '.join(blank))
    print('The last tab is work product; remove it before the log is served. The attorney reads and edits every description first.')


if __name__ == '__main__':
    main()
