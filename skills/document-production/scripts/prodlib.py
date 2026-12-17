#!/usr/bin/env python3
"""Shared helpers for the document-production scripts.

Every script takes the path of a production settings file (production.json) as
its first argument. That file points to the settings file of the review the
production starts from (review.json, written for the production-review skill
in folder mode). The review supplies the document numbers, the families, the
text, the counsel screen, and the coding log; nothing is inventoried twice.

These scripts use the production-review skill's own library and do not carry
a copy of it. Both skills ship in the same plugin, side by side.

Run every script as:  python3 -I -B <script>.py <production.json> [arguments]

What these scripts record, and what they never do. They record what Claude
proposed and what the attorney decided, with the attorney's name, the date,
and how the decision was given. A proposal is never treated as a decision.
No script sends a production to anyone.
"""
import datetime
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REVIEW_SCRIPTS = os.path.normpath(os.path.join(HERE, '..', '..', 'production-review', 'scripts'))
if not os.path.isfile(os.path.join(REVIEW_SCRIPTS, 'prlib.py')):
    print('STOP: the production-review skill was not found beside this one (%s). The document-production scripts need its library.' % REVIEW_SCRIPTS)
    sys.exit(1)
sys.path.insert(0, HERE)
sys.path.insert(1, REVIEW_SCRIPTS)
import prlib  # noqa: E402

ACTIONS = ('Produce', 'Redact', 'Withhold', 'Not Responsive')
CLEARABLE = (2, 3, 4, 5, 8, 9, 10)
LEFT_OUT_HEADING = 'Left out of a produced family'   # the gate checks an attorney's clearance can resolve; the others need a decision or a redaction step
PRODUCED = ('Produce', 'Redact')
DEFAULTS = {
    'attorneys': [],                      # the only names whose decisions and clearances are accepted
    'privilege_terms': ['attorney-client', 'work product'],
    'counsel_terms': [],                  # names, addresses, or domains of counsel, added to the review's counsel list
    'privilege_types': ['Attorney-client', 'Work product', 'Other'],
    'excused_categories': ['Post-complaint communications with litigation counsel'],
    'redaction_reasons': ['Privilege', 'Personal identifier'],
    'identifier_kinds': ['ssn', 'card', 'account'],   # what the gate looks for in documents to be produced
    'passage_min_chars': 40,              # an approved passage (a standard footer, say) must be at least this long
    'designations': ['CONFIDENTIAL', 'HIGHLY CONFIDENTIAL'],   # set these to the protective order's exact words
    'rulings_file': '',
    'cleared_heading': 'Cleared for production',
    'bates_prefix': '',
    'bates_digits': 6,
    'bates_start': 1,
    'volume': '',
    'load_files': False,
}


class Production:
    def __init__(self, settings_path):
        if not os.path.isfile(settings_path):
            prlib.die('production settings file not found: ' + settings_path)
        cfg = dict(DEFAULTS)
        cfg.update(json.load(open(settings_path, encoding='utf-8')))
        self.cfg, self.settings_path = cfg, os.path.abspath(settings_path)
        for k in ('review', 'work_dir', 'rulings_file'):
            if not cfg.get(k):
                prlib.die('production settings file lacks "%s"' % k)
        if not cfg['attorneys']:
            prlib.die('production settings file lists no "attorneys"; name the attorney(s) whose decisions these scripts may record')
        self.rv = prlib.Review(self.p(cfg['review']))
        if not self.rv.folder_mode:
            prlib.die('the review must be in folder mode; a firm that hosts its documents on a platform produces from the platform')
        self.work_dir = self.p(cfg['work_dir'])
        os.makedirs(self.work_dir, exist_ok=True)
        self._dec = None

    def p(self, path):
        path = os.path.expanduser(path)
        return path if os.path.isabs(path) else os.path.normpath(os.path.join(os.path.dirname(self.settings_path), path))

    def work(self, *parts):
        return os.path.join(self.work_dir, *parts)

    # ---- the documents, as the review numbered them ------------------------
    def docs(self):
        """Document number -> (index key, index entry), for every numbered document."""
        return {f['docid']: (fn, f) for fn, f in self.rv.index().items() if f.get('docid')}

    def doc_ids(self):
        return sorted(self.docs())

    def find(self, ref):
        return self.rv.index()[self.rv.find(ref)]['docid']

    def review_rows(self):
        return {r['docid']: r for r in self.rv.rows()}

    def text(self, fn):
        """A document's searchable text in lower case ('' when the scripts have none)."""
        return self.rv.text(fn).lower() if self.rv.index()[fn].get('key') else ''

    def families(self):
        """Family head -> its members' numbers (the head is not in the list)."""
        fam = {}
        for d, (fn, f) in self.docs().items():
            if f.get('parent'):
                fam.setdefault(f['parent'], []).append(d)
        return {k: sorted(v) for k, v in fam.items()}

    def marks(self, docid, rows=None):
        """Why a document may not be produced without the attorney's clearance. Empty when nothing restricts it."""
        fn, f = self.docs()[docid]
        r = (rows if rows is not None else self.review_rows()).get(docid) or {}
        out = []
        stop = self.rv.cfg['stop_flag']
        if stop and stop in [t.strip() for t in (r.get('flags') or '').split(';')]:
            out.append('flagged "%s" in the review' % stop)
        if f.get('aside'):
            out.append('set aside by the counsel screen')
        if f.get('released') or r.get('caution'):
            out.append('privilege caution (attached to a message the counsel screen set aside)')
        return out

    def counsel_terms(self):
        return sorted({t.lower().strip() for t in list(self.rv.cfg['counsel_addresses']) + list(self.cfg['counsel_terms']) if t.strip()})

    def privilege_terms(self):
        return sorted({t.lower().strip() for t in self.cfg['privilege_terms'] if t.strip()})

    # ---- decisions ---------------------------------------------------------
    def decisions(self):
        if self._dec is None:
            path = self.work('decisions.json')
            self._dec = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
        return self._dec

    def save_decisions(self, label):
        path = self.work('decisions.json')
        if os.path.exists(path):
            os.makedirs(self.work('backups'), exist_ok=True)
            stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
            shutil.copy2(path, self.work('backups', 'decisions_%s_before-%s.json' % (stamp, re.sub(r'[^A-Za-z0-9-]+', '-', label)[:40])))
        json.dump(self._dec, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    def decision(self, docid):
        return (self.decisions().get(docid) or {}).get('decision') or {}

    def action(self, docid):
        return self.decision(docid).get('action', '')

    def cleared_in_rulings(self):
        """Document numbers listed under the rulings file's "Cleared for production" heading."""
        path = self.p(self.cfg['rulings_file'])
        if not os.path.exists(path):
            return set()
        text = open(path, encoding='utf-8').read()
        m = re.search(r'^#+\s*%s\s*$(.*?)(?=^#+\s|\Z)' % re.escape(self.cfg['cleared_heading']), text, re.M | re.S | re.I)
        if not m:
            return set()
        pre = re.escape(self.rv.cfg['control_prefix'])
        return set(re.findall(r'%s\d+' % pre, m.group(1)))

    def add_cleared_lines(self, lines, heading=None):
        """Write each line under a heading of the rulings file ("Cleared for production" unless another is given). lines: (number, reason, attorney, date)."""
        heading = heading or self.cfg['cleared_heading']
        path = self.p(self.cfg['rulings_file'])
        text = open(path, encoding='utf-8').read() if os.path.exists(path) else '# Production rulings\n'
        new = ''.join('- %s: %s (%s, %s)\n' % l for l in lines)
        m = re.search(r'^#+\s*%s\s*$' % re.escape(heading), text, re.M | re.I)
        if not m:
            text = text.rstrip('\n') + '\n\n## %s\n\n%s' % (heading, new)
        else:
            nxt = re.search(r'^#+\s', text[m.end():], re.M)
            cut = m.end() + nxt.start() if nxt else len(text)
            text = text[:cut].rstrip('\n') + '\n' + new + ('\n' + text[cut:] if nxt else '')
        if os.path.exists(path):
            os.makedirs(self.work('backups'), exist_ok=True)
            shutil.copy2(path, self.work('backups', 'rulings_%s.md' % datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')))
        open(path, 'w', encoding='utf-8', newline='\n').write(text)

    def passages(self):
        """Passages the attorney approved as harmless (a standard confidentiality footer, say); the gate ignores exactly these words."""
        return self.decisions().get('_passages', [])

    def redactions(self):
        path = self.work('redactions.json')
        return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}

    def save_redactions(self, red):
        path = self.work('redactions.json')
        if os.path.exists(path):
            os.makedirs(self.work('backups'), exist_ok=True)
            shutil.copy2(path, self.work('backups', 'redactions_%s.json' % datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')))
        json.dump(red, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    def file_of(self, docid):
        """The path on disk of the file a person would open to look at a document ('' when there is none)."""
        fn, f = self.docs()[docid]
        if f.get('aside_file'):  # the attorney-only copy of a document the counsel screen set aside
            return self.rv.work(f['aside_file'])
        if f.get('conv'):
            return self.rv.work(f['conv'])
        rec = self.rv.manifest()['items'].get(fn)
        if rec:
            return self.rv.work(rec['file']) if rec.get('file') else ''
        src = self.rv.source()
        return '' if src.zip else os.path.join(src.path, fn)

    def produced_pages(self, docid):
        """The text that would be produced, page by page: the redacted file's text once it is built, else the document's own. Second value: is it the redacted file?"""
        fn, f = self.docs()[docid]
        path = self.work('redacted', docid + '.pdf')
        recs = self.redactions().get(docid, [])
        done = [r for r in recs if r.get('status') == 'approved']
        if self.action(docid) == 'Redact' and done and all(r.get('applied') for r in done) and os.path.exists(path):
            import subprocess
            t = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, timeout=180).stdout.split('\f')
            return [p for p in t[:int(f.get('pages') or len(t))]], True
        return (self.rv.pages(fn) if f.get('key') else []), False

    def cleared(self, docid, in_rulings=None, issue=None):
        """Has the attorney cleared this document? With issue=(check number, reason text), has the attorney cleared that very issue?

        A clearance is recorded with the attorney's name and date and listed in the rulings file. It resolves the issues the gate
        had shown for the document when the attorney cleared it, and stays resolved on every later run. An issue the gate finds
        afterward is new and is shown again."""
        rec = (self.decisions().get(docid) or {}).get('cleared')
        listed = docid in (self.cleared_in_rulings() if in_rulings is None else in_rulings)
        if not (rec and listed):
            return False
        if issue is None or rec.get('issues') is None:   # an early clearance that named no issues covers the document
            return True
        return [issue[0], issue[1]] in rec['issues']


def check_attorney(pd, batch):
    """A batch of decisions or clearances must say which attorney decided, when, and how the decision was given."""
    who, when, how = batch.get('attorney', ''), batch.get('date', ''), batch.get('source', '')
    if who not in pd.cfg['attorneys']:
        prlib.die('"%s" is not one of the attorneys named in the production settings (%s). Nothing was saved.' % (who, ', '.join(pd.cfg['attorneys'])))
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', when):
        prlib.die('the batch needs the date of the attorney\'s decision as YYYY-MM-DD. Nothing was saved.')
    if len(how.strip()) < 8:
        prlib.die('the batch needs "source": how the attorney gave the decision (for example "chat with the attorney, 2030-02-10" or "marked-up decision sheet"). Nothing was saved.')
    return {'attorney': who, 'date': when, 'source': how.strip()}


def open_production(argv=None):
    argv = sys.argv if argv is None else argv
    if len(argv) < 2:
        prlib.die('usage: python3 -I -B %s <production.json> ...' % os.path.basename(argv[0]))
    return Production(argv[1]), argv[2:]
