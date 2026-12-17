#!/usr/bin/env python3
"""Keep the coding log: add a batch, check it, and rebuild the workbook.

Usage:
  python3 -I -B logbook.py <review.json> add <batch.json> [--replace]
  python3 -I -B logbook.py <review.json> check
  python3 -I -B logbook.py <review.json> build
  python3 -I -B logbook.py <review.json> status
  python3 -I -B logbook.py <review.json> add-screened

The data file (JSON, one row per document, keyed by document ID) is the
source of truth; the workbook is rebuilt from it and never edited by script.
Every write first saves the prior data file under <work_dir>/backups/.

add     Adds the entries in a batch file. For each entry the script fills in
        the Bates range, pages, and the platform's original title and date
        from the index, and checks the quoted passage against the text layer
        of the cited page. A passage that is not found is marked {verify};
        it is never dropped silently. A document already in the log is
        skipped unless --replace is given.
check   Re-verifies every passage the log says was found in the text layer, and lists: invalid codes; titles
        over the cap or starting with a date; undated rows; rows with no date
        basis; cross-references that call a copy the kept copy when it is no
        longer coded yes; bracketed cautions; and anything that looks like an
        email address or telephone number in a field bound for the platform.
build   Rebuilds the workbook.
status  Counts by code and batch, and how many documents remain.

A batch file:
  {"batch": "Batch 3", "entries": [{"doc": "<Bates, Doc Id, or file name>",
    "hot": "Hot", "title": "...", "basis": "...", "read": "Full",
    "issues": "a; b", "wit": "x; y", "notes": "...", "type": "Email",
    "author": "...", "rec": "...", "quote": "verbatim words", "qpage": 2,
    "mdate": "2021-03-04", "mdbasis": "Date on the document",
    "mtime": "14:05",
    "chron": "...", "exh": "...", "dup": "...", "follow": "..."}]}
"mtime" is optional: the time of day, in the settings' time zone, for a
document whose time matters to the order of a day's documents (upload.py
writes it to the platform). An entry with "dupof": "<the kept copy>" is coded no, with a basis that
begins "Duplicate" and names the kept copy.

Flags and tags. When the settings list "flags" (for example Hot and Possibly
privileged), an entry may carry "flags": "Hot". When they list "issue_tags"
or "witness_tags", an entry's issues and witnesses must come from those
lists, so that the same tag is always spelled the same way. A witness tag
marks a document to be used as an exhibit with that witness.

The stop flag. When the settings name a "stop_flag" (for example Possibly
privileged), an entry that carries it may not quote the document, and add
prints a notice: stop reading those documents and tell the attorney. The
script records the flag; the attorney decides what to do.

Email in folder mode. For a message, add fills in the author, recipients,
and date from the message itself (the sent time, shown in the settings' time
zone) unless the entry gives them. Each row shows its parent (the message a
document was attached to) and its family's range of numbers. add-screened
writes a row for every message and attachment the counsel screen set aside:
coded "not read", carrying the stop flag, with the parties and the sent time
but no subject and no description, because nobody has read them.

In folder mode the workbook leaves out the platform columns, names each
document by its control number and source file, and build also writes the
log as a CSV file beside the workbook.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib

COLUMNS = [  # (heading, data key, width, a coding column?)
    ('Doc Id', 'docid', 38, True), ('Title', 'title', 46, True), ('Master Date', 'mdate', 12, True),
    ('Master Date basis', 'mdbasis', 24, False), ('{code}', 'hot', 15, True), ('Issues', 'issues', 24, True),
    ('Witnesses', 'wit', 24, True), ('Notes', 'notes', 60, True), ('{code} – basis or question', 'basis', 52, False),
    ('Bates range', 'bates', 24, False), ('Pages', 'pp', 7, False), ('Document type', 'typ', 16, False),
    ('Author', 'author', 26, False), ('Recipients', 'rec', 40, False), ('Key passage (verbatim)', 'quote', 44, False),
    ('Passage location', 'qloc', 12, False), ('Passage check', 'check', 22, False), ('How read', 'read', 12, False),
    ('In chronology?', 'chron', 44, False), ('Deposition exhibit (this or a substantially similar document)', 'exh', 44, False),
    ('Duplicates and related copies', 'dup', 36, False), ('Follow-up needed', 'follow', 40, False),
    ('Title before shortening', 'title_full', 46, False), ('Platform title (original)', 'ltitle', 18, False),
    ('Platform date (original)', 'mdate0', 13, False), ('Extension', 'ext', 9, False), ('In export log?', 'inlog', 12, False),
    ('Batch', 'batch', 9, False), ('Checked (attorney)', None, 12, False)]
FOUND = 'Quote found at cited page (text layer)'
FOUND_OCR = 'Quote found at cited page (OCR text; confirm against the image)'
CAUTION_ASIDE = 'Set aside by the counsel screen. Not reviewed; not cleared for production.'
CAUTION_RELEASED = ("Attached to a message the counsel screen set aside; released for review by the attorney's setting. "
                    'Not cleared for production: the attorney must confirm it is not privileged.')
FOLDER_DROP = ('ltitle', 'mdate0', 'inlog')  # platform columns that mean nothing without a platform


def columns(rv):
    """The workbook's columns for this review's settings."""
    out = []
    for h, k, w, plat in COLUMNS:
        if rv.folder_mode and k in FOLDER_DROP:
            continue
        if k == 'docid' and rv.folder_mode:
            h = 'Document No.'
        if k == 'wit':
            h = rv.cfg['witness_label']
        if rv.folder_mode and k in ('mdate', 'mdbasis'):
            h = {'mdate': 'Document date', 'mdbasis': 'Date basis'}[k]
        out.append((h, k, w, plat))
        if k == 'hot' and rv.cfg['flags']:
            out.append(('Flags', 'flags', 20, True))
        if k == 'hot' and rv.folder_mode:
            out.append(('Privilege caution', 'caution', 34, True))
        if k == 'bates' and rv.folder_mode:
            out += [('Source file', 'src', 40, False), ('Parent (email it was attached to)', 'parent', 14, False), ('Family', 'family', 24, False),
                    ('Sent (%s)' % rv.cfg['time_zone'], 'sent', 20, False), ('Mailbox folder', 'folder', 22, False)]
    return out


def family(rv, f):
    """The numbers of a document's family: its parent message and everything attached to it."""
    top = f.get('parent') or f.get('docid')
    kids = sorted(x['docid'] for x in rv.index().values() if x.get('parent') == top)
    if not kids:
        return ''
    num = lambda d: int(re.search(r'(\d+)$', d).group(1))
    run = num(kids[-1]) - num(top) == len(kids)  # the numbers run in sequence with no gap
    return '%s–%s' % (top, kids[-1]) if run else '%s; %s' % (top, ', '.join(kids))


def message_fields(rv, f):
    """Author, recipients, date, and time taken from a message's own header fields."""
    m = f.get('msg')
    if not m:
        return {}
    local = prlib.local_time(rv, m.get('sent_utc', ''))
    rec = '; '.join(x for x in (m.get('to', ''), ('CC: ' + m['cc']) if m.get('cc') else '', ('BCC: ' + m['bcc']) if m.get('bcc') else '') if x)
    return {'author': m.get('from', ''), 'rec': rec, 'mdate': local[:10], 'sent': local,
            'mdbasis': ('Sent time in the message, shown in %s' % rv.cfg['time_zone']) if local else ''}


def tags(value):
    return [t.strip() for t in (value or '').split(';') if t.strip()]
MISSING = 'NOT FOUND – {verify}'
PERSONAL = re.compile(r'[\w.+-]+@[\w.-]+\.\w+|\b\d{3}[-. ]\d{3}[-. ]\d{4}\b')


def quote_check(rv, fn, quote, page):
    """Where a quotation was found on the cited page: 'layer' (the text layer), 'ocr' (OCR text only), or '' (not found)."""
    layer, both = rv.layer_pages(fn), rv.pages(fn)
    if not 1 <= page <= len(both):
        return ''
    q = prlib.norm(quote)
    return 'layer' if q in prlib.norm(layer[page - 1]) else ('ocr' if q in prlib.norm(both[page - 1]) else '')


def bates_range(rv, f):
    a, b = rv.bates_fmt(f.get('bates')), rv.bates_fmt(f.get('bates_last'))
    if not a and not b:
        return '' if rv.folder_mode else '(no Bates number in the text layer)'
    return a if a == b or not b else '%s–%s' % (a or '?', b)


def add(rv, path, replace):
    ix, rows = rv.index(), rv.rows()
    new = json.load(open(path, encoding='utf-8'))
    batch, by_id = new['batch'], {r['docid'].lower(): r for r in rows}
    valid = {rv.YES, rv.NO, rv.YES + ' – question', rv.YES + ' – not read'}
    ents = [(rv.find(e.get('doc') or e.get('fn')), e) for e in new['entries']]
    in_batch = {fn: e for fn, e in ents}
    added = skipped = 0
    stopped = []
    allowed = {'flags': rv.cfg['flags'], 'issues': rv.cfg['issue_tags'], 'wit': rv.cfg['witness_tags']}
    for fn, e0 in ents:
        f, e = ix[fn], dict(e0)
        if not f.get('docid'):
            prlib.die('%s has no document ID in the index' % rv.label(fn))
        if f['docid'].lower() in by_id and not replace:
            print('SKIP, already in the log: ' + rv.label(fn))
            skipped += 1
            continue
        if e.get('dupof'):
            kfn = rv.find(e['dupof'])
            k = in_batch.get(kfn) or by_id.get(ix[kfn]['docid'].lower())
            if not k:
                prlib.die('%s is called a duplicate of %s, which is not in the log or this batch' % (rv.label(fn), rv.label(kfn)))
            kept = rv.label(kfn)
            e.setdefault('title', k['title'])
            for key in ('issues', 'wit'):
                e.setdefault(key, k.get(key, ''))
            e.setdefault('type', k.get('type') or k.get('typ', ''))
            e['hot'] = rv.NO
            e.setdefault('basis', 'Duplicate of %s%s.' % (kept, ' (the %s copy)' % rv.YES if k['hot'] == rv.YES else ''))
            e.setdefault('notes', 'Same content as %s; see that row.' % kept)
            e.setdefault('dup', 'Duplicate of %s.' % kept)
            e.setdefault('read', 'Duplicate (compared)')
        for key in ('title', 'hot', 'basis', 'read'):
            if not e.get(key):
                prlib.die('%s: the entry lacks "%s"' % (rv.label(fn), key))
        if e['hot'] not in valid:
            prlib.die('%s: code "%s" is not one of %s' % (rv.label(fn), e['hot'], sorted(valid)))
        for key, ok in allowed.items():
            bad = [t for t in tags(e.get(key)) if t not in ok] if (ok or key == 'flags') else []
            if bad:
                prlib.die('%s: %s is not in the settings\' list of %s (%s); nothing was saved' % (rv.label(fn), bad, key, ', '.join(ok) or 'none listed'))
        if rv.cfg['stop_flag'] and rv.cfg['stop_flag'] in tags(e.get('flags')):
            if e.get('quote'):
                prlib.die('%s is flagged "%s" and the entry quotes it; remove the quotation. Nothing was saved' % (rv.label(fn), rv.cfg['stop_flag']))
            stopped.append(rv.label(fn))
        if e.get('quote') and e.get('qpage') and f.get('key'):
            check = {'layer': FOUND, 'ocr': FOUND_OCR, '': MISSING}[quote_check(rv, fn, e['quote'], int(e['qpage']))]
        elif e.get('dupof'):
            check = 'Duplicate; compared by script and by reading'
        else:
            check = e.get('check') or ('Checked in the native file' if e.get('qloc') else 'No passage recorded')
        m0 = (f.get('date') or '')[:10]
        mf = message_fields(rv, f) if rv.folder_mode else {}
        for key in ('author', 'rec', 'mdate', 'mdbasis'):
            if mf.get(key) and not e.get(key):
                e[key] = mf[key]
        row = {'docid': f['docid'], 'link': rv.cfg['doc_link'].replace('{id}', f['docid']) if rv.cfg['doc_link'] else '',
               'title': prlib.ILLEGAL.sub('', e['title']), 'mdate': e.get('mdate') or '', 'mtime': e.get('mtime', ''), 'mdate0': m0, 'mdbasis': e.get('mdbasis', ''),
               'hot': e['hot'], 'flags': '; '.join(tags(e.get('flags'))), 'issues': e.get('issues', ''), 'wit': e.get('wit', ''), 'notes': prlib.ILLEGAL.sub('', e.get('notes', '')),
               'basis': prlib.ILLEGAL.sub('', e['basis']), 'bates': bates_range(rv, f), 'pp': f.get('pages', ''), 'typ': e.get('type', ''),
               'author': e.get('author', ''), 'rec': e.get('rec', ''), 'read': e['read'], 'quote': prlib.ILLEGAL.sub('', e.get('quote', '')),
               'qloc': ('p. %d' % int(e['qpage'])) if e.get('qpage') else e.get('qloc', ''), 'check': check, 'chron': e.get('chron', ''),
               'exh': e.get('exh', ''), 'dup': e.get('dup', ''), 'follow': e.get('follow', ''), 'ltitle': f.get('title', ''),
               'ext': f.get('ext', ''), 'inlog': 'Yes' if f.get('in_export') else 'No (family member)', 'batch': batch}
        if rv.folder_mode:
            row['src'], row['inlog'] = fn, ''
            row['parent'], row['family'], row['sent'], row['folder'] = f.get('parent', ''), family(rv, f), mf.get('sent', ''), f.get('folder', '')
            row['caution'] = CAUTION_RELEASED if f.get('released') else ''
            if f.get('same_message_as') and not row['dup']:
                row['dup'] = 'The same message as %s (same Message-ID).' % f['same_message_as']
            if f.get('dup_of') and not row['dup']:
                row['dup'] = 'Exact duplicate (the same file) of %s.' % f['dup_of']
        if not rv.cfg['flags']:
            del row['flags']
        if f.get('bates_platform'):
            row['notes'] = (row['notes'] + ' ' if row['notes'] else '') + 'The platform footer shows %s; the stamp governs.' % rv.bates_fmt(f['bates_platform'])
        if f['docid'].lower() in by_id:
            rows[rows.index(by_id[f['docid'].lower()])] = row
        else:
            rows.append(row)
        by_id[f['docid'].lower()] = row
        added += 1
    rv.save_rows(rows, 'add-' + batch)
    bad = [prlib.row_label(r) for r in rows if r.get('batch') == batch and r.get('check') == MISSING]
    print('Added %d, skipped %d. Log rows: %d. Quoted passages not found at the cited page: %d %s' % (added, skipped, len(rows), len(bad), bad))
    if any(len(r['title']) > rv.cfg['title_cap'] for r in rows if r.get('batch') == batch):
        print('Some titles in this batch are over %d characters; run titles.py check.' % rv.cfg['title_cap'])
    if stopped:
        print('STOP: %d document(s) flagged "%s": %s' % (len(stopped), rv.cfg['stop_flag'], ', '.join(stopped)))
        print('Do not read further into them, quote them, or summarize them. Tell the attorney now and wait for instructions.')


def add_screened(rv):
    """A row for every document the counsel screen set aside, so that each is accounted for and none is described."""
    flag = rv.cfg['stop_flag']
    if not flag:
        prlib.die('the settings name no stop_flag; add one (for example "Possibly privileged") and list it under flags')
    ix, rows = rv.index(), rv.rows()
    aside = {f['docid'].lower() for f in ix.values() if f.get('aside')}
    stale = [r for r in rows if r.get('batch') == 'Counsel screen' and r['docid'].lower() not in aside]  # released since, or no longer in the set
    rows = [r for r in rows if r not in stale]
    have = {r['docid'].lower() for r in rows}
    added = 0
    old = [r for r in rows if r.get('batch') == 'Counsel screen' and r.get('caution') != CAUTION_ASIDE]
    for r in old:  # rows written before the caution column existed
        r['caution'] = CAUTION_ASIDE
    for fn, f in sorted(ix.items(), key=lambda kv: kv[1].get('docid') or ''):
        if not f.get('aside') or f['docid'].lower() in have:
            continue
        mf = message_fields(rv, f)
        rows.append({'docid': f['docid'], 'link': '', 'title': 'Set aside unread (counsel screen): %s' % ('message' if f.get('msg') else 'attachment'),
                     'mdate': mf.get('mdate', ''), 'mdate0': '', 'mdbasis': mf.get('mdbasis', '') or 'Not read', 'hot': rv.YES + ' – not read', 'flags': flag,
                     'issues': '', 'wit': '', 'notes': '', 'basis': 'To or from an address on the counsel list in the settings. Not opened; the attorney decides.',
                     'bates': '', 'pp': '', 'typ': 'Email' if f.get('msg') else 'Attachment', 'author': mf.get('author', ''), 'rec': mf.get('rec', ''),
                     'read': 'Not read', 'quote': '', 'qloc': '', 'check': 'No passage recorded', 'chron': '', 'exh': '', 'dup': '', 'follow': '',
                     'ltitle': '', 'ext': os.path.splitext(fn)[1].lower(), 'inlog': '', 'batch': 'Counsel screen', 'src': fn,
                     'parent': f.get('parent', ''), 'family': family(rv, f), 'sent': mf.get('sent', ''), 'folder': f.get('folder', ''), 'caution': CAUTION_ASIDE})
        added += 1
    if added or stale or old:
        rv.save_rows(rows, 'add-screened')
    if stale:
        print('Removed %d set-aside row(s) for documents no longer set aside (released by the settings, or gone); they held no review. Review those documents in a batch.' % len(stale))
    print('Rows added for documents set aside by the counsel screen: %d (already in the log: %d)' % (added, sum(1 for f in ix.values() if f.get('aside')) - added))
    if added:
        print('STOP: they carry the flag "%s". Tell the attorney how many there are and wait for instructions.' % flag)


def check(rv):
    ix, rows = rv.index(), rv.rows()
    by_doc = {(f.get('docid') or '').lower(): fn for fn, f in ix.items()}
    cap, issues = rv.cfg['title_cap'], collections.OrderedDict()

    def note(kind, r, extra=''):
        issues.setdefault(kind, []).append((prlib.row_label(r) + (' ' + extra if extra else '')).strip())

    labels = collections.defaultdict(list)
    for r in rows:
        labels[r['bates'].split('–')[0]].append(r['hot'])
    valid = {rv.YES, rv.NO, rv.YES + ' – question', rv.YES + ' – not read'}
    lab = r'(?:%s)[ _]?\d{3,9}' % '|'.join(re.escape(b['prefix']) for b in rv.cfg['bates']) if rv.cfg['bates'] else None
    ref = re.compile(r'(%s)(?:[–-][A-Za-z_ ]*\d+)? \((?:the )?%s(?: copy)?[,)]|(%s) is the %s copy' % (lab, re.escape(rv.YES), lab, re.escape(rv.YES))) if lab else None
    for r in rows:
        fn = by_doc.get(r['docid'].lower())
        if not fn:
            note('Not in the index (document ID unknown)', r)
        if r['hot'] not in valid:
            note('Invalid code', r, r['hot'])
        if r['hot'] != rv.YES and r['hot'] != rv.NO:
            note('Open: question or not read', r, r['hot'])
        if [t for t in tags(r.get('flags')) if t not in rv.cfg['flags']]:
            note('Flag not in the settings', r, r.get('flags'))
        for key, name in (('issues', 'issue_tags'), ('wit', 'witness_tags')):
            if rv.cfg[name] and [t for t in tags(r.get(key)) if t not in rv.cfg[name]]:
                note('Tag not in the settings\' %s' % name, r)
        if rv.cfg['stop_flag'] and rv.cfg['stop_flag'] in tags(r.get('flags')):
            note('Flagged "%s": the attorney decides' % rv.cfg['stop_flag'], r)
            if r.get('quote'):
                note('Flagged "%s" but the row quotes the document' % rv.cfg['stop_flag'], r)
        if r.get('caution'):
            note('Privilege caution: not cleared for production', r)
        if fn and ix[fn].get('released') and not r.get('caution'):
            note('PROBLEM: released from a set-aside message but the row has no privilege caution', r)
        if (r.get('check') or '') == FOUND_OCR:
            note('Quotation checked against OCR text only; confirm against the image', r, r.get('qloc', ''))
        m = re.match(r'p\. (\d+)$', r.get('qloc') or '')
        if fn and r.get('quote') and m and (r.get('check') or '').startswith('Quote found') and not quote_check(rv, fn, r['quote'], int(m.group(1))):
            note('Quoted passage not found at the cited page', r, r['qloc'])
        if len(r['title']) > cap:
            note('Title over %d characters' % cap, r, '(%d)' % len(r['title']))
        if re.match(r'\d{4}-\d\d|\d{1,2}/\d{1,2}/\d{2,4}', r['title']):
            note('Title starts with a date', r)
        if r.get('mdate') and not re.fullmatch(r'\d{4}-\d\d-\d\d', r['mdate']):
            note('Date not in YYYY-MM-DD form', r, r['mdate'])
        if not r.get('mdbasis'):
            note('No date basis', r)
        if not r.get('mdate'):
            note('Undated', r, '(%s)' % r['hot'])
        if '{verify}' in (r.get('mdbasis') or ''):
            note('Date marked {verify}', r)
        if (r.get('basis') or '').startswith('Duplicate') and r['hot'] == rv.YES:
            note('Basis says Duplicate but the row is coded ' + rv.YES, r)
        for m in (ref.finditer(r.get('basis') or '') if ref else []):
            t = rv.bates_fmt(rv.bates_parse(m.group(1) or m.group(2)))
            if t != r['bates'].split('–')[0] and t in labels and rv.YES not in labels[t]:
                note('Calls a copy the kept copy that is no longer coded ' + rv.YES, r, '-> ' + t)
        for k in ('title', 'notes', 'basis', 'follow'):
            if '{' in (r.get(k) or ''):
                note('Bracketed caution in ' + k, r)
            if PERSONAL.search(r.get(k) or ''):
                note('Possible email address or telephone number in ' + k, r)
    c = collections.Counter(r['hot'] for r in rows)
    print('Rows: %d | %s | in the index but not in the log: %d' % (len(rows), dict(c), len({(f.get('docid') or '').lower() for f in ix.values() if f.get('key')} - {r['docid'].lower() for r in rows})))
    if len({r['docid'].lower() for r in rows}) != len(rows):
        print('PROBLEM: duplicate document IDs in the log')
    for kind, items in issues.items():
        print('%s: %d  %s' % (kind, len(items), ', '.join(items[:8]) + (' ...' if len(items) > 8 else '')))
    if not issues:
        print('No problems found.')


def build(rv):
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    rows = rv.rows()
    out = rv.p(rv.cfg.get('workbook') or re.sub(r'(_data)?\.json$', '', rv.cfg['data_file']) + '.xlsx')
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Log'
    COLUMNS = columns(rv)
    heads = [h.replace('{code}', rv.cfg['code_label']) for h, _, _, _ in COLUMNS]
    ws.append(['Blue columns hold the coding. Gray columns are working columns.' if rv.folder_mode else
               'Blue columns hold coding bound for the review platform. Gray columns are working columns and stay here.'])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=8)
    ws.append(heads)
    blue, gray = PatternFill('solid', fgColor='DDEBF7'), PatternFill('solid', fgColor='EDEDED')
    ask, unread = PatternFill('solid', fgColor='FFF2CC'), PatternFill('solid', fgColor='F8CBAD')
    wrap = Alignment(wrap_text=True, vertical='top')
    for j, (_, _, width, plat) in enumerate(COLUMNS, 1):
        c = ws.cell(2, j)
        c.font, c.fill, c.alignment = Font(bold=True), (blue if plat else gray), wrap
        ws.column_dimensions[get_column_letter(j)].width = width
    code_col = [k for _, k, _, _ in COLUMNS].index('hot') + 1
    for r in rows:
        ws.append([prlib.ILLEGAL.sub('', str(r.get(k, ''))) if k and not isinstance(r.get(k), int) else (r.get(k, '') if k else '') for _, k, _, _ in COLUMNS])
        i = ws.max_row
        if r.get('link'):
            ws.cell(i, 1).hyperlink = r['link']
            ws.cell(i, 1).font = Font(color='0563C1', underline='single')
        for j in range(1, len(COLUMNS) + 1):
            ws.cell(i, j).alignment = wrap
        if 'question' in r['hot']:
            ws.cell(i, code_col).fill = ask
        if 'not read' in r['hot']:
            ws.cell(i, code_col).fill = unread
    ws.freeze_panes = 'C3'
    ws.auto_filter.ref = 'A2:%s%d' % (get_column_letter(len(COLUMNS)), ws.max_row)
    ab = wb.create_sheet('About')
    c = collections.Counter(r['hot'] for r in rows)
    lines = ['Coding log: %s. %d documents. %s.' % (rv.cfg.get('name', ''), len(rows), '; '.join('%s %d' % kv for kv in sorted(c.items()))),
             'The data file beside this workbook is the source of truth; this workbook is rebuilt from it. Edit by telling Claude, not by typing here, or the next rebuild will lose the change.',
             ('Each document is coded %s or %s. A duplicate is coded %s and its basis begins with the word Duplicate. Yellow marks a question for the attorney; orange marks a document that could not be read.' % (rv.YES, rv.NO, rv.NO)) if rv.folder_mode else
             'Every document starts as %s. "%s" is a proposed change. A duplicate is coded %s and its basis begins with the word Duplicate. Yellow marks a question for the attorney; orange marks a document that could not be read.' % (rv.YES, rv.NO, rv.NO),
             'Each key passage was checked by script against the text layer of the cited page. The text layer is machine-read and contains errors; a quotation is confirmed against the page image before it goes into the chronology.',
             ('Document numbers are control numbers assigned by this review, recorded in register.csv; they are not Bates numbers. Pages with no text layer were read by OCR; a passage marked "OCR text" has not been confirmed against the image.' if rv.folder_mode else
              'Nothing in this file has been sent to the review platform.')] + list(rv.cfg['about'])
    if rv.cfg['stop_flag']:
        lines.insert(3, 'A document flagged "%s" was set aside without further reading. The attorney decides what to do with it.' % rv.cfg['stop_flag'])
    for t in lines:
        ab.append([t])
    ab.column_dimensions['A'].width = 150
    for row in ab.iter_rows():
        row[0].alignment = wrap
    wb.save(out)
    print('Saved %s (%d rows, %d bytes)' % (os.path.basename(out), len(rows), os.path.getsize(out)))
    if rv.folder_mode:
        import csv
        path = os.path.splitext(out)[0] + '.csv'
        with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(heads[:-1])
            for r in rows:
                w.writerow([prlib.ILLEGAL.sub('', str(r.get(k, ''))) for _, k, _, _ in COLUMNS[:-1]])
        print('Saved %s' % os.path.basename(path))


def status(rv):
    ix, rows = rv.index(), rv.rows()
    done = {r['docid'].lower() for r in rows}
    left = [fn for fn in rv.docs() if (ix[fn].get('docid') or '').lower() not in done]
    print('In the log: %d of %d | %s' % (len(rows), len(rv.docs()), dict(collections.Counter(r['hot'] for r in rows))))
    print('Duplicates (basis begins "Duplicate"): %d' % sum(1 for r in rows if (r.get('basis') or '').startswith('Duplicate')))
    print('By batch: ' + '; '.join('%s %d' % kv for kv in collections.Counter(r.get('batch', '') for r in rows).items()))
    print('Remaining: %d documents, %d pages (%d slip sheets, %d with fewer than 30 words)'
          % (len(left), sum(ix[f]['pages'] for f in left), sum(1 for f in left if ix[f].get('slip')), sum(1 for f in left if ix[f]['words'] < 30)))
    if rv.folder_mode:
        other = [f for f in ix.values() if not f.get('key') and (f.get('docid') or '').lower() not in done]
        print('Files this script cannot read, not yet in the log: %d %s' % (len(other), dict(collections.Counter(os.path.splitext(f['fn'])[1].lower() for f in other)) if other else ''))


def main():
    rv, args = prlib.open_review()
    cmd = args[0] if args else ''
    if cmd == 'add' and len(args) > 1:
        add(rv, args[1], '--replace' in args)
    elif cmd == 'check':
        check(rv)
    elif cmd == 'build':
        build(rv)
    elif cmd == 'status':
        status(rv)
    elif cmd == 'add-screened':
        add_screened(rv)
    else:
        prlib.die('give a command: add <batch.json>, check, build, status, or add-screened')


if __name__ == '__main__':
    main()
