#!/usr/bin/env python3
"""Build the file that returns the log's coding to the review platform.

Usage:
  python3 -I -B upload.py <review.json> check
  python3 -I -B upload.py <review.json> build
  python3 -I -B upload.py <review.json> build --only <Bates or document IDs, separated by commas>

Platform mode only. Nothing is sent: the attorney imports the file, or sends
it to the platform's support desk. Everything about the platform comes from
the "upload" block of the settings file (see
references/review-settings.example.json, which holds Lexbe's values).

check  Reads the log's data file and a fresh export from the platform, and
       reports what the upload would do in each column: how many values
       change, how many are kept as they are, and how many would be cleared.
       It stops, and says why, when the export lacks a column the upload
       would write, when a log row is not in the export, when a value is
       longer than the platform allows, or when a column is one the settings
       say must never be written. Writes nothing.
build  The same checks, then writes the upload workbook and saves a copy of
       the export under <work_dir>/backups/ as the restore point. With
       --only, the workbook holds just the documents named and "_TEST" is
       added to its name: the few rows to try on the platform before the
       full update.

Why a fresh export. On a platform where a blank cell clears the field
("blank_clears": true), every row of every column must be filled, so a value
the review does not change is copied from the export. Export the set again,
with the document ID and every column the upload writes showing, immediately
before building: coding entered on the platform after the export would be
overwritten with the older value.

The upload block:
  "file"               where to write the upload workbook
  "export"             the fresh export (.xlsx, or a .zip holding one)
  "name_must_end"      a required ending for the file name, e.g. ".multidocupdate.xlsx"
  "blank_clears"       true when a blank cell clears the field on the platform
  "time_zone"          the zone every uploaded time is written in (e.g. "UTC")
  "platform_time_zone" the zone the platform's own times are in; a production
                       stored in another zone names it in its "bates" entry
                       as "platform_time_zone"
  "date_format"        the cell format for dates, e.g. "mm/dd/yyyy hh:mm:ss"
  "date_only_zone"     set this when the platform's export shows a date that
                       was entered without a time as midnight in some zone
                       (in a UTC export, midnight Central reads 05:00:00 or
                       06:00:00). Such a value is a date with no time: it is
                       compared by its day in that zone and written back at
                       00:00:00, so that it does not display as 5:00 AM.
  "undated"            "keep" (the default): an undated row leaves the
                       platform's date as it is; "clear": it clears the date
  "comment_label"      what precedes a follow-up added to an existing comment
  "read_only"          columns the platform will not accept
  "never_write"        columns the firm has ruled must not be written
  "columns"            what to write, in order. Each has "to" (the platform's
                       exact column title), "from" (title, date, code, follow,
                       issues, wit, basis, notes, or any other key of a log
                       row), and optionally "limit" (characters), "mode"
                       ("append": add after the platform's existing text;
                       "tags": a list separated by semicolons), "yes"/"no"
                       (the values a checkbox takes), "clear_when_empty", and,
                       for a tags column, "merge": the platform's existing
                       checkbox columns to carry into the tag list, each with
                       the tag (or tags, separated by semicolons) a checked
                       box adds; "" for a checkbox deliberately not carried.
                       The export must show every checkbox named.

Dates. The log's date is a day in the settings' "time_zone" (the review's
zone), with an optional time ("mtime", HH:MM) in the same zone. Where the
platform's date is the same day, its value is kept with its time of day, so
documents of the same day keep their order. Where the review set a different
day, that day is written (at 00:00:00 when the row has no time). Times are
converted to the upload's zone. A date-only value is never shifted.

Text. Braces around a caution ({verify}) become parentheses, because the log's
working markers are not for the platform. Nothing is shortened: a value over
its limit stops the run so that a person shortens it.
"""
import collections
import datetime
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prlib

FROM_KEYS = {'date': 'mdate', 'code': 'hot'}
EMPTY = re.compile(r'^(\(none[^)]*\)|—|–|-|none\.?|n/a)$', re.I)
DATE_FORMS = ('%m/%d/%Y %H:%M:%S', '%m/%d/%Y %I:%M:%S %p', '%m/%d/%Y %H:%M', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d')


def zone(name, what):
    if not name or name.upper() == 'UTC':
        return datetime.timezone.utc
    try:
        import zoneinfo
        return zoneinfo.ZoneInfo(name)
    except Exception:
        prlib.die('%s is not a zone this computer knows: %s (use a name like America/Chicago)' % (what, name))


def clean(s):
    """A log value as the platform should receive it."""
    s = prlib.ILLEGAL.sub('', str(s or '')).strip()
    s = re.sub(r'\{([^{}]*)\}', r'(\1)', s)
    return '' if EMPTY.match(s) else s


def as_date(v, where):
    """An export cell as a datetime, or None when it is blank."""
    if v is None or v == '':
        return None
    if isinstance(v, datetime.datetime):
        return v.replace(tzinfo=None)
    if isinstance(v, datetime.date):
        return datetime.datetime(v.year, v.month, v.day)
    for form in DATE_FORMS:
        try:
            return datetime.datetime.strptime(str(v).strip(), form)
        except ValueError:
            pass
    prlib.die('the export holds a date this script cannot read (%s): %r' % (where, v))


def shift(d, src, dst):
    """A time moved from one zone to another. A date-only value (midnight) is never shifted."""
    if d is None or src == dst or (d.hour, d.minute, d.second) == (0, 0, 0):
        return d
    return d.replace(tzinfo=src).astimezone(dst).replace(tzinfo=None)


class Plan:
    def __init__(self, rv):
        if rv.folder_mode:
            prlib.die('a folder-mode review has no platform to upload to; the log is the result')
        up = rv.cfg.get('upload') or {}
        for k in ('file', 'export', 'columns', 'time_zone', 'platform_time_zone'):
            if not up.get(k):
                prlib.die('the settings file\'s "upload" block lacks "%s" (see references/review-settings.example.json)' % k)
        self.rv, self.up = rv, up
        self.id_col = rv.cfg['export_columns']['id']
        self.out = rv.p(up['file'])
        end = up.get('name_must_end', '')
        if end and not self.out.lower().endswith(end.lower()):
            prlib.die('the upload file\'s name must end in %s: %s' % (end, os.path.basename(self.out)))
        self.blank_clears = bool(up.get('blank_clears', True))
        self.undated = up.get('undated', 'keep')
        if self.undated not in ('clear', 'keep'):
            prlib.die('"undated" in the upload block must be "clear" or "keep"')
        self.fmt = up.get('date_format', 'mm/dd/yyyy hh:mm:ss')
        self.rz = zone(rv.cfg['time_zone'], '"time_zone" in the settings file')
        self.uz = zone(up['time_zone'], '"time_zone" in the upload block')
        self.pz = zone(up['platform_time_zone'], '"platform_time_zone" in the upload block')
        self.dz = zone(up['date_only_zone'], '"date_only_zone" in the upload block') if up.get('date_only_zone') else None
        self.pz_by_prefix = {b['prefix']: zone(b['platform_time_zone'], 'a "platform_time_zone" in "bates"')
                             for b in rv.cfg['bates'] if b.get('platform_time_zone')}
        self.cols = up['columns']
        barred = {c.lower(): 'read-only on the platform' for c in up.get('read_only', [])}
        barred.update({c.lower(): 'never to be written (the settings\' "never_write" list)' for c in up.get('never_write', [])})
        seen = set()
        for c in self.cols:
            if not c.get('to') or not c.get('from'):
                prlib.die('every entry in the upload block\'s "columns" needs "to" and "from"')
            low = c['to'].lower()
            if low in barred:
                prlib.die('the column "%s" is %s. Nothing was written.' % (c['to'], barred[low]))
            if low in seen or low == self.id_col.lower():
                prlib.die('the column "%s" is listed twice, or is the document ID column' % c['to'])
            seen.add(low)
        self.read_export()

    def read_export(self):
        import io
        import zipfile
        import openpyxl
        path = self.rv.p(self.up['export'])
        if not os.path.isfile(path):
            prlib.die('the fresh export was not found: ' + path)
        self.export_path = path
        raw = open(path, 'rb').read()
        if path.lower().endswith('.zip'):
            z = zipfile.ZipFile(io.BytesIO(raw))
            inner = [n for n in z.namelist() if n.lower().endswith('.xlsx')]
            if len(inner) != 1:
                prlib.die('the export zip must hold exactly one .xlsx file; it holds %d' % len(inner))
            raw = z.read(inner[0])
        ws = openpyxl.load_workbook(io.BytesIO(raw), read_only=True).worksheets[0]
        it = ws.iter_rows(values_only=True)
        head = [str(h) if h is not None else '' for h in next(it)]
        if self.id_col not in head:
            prlib.die('the export has no "%s" column. Export again with it showing: without it no row can be matched to its document.' % self.id_col)
        missing = [c['to'] for c in self.cols if c['to'] not in head]
        if missing:
            prlib.die('the export lacks %s: %s. Show every field the upload writes in the platform\'s layout and export again; '
                      'a field that does not exist yet must be created on the platform first. Column titles must match exactly.'
                      % ('this column' if len(missing) == 1 else 'these columns', ', '.join('"%s"' % m for m in missing)))
        self.titles = {h.strip().lower(): h for h in head if h}  # an export title may carry a stray space
        lost = sorted({k for c in self.cols for k in (c.get('merge') or {}) if k.strip().lower() not in self.titles})
        if lost:
            prlib.die('the export does not show %s to be merged into the tags: %s. Show them in the platform\'s layout and export again.'
                      % ('this checkbox' if len(lost) == 1 else 'these checkboxes', ', '.join('"%s"' % x for x in lost)))
        self.current = {}
        for r in it:
            row = dict(zip(head, r or ()))
            if row.get(self.id_col) in (None, ''):  # the document ID may be in any column of the export
                continue
            key = str(row[self.id_col]).strip().lower()
            if key in self.current:
                prlib.die('the export lists %s twice' % row[self.id_col])
            self.current[key] = row

    # ---- one cell ----------------------------------------------------------
    def date_cell(self, r, cur_raw, tally):
        cur = as_date(cur_raw, prlib.row_label(r))
        prefix = (self.rv.bates_parse(r.get('bates') or '') or ('',))[0]
        pz = self.pz_by_prefix.get(prefix, self.pz)
        day = r.get('mdate') or ''
        plain = False  # the platform's value is a date with no time
        if cur is not None:
            if (cur.hour, cur.minute, cur.second) == (0, 0, 0):
                plain = True
            elif self.dz is not None:
                there = cur.replace(tzinfo=self.pz).astimezone(self.dz)
                if (there.hour, there.minute, there.second) == (0, 0, 0):  # midnight in the date-only zone, as the export shows it
                    cur, plain = datetime.datetime(there.year, there.month, there.day), True
                    self.plain_fixed += 1
            if not plain and (cur.minute, cur.second) == (0, 0):
                self.on_the_hour.append('%s (%s)' % (prlib.row_label(r), cur.strftime('%m/%d/%Y %H:%M:%S')))
        if not day:
            if self.undated == 'keep' or cur is None:
                tally['undated; the platform has no date' if cur is None else 'undated; the platform\'s date kept'] += 1
                return cur if plain else shift(cur, pz, self.uz)
            tally['CLEARED: undated in the log, and the platform has a date'] += 1
            self.cleared.append('%s (the platform has %s)' % (prlib.row_label(r), cur.strftime('%m/%d/%Y')))
            return None
        d = datetime.date.fromisoformat(day)
        if r.get('mtime'):
            hh, mm = (int(x) for x in r['mtime'].split(':')[:2])
            new = shift(datetime.datetime(d.year, d.month, d.day, hh, mm).replace(second=1), self.rz, self.uz).replace(second=0)
            was = None if plain else shift(cur, pz, self.uz)
            if was is not None and was.replace(second=0, microsecond=0) == new:  # the same minute: keep the platform's value, seconds and all
                tally['kept: the same time as the platform\'s'] += 1
                return was
            tally['written with the log\'s time'] += 1
            return new
        if cur is not None and plain:
            if d == cur.date():
                tally['kept: the same day as the platform\'s (a date with no time)'] += 1
                return cur
        elif cur is not None and d in (cur.date(), shift(cur, pz, self.rz).date()):
            tally['kept: the same day as the platform\'s, with its time of day'] += 1
            return shift(cur, pz, self.uz)
        tally['changed to the log\'s date' if cur is not None else 'added: the platform had no date'] += 1
        return datetime.datetime(d.year, d.month, d.day)

    def cell(self, c, r, cur_row, tally):
        cur_raw = cur_row.get(c['to'])
        key = FROM_KEYS.get(c['from'], c['from'])
        if c['from'] == 'date':
            return self.date_cell(r, cur_raw, tally)
        cur = '' if cur_raw is None else str(cur_raw).strip()
        if c['from'] == 'code':
            v = {self.rv.YES: c.get('yes', 'Yes'), self.rv.NO: c.get('no', 'No')}.get(r.get('hot'))
            if v is None:
                self.unresolved.append('%s (%s)' % (prlib.row_label(r), r.get('hot')))
                tally['kept: the row is not coded yes or no'] += 1
                return cur
            tally['unchanged' if v == cur else 'changed'] += 1
            return v
        new = clean(r.get(key))
        mode = c.get('mode', '')
        if mode == 'tags':
            have = [t for t in (clean(x) for x in re.split(r';', new)) if t]
            merged = False
            for box, adds in (c.get('merge') or {}).items():
                if str(cur_row.get(self.titles[box.strip().lower()]) or '').strip().lower() != str(c.get('checked', 'Yes')).lower():
                    continue
                if not adds.strip():
                    self.not_carried[box.strip()] += 1
                    continue
                for t in (x.strip() for x in adds.split(';')):
                    if t and t.lower() not in (h.lower() for h in have):
                        have.append(t)
                        merged = True
            if merged:
                self.merged[c['to']] += 1
            new = '; '.join(have)
            for t in new.split('; '):
                if t:
                    self.tags[c['to']].add(t)
        if mode == 'append':
            if not new or new in cur:
                tally['kept: nothing to add' if cur else 'blank in both'] += 1
                return cur
            tally['added after the existing text' if cur else 'added'] += 1
            label = self.up.get('comment_label', '')
            return ('%s [%s%s]' % (cur, (label + ': ') if label else '', new)) if cur else new
        if not new:
            if cur and self.blank_clears and not c.get('clear_when_empty'):
                tally['kept: blank in the log, so the platform\'s value is repeated'] += 1
                return cur
            tally['CLEARED: blank in the log' if cur else 'blank in both'] += 1
            if cur:
                self.cleared.append('%s, %s' % (prlib.row_label(r), c['to']))
            return ''
        tally['unchanged' if new == cur else ('changed' if cur else 'added')] += 1
        return new

    # ---- the whole sheet ---------------------------------------------------
    def rows(self, only=None):
        log = self.rv.rows()
        if not log:
            prlib.die('the log is empty')
        if only:
            flat = lambda s: re.sub(r'[\s_]+', '', s).lower()
            want = {flat(x) for x in only}
            pick = [r for r in log if flat(r['docid']) in want or flat(prlib.row_label(r)) in want]
            found = {flat(r['docid']) for r in pick} | {flat(prlib.row_label(r)) for r in pick}
            lost = sorted(x for x in only if flat(x) not in found)
            if lost:
                prlib.die('not in the log: %s. Nothing was written.' % ', '.join(lost))
            log = pick
        self.partial = bool(only)
        absent = [prlib.row_label(r) for r in log if r['docid'].lower() not in self.current]
        if absent:
            prlib.die('%d log rows are not in the export (%s%s). Export the whole set again; a row that cannot be matched cannot be filled.'
                      % (len(absent), ', '.join(absent[:8]), ', …' if len(absent) > 8 else ''))
        self.tallies = collections.OrderedDict((c['to'], collections.Counter()) for c in self.cols)
        self.cleared, self.unresolved, self.over = [], [], []
        self.tags = collections.defaultdict(set)
        self.merged, self.not_carried = collections.Counter(), collections.Counter()
        self.plain_fixed, self.on_the_hour = 0, []
        out = []
        for r in log:
            cur = self.current[r['docid'].lower()]
            line = [str(cur[self.id_col]).strip()]
            for c in self.cols:
                v = self.cell(c, r, cur, self.tallies[c['to']])
                if isinstance(v, str) and c.get('limit') and len(v) > int(c['limit']):
                    self.over.append('%s, %s: %d characters (limit %d)' % (prlib.row_label(r), c['to'], len(v), int(c['limit'])))
                line.append(v if v != '' else None)
            out.append(line)
        self.extra = 0 if only else len(self.current) - len(log)
        return out

    def report(self, out):
        print('Upload plan: %d documents, %d columns besides "%s".' % (len(out), len(self.cols), self.id_col))
        print('Export read: %s (saved %s).' % (os.path.basename(self.export_path),
              datetime.datetime.fromtimestamp(os.path.getmtime(self.export_path)).strftime('%Y-%m-%d %H:%M')))
        if self.extra:
            print('%d documents in the export are not in the log and are left out of the upload.' % self.extra)
        for c in self.cols:
            print('\n%s  (from the log\'s %s%s)' % (c['to'], c['from'], ('; limit %s' % c['limit']) if c.get('limit') else ''))
            for k, n in self.tallies[c['to']].most_common():
                print('  %5d  %s' % (n, k))
            if c.get('merge'):
                print('  %5d  documents gain a tag from the platform\'s checkboxes (counted above as added or changed)' % self.merged[c['to']])
        if any(c['from'] == 'date' for c in self.cols):
            print('\nTimes are written in %s. The log\'s dates are days in %s.' % (self.up['time_zone'], self.rv.cfg['time_zone']))
            if self.plain_fixed:
                print('%d dates the export showed at midnight in %s are dates with no time; any that are kept are written back at 00:00:00.'
                      % (self.plain_fixed, self.up['date_only_zone']))
            if self.on_the_hour:
                print('%d of the platform\'s dates carry a time exactly on the hour. If the export shows a date entered without a time that way, '
                      'set "date_only_zone"; otherwise a kept date displays with that hour: %s%s'
                      % (len(self.on_the_hour), ', '.join(self.on_the_hour[:8]), ', …' if len(self.on_the_hour) > 8 else ''))
        if self.not_carried:
            print('\nChecked boxes the settings say not to carry into the tags: '
                  + '; '.join('%s (%d)' % kv for kv in sorted(self.not_carried.items())))
        if self.cleared:
            print('\nValues the upload would CLEAR (%d). Read these to the attorney before building:' % len(self.cleared))
            for x in self.cleared:
                print('  ' + x)
        if self.unresolved:
            print('\nRows not coded yes or no (%d); the platform\'s present value is repeated for each:' % len(self.unresolved))
            for x in self.unresolved:
                print('  ' + x)
        for col, tags in self.tags.items():
            inside = sorted((a, b) for a in tags for b in tags if a != b and a.lower() in b.lower())
            if inside:
                print('\n%s: a tag that sits inside another tag. A "contains" filter for the first also returns the second:' % col)
                for a, b in inside:
                    print('  "%s" is inside "%s"' % (a, b))
        if self.over:
            print('\nOver the platform\'s limit (%d). Shorten these in the log; nothing is cut by script:' % len(self.over))
            for x in self.over:
                print('  ' + x)

    def build(self, out):
        import openpyxl
        if self.over:
            prlib.die('%d values are over the platform\'s limit. Nothing was written.' % len(self.over))
        if self.partial:
            end = self.up.get('name_must_end') or os.path.splitext(self.out)[1]
            self.out = self.out[:len(self.out) - len(end)] + '_TEST' + self.out[len(self.out) - len(end):]
        if os.path.exists(self.out):
            prlib.die('the upload file already exists: %s. Move it aside or name a new file; an upload file is never rebuilt in place.' % self.out)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Sheet1'
        ws.append([self.id_col] + [c['to'] for c in self.cols])
        for line in out:
            ws.append([None] * len(line))
            n = ws.max_row
            for i, v in enumerate(line, 1):
                if v is None:
                    continue
                cell = ws.cell(row=n, column=i)
                if isinstance(v, datetime.datetime):
                    cell.value = v
                    cell.number_format = self.fmt
                else:
                    cell.value = str(v)
                    cell.data_type = 's'  # text always: a value that begins with "=" must not become a formula
                    if i == 1:
                        cell.number_format = '@'
        os.makedirs(os.path.dirname(self.out), exist_ok=True)
        wb.save(self.out)
        os.makedirs(self.rv.work('backups'), exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
        keep = self.rv.work('backups', '%s_export-before-upload%s' % (stamp, os.path.splitext(self.export_path)[1].lower()))
        shutil.copy2(self.export_path, keep)
        print('\nWrote %s: %d rows.' % (self.out, len(out)))
        print('Restore point (the export as it stood): %s' % keep)
        print('Nothing was sent. Test a few rows on the platform before the full update, and have the attorney look at them there.')


def main():
    rv, args = prlib.open_review()
    cmd = args[0] if args else ''
    if cmd not in ('check', 'build'):
        prlib.die('give a command: check or build')
    only = None
    if '--only' in args:
        i = args.index('--only')
        only = [x.strip() for x in ' '.join(args[i + 1:]).split(',') if x.strip()]
        if cmd != 'build' or not only:
            prlib.die('--only goes with build and needs at least one Bates number or document ID')
    plan = Plan(rv)
    out = plan.rows(only)
    plan.report(out)
    if cmd == 'build':
        plan.build(out)
    else:
        print('\nNothing was written. Run "build" after the attorney has heard this report.')


if __name__ == '__main__':
    main()
