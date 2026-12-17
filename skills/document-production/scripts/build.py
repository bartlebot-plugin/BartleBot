#!/usr/bin/env python3
"""Number, stamp, and write out a production, after the gate passes and the attorney signs off.

Usage:
  python3 -I -B build.py <production.json> plan
  python3 -I -B build.py <production.json> build --attorney "<name>" --confirm "<the attorney's own words>"

plan    Runs the gate. If it passes, prints what would be built: the number
        of documents and pages, the Bates range, how many are redacted,
        withheld, designated, or produced natively. Nothing is written.
        Read this to the attorney.
build   Runs the gate again and stops if it does not pass. Requires the name
        of an attorney listed in the settings and the attorney's own typed
        confirmation, which must state the first and last Bates numbers of
        the plan. Then writes the production folder:
          PDF/      one PDF per document, named by its first Bates number,
                    each page stamped with its Bates number (lower right)
                    and any confidentiality designation (lower left)
          NATIVES/  files produced in native form, named by Bates number,
                    each with a one-page slip sheet in PDF/
          TEXT/     the text of each document as produced
          DATA/     a CSV of metadata, one row per document (and a
                    Concordance DAT and Opticon file when "load_files" is
                    true in the settings)
        After writing, it checks the built files: page counts against the
        Bates ranges, and the text of every built PDF for counsel's names,
        privilege terms, personal identifiers, and the words under each
        redaction. If anything is found it marks the folder BUILD-FAILED
        and stops.

Where the stamp goes. The stamp is placed in the bottom margin. When a page
has anything printed in that strip, the page is made slightly taller and the
stamp goes in the added strip, so a stamp never covers part of a document.

What stays out of the production folder. The folder holds only what goes to
the other side. The cross-reference from the review's document numbers to
Bates numbers, the build record, and the attorney's sign-off are kept in the
production's working folder and the rulings file. Titles and notes written
during the review are work product and are never put in the metadata.

The folder is written under a working name ending in ".building" and is
given the production's name only after it passes its checks; a folder that
fails is renamed ".FAILED". A production is never rebuilt in place: if the
folder exists, the script stops. The script sends nothing. The attorney delivers the production.

Needs pypdf, reportlab, Pillow, pdftotext and pdftoppm (poppler), and, for
image files, Tesseract with pytesseract.
"""
import collections
import csv
import datetime
import hashlib
import io
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prodlib
from prodlib import prlib
import gate
import redact

BAND = 30   # points: the strip at the foot of a page that holds the stamp
FIELDS = ['ProdBeg', 'ProdEnd', 'ProdBegAtt', 'ProdEndAtt', 'AttachmentCount', 'Custodian', 'From', 'To', 'CC', 'BCC', 'EmailSubject', 'DateSent', 'TimeSent',
          'TimeZoneUsed', 'FileName', 'FileExt', 'DocType', 'PgCount', 'HashValue', 'TextPath', 'NativeLink', 'Redacted', 'Confidentiality', 'ProductionVolume']


def bates(pd, n):
    return '%s%0*d' % (pd.cfg['bates_prefix'], int(pd.cfg['bates_digits']), n)


def production_order(pd, prod):
    fam = pd.families()
    head_of = {m: h for h, ms in fam.items() for m in ms}
    return sorted(prod, key=lambda d: (head_of.get(d, d), 0 if d not in head_of else 1, d))


def as_pdf(pd, d):
    """The document as it will be produced, before stamping: ('pdf', bytes) or ('native', bytes, extension)."""
    fn, f = pd.docs()[d]
    if pd.action(d) == 'Redact':
        raw = open(pd.work('redacted', d + '.pdf'), 'rb').read()
        return ('pdf', on_letter(raw) if f.get('kind') == 'image' else raw)
    if not f.get('key'):
        return ('native', pd.rv.read_doc(fn), os.path.splitext(fn)[1].lower())
    if f.get('kind') == 'image':  # a picture becomes a PDF page with a text layer read from it
        from pypdf import PdfReader, PdfWriter
        doc, w = redact.Doc(pd, d), PdfWriter()
        for page in range(1, doc.pages + 1):
            w.add_page(PdfReader(io.BytesIO(redact.page_pdf(pd, doc.image(page)))).pages[0])
        out = io.BytesIO()
        w.write(out)
        return ('pdf', on_letter(out.getvalue()))
    return ('pdf', pd.rv.read_doc(fn))


def on_letter(raw):
    """A picture's pages placed on letter-size pages (turned sideways for a wide picture), with room left at the foot for the stamp."""
    from pypdf import PdfReader, PdfWriter, Transformation
    w = PdfWriter()
    for src in PdfReader(io.BytesIO(raw)).pages:
        pw, ph = float(src.mediabox.width), float(src.mediabox.height)
        W, H = (792.0, 612.0) if pw > ph * 1.15 else (612.0, 792.0)
        s = min((W - 72) / pw, (H - 72 - BAND) / ph, 2.0)
        page = w.add_blank_page(width=W, height=H)
        page.merge_transformed_page(src, Transformation().scale(s).translate((W - pw * s) / 2, H - 36 - ph * s))
    out = io.BytesIO()
    w.write(out)
    return out.getvalue()


def slip_sheet(name):
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    b = io.BytesIO()
    c = canvas.Canvas(b, pagesize=letter)
    c.setFont('Helvetica-Bold', 16)
    c.drawCentredString(306, 420, 'PRODUCED IN NATIVE FORMAT')
    c.setFont('Helvetica', 11)
    c.drawCentredString(306, 392, name[:90])
    c.showPage()
    c.save()
    return b.getvalue()


def ink_at_foot(pd, raw, pages):
    """For each page, is anything printed in the strip where the stamp would go?"""
    from PIL import Image
    tmp = pd.work('tmp', 'stamp-src.pdf')
    os.makedirs(pd.work('tmp'), exist_ok=True)
    with open(tmp, 'wb') as fh:
        fh.write(raw)
    out = []
    for n in range(1, pages + 1):
        png = pd.work('tmp', 'stamp-page')
        subprocess.run(['pdftoppm', '-r', '40', '-gray', '-f', str(n), '-l', str(n), '-png', '-singlefile', tmp, png], check=True, capture_output=True, timeout=180)
        g = Image.open(png + '.png').convert('L')
        W, H = g.size
        strip = g.crop((0, int(H * (1 - (BAND + 6) / max(1.0, H / 40 * 72))), W, H)).tobytes()
        out.append(sum(1 for v in strip if v < 235) > max(3, len(strip) * 0.001))
    return out


def stamp(pd, raw, labels, designation):
    """Stamp each page with its Bates number and the designation. Returns the new PDF's bytes."""
    from pypdf import PdfReader, PdfWriter, Transformation
    from reportlab.pdfgen import canvas
    r = PdfReader(io.BytesIO(raw))
    if len(r.pages) != len(labels):
        prlib.die('page count changed while building (%d pages, %d Bates numbers)' % (len(r.pages), len(labels)))
    busy = ink_at_foot(pd, raw, len(labels))
    w = PdfWriter()
    for src_page, label, extend in zip(r.pages, labels, busy):
        page = w.add_page(src_page)
        if page.rotation:
            page.transfer_rotation_to_content()
        box = page.mediabox
        x0, y0, width = float(box.left), float(box.bottom), float(box.width)
        if extend:  # make the page taller at the foot; nothing on it moves
            y0 -= BAND
            for name in ('mediabox', 'cropbox'):
                b = getattr(page, name)
                b.lower_left = (float(b.left), float(b.bottom) - BAND)
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(width, BAND))
        c.setFont('Helvetica-Bold', 9)
        c.drawRightString(width - 18, 10, label)
        if designation:
            c.drawString(18, 10, designation)
        c.showPage()
        c.save()
        page.merge_transformed_page(PdfReader(io.BytesIO(buf.getvalue())).pages[0], Transformation().translate(x0, y0))
    w.add_metadata({'/Title': labels[0]})
    out = io.BytesIO()
    w.write(out)
    return out.getvalue()


def make_plan(pd):
    checks, prod, act = gate.run(pd)
    failed = [c for c in checks if not c['ok']]
    docs = pd.docs()
    items, n = [], int(pd.cfg['bates_start'])
    for d in production_order(pd, prod):
        fn, f = docs[d]
        native = not f.get('key') and act[d] != 'Redact'
        pages = 1 if native else int(f['pages'])
        items.append({'doc': d, 'beg': n, 'end': n + pages - 1, 'pages': pages, 'native': native, 'redacted': act[d] == 'Redact',
                      'designation': pd.decision(d).get('designation', '')})
        n += pages
    return {'failed': failed, 'items': items, 'next': n, 'act': act}


def summary(pd, plan):
    it = plan['items']
    act = collections.Counter(plan['act'].values())
    if not it:
        return 'Nothing is to be produced.'
    return ('%s: %d documents, %d pages, %s to %s. Redacted: %d. Produced natively: %d. Designated: %s. Withheld: %d. Not responsive: %d.'
            % (pd.cfg['volume'] or 'Production', len(it), sum(i['pages'] for i in it), bates(pd, it[0]['beg']), bates(pd, it[-1]['end']), sum(1 for i in it if i['redacted']),
               sum(1 for i in it if i['native']), dict(collections.Counter(i['designation'] for i in it if i['designation'])) or 'none', act.get('Withhold', 0), act.get('Not Responsive', 0)))


def meta_row(pd, item, by_doc, fam, head_of, text_rel, native_rel, md5):
    d = item['doc']
    fn, f = pd.docs()[d]
    m = f.get('msg') or {}
    group = [x for x in ([head_of.get(d, d)] + fam.get(head_of.get(d, d), [])) if x in by_doc]
    in_family = len(group) > 1
    sent = ''
    if m.get('sent_utc'):
        sent = datetime.datetime.strptime(m['sent_utc'], '%Y-%m-%dT%H:%M:%SZ')
    leaf = fn.split('//')[-1]
    name = re.sub(r'^\d{3} ', '', leaf) if '//' in fn else os.path.basename(fn)
    if f.get('kind') == 'message' and not os.path.splitext(name)[1]:
        name = ''   # a message taken from a mailbox file has no file name of its own
    return {'ProdBeg': bates(pd, item['beg']), 'ProdEnd': bates(pd, item['end']),
            'ProdBegAtt': bates(pd, min(by_doc[x]['beg'] for x in group)) if in_family else '', 'ProdEndAtt': bates(pd, max(by_doc[x]['end'] for x in group)) if in_family else '',
            'AttachmentCount': (len(group) - 1) if in_family and d == group[0] else '', 'Custodian': pd.cfg.get('custodian', ''),
            'From': m.get('from', ''), 'To': m.get('to', ''), 'CC': m.get('cc', ''), 'BCC': m.get('bcc', ''), 'EmailSubject': m.get('subject', ''),
            'DateSent': sent.strftime('%m/%d/%Y') if sent else '', 'TimeSent': sent.strftime('%H:%M:%S') if sent else '', 'TimeZoneUsed': 'UTC' if sent else '',
            'FileName': name, 'FileExt': os.path.splitext(name)[1].lstrip('.').lower() or ('msg' if f.get('kind') == 'message' else ''),
            'DocType': 'Email' if f.get('kind') == 'message' else ('Email attachment' if f.get('parent') else 'File'), 'PgCount': item['pages'], 'HashValue': md5,
            'TextPath': text_rel, 'NativeLink': native_rel, 'Redacted': 'Yes' if item['redacted'] else 'No', 'Confidentiality': item['designation'],
            'ProductionVolume': pd.cfg['volume']}


def check_built(pd, out, plan):
    """Look again at what was actually written. Returns a list of problems."""
    problems = []
    listed = pd.cleared_in_rulings()
    rx_c, rx_p = gate.term_rx(pd.counsel_terms()), gate.term_rx(pd.privilege_terms())
    red = pd.redactions()
    labels = sorted({'REDACTED: ' + r for r in pd.cfg['redaction_reasons']}, key=len, reverse=True)
    for item in plan['items']:
        d, name = item['doc'], bates(pd, item['beg'])
        path = os.path.join(out, 'PDF', name + '.pdf')
        pages = redact.pdf_pages(path)
        if len(pages) != item['pages']:
            problems.append('%s (%s): %d pages written, %d Bates numbers assigned' % (name, d, len(pages), item['pages']))
        for n, text in enumerate(pages, 1):
            want = bates(pd, item['beg'] + n - 1)
            if want not in text.replace(' ', ''):
                problems.append('%s p. %d: the Bates stamp %s is not in the page\'s text' % (name, n, want))
            for r in red.get(d, []):
                if item['redacted'] and r.get('applied') and r['page'] == n and r['words'] and redact.phrase_rx(r['words']).search(text):
                    problems.append('%s p. %d: words under redaction %s are in the built page\'s text' % (name, n, r['id']))
            if item['native'] or pd.cleared(d, listed):
                continue
            flat = text
            for junk in labels + [want, item['designation']]:
                if junk:
                    flat = flat.replace(junk, ' ')
            flat, _ = gate.without_passages(pd, prlib.norm(flat))
            hits = sorted({prlib.norm(h).lower() for rx in (rx_c, rx_p) if rx for h in rx.findall(flat)}) + gate.identifiers(text, pd.cfg['identifier_kinds'])
            if hits:
                problems.append('%s p. %d (%s): the built page contains %s' % (name, n, d, ', '.join('"%s"' % h for h in hits)))
    return problems


def build(pd, args):
    def opt(flag):
        return args[args.index(flag) + 1] if flag in args and args.index(flag) + 1 < len(args) else ''
    who, words = opt('--attorney'), opt('--confirm')
    if who not in pd.cfg['attorneys']:
        prlib.die('"%s" is not one of the attorneys named in the production settings. Nothing was built.' % who)
    for k in ('bates_prefix', 'volume'):
        if not pd.cfg[k]:
            prlib.die('the production settings lack "%s". Nothing was built.' % k)
    plan = make_plan(pd)
    if plan['failed']:
        prlib.die('the gate does not pass (%s). Nothing was built. Run gate.py for the details.' % ', '.join('check %d' % c['n'] for c in plan['failed']))
    it = plan['items']
    if not it:
        prlib.die('nothing is to be produced. Nothing was built.')
    first, last = bates(pd, it[0]['beg']), bates(pd, it[-1]['end'])
    flat = re.sub(r'[\s\-]', '', words).upper()
    if first.replace('-', '').upper() not in flat or last.replace('-', '').upper() not in flat:
        prlib.die('the attorney\'s confirmation must state the first and last Bates numbers (%s and %s) in the attorney\'s own words. Nothing was built.' % (first, last))
    out = pd.p(pd.cfg.get('output_dir') or os.path.join(os.path.dirname(pd.work_dir), pd.cfg['volume']))
    if os.path.exists(out):
        prlib.die('%s already exists. A production is never rebuilt in place; use a new volume name, or have the attorney remove the folder. Nothing was built.' % out)
    final, stamp_ = out, datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out = '%s.building-%s' % (final, stamp_)   # written under a working name; it gets the production's name only after it passes its checks
    for sub in ('PDF', 'TEXT', 'DATA'):
        os.makedirs(os.path.join(out, sub))
    docs, fam = pd.docs(), pd.families()
    head_of = {m: h for h, ms in fam.items() for m in ms}
    by_doc = {i['doc']: i for i in it}
    rows, cross = [], []
    for item in it:
        d, name = item['doc'], bates(pd, item['beg'])
        fn, f = docs[d]
        labels = [bates(pd, n) for n in range(item['beg'], item['end'] + 1)]
        kind = as_pdf(pd, d)
        native_rel = ''
        if kind[0] == 'native':
            os.makedirs(os.path.join(out, 'NATIVES'), exist_ok=True)
            native_rel = 'NATIVES/%s%s' % (name, kind[2])
            with open(os.path.join(out, native_rel), 'wb') as fh:
                fh.write(kind[1])
            leaf = fn.split('//')[-1]
            raw, md5 = slip_sheet(re.sub(r'^\d{3} ', '', leaf) if '//' in fn else os.path.basename(fn)), hashlib.md5(kind[1]).hexdigest()
        else:
            raw, md5 = kind[1], None
        done = stamp(pd, raw, labels, item['designation'])
        with open(os.path.join(out, 'PDF', name + '.pdf'), 'wb') as fh:
            fh.write(done)
        text = subprocess.run(['pdftotext', '-layout', os.path.join(out, 'PDF', name + '.pdf'), '-'], capture_output=True, text=True, timeout=180).stdout if kind[0] == 'pdf' else ''
        text_rel = 'TEXT/%s.txt' % name
        with open(os.path.join(out, text_rel), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text if kind[0] == 'pdf' else 'Produced in native format.')
        rows.append(meta_row(pd, item, by_doc, fam, head_of, text_rel, native_rel, md5 or hashlib.md5(done).hexdigest()))
        cross.append((d, labels[0], labels[-1], item['pages'], fn))
    with open(os.path.join(out, 'DATA', pd.cfg['volume'] + '.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    if pd.cfg['load_files']:
        q, sep = 'þ', '\x14'
        with open(os.path.join(out, 'DATA', pd.cfg['volume'] + '.dat'), 'w', encoding='utf-8', newline='') as fh:
            fh.write(sep.join(q + h + q for h in FIELDS) + '\r\n')
            for r in rows:
                fh.write(sep.join(q + str(r[h]).replace('\n', '®') + q for h in FIELDS) + '\r\n')
        with open(os.path.join(out, 'DATA', pd.cfg['volume'] + '.opt'), 'w', encoding='utf-8', newline='') as fh:
            for r in rows:
                fh.write('%s,%s,PDF\\%s.pdf,Y,,,%s\r\n' % (r['ProdBeg'], pd.cfg['volume'], r['ProdBeg'], r['PgCount']))
    problems = check_built(pd, out, plan)
    now = datetime.datetime.now().astimezone()
    if problems:
        with open(os.path.join(out, 'BUILD-FAILED.txt'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write('This folder failed its checks after it was written. Do not send it.\n\n' + '\n'.join('- ' + p for p in problems) + '\n')
        os.rename(out, '%s.FAILED-%s' % (final, stamp_))
        print('BUILD FAILED its checks. The folder is named %s.FAILED-%s and marked BUILD-FAILED. Do not send it:' % (os.path.basename(final), stamp_))
        for p in problems:
            print('   - ' + p)
        sys.exit(1)
    os.rename(out, final)
    out = final
    with open(pd.work('bates-crossref_%s.csv' % pd.cfg['volume']), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['Document No. (review)', 'Bates Begin', 'Bates End', 'Pages', 'Source'])
        w.writerows(cross)
    record = {'time': now.strftime('%Y-%m-%d %H:%M %Z'), 'attorney': who, 'confirmation': words, 'volume': pd.cfg['volume'], 'first': first, 'last': last,
              'documents': len(it), 'pages': sum(i['pages'] for i in it), 'next_bates_number': plan['next'], 'folder': out, 'summary': summary(pd, plan),
              'files': {r['ProdBeg']: r['HashValue'] for r in rows}}
    json.dump(record, open(pd.work('build-record_%s.json' % pd.cfg['volume']), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    pd.add_cleared_lines([(pd.cfg['volume'], '%s Confirmation, in the attorney\'s words: "%s"' % (summary(pd, plan), words), who, now.strftime('%Y-%m-%d'))], 'Sign-off')
    print('BUILT and checked: ' + summary(pd, plan))
    print('Folder: %s' % out)
    print('The next production starts at %s (set "bates_start" to %d). The sign-off is recorded in the rulings file; the cross-reference and build record are in the working folder.'
          % (bates(pd, plan['next']), plan['next']))
    print('Nothing was sent. The attorney looks through the folder and delivers it.')


def main():
    pd, args = prodlib.open_production()
    cmd = args[0] if args else ''
    if cmd == 'plan':
        plan = make_plan(pd)
        if plan['failed']:
            print('The gate does not pass (%s). Nothing can be planned. Run gate.py for the details.' % ', '.join('check %d' % c['n'] for c in plan['failed']))
            sys.exit(1)
        print('PLAN (nothing is written yet): ' + summary(pd, plan))
        if plan['items']:
            print('To build, the attorney confirms in the attorney\'s own words, stating the first and last Bates numbers: %s and %s.'
                  % (bates(pd, plan['items'][0]['beg']), bates(pd, plan['items'][-1]['end'])))
    elif cmd == 'build':
        build(pd, args[1:])
    else:
        prlib.die('give a command: plan, or build --attorney "<name>" --confirm "<the attorney\'s own words>"')


if __name__ == '__main__':
    main()
