#!/usr/bin/env python3
"""Index every PDF in a briefcase and save its text layer.

Usage:  python3 -I -B inventory.py <review.json> [--seconds 140] [--report]

For each PDF: page count, text layer (one string per page, saved under
<work_dir>/text/), document ID (read from the ID stamp on the pages, or matched
to the export log by title when the pages carry no stamp), first and last
Bates numbers, word count, and whether the document is an email or a slip
sheet standing in for a native file. Then it adds the export log's title,
extension, and date, and counts the settings' keywords.

Two numbers can appear on a page: the producing party's stamp and the review
platform's own footer. The stamp is the number to cite. When the settings give
the footer's pattern (platform_bates_footer), the script reports every document
on which the two differ.

In folder mode ("mode": "folder" in the settings) there is no platform and
no export log. The script first brings the register of control numbers up to
date (register.py), then indexes every PDF and every image file; an image has
no text until ocr.py reads it. Files it cannot read (email files, office
files) are listed with their numbers so that none is overlooked. A file's
title is its file name until the reviewer writes one.

Email files are opened first (messages.py): each message becomes a document
with a plain PDF of its own, and each attachment a document numbered after
it. If a package needed to open them is missing, the script stops before
numbering anything; --without-email numbers the email files as unread
instead. --libs <folder> says where those packages were installed.

The run stops after --seconds and can be repeated until nothing remains.
Nothing in the briefcase or source folder is changed.
"""
import collections
import hashlib
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib


def page_texts(raw, tmp):
    """Text layer by page: pdftotext -layout when installed, pypdf otherwise."""
    with open(tmp, 'wb') as fh:
        fh.write(raw)
    try:
        r = subprocess.run(['pdftotext', '-layout', tmp, '-'], capture_output=True, text=True, timeout=90)
        if r.returncode:
            raise ValueError('the PDF could not be opened')
        t = r.stdout
        pages = t.split('\f')
        return pages[:-1] if t.endswith('\f') else pages
    except FileNotFoundError:
        from pypdf import PdfReader
        return [(p.extract_text() or '') for p in PdfReader(tmp).pages]


EMAIL_EXT = ('.msg', '.eml', '.pst', '.ost', '.mbox')


def other_file(rv, src, n, ext):
    """Index entry for a file that is not a PDF: an image (one blank page per frame until OCR), or a file left unread."""
    base = {'fn': n, 'stem': os.path.splitext(os.path.basename(n))[0]}
    if ext in prlib.IMAGE_EXT:
        try:
            import io
            from PIL import Image
            frames = getattr(Image.open(io.BytesIO(src.read(n))), 'n_frames', 1)
        except Exception as e:
            return dict(base, error=type(e).__name__)
        key = hashlib.md5(n.encode('utf-8')).hexdigest()[:12]
        prlib.json.dump([''] * frames, open(rv.work('text', key + '.json'), 'w', encoding='utf-8'))
        return dict(base, key=key, kind='image', pages=frames, chars=0, words=0, docid=None, ids_seen=0, slip=False, email_text=False)
    why = 'email file: convert it before review' if ext in EMAIL_EXT else 'not a PDF or an image: open it in its own program'
    return dict(base, unread=why)


def stamp(rv, page):
    """The Bates number stamped on a page: the last one printed, ignoring the platform's own footer."""
    foot = rv.cfg.get('platform_bates_footer')
    own = rv.bates_all(re.sub(foot, ' ', page)) if foot else rv.bates_all(page)
    alt = [b for m in re.finditer(foot, page) for b in rv.bates_all(m.group(0))] if foot else []
    body = re.sub(foot, ' ', page) if foot else page
    raw = rv.bates_rx.findall(body) if rv.bates_rx else []
    width = {s['prefix']: int(s.get('digits', 0)) for s in rv.cfg['bates']}
    short = bool(raw) and bool(width.get(raw[-1][0])) and len(raw[-1][1]) != width[raw[-1][0]]  # a digit lost to the text layer
    return (own[-1] if own else (alt[-1] if alt else None)), (alt[-1] if alt else None), short


def main():
    rv, args = prlib.open_review()
    budget = int(args[args.index('--seconds') + 1]) if '--seconds' in args else 140
    t0 = time.time()
    ix = rv.index()
    reg, info = {}, {}
    if rv.folder_mode:
        import register
        import messages
        got = messages.extract(rv, args)
        if got['blocked'] and '--without-email' not in args:
            prlib.die('%d email file(s) cannot be opened because a package is not installed (see messages.py). Nothing was numbered: an attachment '
                      'extracted after its message is numbered cannot sit next to it. Install the package, or give --without-email to number the '
                      'email files as unread and go on.' % len(got['blocked']))
        reg = register.update(rv)
        src = rv.items()
        pdfs, info = list(src.names), src.info
        for gone in [k for k in ix if k not in pdfs or ix[k].get('sha256') != reg[k]['sha256']
                     or bool(ix[k].get('aside')) != bool((info.get(k) or {}).get('screened'))
                     or bool(ix[k].get('aside_file')) != bool((info.get(k) or {}).get('aside_file')) or (k in info and not ix[k].get('key') and not ix[k].get('aside') and info[k].get('file'))]:
            del ix[gone]  # renamed, removed, or changed since the last run: indexed afresh; the register keeps the history
    else:
        src = rv.source()
        folder = rv.cfg['pdf_folder'].strip('/') + '/'
        pdfs = [n for n in src.names() if n.startswith(folder) and n.lower().endswith('.pdf')]
    todo = [n for n in pdfs if n not in ix] if '--report' not in args else []
    os.makedirs(rv.work('tmp'), exist_ok=True)
    for n in todo:
        if time.time() - t0 > budget:
            break
        ext = os.path.splitext(n)[1].lower()
        stale = rv.work('ocr', hashlib.md5(n.encode('utf-8')).hexdigest()[:12] + '.json')
        if os.path.exists(stale):  # OCR text saved for an earlier version of this file must not be read as this one's
            with open(stale, 'w', encoding='utf-8') as fh:
                fh.write('{}')
        rec = info.get(n) if rv.folder_mode else None
        conv = ''
        if rec and (rec['screened'] or not rec.get('file')):  # set aside by the counsel screen, or nothing could be extracted
            why = 'set aside unread: to or from an address on the counsel list' if rec['screened'] else (rec.get('note') or 'could not be extracted from the email file')
            ix[n] = {'fn': n, 'stem': os.path.splitext(os.path.basename(n))[0], 'unread': why, 'aside': bool(rec['screened'])}
            if rec['screened'] and rec.get('aside_file'):  # the attorney-only copy: written, linked for the attorney, never indexed
                if rec['kind'] == 'message':
                    ix[n]['aside_file'] = 'aside/%s.pdf' % reg[n]['id']
                    kids = [os.path.basename(k).split(' ', 1)[-1] for k in pdfs if (info.get(k) or {}).get('top') == n]
                    messages.make_pdf(rv, dict(rec, file=rec['aside_file']), reg[n]['id'], rv.work(ix[n]['aside_file']), kids,
                                      banner='ATTORNEY ONLY. Set aside by the counsel screen; not reviewed, not searched, not cleared for production.')
                else:
                    ix[n]['aside_file'] = rec['aside_file']
            continue
        if rec and rec['kind'] == 'message':
            conv = 'converted/%s.pdf' % reg[n]['id']
            kids = [os.path.basename(k).split(' ', 1)[-1] for k in pdfs if (info.get(k) or {}).get('top') == n]
            messages.make_pdf(rv, rec, reg[n]['id'], rv.work(conv), kids)
        elif ext != '.pdf':
            ix[n] = other_file(rv, src, n, ext)
            continue
        key = hashlib.md5(n.encode('utf-8')).hexdigest()[:12]
        try:
            pages = page_texts(open(rv.work(conv), 'rb').read() if conv else src.read(n), rv.work('tmp', 'one.pdf'))
        except Exception as e:  # unreadable PDF: record it and go on
            ix[n] = {'fn': n, 'stem': os.path.splitext(os.path.basename(n))[0], 'error': type(e).__name__}
            continue
        prlib.json.dump(pages, open(rv.work('text', key + '.json'), 'w', encoding='utf-8'))
        whole = ' '.join(pages)
        ids = collections.Counter(x.lower() for x in rv.id_rx.findall(whole))
        body = prlib.strip_stamps(rv, whole)
        words = len(re.findall(r'[A-Za-z]{3,}', body))
        slip = len(pages) == 1 and words < 60 and any(ph.lower() in prlib.norm(whole).lower() for ph in rv.cfg['slip_sheet_phrases'])
        ix[n] = {'fn': n, 'key': key, 'stem': os.path.splitext(os.path.basename(n))[0], 'pages': len(pages),
                 'chars': len(whole), 'words': words, 'docid': ids.most_common(1)[0][0] if ids else None, 'ids_seen': len(ids),
                 'slip': slip, 'email_text': prlib.is_email_text(pages[0] if pages else '')}
        if conv:
            ix[n].update(kind='message', conv=conv)
    left = [n for n in pdfs if n not in ix]

    # second pass (quick, repeated on every run): export-log fields and keyword counts
    col = rv.cfg['export_columns']
    exp = rv.export_rows()
    by_id = {str(r.get(col['id'], '')).lower(): r for r in exp}
    by_title = collections.defaultdict(list)
    for r in exp:
        by_title[prlib.norm(str(r.get(col['title'], ''))).lower()].append(r)
    kws = {k: re.compile(v, re.I) for k, v in rv.cfg['keywords'].items()}
    for n, f in ix.items():
        if rv.folder_mode and n in reg:  # the control number, read from the register on every run
            f['docid'], f['dup_of'], f['sha256'] = reg[n]['id'], reg[n].get('dup_of', ''), reg[n]['sha256']
            f['title'], f['ext'], f['date'] = f['stem'], os.path.splitext(n)[1].lower(), ''
            f['parent'] = reg[n].get('parent', '')
            rec = info.get(n)
            if rec:
                f['via'], f['folder'], f['released'] = rec.get('via', ''), rec.get('folder', ''), bool(rec.get('released'))
            if rec and rec['kind'] == 'message':
                f['msg'] = rec['meta']
                f['ext'], f['date'] = f['ext'] if f['ext'] in ('.msg', '.eml') else '.msg', prlib.local_time(rv, rec['meta']['sent_utc'])[:16]
                if rec['meta'].get('subject'):
                    f['title'] = rec['meta']['subject']
        if 'key' not in f:
            continue
        if not f.get('docid'):  # no ID stamp: a title that matches exactly one export row
            c = by_title.get(prlib.norm(f['stem']).lower(), [])
            if len(c) == 1:
                f['docid'], f['docid_from'] = str(c[0][col['id']]).lower(), 'title'
        pages = rv.pages(n)  # Bates numbers are re-read on every run, so a settings change takes effect
        first, alt, short = stamp(rv, pages[0]) if pages else (None, None, False)
        last = stamp(rv, pages[-1])[0] if pages else None
        f['bates_note'] = ''
        if first and alt and alt != first and (short or (last and last[0] == alt[0] and last[1] - len(pages) + 1 == alt[1])):
            first, f['bates_note'] = alt, 'stamp on page 1 unreadable; number taken from the platform footer'
        f['bates'] = list(first) if first else None
        f['bates_last'] = list(last) if last else None
        f['bates_platform'] = list(alt) if alt and alt != first else None
        r = by_id.get(f.get('docid') or '')
        f['in_export'] = bool(r)
        if r:
            d = r.get(col['date'])
            f['title'] = str(r.get(col['title']) or '')
            f['ext'] = str(r.get(col['ext']) or '').lower()
            f['date'] = d.strftime('%Y-%m-%d %H:%M') if hasattr(d, 'strftime') else (str(d)[:16] if d else '')
        f['email'] = f.get('ext') in ('.eml', '.msg') or bool(f.get('email_text'))
        if kws and ('kw' not in f or '--report' in args):
            t = rv.text(n).lower()
            f['kw'] = {k: len(rx.findall(t)) for k, rx in kws.items()}
    rv.save_index()

    done = [f for f in ix.values() if 'key' in f]
    ids = collections.Counter(f.get('docid') for f in done if f.get('docid'))
    print('%s: %d | indexed: %d | unreadable: %d | still to do: %d | %.0f seconds'
          % ('Files in the source folder' if rv.folder_mode else 'PDFs in the briefcase', len(pdfs), len(done), sum(1 for f in ix.values() if 'error' in f), len(left), time.time() - t0))
    if left:
        print('Run the same command again to continue.')
        return
    if rv.folder_mode:
        low = sum(1 for f in done for n, p in enumerate(rv.pages(f['fn']), 1) if len(prlib.norm(p)) < int(rv.cfg['ocr_min_chars']) and n not in f.get('ocr_pages', []))
        unread = [f for f in ix.values() if f.get('unread')]
        kinds = collections.Counter(os.path.splitext(f['fn'])[1].lower() for f in unread)
        seen = {}
        for n in pdfs:  # the same message saved twice (say, as a .msg file and inside a mailbox) shares a Message-ID
            mid = (ix[n].get('msg') or {}).get('message_id') if n in ix else ''
            if mid:
                ix[n]['same_message_as'] = seen.get(mid, '')
                seen.setdefault(mid, ix[n]['docid'])
        rv.save_index()
        aside = sum(1 for f in ix.values() if f.get('aside'))
        rel = sum(1 for f in ix.values() if f.get('released'))
        if rel:
            print('Released for review by the settings (counsel_release): %d attachment(s) of set-aside messages. Each carries a privilege caution in the log.' % rel)
        if info:
            print('Email: messages %d | attachments %d | set aside unread by the counsel screen: %d | the same message found twice: %d | containers (no number): %d'
                  % (sum(1 for n in pdfs if (info.get(n) or {}).get('kind') == 'message'), sum(1 for n in pdfs if (info.get(n) or {}).get('kind') == 'attachment'),
                     aside, sum(1 for f in ix.values() if f.get('same_message_as')), len(src.containers)))
        print('Files with a control number: %d | PDFs indexed: %d | images indexed: %d | exact duplicates: %d'
              % (len(reg), sum(1 for f in done if f.get('kind') != 'image'), sum(1 for f in done if f.get('kind') == 'image'), sum(1 for f in ix.values() if f.get('dup_of'))))
        print('Not read by this script: %d %s | could not be opened: %d' % (len(unread), dict(kinds) if kinds else '', sum(1 for f in ix.values() if 'error' in f)))
        print('Pages in all: %d | pages with no text that OCR has not read yet (run ocr.py): %d | emails by their headings: %d | documents with a Bates stamp: %d'
              % (sum(f['pages'] for f in done), low, sum(1 for f in done if f.get('email')), sum(1 for f in done if f.get('bates'))))
        return
    print('Document IDs: none found for %d | shared by two PDFs: %d | more than one ID on a document: %d'
          % (sum(1 for f in done if not f.get('docid')), sum(1 for c in ids.values() if c > 1), sum(1 for f in done if f.get('ids_seen', 0) > 1)))
    print('Export log rows: %d | PDFs with an export row: %d | PDFs without one (family members or strays): %d'
          % (len(exp), sum(1 for f in done if f.get('in_export')), sum(1 for f in done if not f.get('in_export'))))
    print('Bates: none on page 1 for %d | platform footer differs from the stamp on %d: %s'
          % (sum(1 for f in done if not f.get('bates')), sum(1 for f in done if f.get('bates_platform')),
             ', '.join(rv.bates_fmt(f['bates']) for f in done if f.get('bates_platform'))[:400]))
    print('Emails: %d | slip sheets for native files: %d | pages in all: %d | documents with fewer than 30 words: %d'
          % (sum(1 for f in done if f.get('email')), sum(1 for f in done if f.get('slip')), sum(f['pages'] for f in done), sum(1 for f in done if f['words'] < 30)))
    tops = sorted({n.split('/')[0] for n in src.names()})
    print('Top-level folders in the briefcase:', ', '.join(tops))


if __name__ == '__main__':
    main()
