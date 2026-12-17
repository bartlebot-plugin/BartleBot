#!/usr/bin/env python3
"""Record what Claude proposed and what the attorney decided for each document.

Usage:
  python3 -I -B decide.py <production.json> propose <batch.json>
  python3 -I -B decide.py <production.json> sheet
  python3 -I -B decide.py <production.json> import [--confirm <code>]
  python3 -I -B decide.py <production.json> decide <batch.json>
  python3 -I -B decide.py <production.json> clear <batch.json>
  python3 -I -B decide.py <production.json> status

One decision is made for every document: Produce, Redact (produce with
redactions), Withhold (privileged), or Not Responsive.

The attorney decides in the decision sheet, not through Claude.

propose  Records Claude's proposals. They appear on the sheet and are never
         treated as decisions. A proposal is refused for a document that has
         no entry in the review's log: Claude proposes only for what it has
         read and logged in the review (or logged as not read).
sheet    Writes decisions.xlsx in the production's working folder.
         Decisions tab: one row per document. The number is a link that
           opens the file; for a message the counsel screen set aside it
           opens the attorney-only copy. The attorney types Y to accept the
           proposal or chooses a decision from the list, and for a withheld
           document confirms the privilege type and edits the drafted
           privilege-log description.
         Stopped by the Gate tab: only the documents the last gate run
           stopped, with the reason. The attorney types a reason to clear a
           document for production, or goes back and changes its decision.
         Redactions tab: Approve or Reject for each proposed redaction.
         Approved Passages tab: the exact words of a harmless standard
           passage (a confidentiality footer, say) for the gate to ignore.
         Recorded tab: what has been recorded, by whom, and when. Read only.
         documents.md, a plain list of the same links, is written beside the
         sheet for anyone who would rather page through the files in a notes
         program.
import   Reads the saved sheet, checks every entry, and prints what would be
         recorded: the counts, every decision that departs from Claude's
         proposal, every withholding, clearance, redaction decision, and
         approved passage. Nothing is recorded yet. Read that summary to the
         attorney. After the attorney confirms it, run import again with
         --confirm and the code the summary printed; the code ties the
         confirmation to that exact saved sheet. The script then records the
         decisions under the attorney's name and date, keeps a dated copy of
         the sheet, notes the "last modified by" name stored in the file, and
         writes each clearance into the rulings file.
decide, clear
         For a small correction given in conversation: a batch naming the
         attorney, the date, and how the decision was given. Read each one
         back to the attorney before recording it.
status   Counts, and the documents still undecided.

A proposal batch:
  {"entries": [{"doc": "DOC-000012", "action": "Produce", "basis": "why",
    "designation": "CONFIDENTIAL"},
   {"doc": "DOC-000007", "action": "Withhold", "basis": "why", "privilege":
    "Attorney-client", "priv_description": "Client's notes prepared for
    counsel"}]}
A correction batch adds "attorney", "date", and "source" (how the attorney
gave it). A clearance batch has those plus "reason" and "docs".

No script can prove who typed in a spreadsheet. The saved copy of the sheet,
the name the file records, and the attorney's confirmation are evidence of
who decided; they are not a lock.
"""
import collections
import datetime
import hashlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prodlib
from prodlib import prlib

FIELDS = ('responsive', 'action', 'basis', 'privilege', 'priv_description', 'excused', 'designation')
HEAD_ROW, FIRST = 4, 5
NONE = '(None)'
COLS = [  # (key, heading, width, the attorney fills it in?)
    ('docid', 'Document No. (Click to Open)', 16, False), ('title', 'Title', 38, False), ('proposal', 'Proposed Action and Why', 52, False),
    ('accept', 'Accept (Y)', 9, True), ('action', 'Or Your Decision', 16, True), ('privilege', 'Privilege Type', 16, True),
    ('priv_description', 'Privilege Log Description', 40, True), ('designation', 'Designation', 20, True)]
KEYS = [c[0] for c in COLS]
STOP_HEADS = [('Document No. (Click to Open)', 16), ('Title', 38), ('Why the Gate Stopped It', 70), ('Your Reason (to Produce It Anyway, or to Leave It Out)', 50)]


def clean(pd, e, label):
    """Check one proposal or decision; return its fields."""
    out = {k: str(e.get(k) or '').strip() for k in FIELDS}
    out = {k: ('' if v == NONE else v) for k, v in out.items()}   # "(None)" on a list is how the attorney empties a cell
    if out['action'] not in prodlib.ACTIONS:
        prlib.die('%s: the decision must be one of %s. Nothing was saved.' % (label, ', '.join(prodlib.ACTIONS)))
    out['responsive'] = 'No' if out['action'] == 'Not Responsive' else 'Yes'
    if out['priv_description'] in pd.cfg['excused_categories']:  # an excused category chosen in the description cell
        out['excused'], out['priv_description'] = out['priv_description'], ''
    for key, allowed in (('designation', pd.cfg['designations']), ('privilege', pd.cfg['privilege_types']), ('excused', pd.cfg['excused_categories'])):
        if out[key] and out[key] not in allowed:
            prlib.die('%s: %s "%s" is not in the production settings (%s). Nothing was saved.' % (label, key, out[key], ', '.join(allowed) or 'none listed'))
    if out['action'] == 'Redact':      # a privilege redaction keeps its privilege type; a description belongs to a withheld document
        out['priv_description'] = out['excused'] = ''
    elif out['action'] != 'Withhold':  # a draft left in the cells of a document that is not withheld means nothing
        out['privilege'] = out['priv_description'] = out['excused'] = ''
    return out


def check_decision(pd, d, f):
    if f['action'] == 'Withhold' and not (f['privilege'] and (f['priv_description'] or f['excused'])):
        prlib.die('%s: a withheld document needs a privilege type and a privilege-log description (or an excused category). Nothing was saved.' % d)
    if f['action'] in prodlib.PRODUCED and pd.docs()[d][1].get('aside'):
        prlib.die('%s was set aside by the counsel screen and has not been reviewed. To produce it, the attorney first releases it in the review; otherwise withhold it. Nothing was saved.' % d)


def propose(pd, path):
    dec, rows, n = pd.decisions(), pd.review_rows(), 0
    todo = []
    for e in json.load(open(path, encoding='utf-8'))['entries']:
        d = pd.find(e['doc'])
        if d not in rows:
            prlib.die('%s has no entry in the review\'s log. Review it first (or log it as not read); a proposal is made only for a document that has been read and logged. Nothing was saved.' % d)
        todo.append((d, dict(clean(pd, e, d), by='Claude')))
    for d, f in todo:
        dec.setdefault(d, {})['proposal'] = f
        n += 1
    pd.save_decisions('propose')
    print('Proposals recorded: %d. They are proposals only; nothing is decided until the attorney decides.' % n)


def decide(pd, path):
    batch = json.load(open(path, encoding='utf-8'))
    who = prodlib.check_attorney(pd, batch)
    dec, todo = pd.decisions(), []
    for e in batch.get('entries', []):
        d = pd.find(e['doc'])
        f = clean(pd, e, d)
        check_decision(pd, d, f)
        todo.append((d, f))
    if len({d for d, _ in todo}) != len(todo):
        prlib.die('a document is listed twice in the batch. Nothing was saved.')
    for d, f in todo:
        dec.setdefault(d, {})['decision'] = dict(f, how='stated by the attorney', **who)
    pd.save_decisions('decide')
    print('Decisions recorded for %s (%s): %d. %s' % (who['attorney'], who['date'], len(todo), dict(collections.Counter(f['action'] for _, f in todo))))


def clear(pd, path):
    batch = json.load(open(path, encoding='utf-8'))
    who = prodlib.check_attorney(pd, batch)
    reason = str(batch.get('reason', '')).strip()
    if len(reason) < 8:
        prlib.die('a clearance needs the attorney\'s reason. Nothing was saved.')
    dec, stops = pd.decisions(), gate_stops(pd)
    docs = [pd.find(r) for r in batch.get('docs', [])]
    for d in docs:
        if not any(n in prodlib.CLEARABLE for n, _ in stops.get(d, [])):
            prlib.die('%s: the last gate run shows nothing for it that a clearance can resolve. Run the gate first. Nothing was saved.' % d)
    for d in docs:
        old = (dec.get(d) or {}).get('cleared') or {}
        issues = (old.get('issues') or []) + [[n, why] for n, why in stops[d] if n in prodlib.CLEARABLE and [n, why] not in (old.get('issues') or [])]
        dec.setdefault(d, {})['cleared'] = dict(who, reason=reason, issues=issues)
    pd.save_decisions('clear')
    pd.add_cleared_lines([(d, reason, who['attorney'], who['date']) for d in docs])
    print('Clearances recorded for %s (%s) and written into the rulings file: %d.' % (who['attorney'], who['date'], len(docs)))


def status(pd):
    dec, docs = pd.decisions(), pd.docs()
    acts = collections.Counter(pd.action(d) or 'UNDECIDED' for d in docs)
    print('Documents: %d | %s' % (len(docs), ' | '.join('%s: %d' % kv for kv in sorted(acts.items()))))
    print('Proposals awaiting a decision: %d | clearances recorded: %d | approved passages: %d'
          % (sum(1 for d in docs if (dec.get(d) or {}).get('proposal') and not pd.decision(d)), sum(1 for d in docs if (dec.get(d) or {}).get('cleared')), len(pd.passages())))
    rows = pd.review_rows()
    marked = [d for d in sorted(docs) if pd.marks(d, rows)]
    print('Restricted by the review (flag, caution, or set aside): %d | of those, to be produced: %d | not yet in the review\'s log: %d'
          % (len(marked), sum(1 for d in marked if pd.action(d) in prodlib.PRODUCED), sum(1 for d in docs if d not in rows)))
    red = pd.redactions()
    if red:
        print('Redactions: %s' % dict(collections.Counter(r['status'] for rs in red.values() for r in rs)))
    left = [d for d in sorted(docs) if not pd.decision(d)]
    if left:
        print('Undecided: ' + ', '.join(left[:30]) + (' ...' if len(left) > 30 else ''))


def link(pd, d, folder):
    path = pd.file_of(d)
    return os.path.relpath(path, folder).replace(os.sep, '/') if path and os.path.exists(path) else ''


def gate_stops(pd):
    """Document -> [(check number, reason)] from the last gate run."""
    stops = collections.defaultdict(list)
    path = pd.work('gate-report.json')
    if os.path.exists(path):
        for c in json.load(open(path, encoding='utf-8'))['checks']:
            for d, why in c['items']:
                stops[d].append((c['n'], why))
    return stops


def sheet(pd):
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    dec, docs, rows = pd.decisions(), pd.docs(), pd.review_rows()
    stops, folder = gate_stops(pd), pd.work_dir
    wb = openpyxl.Workbook()
    wrap, bold = Alignment(wrap_text=True, vertical='top'), Font(bold=True)
    blue, gray, warn = PatternFill('solid', fgColor='DDEBF7'), PatternFill('solid', fgColor='EDEDED'), PatternFill('solid', fgColor='F8CBAD')
    blue_link = Font(color='0563C1', underline='single')
    title_of = lambda d: prlib.ILLEGAL.sub('', (rows.get(d) or {}).get('title') or docs[d][1].get('title') or '')

    def header(ws, heads, fill_from):
        for j, (h, w) in enumerate(heads, 1):
            c = ws.cell(HEAD_ROW, j, h)
            c.font, c.alignment, c.fill = bold, wrap, (blue if j >= fill_from else gray)
            ws.column_dimensions[get_column_letter(j)].width = w

    def top(ws, text, span):
        ws['A1'] = text
        ws.merge_cells('A1:%s1' % span)
        ws['A1'].alignment = wrap
        ws.row_dimensions[1].height = 46

    def lists(ws, col, values, first=FIRST, end=None, strict=True):
        if values:
            dv = DataValidation(type='list', formula1='"%s"' % ','.join(values), allow_blank=True, showErrorMessage=strict)
            ws.add_data_validation(dv)
            dv.add('%s%d:%s%d' % (col, first, col, end or max(ws.max_row, first)))

    def doc_cell(ws, i, d):
        target = link(pd, d, folder)
        if target:
            ws.cell(i, 1).hyperlink, ws.cell(i, 1).font = target, blue_link

    ws = wb.active
    ws.title = 'Decisions'
    top(ws, 'Fill in the blue columns. Type Y to accept the proposal, or choose your own decision from the list. For a withheld document, confirm the privilege type and edit the '
            'drafted description. Save the file where it is, then tell Claude. Nothing counts until Claude reads the summary back to you and you confirm it.', 'H')
    ws['A2'] = 'Attorney Deciding:'
    ws['A2'].font = bold
    ws['B2'] = pd.cfg['attorneys'][0] if len(pd.cfg['attorneys']) == 1 else ''
    ws['B2'].fill = blue
    header(ws, [(h, w) for _, h, w, _ in COLS], 4)
    for d in sorted(docs):
        rec = dec.get(d) or {}
        p, k = rec.get('proposal') or {}, rec.get('decision') or {}
        marks = pd.marks(d, rows)
        text = ('%s. %s' % (p['action'].upper(), p.get('basis', ''))) if p else ('(No proposal yet: not in the review\'s log)' if d not in rows else '(No proposal yet)')
        if marks:
            text += '\nCAUTION: ' + '; '.join(marks) + '.'
        src = k or p
        v = {'docid': d, 'title': title_of(d), 'proposal': text, 'accept': '', 'action': k.get('action', ''), 'privilege': src.get('privilege', ''),
             'priv_description': src.get('priv_description') or src.get('excused', ''), 'designation': src.get('designation', '')}
        ws.append([v[key] for key in KEYS])
        i = ws.max_row
        for j, (_, _, _, fill_in) in enumerate(COLS, 1):
            ws.cell(i, j).alignment = wrap
            if fill_in:
                ws.cell(i, j).fill = blue
        doc_cell(ws, i, d)
        if marks:
            ws.cell(i, 3).fill = warn
    col = lambda key: get_column_letter(KEYS.index(key) + 1)
    lists(ws, col('accept'), ['Y'])
    lists(ws, col('action'), list(prodlib.ACTIONS))
    lists(ws, col('privilege'), list(pd.cfg['privilege_types']) + [NONE])
    lists(ws, col('priv_description'), pd.cfg['excused_categories'], strict=False)   # pick an excused category, or type a description
    lists(ws, col('designation'), (list(pd.cfg['designations']) + [NONE]) if pd.cfg['designations'] else [])
    lists(ws, 'B', pd.cfg['attorneys'], 2, 2)
    ws.freeze_panes = ws.cell(FIRST, 4)
    ws.auto_filter.ref = 'A%d:%s%d' % (HEAD_ROW, get_column_letter(len(COLS)), max(ws.max_row, FIRST))

    st = wb.create_sheet('Stopped by the Gate')
    top(st, 'These are the documents the last gate check stopped, and why. To let one be produced anyway, or to leave a family member out of the production, type your reason in the blue column. '
            'Otherwise go back to the Decisions tab and change its decision. A line marked "not clearable" needs a decision or a redaction step, not a reason.', 'D')
    header(st, STOP_HEADS, 4)
    for d in sorted(stops):
        why = '\n'.join('%s%s' % (w, '' if n in prodlib.CLEARABLE else ' (not clearable here)') for n, w in stops[d])
        st.append([d, title_of(d), why, ''])
        i = st.max_row
        for j in range(1, 5):
            st.cell(i, j).alignment = wrap
        st.cell(i, 4).fill = blue
        doc_cell(st, i, d)
    if not stops:
        st.append(['(The gate has not stopped anything, or has not been run since the last decisions.)'])
    st.freeze_panes = st.cell(FIRST, 2)

    rs = wb.create_sheet('Redactions')
    top(rs, 'Each row is one proposed redaction. The preview PDF (redaction-preview.pdf, in this folder) shows each one outlined in red with its number. Choose Approve or Reject in the blue column.', 'G')
    header(rs, [('No.', 9), ('Document (Click to Open)', 16), ('Page', 6), ('Reason', 20), ('Words to Be Covered', 50), ('Recorded', 24), ('Your Decision', 14)], 7)
    red = pd.redactions()
    for d in sorted(red):
        for r in red[d]:
            rec = r['status'].capitalize() + ((' by %s, %s' % (r['approved_by'], r.get('date', ''))) if r.get('approved_by') else '')
            rs.append([r['id'], d, r['page'], r['reason'], prlib.ILLEGAL.sub('', r.get('words', '') or '(a marked area)'), rec, ''])
            i = rs.max_row
            target = link(pd, d, folder)
            if target:
                rs.cell(i, 2).hyperlink, rs.cell(i, 2).font = target, blue_link
            rs.cell(i, 7).fill = blue
            for j in range(1, 8):
                rs.cell(i, j).alignment = wrap
    lists(rs, 'G', ['Approve', 'Reject'])

    ps = wb.create_sheet('Approved Passages')
    top(ps, 'A standard passage that is not privileged, such as a confidentiality footer that uses the words "attorney-client." Paste its exact words (at least %d characters) and give your reason. '
            'The gate then ignores exactly those words wherever they appear, and nothing else.' % pd.cfg['passage_min_chars'], 'C')
    header(ps, [('Exact Words of the Passage', 90), ('Your Reason', 40), ('Recorded', 24)], 4)
    for j in (1, 2):
        ps.cell(HEAD_ROW, j).fill = blue
    for p in pd.passages():
        ps.append([p['text'], p['reason'], '%s, %s' % (p['attorney'], p['date'])])
    for i in range(FIRST, max(ps.max_row, FIRST) + 12):
        for j in (1, 2):
            ps.cell(i, j).fill, ps.cell(i, j).alignment = blue, wrap

    rc = wb.create_sheet('Recorded')
    top(rc, 'What has been recorded so far. This tab is for reading only; changes are made on the other tabs.', 'I')
    header(rc, [('Document No.', 14), ('Decision', 16), ('Privilege Type', 16), ('Privilege Log Description', 40), ('Designation', 20), ('Decided By', 16),
                ('Date', 12), ('How Given', 40), ('Cleared (By, Date, Reason)', 50)], 99)
    for d in sorted(docs):
        k, c = pd.decision(d), (dec.get(d) or {}).get('cleared') or {}
        if k or c:
            rc.append([d, k.get('action', ''), k.get('privilege', ''), k.get('priv_description') or k.get('excused', ''), k.get('designation', ''), k.get('attorney', ''),
                       k.get('date', ''), ('%s; %s' % (k.get('how', ''), k.get('source', ''))) if k else '', ('%s, %s: %s' % (c['attorney'], c['date'], c['reason'])) if c else ''])
            for j in range(1, 10):
                rc.cell(rc.max_row, j).alignment = wrap

    out = pd.work('decisions.xlsx')
    wb.save(out)
    with open(pd.work('documents.md'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('# Documents: %s\n\n*A list of links for paging through the files. Decisions are recorded in decisions.xlsx, not here.*\n\n' % pd.cfg.get('name', ''))
        for d in sorted(docs):
            target = link(pd, d, folder)
            fh.write('- %s %s%s\n' % (('[%s](<%s>)' % (d, target)) if target else d + ' (no file to open)', title_of(d), (' **' + '; '.join(pd.marks(d, rows)) + '**') if pd.marks(d, rows) else ''))
    print('Saved decisions.xlsx and documents.md (%d documents, %d stopped by the gate, %d proposed redactions) in %s'
          % (len(docs), len(stops), sum(len(v) for v in red.values()), pd.work_dir))


class SheetProblem(Exception):
    pass


def read_sheet(pd):
    """Read the saved sheet. Every problem on it is collected and reported together, so the attorney can fix them in one pass."""
    def raise_problem(msg):
        raise SheetProblem(msg.replace(' Nothing was saved.', '').replace(' Nothing was recorded.', ''))
    real_die, prlib.die = prlib.die, raise_problem
    try:
        plan, problems = read_sheet_rows(pd)
    except SheetProblem as e:   # a problem with the sheet as a whole
        plan, problems = None, [str(e)]
    finally:
        prlib.die = real_die
    if problems:
        print('THE SHEET HAS %d PROBLEM(S). Nothing was recorded. Fix them in the sheet, save it, and tell Claude:' % len(problems))
        for p in problems:
            print('   - ' + p)
        sys.exit(1)
    return plan


def read_sheet_rows(pd):
    import openpyxl
    problems = []
    path = pd.work('decisions.xlsx')
    if not os.path.exists(path):
        prlib.die('no decision sheet yet; run "sheet" first')
    raw = open(path, 'rb').read()
    wb = openpyxl.load_workbook(path)
    ws = wb['Decisions']
    if [c.value for c in ws[HEAD_ROW]][:len(COLS)] != [c[1] for c in COLS]:
        prlib.die('the sheet\'s column headings have been changed; rebuild it with "sheet" and fill it in again')
    cell = lambda v: '' if v is None else str(v).strip()
    saved = datetime.datetime.fromtimestamp(os.path.getmtime(path)).astimezone()   # this computer's clock; the zone is stated so the record is not misread
    who = {'attorney': cell(ws['B2'].value), 'date': saved.strftime('%Y-%m-%d'),
           'source': 'decision sheet saved %s; the file records "%s" as last modified by' % (saved.strftime('%Y-%m-%d %H:%M %Z'), wb.properties.lastModifiedBy or 'no name')}
    prodlib.check_attorney(pd, who)
    dec, docs = pd.decisions(), pd.docs()
    plan = {'who': who, 'decisions': [], 'clear': [], 'left_out': [], 'redactions': [], 'passages': [], 'sha': hashlib.sha256(raw).hexdigest()}
    stops = gate_stops(pd)
    for row in ws.iter_rows(min_row=FIRST, values_only=True):
      try:
        v = dict(zip(KEYS, [cell(x) for x in row[:len(COLS)]]))
        d = v['docid']
        if not d:
            continue
        if d not in docs:
            prlib.die('%s is on the sheet but is not a document in the review. Nothing was recorded.' % d)
        rec = dec.get(d) or {}
        prop, old = rec.get('proposal') or {}, rec.get('decision') or {}
        extra = {k: v[k] for k in ('privilege', 'priv_description', 'designation')}
        if v['accept'].upper() == 'Y':
            if not prop:
                prlib.die('%s: Y accepts a proposal, but there is none for it. Choose a decision from the list. Nothing was recorded.' % d)
            if v['action'] and v['action'] != prop['action'] and v['action'] != old.get('action'):
                prlib.die('%s: the row both accepts the proposal (Y) and chooses a different decision. Choose one. Nothing was recorded.' % d)
            new, how = clean(pd, dict(extra, action=prop['action'], basis=prop.get('basis', '')), d), 'accepted as proposed'
        elif v['action']:
            new, how = clean(pd, dict(extra, action=v['action'], basis=old.get('basis') or prop.get('basis', '')), d), 'chosen by the attorney'
        else:
            if old:
                prlib.die('%s: a decision was recorded earlier and the row now has none. A decision can be changed but not erased. Nothing was recorded.' % d)
            new = None
        if new is not None and any(new.get(k, '') != old.get(k, '') for k in FIELDS):
            check_decision(pd, d, new)
            plan['decisions'].append((d, new, how, prop, old))
      except SheetProblem as e:
        problems.append(str(e))
    if 'Stopped by the Gate' in wb.sheetnames:
        for row in wb['Stopped by the Gate'].iter_rows(min_row=FIRST, values_only=True):
            d, reason = cell(row[0]), cell(row[3] if len(row) > 3 else '')
            family_only = bool(stops.get(d)) and all(n == 5 for n, _ in stops[d])   # stopped only because a family member is left out
            if d in docs and reason and stops.get(d):
                if len(reason) < 8:
                    problems.append('%s: the reason is too short to be a reason.' % d)
                elif not any(n in prodlib.CLEARABLE for n, _ in stops[d]):
                    problems.append('%s: what stopped it cannot be resolved with a reason; it needs a decision or a redaction step.' % d)
                else:
                    plan['left_out' if family_only else 'clear'].append((d, reason))
    red = pd.redactions()
    by_id = {r['id']: (d, r) for d, rs in red.items() for r in rs}
    for row in wb['Redactions'].iter_rows(min_row=FIRST, values_only=True):
        rid, choice = cell(row[0]), cell(row[6])
        if not rid or not choice:
            continue
        if rid not in by_id or choice not in ('Approve', 'Reject'):
            prlib.die('Redactions tab: "%s" / "%s" is not a known redaction or a valid choice. Nothing was recorded.' % (rid, choice))
        status_ = 'approved' if choice == 'Approve' else 'rejected'
        if by_id[rid][1]['status'] != status_:
            if by_id[rid][1].get('applied'):
                prlib.die('%s has already been applied to a built file; changing it needs the redacted file rebuilt. Tell Claude. Nothing was recorded.' % rid)
            plan['redactions'].append((rid, by_id[rid][0], status_))
    known = {prlib.norm(p['text']).lower() for p in pd.passages()}
    for row in wb['Approved Passages'].iter_rows(min_row=FIRST, values_only=True):
        text, reason = cell(row[0]), cell(row[1])
        if not text or prlib.norm(text).lower() in known:
            continue
        if len(prlib.norm(text)) < int(pd.cfg['passage_min_chars']) or len(reason) < 8:
            prlib.die('Approved Passages tab: a passage must be at least %d characters and needs your reason. A bare term cannot be approved. Nothing was recorded.' % pd.cfg['passage_min_chars'])
        plan['passages'].append((text, reason))
    return plan, problems


def import_sheet(pd, args):
    plan = read_sheet(pd)
    who, code = plan['who'], plan['sha'][:8]
    n = len(plan['decisions']) + len(plan['clear']) + len(plan['left_out']) + len(plan['redactions']) + len(plan['passages'])
    print('DECISION SHEET of %s (%s)' % (who['attorney'], who['source']))
    if '"no name"' in who['source'] or '"openpyxl"' in who['source']:
        print('NOTE: the file does not show that a person saved it from a spreadsheet program. Ask the attorney whether these are the attorney\'s own entries.')
    print('New or changed decisions: %d %s' % (len(plan['decisions']), dict(collections.Counter(f['action'] for _, f, _, _, _ in plan['decisions']))))
    for d, f, how, prop, old in plan['decisions']:
        notes = []
        if prop and f['action'] != prop.get('action'):
            notes.append('DEPARTS from the proposal (%s)' % prop.get('action'))
        if not prop:
            notes.append('no proposal was made for it')
        if old:
            notes.append('CHANGES the recorded decision (%s)' % old.get('action'))
        if f['action'] == 'Withhold':
            notes.append('withheld as %s: %s' % (f['privilege'], f['priv_description'] or 'excused, ' + f['excused']))
        if f['designation']:
            notes.append('designated ' + f['designation'])
        if notes:
            print('   %s -> %s | %s' % (d, f['action'], '; '.join(notes)))
    print('Clearances: %d' % len(plan['clear']))
    for d, reason in plan['clear']:
        print('   %s cleared: %s' % (d, reason))
    print('Left out of a produced family, with a reason: %d' % len(plan['left_out']))
    for d, reason in plan['left_out']:
        print('   %s left out: %s' % (d, reason))
    print('Redaction decisions: %d %s' % (len(plan['redactions']), dict(collections.Counter(s for _, _, s in plan['redactions']))))
    for rid, d, s in plan['redactions']:
        print('   %s (%s): %s' % (rid, d, s))
    print('Approved passages: %d' % len(plan['passages']))
    for text, reason in plan['passages']:
        print('   "%s..." (%d characters): %s' % (prlib.norm(text)[:60], len(prlib.norm(text)), reason))
    if not n:
        print('Nothing on the sheet differs from what is recorded.')
        return
    if '--confirm' not in args:
        print('NOTHING IS RECORDED YET. Read this summary to the attorney. When the attorney confirms it, run: import --confirm %s' % code)
        return
    if args[args.index('--confirm') + 1] != code:
        prlib.die('the sheet has changed since that summary was printed (its code is now %s). Print the summary again and have the attorney confirm it.' % code)
    dec = pd.decisions()
    for d, f, how, _, _ in plan['decisions']:
        dec.setdefault(d, {})['decision'] = dict(f, how=how, **who)
    stops = gate_stops(pd)
    for d, reason in plan['clear']:   # a clearance resolves the issues the gate had shown; earlier ones stay resolved
        old = (dec.get(d) or {}).get('cleared') or {}
        issues = (old.get('issues') or []) + [[n, why] for n, why in stops.get(d, []) if n in prodlib.CLEARABLE and [n, why] not in (old.get('issues') or [])]
        dec.setdefault(d, {})['cleared'] = dict(who, reason=('%s; %s' % (old['reason'], reason)) if old.get('reason') and old['reason'] != reason else reason, issues=issues)
    for text, reason in plan['passages']:
        dec.setdefault('_passages', []).append(dict(who, text=text, reason=reason))
    for d, reason in plan['left_out']:
        dec.setdefault(d, {})['left_out'] = dict(who, reason=reason)
    pd.save_decisions('import-sheet')
    if plan['left_out']:
        pd.add_cleared_lines([(d, reason, who['attorney'], who['date']) for d, reason in plan['left_out']], prodlib.LEFT_OUT_HEADING)
    if plan['clear']:
        pd.add_cleared_lines([(d, reason, who['attorney'], who['date']) for d, reason in plan['clear']])
    if plan['redactions']:
        red = pd.redactions()
        for rid, d, s in plan['redactions']:
            for r in red[d]:
                if r['id'] == rid:
                    r.update(status=s, approved_by=who['attorney'], date=who['date'])
        pd.save_redactions(red)
    os.makedirs(pd.work('sheets'), exist_ok=True)
    kept = pd.work('sheets', 'decisions_%s.xlsx' % datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S'))
    shutil.copy2(pd.work('decisions.xlsx'), kept)
    print('RECORDED for %s. A copy of the sheet is kept as %s. Rebuild the sheet ("sheet") so it shows what is now recorded.' % (who['attorney'], os.path.basename(kept)))


def main():
    pd, args = prodlib.open_production()
    cmd = args[0] if args else ''
    if cmd in ('propose', 'decide', 'clear') and len(args) > 1:
        {'propose': propose, 'decide': decide, 'clear': clear}[cmd](pd, args[1])
    elif cmd == 'status':
        status(pd)
    elif cmd == 'sheet':
        sheet(pd)
    elif cmd == 'import':
        import_sheet(pd, args[1:])
    else:
        prlib.die('give a command: propose <batch.json>, sheet, import [--confirm <code>], decide <batch.json>, clear <batch.json>, or status')


if __name__ == '__main__':
    main()
