# Document-production scripts

*The scripts behind the document-production skill: the settings, the decision sheet, the gate, redaction, the build, and the privilege log. `SKILL.md` says when to use each.*

Run each script as:

    python3 -I -B <script>.py <production.json> [arguments]

`production.json` points to the review's `review.json` (the production-review skill, folder mode). These scripts use that skill's library; the two skills ship side by side in the plugin, and the scripts stop with a message if the other is missing. They need `openpyxl`, `pypdf`, `reportlab`, `Pillow`, `pdftotext` and `pdftoppm` (poppler), and Tesseract with `pytesseract`. Nothing is ever sent anywhere.

| Script | What it does | When |
|---|---|---|
| `prodlib.py` | Shared helpers: the production settings, the review's documents and families, the decisions and redactions files with a backup before every write, clearances, approved passages | Used by the others |
| `decide.py` | `propose` records Claude's proposals; `sheet` writes the decision sheet for the attorney; `import` reads the saved sheet, prints a summary, and records it only with the confirmation code; `decide` and `clear` take a small correction given in conversation; `status` | Throughout |
| `redact.py` | `propose` and `find-identifiers` record proposed redactions; `preview` shows them outlined on the page; `apply` builds redacted PDFs from approved redactions; `verify` checks the built files | After the attorney decides which documents to redact |
| `gate.py` | Ten checks that must all pass before anything is built; writes `gate-report.md` | Before the build; after every change |
| `build.py` | `plan` says what would be built; `build` runs the gate again, requires an attorney's name and typed confirmation stating the Bates range, writes and stamps the production folder, then checks the built files | After the gate passes and the attorney signs off |
| `privlog.py` | Writes the privilege log from the attorney's decisions | After the decisions are recorded; again after any change |

## How the attorney decides

1. Claude reviews the documents first (production-review). A proposal is refused for a document that has no entry in the review's log.
2. Claude records proposals (`decide.py propose`, `redact.py propose`) and writes the sheet (`decide.py sheet`).
3. The attorney opens `decisions.xlsx`. The Decisions tab has eight columns, the first three frozen so the proposal stays in view: Document No. (a link that opens the file), Title, Proposed Action and Why (with any caution highlighted), Accept (Y), Or Your Decision, Privilege Type, Privilege Log Description (drafted by Claude for a proposed withholding; the attorney edits it, or picks an excused category), and Designation. For a message the counsel screen set aside, the link opens the attorney-only copy.
4. The four decisions are Produce, Redact, Withhold (privileged), and Not Responsive.
5. Other tabs: Stopped by the Gate (only after a gate run: the stopped documents, why, and a column for the attorney's reason to clear one); Redactions (Approve or Reject); Approved Passages; Recorded (read only).
6. The attorney saves the file where it is. `decide.py import` prints what would be recorded, with every departure from a proposal; Claude reads that to the attorney; `decide.py import --confirm <code>` records it. The code is tied to the saved file: if the sheet changes after the summary, the code no longer works.
7. The script keeps a dated copy of the sheet under `sheets/`, notes the "last modified by" name stored in the file, dates the decisions by the day the sheet was saved, and writes each clearance under "Cleared for production" in the rulings file.

`documents.md`, written beside the sheet, is the same list of links as a plain note, for anyone who would rather page through the files in a notes program such as Obsidian while filling in the sheet.

No script can prove who typed in a spreadsheet. These records are evidence of who decided, not a lock.

## Where things are kept

- `decisions.json`: proposals, decisions, clearances, and approved passages, keyed by the review's document numbers. They are not written into the review's coding log, so re-coding a document in the review cannot erase a production decision, and one review can feed more than one production.
- `redactions.json`: every proposed redaction with its number, page, place, reason, and status.
- `redacted/`: the redacted PDFs. `redaction-preview.pdf` and `redacted-pages.pdf` are for the attorney's eye.
- `gate-report.md`: the last gate run.

## Redaction

A page that carries a redaction is turned into a picture; the redaction is painted on the picture; the page in the new file is that picture with a fresh text layer read from it by OCR. The words under a redaction are not in the new file in any form. Other pages are copied without annotations, and the new file carries none of the original's properties, bookmarks, or attachments.

- Words are found from the text layer, or from OCR for scans and images. A word OCR misread cannot be found by its correct spelling; propose an area for handwriting and poor scans.
- Each place the words appear on a page is its own numbered redaction.
- The text of a redacted page is OCR text. In testing it was noticeably rougher than the original, and a word right beside a black box was misread. The picture of the page is unaffected.
- Native files (spreadsheets) cannot be redacted here.

## The build

- **Order and numbers.** Documents are produced in document order with each family together. Bates numbers run from `bates_start`; the script prints the number the next production should start at.
- **Stamps.** Bates number lower right, designation lower left, in the bottom margin. If anything is printed in that strip, the page is made 30 points taller and the stamp goes in the added strip, so nothing is covered. A rotated page is turned upright first.
- **Images** become PDF pages with a text layer read by OCR, placed on letter-size pages (turned sideways for a wide picture).
- **Native files** (anything the scripts cannot read, such as a spreadsheet) are copied to `NATIVES/` under their Bates number with a slip sheet in `PDF/`.
- **Emails** are produced as the plain PDF made in the review, which shows only the message: its header fields and its text.
- **Metadata.** `DATA/<volume>.csv`: ProdBeg, ProdEnd, ProdBegAtt, ProdEndAtt, AttachmentCount, Custodian, From, To, CC, BCC, EmailSubject, DateSent, TimeSent, TimeZoneUsed (UTC), FileName, FileExt, DocType, PgCount, HashValue (MD5 of the file as produced), TextPath, NativeLink, Redacted, Confidentiality, ProductionVolume. Titles, notes, and coding from the review are work product and are not included. With `load_files` true, a Concordance DAT and an Opticon file are written too; neither has been loaded into a platform.
- **After writing,** every built PDF is read back: page counts against Bates ranges, the stamp on every page, the words under each redaction, counsel's names, privilege terms, and identifiers. The folder is written under a name ending `.building` and gets the volume's name only if it passes; otherwise it is renamed `.FAILED`.
- **Kept out of the folder:** `bates-crossref_<volume>.csv`, `build-record_<volume>.json`, the privilege log, and the sign-off (written under "Sign-off" in the rulings file).
- A redaction box too small to hold its label is solid black with no label; the metadata still says Redacted.

## The privilege log

`privilege-log.xlsx`: withheld documents numbered PRIV-0001 and up, with the parties and date from the email's own header (in the review's time zone), the privilege type, and the description the attorney approved. An attachment takes its email's parties and date and says which entry it was attached to. Documents produced with privilege redactions are listed on their own tab and not itemized unless `log_redactions` is true. The last tab keys log numbers to the review's document numbers; it is work product and is removed before service.

## The gate

The ten checks, approved passages, clearances, and what the gate cannot see are set out at the top of `gate.py` and repeated in every gate report. No option skips a check. An issue the attorney has resolved is not raised again: a clearance covers the issues the gate had shown for that document when it was cleared, each name or term counted separately, and later runs report only what is new. For a document to be redacted, the text checks search the redacted file once it exists.

## Tested (12/16/2026), on a fictional set of 13 documents with planted problems

- `decide.py` refused: a decision in the name of someone not listed as an attorney; a correction that did not say how it was given; a withheld document with no privilege type; an attempt to produce a message the counsel screen had set aside; a Y on a row with no proposal; a confirmation code that did not match the saved sheet; an approved passage shorter than the minimum (a bare privilege term).
- The sheet round trip: a sheet filled in by script to imitate an attorney (13 decisions, three clearances, three redaction approvals, one approved passage) produced a summary that listed each departure from a proposal, and was recorded only with the right code. Clearances appeared in the rulings file.
- `gate.py` stopped on every planted problem: an undecided document; an attachment carrying a privilege caution; a message copied to a person on the production's counsel list; a confidentiality footer using a privilege term (until the passage was approved); counsel's advice forwarded inside a message to a third person (found by the text search, not the header screen); a family with one member left out; redactions unapproved, undecided, unapplied, or unverified; a privilege redaction with no privilege type; a loose file that was an exact duplicate of a withheld attachment; a spreadsheet the scripts cannot read; a photograph with no text; a Social Security number in a scanned form.
- `redact.py`: found a Social Security number in an image by OCR and two passages in a converted email by its text layer; reported words that were not on the page; refused a reason not in the settings. After `apply`, the covered words were absent from the redacted files' text by two extractors and from their uncompressed raw content, and the files carried no original properties. When an unredacted file was put in a redacted file's place, `verify` and the gate both caught it.
- After the attorney-side steps were completed, the gate passed.
- Not tested: a real document set; a real person filling in the sheet in Excel (the links, the drop-down lists, and the stored name were checked only by script); multi-page documents with redactions on some pages; a redaction by area; scanned PDFs; a set of more than 13 documents.
- The sheet as revised after an attorney tried the first version in Excel (the links opened; the attorney asked for fewer columns, a link for set-aside messages, a Highly Confidential designation, and capitalized headings): rerun by script on the fictional set through two rounds. Round one recorded 13 decisions and three redaction approvals; the gate stopped five documents and the Stopped by the Gate tab listed them; round two recorded four clearances and an approved passage. One document that the review had flagged possibly privileged stayed stopped until cleared, as intended. An attorney then tried this form in Excel through three rounds: decisions, redaction approvals, and clearances were recorded after read-back; a sheet with two withheld documents lacking descriptions was refused with both problems listed; the file's stored name matched the person who saved it. The Approved Passages tab and the reason for leaving a family member out have been tried by script only.
- Stage 3 (12/16/2026), on a scratch copy of the fictional set after its gate passed: `build.py` refused a name not listed as an attorney, a confirmation that did not state the Bates range, and a second build into an existing folder; it then built 8 documents (5 PDFs, 2 images, 1 native with a slip sheet; 1 redacted; 1 designated), and the built files passed their checks. With a planted counsel term, the check of the built files reported the page. Stamping was also tried on a page with a footer at the very bottom (the page grew by 30 points and nothing was covered) and on a rotated page. The gate's check for comments and attached files inside a PDF was tried on a PDF made for the purpose. `privlog.py` wrote four entries, the attachment taking its email's parties and date. Four built pages were looked at as pictures.
- Not tested in stage 3: multi-page documents; scanned PDFs; a second production continuing the numbering; the DAT and Opticon files; loading the CSV into any platform; filled PDF forms.- Resolved issues stay resolved (12/16/2026): after a document stopped for a counsel-list name and a privilege term was cleared, the gate passed and listed it as already resolved; when a new privilege term was then added to the settings, the gate stopped the same document for the new term alone. Two clearances recorded before this change still held.
- Images on letter pages and emails without the identifying first line: rebuilt on the scratch copy (9 documents); the built files passed their checks, and one image page was looked at as a picture.

