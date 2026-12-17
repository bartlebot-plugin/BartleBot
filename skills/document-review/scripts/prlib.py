#!/usr/bin/env python3
"""Shared helpers for the document-review scripts.

Every script takes the path of a review settings file (review.json) as its
first argument. The settings name the briefcase, the export log, the working
folder, the log's data file, and the Bates prefixes of the productions.

Two modes. "platform" (the default): the documents come from a review
platform as a briefcase of PDFs plus an export log, and each PDF carries the
platform's document ID. "folder": the documents are PDFs and image files in
a folder, with no platform; register.py gives every file a control number,
and ocr.py reads the pages that have no text layer.
Nothing about a firm, a case, or a review platform is written into the
scripts; all of it comes from the settings file (see
references/review-settings.example.json).

Run every script as:  python3 -I -B <script>.py <review.json> [arguments]
(-I keeps a planted module in a document folder from being imported; -B keeps
__pycache__ out of the shared folder.)
"""
import collections
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

GUID = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
IMAGE_EXT = ('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.gif', '.bmp', '.webp')
DEFAULTS = {
    'mode': 'platform',
    'flags': [],             # extra yes/no flags a row may carry, e.g. ["Hot", "Possibly privileged"]
    'stop_flag': '',         # a flag that means: stop reading the document and tell the attorney
    'issue_tags': [],        # when not empty, the only issue tags a row may carry
    'witness_tags': [],      # when not empty, the only witness tags a row may carry
    'witness_label': 'Witnesses',
    'control_prefix': 'DOC-',
    'control_digits': 6,
    'ocr_min_chars': 40,     # a page with fewer characters of text is sent to OCR
    'ocr_language': 'eng',
    'time_zone': 'UTC',      # the zone in which message times are shown, e.g. America/Chicago; they are stored in UTC
    'counsel_addresses': [], # addresses, domains, or names; a message to or from one is set aside unread (messages.py)
    'counsel_aside_copies': True,  # keep an attorney-only copy of each set-aside message under <work_dir>/aside/, never indexed or searched
    'counsel_release': 'none',  # 'attachments': the attorney releases the attachments of set-aside messages for review; the messages stay aside
    'skip_files': r'(?i)(^|/)(thumbs\.db|desktop\.ini|\.ds_store|~\$[^/]*|\.[^/]+)$',
    'pdf_folder': 'PDF',
    'native_folder': 'ORIGINALS',
    'doc_id_regex': GUID,
    'export_columns': {'id': 'Doc Id', 'title': 'Title', 'ext': 'Extension', 'date': 'Master Date'},
    'codes': {'yes': 'Hot', 'no': 'Not'},
    'code_label': 'Hot Doc',
    'title_cap': 80,
    'slip_sheet_phrases': ['Document Produced in Native Format', 'No Images Produced', 'File Provided Natively',
                           'Document Produced As Native', 'Produced in Native'],
    'keywords': {},
    'boilerplate': [],
    'bates': [],
    'platform_bates_footer': '',
    'family_exempt': r'(?i)^chart data|logo|signature (block|graphic)|blank page',
    'chronology': '02-chronology.md',
    'clean_copies': 'key-documents',
    'doc_link': '',
    'about': [],
    'upload': {},            # platform mode: how the log's coding goes back to the platform (upload.py)
}
ILLEGAL = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')


def die(msg):
    print('STOP: ' + msg)
    sys.exit(1)


def norm(s):
    """Collapse whitespace; used for every text comparison."""
    return re.sub(r'\s+', ' ', s or '').strip()


class Source:
    """A briefcase: a zip file or an extracted folder. Names use forward slashes."""

    def __init__(self, path):
        if not os.path.exists(path):
            die('briefcase not found: ' + path)
        self.path = path
        self.zip = zipfile.ZipFile(path) if os.path.isfile(path) else None

    def names(self):
        if self.zip:
            return [n for n in self.zip.namelist() if not n.endswith('/')]
        out = []
        for d, _, fs in os.walk(self.path):
            for f in fs:
                out.append(os.path.relpath(os.path.join(d, f), self.path).replace(os.sep, '/'))
        return sorted(out)

    def read(self, name):
        if self.zip:
            return self.zip.read(name)
        with open(os.path.join(self.path, name), 'rb') as fh:
            return fh.read()

    def size(self, name):
        return self.zip.getinfo(name).file_size if self.zip else os.path.getsize(os.path.join(self.path, name))

    def sha256(self, name):
        """A file's fingerprint, read in pieces so a large file does not fill memory."""
        h = hashlib.sha256()
        fh = self.zip.open(name) if self.zip else open(os.path.join(self.path, name), 'rb')
        with fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()


class Review:
    def __init__(self, settings_path):
        if not os.path.isfile(settings_path):
            die('settings file not found: ' + settings_path)
        cfg = dict(DEFAULTS)
        cfg.update(json.load(open(settings_path, encoding='utf-8')))
        for k in ('export_columns', 'codes'):
            merged = dict(DEFAULTS[k])
            merged.update(cfg.get(k) or {})
            cfg[k] = merged
        self.cfg = cfg
        self.settings_path = os.path.abspath(settings_path)
        self.folder_mode = cfg['mode'] == 'folder'
        if cfg['mode'] not in ('platform', 'folder'):
            die('"mode" in the settings file must be "platform" or "folder"')
        if self.folder_mode:  # the whole source folder is the set; there is no PDF subfolder and no export log
            cfg['briefcase'] = cfg.get('source_folder') or cfg.get('briefcase')
            cfg['pdf_folder'] = ''
            cfg['export_log'] = ''
        for k in ('work_dir', 'briefcase', 'data_file'):
            if not cfg.get(k):
                die('settings file lacks "%s"' % k)
        self.work_dir = self.p(cfg['work_dir'])
        os.makedirs(os.path.join(self.work_dir, 'text'), exist_ok=True)
        self.YES, self.NO = cfg['codes']['yes'], cfg['codes']['no']
        pre = sorted((b['prefix'] for b in cfg['bates']), key=len, reverse=True)
        self.bates_rx = re.compile(r'(?<![A-Za-z0-9])(%s)[ _]?(\d{3,9})(?!\d)' % '|'.join(map(re.escape, pre))) if pre else None
        self.id_rx = re.compile(cfg['doc_id_regex'], re.I)
        self._index = None
        self._text = {}
        self._manifest = None

    # ---- paths -------------------------------------------------------------
    def p(self, path):
        """Expand ~ and make a path relative to the settings file absolute."""
        path = os.path.expanduser(path)
        return path if os.path.isabs(path) else os.path.normpath(os.path.join(os.path.dirname(self.settings_path), path))

    def work(self, *parts):
        return os.path.join(self.work_dir, *parts)

    def case(self, *parts):
        if not self.cfg.get('case_folder'):
            die('settings file lacks "case_folder"')
        return os.path.join(self.p(self.cfg['case_folder']), *parts)

    def source(self, clean=False):
        key = 'clean_briefcase' if clean and self.cfg.get('clean_briefcase') else 'briefcase'
        return Source(self.p(self.cfg[key]))

    # ---- Bates numbers -----------------------------------------------------
    def bates_all(self, text):
        """Every Bates number in a text, in order, as (prefix, number)."""
        if not self.bates_rx:
            return []
        return [(a, int(b)) for a, b in self.bates_rx.findall(text or '')]

    def bates_fmt(self, b):
        if not b:
            return ''
        for spec in self.cfg['bates']:
            if spec['prefix'] == b[0]:
                return '%s%s%0*d' % (b[0], spec.get('sep', ''), int(spec.get('digits', 6)), b[1])
        return '%s %d' % tuple(b)

    def bates_parse(self, s):
        m = self.bates_all(s)
        return m[0] if m else None

    # ---- index and text ----------------------------------------------------
    def index(self):
        if self._index is None:
            path = self.work('index.json')
            self._index = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
        return self._index

    def save_index(self):
        json.dump(self._index, open(self.work('index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    def pages(self, fn):
        """The text of one document, one string per page: the text layer, or the OCR text for a page ocr.py has read."""
        key = self.index()[fn]['key']
        pages = self.layer_pages(fn)
        ocr = self.work('ocr', key + '.json')
        if os.path.exists(ocr):
            for n, page in json.load(open(ocr, encoding='utf-8')).items():
                if 1 <= int(n) <= len(pages) and len(norm(page['text'])) > len(norm(pages[int(n) - 1])):  # a short but real text layer is kept
                    pages[int(n) - 1] = page['text']
        return pages

    def layer_pages(self, fn):
        """The text layer alone, one string per page, without any OCR text."""
        return json.load(open(self.work('text', self.index()[fn]['key'] + '.json'), encoding='utf-8'))

    def manifest(self):
        """What messages.py took out of the email files: {'sources': {...}, 'items': {...}}."""
        if self._manifest is None:
            path = self.work('messages.json')
            self._manifest = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'sources': {}, 'items': {}}
        return self._manifest

    def items(self):
        """Everything to be numbered, in order: each file, and after each email its attachments."""
        return Items(self)

    def read_doc(self, fn):
        """The bytes of a document as it was indexed: the PDF made from a message, an extracted attachment, or the source file."""
        f = self.index().get(fn, {})
        if f.get('conv'):
            with open(self.work(f['conv']), 'rb') as fh:
                return fh.read()
        if not hasattr(self, '_items'):
            self._items = self.items() if self.folder_mode else self.source()
        return self._items.read(fn)

    def doc_files(self):
        """Names in the source that belong to the set (junk files and the working folder left out)."""
        src = self.source()
        skip = re.compile(self.cfg['skip_files'])
        folder = self.cfg['pdf_folder'].strip('/')
        names = [n for n in src.names() if not skip.search(n) and (not folder or n.startswith(folder + '/'))]
        if not src.zip:  # a working folder inside the source folder is not part of the set
            inside = os.path.relpath(self.work_dir, src.path).replace(os.sep, '/')
            if not inside.startswith('..'):
                names = [n for n in names if not (n + '/').startswith(inside.rstrip('/') + '/')]
        return src, names

    def text(self, fn):
        if fn not in self._text:
            self._text[fn] = norm(' '.join(self.pages(fn)))
        return self._text[fn]

    def docs(self):
        """Indexed documents that have a text layer file."""
        return [fn for fn, f in self.index().items() if f.get('key')]

    def by_bates(self):
        ix = self.index()
        return sorted((fn for fn in self.docs() if ix[fn].get('bates')), key=lambda fn: tuple(ix[fn]['bates']))

    def find(self, ref):
        """A document by Doc Id, Bates number, or file name. Returns the index key."""
        ix = self.index()
        if ref in ix:
            return ix[ref].get('fn', ref) and ref
        low = ref.lower()
        hits = [fn for fn, f in ix.items() if (f.get('docid') or '').lower() == low]
        if not hits:
            b = self.bates_parse(ref)
            if b:
                hits = [fn for fn, f in ix.items() if f.get('bates') and tuple(f['bates']) == b]
        if len(hits) != 1:
            die('%s matches %d documents in the index' % (ref, len(hits)))
        return hits[0]

    def label(self, fn):
        f = self.index()[fn]
        return self.bates_fmt(f.get('bates')) or (f.get('docid') if self.folder_mode else '') or f.get('stem', fn)[:40]

    # ---- the log's data file -----------------------------------------------
    def rows(self):
        path = self.p(self.cfg['data_file'])
        return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else []

    def save_rows(self, rows, label):
        """Write the data file, after saving the prior version under backups/."""
        path = self.p(self.cfg['data_file'])
        ids = [r['docid'] for r in rows]
        if len(ids) != len(set(ids)):
            die('duplicate Doc Ids in the log; nothing was saved')
        if os.path.exists(path):
            os.makedirs(self.work('backups'), exist_ok=True)
            stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
            shutil.copy2(path, self.work('backups', '%s_before-%s.json' % (stamp, re.sub(r'[^A-Za-z0-9-]+', '-', label)[:50])))
        json.dump(rows, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    def coding(self):
        """Doc Id (lower case) -> log row."""
        return {r['docid'].lower(): r for r in self.rows()}

    def code_of(self, fn, coding=None):
        coding = self.coding() if coding is None else coding
        r = coding.get((self.index()[fn].get('docid') or '').lower())
        return r['hot'] if r else 'UNREVIEWED'

    # ---- the platform's export log -----------------------------------------
    def export_rows(self):
        """The export log as a list of dicts keyed by its column titles."""
        path = self.cfg.get('export_log')
        if not path:
            return []
        import openpyxl
        path = self.p(path)
        raw = open(path, 'rb').read()
        if path.lower().endswith('.zip'):
            z = zipfile.ZipFile(io.BytesIO(raw))
            raw = z.read([n for n in z.namelist() if n.lower().endswith('.xlsx')][0])
        ws = openpyxl.load_workbook(io.BytesIO(raw), read_only=True).worksheets[0]
        it = ws.iter_rows(values_only=True)
        head = [str(h) if h is not None else '' for h in next(it)]
        return [dict(zip(head, r)) for r in it if r and r[0]]


class Items:
    """Folder mode's set: the source files plus what messages.py extracted from the email files among them."""

    def __init__(self, rv):
        self.rv = rv
        self.src, files = rv.doc_files()
        man = rv.manifest()
        self.info, self.names, self.containers = man['items'], [], []
        for f in sorted(files, key=natural):
            s = man['sources'].get(f)
            if s and not s.get('error'):
                self.names.extend(s['items'])
                if s.get('container'):
                    self.containers.append((f, len(s['items'])))
            else:
                self.names.append(f)

    def read(self, name):
        rec = self.info.get(name)
        if rec is None:
            return self.src.read(name)
        if not rec.get('file'):
            raise ValueError('nothing was extracted for ' + name)
        with open(self.rv.work(rec['file']), 'rb') as fh:
            return fh.read()

    def sha256(self, name):
        rec = self.info.get(name)
        return rec['sha256'] if rec else self.src.sha256(name)

    def stat(self, name):
        """(size, modified time); the time is 0 when it is not known, which means: do not trust a remembered fingerprint."""
        rec = self.info.get(name)
        if rec:
            return rec['size'], 0
        if self.src.zip:
            return self.src.size(name), 0
        st = os.stat(os.path.join(self.src.path, name))
        return st.st_size, int(st.st_mtime)


def local_time(rv, utc_iso):
    """A stored UTC time shown in the settings' time zone, e.g. '2030-02-01 14:05 CST'."""
    if not utc_iso:
        return ''
    d = datetime.datetime.strptime(utc_iso, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    zone = rv.cfg['time_zone']
    if zone and zone.upper() != 'UTC':
        try:
            import zoneinfo
            d = d.astimezone(zoneinfo.ZoneInfo(zone))
        except Exception:
            die('"time_zone" in the settings file is not a zone this computer knows: %s (use a name like America/Chicago)' % zone)
    return d.strftime('%Y-%m-%d %H:%M ') + (d.tzname() or 'UTC')


def row_label(r):
    """How a log row is named in reports: its first Bates number, or its document number when it has none."""
    b = (r.get('bates') or '').split('–')[0]
    return b if b and not b.startswith('(') else r['docid']


def natural(s):
    """Sort key that puts file2 before file10."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]


def strip_stamps(rv, s):
    """Remove Doc Ids, Bates numbers, and the settings' boilerplate before comparing texts."""
    s = rv.id_rx.sub(' ', s)
    if rv.bates_rx:
        s = rv.bates_rx.sub(' ', s)
    for pat in rv.cfg['boilerplate']:
        s = re.sub(pat, ' ', s, flags=re.I | re.S)
    return s


def is_email_text(first_page):
    h = (first_page or '')[:900]
    return bool(re.search(r'\bFrom:', h) and re.search(r'\b(To|Sent|Date):', h) and re.search(r'Subje', h))


def open_review(argv=None):
    argv = sys.argv if argv is None else argv
    if len(argv) < 2:
        die('usage: python3 -I -B %s <review.json> ...' % os.path.basename(argv[0]))
    return Review(argv[1]), argv[2:]
