#!/usr/bin/env python3
"""Open email files so they can be numbered and reviewed like other documents.

Usage:  python3 -I -B messages.py <review.json> [--libs <folder>] [--check]

Folder mode only. inventory.py runs this first; run it alone to see what it
found. It opens every .msg, .eml, .pst, and .ost file in the source folder
and writes, under <work_dir>/extracted/, each message's header fields and
text and each attachment as a file of its own. The email files themselves are
never changed. From then on:

- A message is a document. inventory.py makes a plain PDF of it (header
  block, then the text) named by its document number. Nothing else is
  printed on it, so the same PDF can later be produced as it is. The text is taken from
  the message itself, not read by OCR.
- An attachment is a document, numbered right after its message, with the
  message recorded as its parent. A .zip attachment is opened and its files
  become attachments; an attached email is opened one level deep.
- A .pst or .zip is a container: it gets no number; what came out of it does.
- Small images that a message shows in its own body (logos, signature
  graphics) are counted and left out. A larger inline image, such as a pasted
  screenshot, is kept as an attachment.
- Times are kept in UTC, with the sender's own UTC offset when the message's
  transport headers give one.

Counsel screen. When the settings list counsel_addresses (email addresses,
domains, or names), a message whose From, To, CC, or BCC line matches one is
set aside before anyone reads it. It is numbered and listed as unread with
only its parties and time; its text is never indexed, searched, or shown in
the log. So that the attorney can look at it and decide, a copy of the
message and its attachments is kept under <work_dir>/aside/, a folder for
the attorney only: no script reads it back, and Claude does not open it.
("counsel_aside_copies": false in the settings keeps no copy at all.)
The screen works on the header lines only. It does not catch a counsel email
quoted or forwarded inside another message, and it misses a mailbox entry
that shows a display name not on the list; the reviewer's stop flag is the
second line of defense.

Release of attachments. A client often sends documents to the lawyer by
email; then nearly every message matches the screen, and the attachments are
the evidence. When the attorney sets "counsel_release": "attachments" in the
settings, the attachments of a set-aside message (and an email attached to
it, unless that email is itself to or from counsel) are written out and
reviewed, while the covering message stays aside. Each released document is
marked, and the log carries a privilege caution on its row from then on: an
attachment can itself be privileged (a client's notes for counsel), and
nothing so marked should be produced until the attorney has cleared it. The
setting is off unless the attorney turns it on for the review.

Needs the extract-msg package for .msg files and libpff-python (pypff) for
.pst and .ost files; .eml files need nothing extra. When a package is missing
the script says which files it could not open; inventory.py then refuses to
number the set, because converting the email later would separate
attachments from their messages. Give --libs a folder the packages were
installed into (pip install --target <folder> extract-msg libpff-python), or
set DOCUMENT_REVIEW_LIBS. reportlab is needed to make the PDFs.
"""
import datetime
import email
import email.policy
import email.utils
import hashlib
import io
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib

CONVERTIBLE = ('.msg', '.eml', '.pst', '.ost')
SMALL_BYTES, SMALL_SIDE = 15000, 150   # an inline image under either size is treated as a logo or signature graphic
ZIP_LIMIT = 2000


def add_libs(args):
    for d in ([args[args.index('--libs') + 1]] if '--libs' in args else []) + [os.environ.get('DOCUMENT_REVIEW_LIBS', ''), os.environ.get('PRODUCTION_REVIEW_LIBS', '')]:
        d = os.path.expanduser(d)
        if d and os.path.isdir(d) and d not in sys.path:
            sys.path.insert(1, d)


def have(module):
    try:
        __import__(module)
        return True
    except Exception:
        return False


def safe(fn, default=''):
    try:
        v = fn()
        return default if v is None else v
    except Exception:
        return default


def html_to_text(html):
    if isinstance(html, bytes):
        m = re.search(rb'charset=["\']?([\w-]+)', html[:2000])
        try:
            html = html.decode(m.group(1).decode('ascii') if m else 'utf-8', 'replace')
        except LookupError:
            html = html.decode('utf-8', 'replace')
    html = re.sub(r'(?is)<(script|style|head)\b.*?</\1>', ' ', html)
    html = re.sub(r'(?i)<br\s*/?>', '\n', html)
    html = re.sub(r'(?i)</(p|div|tr|li|h[1-6]|blockquote|table)>', '\n', html)
    html = re.sub(r'(?s)<[^>]+>', '', html)
    import html as htmllib
    text = htmllib.unescape(html).replace('\xa0', ' ').replace('\r', '')
    lines = [re.sub(r'[ \t]+', ' ', l).strip() for l in text.split('\n')]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip()


def sent_fields(header_date, fallback=None):
    """(UTC time as ISO text, the sender's offset) from a Date header, or from a UTC datetime the mailbox recorded."""
    d = safe(lambda: email.utils.parsedate_to_datetime(header_date), None) if header_date else None
    if d is not None and d.tzinfo is not None:
        off = d.utcoffset()
        mins = int(off.total_seconds() // 60)
        return d.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), '%s%02d:%02d' % ('-' if mins < 0 else '+', abs(mins) // 60, abs(mins) % 60)
    d = d or fallback
    if d is None:
        return '', ''
    if d.tzinfo is not None:
        d = d.astimezone(datetime.timezone.utc)
    return d.strftime('%Y-%m-%dT%H:%M:%SZ'), ''


# ---- readers: each returns a plain dict for one message ----------------------

def from_eml(raw, depth=0):
    m = email.message_from_bytes(raw, policy=email.policy.default)
    body = m.get_body(preferencelist=('plain',))
    html = m.get_body(preferencelist=('html',))
    text = safe(lambda: body.get_content(), '') if body is not None else ''
    hraw = safe(lambda: html.get_content(), '') if html is not None else ''
    atts = []
    for part in m.iter_attachments():
        name = part.get_filename() or ''
        if part.get_content_type() == 'message/rfc822':
            inner = safe(lambda: part.get_payload()[0].as_bytes(), None)
            atts.append({'name': name or 'attached message.eml', 'data': None, 'cid': '', 'embedded': safe(lambda: from_eml(inner, depth + 1), None) if inner else None})
        else:
            atts.append({'name': name, 'data': safe(lambda: part.get_payload(decode=True), b'') or b'', 'cid': (part.get('Content-ID') or '').strip('<>'), 'embedded': None})
    listed = {id(p) for p in m.iter_attachments()}
    for part in m.walk():  # images the message shows in its own body are not "attachments" to the parser; keep them for the size test
        if part.get_content_maintype() == 'image' and id(part) not in listed:
            atts.append({'name': part.get_filename() or 'inline image.' + part.get_content_subtype(), 'data': safe(lambda: part.get_payload(decode=True), b'') or b'',
                         'cid': (part.get('Content-ID') or '').strip('<>'), 'embedded': None})
    utc, off = sent_fields(m.get('Date'))
    return {'from': str(m.get('From') or ''), 'to': str(m.get('To') or ''), 'cc': str(m.get('Cc') or ''), 'bcc': str(m.get('Bcc') or ''),
            'subject': str(m.get('Subject') or ''), 'sent_utc': utc, 'offset': off, 'message_id': str(m.get('Message-ID') or '').strip(),
            'in_reply_to': str(m.get('In-Reply-To') or '').strip(), 'class': 'email', 'headers': True,
            'body': text.strip() or html_to_text(hraw), 'html': hraw, 'attachments': atts}


def from_msg(m, depth=0):
    """m is an open extract_msg message."""
    hdr = safe(lambda: m.header, None)
    utc, off = sent_fields(safe(lambda: hdr.get('Date'), '') if hdr is not None else '', safe(lambda: m.date, None))
    html = safe(lambda: m.htmlBody, b'') or b''
    atts = []
    for a in safe(lambda: list(m.attachments), []):
        name = safe(lambda: a.longFilename) or safe(lambda: a.shortFilename) or ''
        data = safe(lambda: a.data, None)
        if isinstance(data, (bytes, bytearray)):
            atts.append({'name': name, 'data': bytes(data), 'cid': safe(lambda: a.cid) or '', 'embedded': None})
        elif data is not None and hasattr(data, 'attachments'):  # an attached message
            atts.append({'name': name or 'attached message.msg', 'data': None, 'cid': '', 'embedded': safe(lambda: from_msg(data, depth + 1), None)})
        else:
            atts.append({'name': name or 'attachment', 'data': None, 'cid': '', 'embedded': None})
    return {'from': safe(lambda: m.sender), 'to': safe(lambda: m.to), 'cc': safe(lambda: m.cc), 'bcc': safe(lambda: m.bcc),
            'subject': safe(lambda: m.subject), 'sent_utc': utc, 'offset': off, 'message_id': (safe(lambda: m.messageId) or '').strip(),
            'in_reply_to': (safe(lambda: m.inReplyTo) or '').strip(), 'class': safe(lambda: m.classType) or 'IPM.Note', 'headers': hdr is not None and bool(safe(lambda: hdr.get('Date'))),
            'body': (safe(lambda: m.body) or '').replace('\r', '').strip() or html_to_text(html), 'html': html, 'attachments': atts}


def prop(obj, tag):
    for rs in safe(lambda: list(obj.record_sets), []):
        for e in safe(lambda: list(rs.entries), []):
            if e.entry_type == tag:
                return safe(lambda: e.data_as_string) or ''
    return ''


def from_pst(m, depth=0):
    """m is a pypff message."""
    heads = safe(lambda: m.transport_headers) or ''
    h = email.message_from_string(heads, policy=email.policy.default) if heads else None
    utc, off = sent_fields(safe(lambda: h.get('Date'), '') if h is not None else '', safe(lambda: m.client_submit_time, None) or safe(lambda: m.delivery_time, None))
    name, addr = safe(lambda: m.sender_name), prop(m, 0x5D01) or prop(m, 0x0C1F)
    frm = (safe(lambda: str(h.get('From') or '')) if h is not None else '') or ('%s <%s>' % (name, addr) if addr and '@' in addr else name)
    html = safe(lambda: m.html_body, b'') or b''
    plain = safe(lambda: m.plain_text_body, b'') or b''
    plain = plain.decode('utf-8', 'replace') if isinstance(plain, bytes) else plain
    atts = []
    for i in range(safe(lambda: m.number_of_attachments, 0)):
        a = safe(lambda: m.get_attachment(i), None)
        if a is None:
            atts.append({'name': 'attachment', 'data': None, 'cid': '', 'embedded': None})
            continue
        name = safe(lambda: a.long_filename) or prop(a, 0x3707) or prop(a, 0x3704) or ''
        size = safe(lambda: a.size, 0)
        data = safe(lambda: a.read_buffer(size), None) if size else None
        emb = None
        if not data and safe(lambda: a.number_of_sub_items, 0):  # an attached message
            emb = safe(lambda: from_pst(a.get_sub_item(0), depth + 1), None)
            name = name or 'attached message'
        atts.append({'name': name, 'data': data, 'cid': prop(a, 0x3712), 'embedded': emb})
    return {'from': frm, 'to': (safe(lambda: str(h.get('To') or '')) if h is not None else '') or prop(m, 0x0E04),
            'cc': (safe(lambda: str(h.get('Cc') or '')) if h is not None else '') or prop(m, 0x0E03), 'bcc': prop(m, 0x0E02),
            'subject': safe(lambda: m.subject), 'sent_utc': utc, 'offset': off,
            'message_id': ((safe(lambda: str(h.get('Message-ID') or '')) if h is not None else '') or prop(m, 0x1035)).strip(),
            'in_reply_to': (safe(lambda: str(h.get('In-Reply-To') or '')) if h is not None else '').strip(), 'class': prop(m, 0x001A) or 'IPM.Note',
            'headers': bool(heads), 'body': plain.replace('\r', '').strip() or html_to_text(html), 'html': html, 'attachments': atts}


def pst_messages(path):
    """Every message in a mailbox file, as (folder path, position, pypff message)."""
    import pypff
    f = pypff.file()
    f.open(path)

    def walk(folder, where):
        for i in range(folder.number_of_sub_messages):
            yield where, i + 1, folder.get_sub_message(i)
        for i in range(folder.number_of_sub_folders):
            sub = folder.get_sub_folder(i)
            yield from walk(sub, (where + '/' + (sub.name or 'folder')).strip('/'))
    yield from walk(f.get_root_folder(), '')
    f.close()


# ---- writing the items out ---------------------------------------------------

class Out:
    def __init__(self, rv, source, sha):
        self.rv, self.source = rv, source
        self.dir = 'extracted/%s-%s' % (hashlib.md5(source.encode('utf-8')).hexdigest()[:12], sha[:6])
        os.makedirs(rv.work(self.dir), exist_ok=True)
        self.n, self.items, self.order = 0, {}, []
        self.count = {'messages': 0, 'attachments': 0, 'set aside (counsel screen)': 0, 'inline graphics left out': 0, 'zip files opened': 0, 'not opened': 0}
        self.terms = [t.lower().strip() for t in rv.cfg['counsel_addresses'] if t.strip()]
        if rv.cfg['counsel_release'] not in ('none', 'attachments'):
            prlib.die('"counsel_release" in the settings file must be "none" or "attachments"')
        self.release = rv.cfg['counsel_release'] == 'attachments'
        self.count['released attachments of set-aside messages'] = 0

    def store(self, data, ext, aside=False):
        self.n += 1
        folder = self.dir.replace('extracted/', 'aside/', 1) if aside else self.dir
        os.makedirs(self.rv.work(folder), exist_ok=True)
        rel = '%s/%05d%s' % (folder, self.n, re.sub(r'[^A-Za-z0-9.]', '', ext)[:10])
        with open(self.rv.work(rel), 'wb') as fh:
            fh.write(data)
        return rel

    def add(self, rec):
        rec['source'] = self.source
        self.items[rec['name']] = rec
        self.order.append(rec['name'])

    def screened(self, msg):
        hay = ' '.join(msg[k] or '' for k in ('from', 'to', 'cc', 'bcc')).lower()
        return any(t in hay for t in self.terms)

    def message(self, name, msg, folder, top='', via='', sha=None, aside=False, released=False):
        aside = aside or self.screened(msg)
        kid_aside = aside and not self.release            # what is attached to a set-aside message stays aside unless the attorney released attachments
        kid_released = released or (aside and self.release)
        body = msg['body'] or ''
        meta = {k: msg[k] for k in ('from', 'to', 'cc', 'bcc', 'sent_utc', 'offset')}
        meta['transport_headers'] = bool(msg['headers'])
        if not aside:
            meta.update({k: msg[k] for k in ('subject', 'message_id', 'in_reply_to', 'class')})
        ident = sha or hashlib.sha256(('message|%s|%s|%s|%s|%s' % (msg['message_id'], msg['sent_utc'], msg['from'], msg['subject'], hashlib.sha256(body.encode('utf-8')).hexdigest())).encode('utf-8')).hexdigest()
        rec = {'name': name, 'kind': 'message', 'top': top, 'via': via, 'folder': folder, 'screened': aside, 'released': released and not aside,
               'sha256': ident, 'size': len(body), 'meta': meta, 'file': None}
        self.add(rec)
        self.count['set aside (counsel screen)' if aside else 'messages'] += 1
        if rec['released']:
            self.count['released attachments of set-aside messages'] += 1
        head = top or name
        html = msg['html'] if isinstance(msg['html'], str) else (msg['html'] or b'').decode('utf-8', 'replace')
        names, k = [], 0
        for a in msg['attachments']:
            k += 1
            fname = re.sub(r'[\\/:*?"<>|\x00-\x1f]', '_', a['name'] or '').strip() or 'attachment-%d' % k
            item = '%s//%03d %s' % (name, k, fname)
            ext = os.path.splitext(fname)[1].lower()
            data = a['data']
            emb = a['embedded']
            if emb is None and data and ext == '.eml':
                emb = safe(lambda: from_eml(data), None)
            if emb is None and data and ext == '.msg' and have('extract_msg'):
                import extract_msg
                emb = safe(lambda: from_msg(extract_msg.openMsg(data)), None)
            if emb is not None:
                if top:  # already inside an attached message: go no deeper
                    self.attachment(item, None, head, 'a message attached to an attached message; not opened', folder, kid_aside, note='nested more than one level', released=kid_released)
                else:
                    self.message(item, emb, folder, top=head, via='attached message', aside=kid_aside, released=kid_released)
                names.append(fname)
                continue
            if data and ext in prlib.IMAGE_EXT and a['cid'] and ('cid:' + a['cid']) in html and small_image(data):
                self.count['inline graphics left out'] += 1
                continue
            names.append(fname)
            if data and ext == '.zip' and not kid_aside:
                members = safe(lambda: unzip(data), None)
                if members is not None:
                    self.count['zip files opened'] += 1
                    for j, (mname, mdata) in enumerate(members, 1):
                        self.attachment('%s//%03d %s' % (item, j, mname.replace('\\', '/').split('/')[-1]), mdata, head, 'inside %s%s' % (fname, ' (attached message)' if top else ''), folder, kid_aside, released=kid_released)
                    continue
                self.attachment(item, data, head, via, folder, kid_aside, note='zip file that could not be opened (password-protected or damaged)', released=kid_released)
                continue
            self.attachment(item, data, head, 'attachment of the attached message' if top else '', folder, kid_aside, note='' if data else 'the attachment could not be read from the email file', released=kid_released)
        if not aside:
            meta['attachments'] = names
            rec['file'] = self.store(json.dumps({'meta': meta, 'body': body}, ensure_ascii=False).encode('utf-8'), '.json')
        elif self.rv.cfg['counsel_aside_copies']:  # the attorney-only copy; the manifest itself still holds no subject and no text
            full = dict(meta, attachments=names, **{k: msg[k] for k in ('subject', 'message_id', 'in_reply_to', 'class')})
            rec['aside_file'] = self.store(json.dumps({'meta': full, 'body': body}, ensure_ascii=False).encode('utf-8'), '.json', aside=True)

    def attachment(self, name, data, top, via, folder, aside, note='', released=False):
        if released and not aside:
            self.count['released attachments of set-aside messages'] += 1
        rec = {'name': name, 'kind': 'attachment', 'top': top, 'via': via, 'folder': folder, 'screened': aside, 'released': released and not aside, 'note': note,
               'sha256': hashlib.sha256(data if data else ('unreadable|' + name).encode('utf-8')).hexdigest(), 'size': len(data or b''), 'file': None}
        if data and not aside:
            rec['file'] = self.store(data, os.path.splitext(name)[1].lower())
        elif data and self.rv.cfg['counsel_aside_copies']:
            rec['aside_file'] = self.store(data, os.path.splitext(name)[1].lower(), aside=True)
        if not data:
            self.count['not opened'] += 1
        self.count['attachments'] += 1
        self.add(rec)


def small_image(data):
    if len(data) < SMALL_BYTES:
        return True
    try:
        from PIL import Image
        w, h = Image.open(io.BytesIO(data)).size
        return min(w, h) < SMALL_SIDE
    except Exception:
        return False


def unzip(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    skip = re.compile(r'(?i)(^|/)(thumbs\.db|desktop\.ini|\.ds_store|__macosx/.*|\.[^/]+)$')
    names = [n for n in z.namelist() if not n.endswith('/') and not skip.search(n)][:ZIP_LIMIT]
    return [(n, z.read(n)) for n in names]


def extract(rv, args=(), quiet=False):
    """Open every email file not opened yet. Returns {'blocked': [files no library could open], 'manifest': ...}."""
    if not rv.folder_mode:
        prlib.die('messages.py is for folder mode ("mode": "folder" in the settings file)')
    add_libs(list(args))
    man = rv.manifest()
    src, files = rv.doc_files()
    lib = {'.msg': have('extract_msg'), '.pst': have('pypff'), '.ost': have('pypff'), '.eml': True}
    blocked, changed, totals = [], False, {}
    for gone in [s for s in man['sources'] if s not in files]:
        for n in man['sources'].pop(gone)['items']:
            man['items'].pop(n, None)
        changed = True
    for f in sorted(files, key=prlib.natural):
        ext = os.path.splitext(f)[1].lower()
        if ext not in CONVERTIBLE:
            continue
        sha = src.sha256(f)
        screen = sorted(rv.cfg['counsel_addresses']) + ['release: ' + rv.cfg['counsel_release'], 'aside copies: %s' % bool(rv.cfg['counsel_aside_copies'])]
        old = man['sources'].get(f)
        if old and old['sha256'] == sha and old.get('screen') == screen:
            continue
        if not lib[ext]:
            blocked.append(f)
            continue
        if old:
            for n in old['items']:
                man['items'].pop(n, None)
        out = Out(rv, f, sha)
        error = ''
        try:
            if ext == '.eml':
                out.message(f, from_eml(src.read(f)), '', sha=sha)
            elif ext == '.msg':
                import extract_msg
                m = extract_msg.openMsg(src.read(f))
                out.message(f, from_msg(m), '', sha=sha)
                m.close()
            else:
                if src.zip:
                    raise ValueError('a mailbox file inside a zip file must be unzipped first')
                for where, i, m in pst_messages(os.path.join(src.path, f)):
                    out.message('%s//%s/%05d' % (f, where or 'top', i), from_pst(m), where)
        except Exception as e:  # a damaged or unsupported file: record it and go on
            error = '%s: %s' % (type(e).__name__, str(e)[:120])
            out.items, out.order = {}, []
        man['items'].update(out.items)
        man['sources'][f] = {'sha256': sha, 'screen': screen, 'items': out.order, 'container': ext in ('.pst', '.ost'), 'error': error, 'count': out.count}
        changed = True
    if changed:
        json.dump(man, open(rv.work('messages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        rv._manifest = man
    for s in man['sources'].values():
        for k, v in s.get('count', {}).items():
            totals[k] = totals.get(k, 0) + v
    if not quiet and (man['sources'] or blocked):
        print('Email files opened: %d | %s' % (len(man['sources']), ' | '.join('%s: %d' % kv for kv in totals.items())))
        bad = ['%s (%s)' % (os.path.basename(f), s['error']) for f, s in man['sources'].items() if s.get('error')]
        if bad:
            print('Could not be opened: ' + '; '.join(bad))
        if blocked:
            need = sorted({'extract-msg' if f.lower().endswith('.msg') else 'libpff-python' for f in blocked})
            print('NOT OPENED, the package is not installed (%s): %d email file(s)' % (', '.join(need), len(blocked)))
    return {'blocked': blocked, 'manifest': man}


# ---- the PDF of a message ----------------------------------------------------

FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf', '/Library/Fonts/Arial Unicode.ttf',
         '/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 'C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf']


def make_pdf(rv, rec, docid, out, attachments=(), banner=''):
    """A plain PDF of one message: where it came from, its header fields, then its text."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except ImportError:
        prlib.die('making a PDF of an email needs the reportlab package (pip install reportlab)')
    from xml.sax.saxutils import escape
    font = 'Helvetica'
    for path in FONTS:
        if os.path.exists(path):
            if 'ReviewFont' not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont('ReviewFont', path))
            font = 'ReviewFont'
            break
    fix = (lambda s: s) if font != 'Helvetica' else (lambda s: s.encode('latin-1', 'replace').decode('latin-1'))
    data = json.load(open(rv.work(rec['file']), encoding='utf-8'))
    meta, body = data['meta'], data['body']
    small = ParagraphStyle('small', fontName=font, fontSize=7.5, leading=9.5, textColor='#555555')
    head = ParagraphStyle('head', fontName=font, fontSize=9.5, leading=12.5, leftIndent=62, firstLineIndent=-62)
    text = ParagraphStyle('text', fontName=font, fontSize=10, leading=13.5, spaceAfter=7)
    where = os.path.basename(rec['source']) + (' | folder: ' + rec['folder'] if rec.get('folder') else '') + (' | ' + rec['via'] if rec.get('via') else '')
    flow = []   # the page shows only the message: no document number and no file name, so the same PDF can be produced as it is
    if banner:
        flow = [Paragraph('<b>%s</b>' % escape(fix(banner)), head), Paragraph(escape(fix('%s | %s' % (docid, where))), small), Spacer(1, 8)]
    sent = prlib.local_time(rv, meta['sent_utc'])
    lines = [('From:', meta['from']), ('To:', meta['to']), ('CC:', meta['cc']), ('BCC:', meta['bcc']),
             ('Sent:', '%s%s' % (sent, (' (%s UTC%s)' % (meta['sent_utc'].replace('T', ' ').replace('Z', ''), '; sender\'s offset ' + meta['offset'] if meta['offset'] else '')) if meta['sent_utc'] else '')),
             ('Subject:', meta.get('subject', '')), ('Attachments:', '; '.join(attachments))]
    for label, value in lines:
        if value or label in ('From:', 'To:', 'Sent:', 'Subject:'):
            flow.append(Paragraph('<b>%s</b> %s' % (label, escape(fix(value or ''))), head))
    flow.append(Spacer(1, 12))
    for para in re.split(r'\n\s*\n', body):
        if para.strip():
            flow.append(Paragraph(escape(fix(prlib.ILLEGAL.sub('', para.strip()))).replace('\n', '<br/>'), text))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    SimpleDocTemplate(out, pagesize=letter, leftMargin=60, rightMargin=60, topMargin=54, bottomMargin=54, title=docid).build(flow)


def main():
    rv, args = prlib.open_review()
    add_libs(args)
    if '--check' in args:
        for name, module in (('extract-msg (.msg files)', 'extract_msg'), ('libpff-python (.pst and .ost files)', 'pypff'), ('reportlab (PDFs of messages)', 'reportlab')):
            print('%s: %s' % (name, 'installed' if have(module) else 'NOT installed'))
        return
    r = extract(rv, args)
    if r['blocked']:
        print('Install the package, then run this again. Until then inventory.py will not number the set.')


if __name__ == '__main__':
    main()
