# Document-review scripts

Thirteen scripts in `scripts/`. None of them names a firm, a case, or a review platform; everything specific comes from one settings file per review (`review.json`; see `review-settings.example.json`). Run each as:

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
- They do not build the platform's upload file. That belongs to the platform profile.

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
