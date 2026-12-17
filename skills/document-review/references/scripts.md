# Document-review scripts

Fourteen scripts in `scripts/`. None of them names a firm, a case, or a review platform; everything specific comes from one settings file per review (`review.json`; see `review-settings.example.json`). Run each as:

    python3 -I -B <script>.py <review.json> [arguments]

They need `pypdf` and `openpyxl`; `pdftotext` and `pdftoppm` (poppler) when installed; `Pillow` for contact sheets, crops, and image files; `xlrd` only for old `.xls` files. OCR needs the Tesseract program and the `pytesseract` package. Email files need `extract-msg` (`.msg`), `libpff-python` (`.pst`, `.ost`), and `reportlab` (the PDFs of messages); `.eml` files need nothing extra. Nothing in the briefcase or source folder is ever changed, and no script sends anything anywhere.

## Two modes

The settings file's `mode` says where the documents come from.

- `platform` (the default): a briefcase of PDFs exported from a review platform, with the platform's export log. Each PDF carries the platform's document ID. Example: `review-settings.example.json`; rulings template: `hot-doc-rulings-template.md`.
- `folder`: PDFs and image files in a folder, with no platform. Every file gets a control number, pages without text are read by OCR, and the log itself is the deliverable. Example: `review-settings.folder-example.json`; rulings template: `review-rulings-template.md`.

Order of work in folder mode: `inventory.py` (which runs `messages.py` and then `register.py`), then `ocr.py`, then `inventory.py` again for the keyword counts, then the review in batches with `logbook.py`.

| Script | What it does | When |
|---|---|---|
| `prlib.py` | Shared helpers: settings, Bates numbers, text layers, the log's data file with a backup before every write | Used by the others |
| `messages.py` | Folder mode. Opens `.msg`, `.eml`, `.pst`, and `.ost` files: each message becomes a document with a plain PDF, each attachment a document numbered after it; opens `.zip` attachments and attached emails one level deep; sets aside, unread, any message to or from an address on the settings' counsel list | Run by `inventory.py`; alone, to see what it found. `--check` says which packages are installed |
| `register.py` | Folder mode. Gives every file a control number tied to its SHA-256 fingerprint, so the number survives renaming; never reuses a number; marks exact duplicates and missing files; writes `register.csv` | Run by `inventory.py`; alone, to see the register |
| `ocr.py` | Reads pages that have no text layer, and image files, with Tesseract; saves the text in the working folder; lists pages it read poorly. Resumable | After the first `inventory.py` run, in either mode |
| `inventory.py` | Indexes every PDF: document ID, stamped Bates range, pages, words, email or slip sheet, keyword counts; saves each page's text. Reports where the platform's footer number differs from the stamp. In folder mode also indexes image files and lists, by number, the files it cannot read. Resumable | First, once per set |
| `natives.py` | Matches native files to their slip sheets, hashes them, says what each holds, lists slip sheets with no native. `--show` prints a spreadsheet's cells with their addresses | At intake, and when reading a native |
| `families.py` | Email families by Bates order, with the Attachments-line count. `--check` lists families coded inconsistently. Says so, and guesses nothing, when a folder-mode set has no Bates numbers | At intake; `--check` after every recode |
| `threads.py` | Groups copies of the same thread or document; near-duplicates and containment. `--new N` shows what an unreviewed copy adds | At intake; before picking the copy to keep |
| `search.py` | `find` a phrase across the whole set; `recheck` documents coded no for keywords; `pages` keyword table for a long document; `show` a text layer; `rank` what to read next | Throughout. `find` before any copy is coded yes |
| `logbook.py` | `add` a batch with the quote check; `check` the whole log; `build` the workbook (and a CSV in folder mode); `status`. Enforces the settings' flags and tag lists, and the stop flag | Every batch |
| `pages.py` | `pull` pages into one PDF; contact `sheet`; high-resolution `crop`; save `clean` copies under the Bates number | Whenever the image must be read |
| `chron.py` | Approved chronology changes: dry run by default, backup on `--apply`, a row must match exactly once | After the attorney approves rows |
| `titles.py` | `check` the title cap; shorten by `rules`; `apply` hand-written titles with a verbatim-quote check | Before the log goes back to the platform |
| `upload.py` | Platform mode. `check` reports what an upload would change, keep, and clear in each column; `build` writes the platform's upload file from the log and a fresh export, and saves the export as the restore point; `build --only` writes a test file of a few named rows | Last, after the attorney has reviewed the log |

## Flags, tags, and the stop flag

- `codes` names the two main codes (Hot and Not for a second pass; Relevant and Not relevant for a whole review).
- `flags` lists extra flags a row may carry, such as Hot and Possibly privileged.
- `issue_tags` and `witness_tags`, when listed, are the only tags a row may carry, so a tag is always spelled one way. A witness tag marks a document to use as an exhibit with that witness; `witness_label` sets the column heading.
- `stop_flag` names the flag that means stop. An entry carrying it may not quote the document, and `logbook.py add` prints a notice to stop reading and tell the attorney. The attorney decides what follows.

## Email in folder mode

- **Convert before numbering.** Attachments are numbered in sequence right after their message, with the message recorded as the parent. That only works if the email is opened before anything is numbered, so `inventory.py` stops when a needed package is missing. `--without-email` overrides this and numbers the email files as unread.
- **The packages do not come with the plugin.** Install them where the scripts run (`pip install --target <folder> extract-msg libpff-python reportlab`) and pass `--libs <folder>`, or set `DOCUMENT_REVIEW_LIBS` (the older name `PRODUCTION_REVIEW_LIBS` still works). In a session whose scratch space is cleared afterward they must be installed again each session.
- **Containers.** A `.pst` or a `.zip` has no number; what came out of it does. Containers are listed at the foot of `register.csv`.
- **Times** are stored in UTC with the sender's own offset when the transport headers give one, and shown in the settings' `time_zone`. Say which zone the rulings file chose, and why.
- **The counsel screen** (`counsel_addresses`: addresses, domains, or names). A message whose From, To, CC, or BCC line matches is set aside before anyone reads it. It is never indexed, searched, or described in the log. A copy of the message and its attachments is kept under `aside/` in the working folder for the attorney only (`counsel_aside_copies`; set it to false to keep no copy); no script reads that folder back, and Claude does not open it. `logbook.py add-screened` gives each one a row with the stop flag, its parties, and its sent time. The screen reads header lines only: it does not catch counsel's words quoted or forwarded inside another message. When a client has sent the documents to the lawyer by email, nearly every message will match, and the attachments (the documents themselves) are set aside with them; the attorney then decides how to release them.
- **Releasing attachments** (`counsel_release`: `attachments`; off unless the attorney turns it on for the review). The attachments of a set-aside message, and an email attached to it unless that email is itself to or from counsel, are written out and reviewed; the covering message stays aside. Every released document carries a privilege caution on its log row ("not cleared for production"), and `logbook.py check` lists them and reports any released document whose row lacks the caution. Settle the counsel list and this setting before the set is first numbered: changing them later opens containers that were closed, so the documents inside get the next free numbers instead of numbers beside their parent, and a number can be retired.
- **Nothing here produces documents.** The privilege caution and the stop flag are records for the attorney and for any later production step, which must refuse a document that carries either until the attorney clears it.
- **Inline images.** A small image shown in a message's body (a logo, a signature graphic) is left out and counted. A larger one, such as a pasted screenshot, is kept as an attachment.
- **The PDF of a message** is plain: the header fields and the text, and nothing else printed on the page, so the same PDF can later be produced as it is. It is named by its document number. It is not a picture of how the message looked, remote images are never fetched, and characters the font lacks (emoji) do not print.

## What the scripts do not do

- They do not decide anything. Grouping, keyword scores, and the family check say what to read and what to explain.
- They do not read images the way a person does. OCR text is searchable but error-prone, and it loses who said what in a screenshot of messages. A date, figure, signature, or quotation that matters is confirmed from the page image.
- They do not open office files (Word, Excel) or `.mbox` mailboxes. In folder mode those files are numbered and listed as unread so that none is overlooked.
- `pages.py` and `natives.py` have not been adapted to folder mode: `pages.py` pulls PDF pages but not image files, and `natives.py` expects a platform's native-file folder.
- They do not send anything to a platform. `upload.py` writes a file; the attorney imports it.

## The upload file

`upload.py` reads the settings' `upload` block; the script's own header lists every key. The example settings file holds Lexbe's values.

- **A fresh export is required.** It supplies the exact column titles and each document's present values. The script stops if the export lacks the document ID column or any column the upload would write, or if a log row is not in it. Documents in the export that are not in the log are left out and counted.
- **Every cell is filled** when `blank_clears` is true. A text value the log leaves blank repeats the platform's value. A follow-up is added after an existing comment, in brackets with `comment_label`; a follow-up already in the comment is not added twice.
- **Dates.** The log's date is a day in the settings' `time_zone`, with an optional time (`mtime`). Where the platform's date is the same day, or the same minute, the platform's value is kept, seconds and all. Where the review set another day, that day is written at 00:00:00. Times are converted from the platform's zone (`platform_time_zone`, or the one named for a production in its `bates` entry) to the upload's `time_zone`. A date with no time is never shifted. When `date_only_zone` is set, a value the export shows at midnight in that zone is treated as a date with no time: it is compared by its day there and, if kept, written back at 00:00:00. The report counts these, and lists any other date of the platform's that falls exactly on the hour. An undated row keeps the platform's date unless `undated` is `clear`; each date that would be cleared is listed.
- **Existing checkboxes.** A tags column may name the platform's checkbox columns to carry over (`merge`: checkbox title to tag, or to several tags separated by semicolons; an empty value for a checkbox deliberately left out). A checked box adds its tag to the document's list unless the list already has it. The log is not changed: it keeps the review's own tags, and the upload file holds both. The export must show every checkbox named.
- **Refusals.** A column on the `read_only` or `never_write` list; a file name without the required ending; an upload file that already exists; any value over its `limit`.
- **Warnings.** A tag that sits inside another tag; rows not coded yes or no, which keep the platform's value.
- **Text.** Braces become parentheses. Every text cell is written as text, so a value that begins with an equals sign cannot become a formula. The document ID column is text.

## Tested (12/16/2026)

Run against the 1,100-document pilot set and compared with the pilot's own working files: the same document ID and page count for all 1,100 PDFs; the same eleven documents where the platform's footer differs from the stamp; the same 190 native files by hash and the same one slip sheet with no native; every passage the log says was found in the text layer found again; an altered quotation caught. The title rules shortened 380 titles where the pilot's shortened 379. Not yet run on a second document set.

## Folder mode tested (12/16/2026)

- Platform mode after the folder-mode changes: the same printed results, the same index and family files, and a workbook identical cell for cell to the one built before the changes, on the 1,100-document pilot set.
- Folder mode on a 66-file set a client collected (3 PDFs, 49 screenshots and photographs, 13 `.msg` files, 1 `.pst`): every file numbered; the 52 PDFs and images indexed; all 54 textless pages read by OCR in 35 seconds; four pages reported as poorly read; the 14 email files listed as unread. One dark-mode message screenshot compared with its OCR text by eye: the words were right, the speakers were lost.
- The register, on a scratch copy: a renamed file kept its number; a copy got its own number and was marked an exact duplicate; a deleted file's number was retired; a changed file got a new number and a warning; a damaged PDF was recorded as unreadable; a `Thumbs.db` file was ignored.
- `logbook.py`: a quotation was checked against OCR text and marked for confirmation against the image; a quotation not on the page was marked {verify}; an unlisted flag and a quotation from a stop-flagged document were both refused with nothing saved; the stop notice printed; the CSV was written.
- Not tested: a folder-mode set that has Bates stamps; multi-page TIFF files; languages other than English; a large set.

## Email tested (12/16/2026)

- Platform mode again unchanged after the email changes (identical output, index, and workbook on the pilot set).
- A synthetic, fictional set of four `.eml` files, a PDF, and an image: messages and attachments numbered in sequence with parents and family ranges; a `.zip` attachment opened and its junk file skipped; an attached email opened with its own attachment; a small inline logo left out; the same message saved twice matched by Message-ID; a message to a listed counsel domain set aside with its attachment, and none of its subject, text, or attachment text found anywhere in the working folder; the sent time shown in the chosen zone with UTC and the sender's offset; a quotation in a message found in the text layer.
- A client-collected set with 13 `.msg` files and one `.pst` of 98 messages, counsel screen on: 228 documents numbered (112 messages, 64 attachments, 52 loose PDFs and images); 174 set aside unread because the client had emailed most of the documents to counsel; 2 messages converted to PDF; 174 stop-flag rows written with no subject, quotation, or note.
- With the `.msg` package absent, `inventory.py` stopped before numbering; with `--without-email` it numbered the files as unread.
- Not tested: extraction of attachments from `.msg` and `.pst` messages that pass the counsel screen (the test set had almost none; the same code path ran on `.eml` files); attached messages inside a `.pst`; password-protected `.zip` files; `.ost` files; calendar entries and contacts; a mailbox of more than 98 messages.
- Release of attachments (12/16/2026): on the fictional set, the attachment of the set-aside message was released with its number unchanged and a privilege caution on its row, while the covering message's subject and text still appeared nowhere in the working folder. On the client-collected set, 68 attachments were released and 109 messages stayed aside; because the setting was changed after numbering, four documents inside a newly opened zip file took numbers at the end and one number was retired, which is why the setting belongs before numbering.
- Attorney-only copies (12/16/2026): on the fictional production test set, the set-aside message was written as a PDF under `aside/` with an "ATTORNEY ONLY" heading; its words were found nowhere else in the working folder, and the index held no text for it.

## Upload file tested (12/17/2026)

- A fictional eight-document log and export: a date kept with the platform's time; a time in the log converted to UTC; a production stored in another zone converted; a changed date; an added date; an undated row kept, and cleared and listed under `undated: clear`; a test file of three named rows written with `--only`; checked boxes merged into the tag list, one mapped to two tags, one already present and not repeated, one deliberately not carried; a follow-up added after an existing comment and not added twice; a tag inside another tag reported; braces turned into parentheses; a value beginning with an equals sign written as text; a blank text value repeating the platform's value. The built workbook was read back: dates are date cells shown as `mm/dd/yyyy hh:mm:ss`, everything else is text.
- Refusals tried: a column missing from the export; a read-only column; a never-write column; a wrong file ending; a log row absent from the export; a value over its limit; a second build over an existing file; a folder-mode review.
- A 1,100-document log run through `check` against its platform export, with stand-in columns added to a copy of the export because the real export predated the new fields: the run finished, nothing was over a limit, and one tag inside another was reported.
- `date_only_zone` (12/17/2026): an export value at midnight Central, shown in UTC as 05:00:00, was kept as the same day at 00:00:00; the same value against a log date one day earlier was changed, not kept; a value at 06:00:00 in summer, which is not midnight Central, was left as a time and listed as on the hour.
- Lexbe's support desk reviewed a six-row test file built by this script (12/17/2026) and confirmed the column titles, the date cells, and the limits. The file was then imported: Lexbe reported all six documents updated, and each one was opened in Lexbe's viewer and read back. Every text field matched the file character for character, the checkbox took Yes and No, the old checkboxes were untouched, and each date displayed exactly as entered (a date with no time as 12:00:00 AM). Not tested: an import of a full-size file; any other platform; a platform whose blank cells leave a value in place (`blank_clears: false`); checkbox values other than Yes and No.
