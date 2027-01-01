# Case Management System — Protocols

*Version 1.18 — {setup-date}*

## Contents — read the sections your task needs, in full

*(Setup splits this file: the long sections move to `_system/protocols/`, and this table is replaced by one that says where each section is. Section numbers never change.)*

This file is long. Do not read it end to end for every task, and do not skim a section you rely on. Find the task below and read each listed section completely.

| Task | Sections |
|---|---|
| Any work on a case | §2 Master Summary · §3 Context-Loading Protocols |
| Filing a new document or processing the inbox | §1 Directory Structure · §4 Document Intake · §5 Intake Checklists · §17.3 Tagging at intake · §20 Links in Case Files |
| Deadlines, hearings, and calendar entries | §6 Deadline and Task Management · §11 Calendaring Protocol |
| Tasks | §12 Task Protocol |
| Drafting or assembling a court filing | §14 Complex Filings and Document Shells · §15 Pre-Filing Final Checks · §22 Forum Rules |
| Appellate record cites | §16 Record on Appeal Cite Crosswalk |
| Chronology and docket views | §17 Tagging Chronology and Docket Entries |
| Prospective clients, new cases, closing a case | §18 Prospective Client Intake · §9 Creating a New Case · §19 Closing a Case |
| Class, collective, and representative actions | §7 Class Action Protocols |
| Plaintiff-side or defense-side posture | §8 Posture Flexibility |
| More than one case | §10 Cross-Case Considerations |
| Several people sharing the folder | §21 Team Mode |
| Building or installing the plugin | §13 Plugin Build and Install Audit Protocol |

## 1. Directory Structure

Each case lives in a subfolder of the BartleBot folder named with a short hyphenated identifier (e.g., `Smith-v-Acme`). Every case folder follows this standard layout:

```
[Case-Short-Name]/
├── 00-master-summary.md          # Compact overview — ALWAYS loaded
├── 01-claims-and-elements.md     # Detailed element-by-element analysis
├── 02-chronology.md              # Case-related facts only (not procedural history)
├── 03-witness-summaries.md       # What each witness knows, credibility, depo status
├── 04-legal-issues.md            # Contested legal questions, each side's arguments
├── 05-discovery-status.md        # Requests, productions, disputes, outstanding items
├── 06-deadlines-and-tasks.md     # Deadlines with sources and derivations, open questions, completed log (tasks live in the task app, §12)
├── 07-procedural-history.md      # Docket history, rulings, significant orders
├── 08-contacts.md                # Key contacts: client, our team and co-counsel, opposing counsel, registered agent, court staff — with source for each entry
├── 09-update-log.md              # Running log of changes to the master summary, newest first (kept out of 00 so it stays short)
├── docket/                       # Everything filed on court docket (pleadings, motions, orders, judgments)
│   └── transcripts/              # Hearing transcripts (court reporter), named by hearing date
├── discovery/
│   ├── requests/                 # Interrogatories, RFPs, RFAs served and received
│   └── responses/                # Written discovery responses (interrogatory answers, RFP responses, RFA responses)
├── depositions/                  # Transcripts and depo summaries
├── correspondence/               # Significant letters and emails
├── key-documents/                # Evidentiary documents produced in discovery ONLY — never pleadings or filings (those go in docket/)
├── legal-research/               # Key cases and research memos, organized by issue
│   └── [issue-name]/             # One subfolder per contested legal issue
├── court-procedures/             # Local rules, judge's procedures, standing orders ONLY (not filed orders)
├── jury-charge/                  # Draft jury instructions and charge conference materials
├── work-product/                 # Attorney work product (outlines, consulting expert analyses, investigation)
│   ├── meeting-notes/            # Meeting notes in any format, each with a Markdown summary (Section 4)
│   ├── hearing-notebooks/        # One dated subfolder per hearing (/hearing-notebook)
│   ├── trial-notebooks/          # One dated subfolder per trial (/trial-prep)
├── press/                        # News and media coverage of the case (articles, screenshots, press releases), named YYYY-MM-DD_[Outlet]_[Short-Title] by publication date. Created when first needed
├── drafts/                       # Working drafts; complex filings get their own dated subfolder (see Section 14)
├── templates/                    # Case document shells — pre-formatted caption/signature Word documents (see Section 14)
├── settlement/                   # Settlement negotiation history — all SA drafts and redlines, dated; mediation materials stay in mediation/
└── engagement/                   # Engagement documents: fee agreements and retainer agreements, class representative agreements, joint prosecution agreements, co-counsel agreements, and the client's intake record
```

**Top level.** Only the case files (`00`–`08`), `_Docket and Chronology.html`, and the folders above belong at a case folder's top level. Never create a new top-level folder or loose file there; new material goes into the matching subfolder (for work product without an obvious home, `work-product/`). If the right subfolder is unclear, ask.

## 2. The Master Summary (00-master-summary.md)

### Purpose
The master summary is the single file loaded into context for EVERY task involving a case. It must be compact — no more than about 1,200 words (roughly 150 short lines of markdown; count words, because a few long lines can hold several pages) — so it provides essential orientation without crowding out working space. It carries no update log; the log for the master summary is `09-update-log.md` in the same folder, which is read only when a task needs the history. Keep detail in the specialized files and point to them: deadlines beyond the next few in `06`, counsel and contacts in `08`, claims detail in `01`.

### What It Contains
- Case caption, court, case number, judge, posture (Plaintiff/Defendant)
- **Billing reference number** (firm's internal billing/matter number for the case)
- Class action status (class definition, certification status, notice status)
- Current litigation phase
- 3–5 upcoming deadlines (most urgent first)
- Case themes (2–3 sentences each, not full development)
- One-line summary of each claim and its current status
- Key players: names and roles only (no detailed analysis)
- Current strategic posture: 2–3 sentences on where the case stands
- Pointers to specialized files for deeper information

### What It Does NOT Contain
- Detailed element analysis (that's 01-claims-and-elements.md)
- Full chronologies, witness assessments, or legal argument development
- Task lists (those live in the case's task list — see Section 12)

### Update Discipline
Update the master summary whenever a development changes the case posture, phase, key deadlines, or strategic picture. Minor factual additions that only affect a specialized file do not require a master summary update.

## 3. Context-Loading Protocols

When beginning a task, Claude loads the master summary PLUS the specialized files indicated below.

### Briefing (Motions, Responses, Replies)
- 00-master-summary.md
- 01-claims-and-elements.md
- 04-legal-issues.md
- Relevant subfolder(s) under `legal-research/`
- Relevant documents from `docket/` (e.g., the motion being responded to)

### Discovery Drafting (Interrogatories, RFPs, RFAs, Responses)
- 00-master-summary.md
- 01-claims-and-elements.md
- 05-discovery-status.md
- 02-chronology.md (for targeted requests tied to specific events)

### Deposition Preparation
- 00-master-summary.md
- 01-claims-and-elements.md
- 03-witness-summaries.md
- 04-legal-issues.md
- 02-chronology.md
- Relevant documents from `depositions/` (prior transcripts of this or related witnesses)

### Client Update Letters
- 00-master-summary.md
- 06-deadlines-and-tasks.md
- 07-procedural-history.md

### Hearing Preparation (Oral Argument Outlines, Bench Briefs)
- 00-master-summary.md
- 04-legal-issues.md
- Relevant documents from `docket/` and `legal-research/`

### Case Strategy Review
- 00-master-summary.md
- 01-claims-and-elements.md
- 04-legal-issues.md
- 06-deadlines-and-tasks.md

### Trial Preparation
- 00-master-summary.md
- 01-claims-and-elements.md
- 02-chronology.md
- 03-witness-summaries.md
- Documents from `jury-charge/`

### General / Unclear Task
- 00-master-summary.md
- Ask which specialized files are relevant before proceeding

## 4. Document Intake Protocol

When a new document is provided, follow these steps:

### Step 1: Read and Classify
Read the document and determine its type:
- **Docket filing**: complaint, answer, amended pleading, motion, brief, order, judgment — anything filed on the court's docket
- **Discovery request**: interrogatories, RFPs, RFAs (served or received)
- **Discovery response**: answers to interrogatories, document production, RFA responses
- **Deposition**: transcript, errata sheet, exhibits
- **Hearing transcript**: a court reporter's transcript of a hearing, oral argument, or other court proceeding (not a deposition)
- **Correspondence**: demand letters, meet-and-confer, client communications
- **Key document**: document produced in discovery that is substantively important. When a document exists in multiple versions (e.g., a standalone production document and the same document used as a deposition exhibit), always prefer the deposition exhibit version as the key document in case files and chronology. Deposition exhibits are pre-authenticated through the deposition process and are the easiest version to get admitted into evidence. File the exhibit version, remove any duplicative standalone versions, and update all references accordingly. Note cross-references to alternate Bates numbers for completeness.
- **Case law**: judicial opinion relevant to a legal issue in the case
- **Court procedure**: local rule, judge's standing order, scheduling order
- **Jury charge**: pattern instruction, proposed charge, objections
- **Engagement document**: fee agreement, retainer agreement, class representative agreement, joint prosecution agreement, co-counsel agreement, fee-sharing agreement

### Step 2: Store in Correct Subfolder
Save the document (or a copy) to the appropriate subfolder within the case directory.

Naming convention: `YYYY-MM-DD_short-description.pdf` (or `.md` for transcribed content). Examples:
- `2026-01-15_defendant-answer.pdf`
- `2026-02-01_jones-deposition-transcript.pdf`
- `2025-11-20_scheduling-order.pdf`

**Hearing transcripts.** File in `docket/transcripts/` as `YYYY-MM-DD_[Hearing]_Transcript.pdf`, using the hearing date (e.g., `2026-03-04_Class-Cert-Hearing_Transcript.pdf`). Use a subfolder named for the hearing (`2026-03-04_Class-Cert-Hearing/`) only when the hearing has more than one file, such as a full transcript and an excerpt or a condensed version.

**Meeting notes (11/4/2026).** Notes of any meeting (client, co-counsel, expert, opposing counsel, internal) arrive in any format: Markdown or text, Word, a scanned or native PDF, an email (.msg/.eml), a transcript (.vtt/.srt/.txt), or a photo of handwritten notes. File the original, unchanged, in the case's `work-product/meeting-notes/`, renamed `YYYY-MM-DD_[Topic]_Meeting-Notes.<ext>` (the meeting date). Beside it write `YYYY-MM-DD_[Topic]_Meeting-Notes-Summary.md`: a **File:** line linking the original (§20); date, attendees, and matter; a short summary; decisions; action items with owner and date where stated; and facts to carry into the case files, each with its source. Read scans and photos by OCR and mark anything unreadable `{illegible}` rather than guessing. If the original is already a short Markdown note, add the header fields to it instead of writing a separate summary, and say so. Action items become tasks (§12) and deadlines to the calendar (§11) with the usual confirmation tables; facts go into the case files citing the summary.

### Step 3: Update Relevant Summary Files
Consult the intake checklists (see Section 5 below) for document-type-specific update tasks. At minimum:

| Document Type | Files to Update |
|---------------|-----------------|
| Pleading (complaint/answer) | 00, 01, 03 (new parties/witnesses), 07 |
| Motion or brief | 00 (if changes posture), 04, 07 |
| Court order or ruling | 00, 04 (if resolves legal issue), 06, 07 |
| Scheduling order | 00, 06 |
| Discovery request (received) | 05, 06 (response deadline) |
| Discovery request (served) | 05 |
| Discovery response (received) | 01 (new evidence), 02, 03, 05 |
| Discovery response (served) | 05 |
| Deposition transcript | 01 (testimony supporting elements), 02, 03 |
| Hearing transcript | 07 (the hearing row, linked to the transcript), 04 (rulings or indications from the bench), 06 (anything the court ordered done) |
| Correspondence | 05 (if discovery-related), 07 (if significant) |
| Key document | 01 (map to elements), 02 (add to chronology) |
| Case law | 04 (add to relevant issue) |
| Court procedures | Store in `court-procedures/`; update 06 if new deadlines |
| Jury charge materials | Store in `jury-charge/` |
| News or media coverage | Store in `press/` as `YYYY-MM-DD_[Outlet]_[Short-Title]` (publication date); create the folder when first needed; update 07 only if the coverage matters procedurally |
| Engagement documents (fee, retainer, class representative, joint prosecution, and co-counsel agreements) | Store in `engagement/`; update 00 (key counsel) if new co-counsel |

**Tagging**: every row added to `02` or `07` is tagged in the same edit — `Category` for `07`, `Issues`/`Witnesses` for `02` — per Section 17.

### Step 4: Flag Deadlines

If the document creates or modifies any deadline, update:
- 06-deadlines-and-tasks.md (add the deadline with source reference)
- 00-master-summary.md (if it becomes one of the top 3–5 upcoming deadlines)
- Calendar entries per Section 11 — **including reconciling any old entries that the new document reschedules or vacates** (see Section 11, "Reschedules and Vacated Deadlines")
- Tasks per Section 12 for any action item the document triggers

### Step 5: Log the Update
Add a date-stamped entry to the "Update Log" section at the bottom of each file that was modified, noting what changed and why. The master summary is the exception: it carries no log. Add its entry at the top of the case's `09-update-log.md` instead (create the file from the template if it is missing).

## 5. Document-Type Intake Checklists

### 5.1 Complaint Intake (New Case)
For any complaint that starts a case — filed by the firm or served on our client — individual or class. Also run §5.2.
- If we are filing: written sign-off from the client on the final complaint
- If we were served: confirm the date and manner of service; calendar the answer or response deadline and, if removal is available, the removal deadline (Section 11); confirm the claim has been tendered to every potentially responsive insurer and indemnitor
- Build out court procedures file:
  - Local Rules: motion/response deadlines, brief format/page limitations, procedure/deadlines for setting hearings, discovery allowed before initial status conference
  - General Standing Orders
  - Judge's Procedures/Standing Orders: courtesy copies required? Proposed orders required with motions? Procedures for resolving discovery disputes? Other unusual procedures?
- Build list of key contacts in `08-contacts.md` (Section 1): client, co-counsel, and opposing counsel once known. Update it whenever new counsel, court staff, or contact details appear in incoming documents
- Research Judge: internet search for political affiliations and reputation, Robing Room, Judgepedia, contact other counsel, search Westlaw for rulings on key legal issues and attorneys' fees
- Create a task (Section 12) for sending a document preservation letter to the opposing party
- Create a task for sending the filed (or served) complaint to the client with a reminder to preserve all potentially relevant documents and devices; for an organization client, confirm a litigation hold has issued

### 5.1A Class Action Complaint Intake (add-on)
When the complaint is pleaded as a class, collective, or representative action, also:
- Court procedures file: special local rules or standing orders for class actions (for example, a deadline to move for class certification); rules or orders on communications with putative class members
- Research Judge: Westlaw rulings on class certification and class-counsel fee awards
- Check for competing or related class, collective, or representative actions (first-filed, MDL, coordination); record them in the case files
- Defendant side: assess removal under the Class Action Fairness Act (28 U.S.C. § 1332(d)) before the removal deadline
- Plaintiff side: create a task for sending the filed Complaint to each named plaintiff with a reminder of the class representative's duties and to preserve all potentially relevant documents, using `_system/templates/client-complaint-filed-email.md` (replaces the general client email in §5.1)

### 5.2 Filed Pleading Intake
- Calendar deadlines
- Calendar hearings
- Create or update tasks (Section 12)
- File in correct folder
- Update procedural history
- If important, update client

### 5.3 Discovery Responses Intake
- If the forum sets a deadline for a motion to compel further responses (e.g., in California state court, 45 days after service of verified responses), calendar it and the meet-and-confer date that precedes it
- Create a task for drafting the meet and confer letter (`/bartlebot:discovery-meet-and-confer-letter`)
- If documents produced, create a task to review them
- File in appropriate folder
- Update discovery status

*(Additional checklists can be added as needed.)*

## 6. Deadline and Task Management

### Deadline Tracking (06-deadlines-and-tasks.md)
- All deadlines include: date, description, source (order, rule, or agreement), owner, and status.
- Where a date is computed rather than stated, the Source column records the **derivation** ("10 court days before the 9/22 hearing, Labor Day excluded, per the parties' joint request rather than a court order"). When a hearing moves and downstream estimates must be re-keyed, that column is what makes it possible.
- The Status column carries the task ID (Todoist task ID or Task List document id) and calendar event ID where those exist.
- Deadlines are sorted chronologically, with past deadlines moved to a "Completed" section.
- Recurring obligations (e.g., monthly status reports) are noted with their recurrence pattern.

### Open Questions (06-deadlines-and-tasks.md)
Unresolved issues attached to a deadline — ambiguity in an order, an unserved setting, a rule whose currency is unconfirmed — go in the file's **Open Questions** section, not in the task app. Record what is uncertain, what would resolve it, and the current treatment. Substantive analysis that grows out of an open question belongs in `04-legal-issues.md`.

### Task Identification
When updating case files, Claude should proactively identify:
- Response deadlines triggered by filings or discovery
- Follow-up tasks arising from new information (e.g., "depose witness X mentioned in production")
- Strategic decisions that need to be made before upcoming deadlines

Identified tasks are logged **in the task app per Section 12** (after confirmation; with `tasks.app: none`, listed in the report only). `06-deadlines-and-tasks.md` carries only the deadline row and its task-ID reference — never a parallel narrative task list.

### Calendar Conventions
See **Section 11: Calendaring Protocol** for complete calendar standards including calendar IDs, colors, reminders, naming conventions, and the confirmation workflow. All commands and skills that create calendar entries must follow those standards.

### Calendar Awareness
At the start of any case-related conversation, Claude should check 06-deadlines-and-tasks.md and flag anything due within the next 14 days. **Check the calendar too, not just the file** — the calendar is the system of record for dates and is often ahead of the case files. If the two disagree, the calendar controls and the file should be corrected — **unless an order in `docket/` contradicts the calendar, in which case surface both to the user and wait.** See Section 11, "The Calendar Is the System of Record for Dates."

## 7. Class Action Protocols

When a case is pleaded as a class action, add these class-specific elements:

### Master Summary Additions
- Class definition (proposed or certified)
- Certification status (pre-certification / motion pending / certified / denied)
- Class notice status (if certified)
- Subclass structure (if applicable)

### Claims-and-Elements Additions
- Class certification requirements (numerosity, commonality, typicality, adequacy)
- Predominance and superiority analysis (if Rule 23(b)(3))
- Common vs. individual issues breakdown

### Additional Considerations
- Named plaintiff adequacy and potential conflicts
- Class notice and communications protocols
- Settlement class issues
- Manageability concerns for trial

## 8. Posture Flexibility

Record the firm's side in the master summary's Posture field (Plaintiff or Defendant). When representing a defendant:
- Set Posture to "Defendant" in the master summary
- Frame 01-claims-and-elements.md around attacking elements rather than proving them
- Frame defenses as affirmative positions rather than anticipated obstacles
- Adjust discovery roadmap to focus on undermining plaintiff's case and building affirmative defenses

## 9. Creating a New Case

1. Create a new subfolder under the BartleBot folder using a short hyphenated name.
2. Copy all template files from `_system/templates/` into the new folder.
3. Create the standard subfolders per Section 1 (docket, discovery, depositions, correspondence, key-documents, legal-research, court-procedures, jury-charge, work-product, drafts, templates, engagement).
4. Obtain the firm's internal billing reference number and include it in the master summary.
5. Populate the master summary from the initial documents provided.
6. Add the case to `_system/case-index.md` (include billing reference number).
7. Work through the specialized files as documents and information are provided.

## 10. Cross-Case Considerations

- Legal research on issues common to multiple cases can be cross-referenced. Note in the relevant `04-legal-issues.md` file if research from another case applies.
- Court procedures for a particular judge can be reused across cases before that judge.
- Template jury charges for recurring claim types can be maintained in `_system/templates/`.

## 11. Calendaring Protocol

All commands and skills that create calendar entries must follow these standards. **Always pause and present proposed calendar entries to the user for confirmation before creating them.**

The firm's calendar provider is `calendars.provider` in `_system/firm-settings.md`: `google` (the Google Calendar connector) or `outlook` (the Microsoft 365 connector). Everything in this section applies to both; "Calendar Tools by Provider" below gives the tool for each step and what differs in Outlook.

### Case Nicknames

Every calendar event title begins with a **one-word case nickname** followed by a space, a dash, a space, making it easy to search the calendar for all events in a case. A firm whose calendar already uses another separator (a space, a vertical bar, a space) or a marker word for deadlines (for example, descriptions that start with "DDLN") records its own format here, and every skill follows it; where titles vary, search by the nickname alone.

| Case Short Name | Calendar Nickname |
|-----------------|-------------------|
| *(Add nicknames as cases are created)* | |

When creating a new case, assign a nickname and add it to this table.

**Title format:** `[Nickname] - [Description]`
Examples: `Acme - Summary Judgment Motion Due`, `Widget - Motion to Dismiss Hearing`, `Globex - RFP Responses Due`

### Calendar Selection

| Event Type | Calendar (name) | Calendar ID |
|------------|----------|-------------|
| **Filing deadlines** | {your-deadlines-calendar-name} | `{your-deadlines-calendar-id}` |
| **Hearings, mediations, depositions, meetings** | {your-primary-calendar-name} | `{your-primary-calendar-id}` |

### Filing Deadlines (Deadlines Calendar)

All filing deadlines are **all-day events** on the Deadlines calendar (Outlook: see the deadline-event rule under "Calendar Tools by Provider").

**Our deadlines** (briefs/filings we need to prepare):
- Color: `"11"` (Tomato — dark red). Outlook: importance `high`
- Reminder (filing deadlines): popup 3 days before at 9:30 AM (`{"useDefault": false, "overrides": [{"method": "popup", "minutes": 4320}]}`)
- Reminder (statute of limitations deadlines): popup **30 days** before (`{"useDefault": false, "overrides": [{"method": "popup", "minutes": 43200}]}`) — SOL deadlines require significant lead time to prepare a complaint
- Example: `Widget - Opposition to Motion to Dismiss Due`

**Opposing party deadlines** (tracking only — filings the other side must file):
- Color: `"4"` (Flamingo — lighter red). Outlook: importance `low`
- Reminders: none (`{"useDefault": false, "overrides": []}`)
- Do NOT create tasks for opposing party deadlines
- Example: `Widget - Reply in Support of Motion to Dismiss Due (Defense)`

### Hearings & Meetings (Primary Calendar)

Hearings, mediations, depositions, and meetings go on the primary calendar.
- Reminder: 30 minutes before (`{"useDefault": true}`)
- Include relevant details in the description (judge, department, case number, agenda items)
- When a meeting or call invite needs a dial-in and the user gives none, use the firm's default conference line (`firm.conference_line` in `_system/firm-settings.md`), if one is set.
- Example: `Widget - Motion to Dismiss Hearing (Hon. Roe, Courtroom 12)` (use the forum's term, e.g., `Demurrer Hearing`, `Dept. 12` in California state court)

### Confirmation Workflow

Before creating any calendar entry, present a summary table to the user:

| Event | Calendar | Date/Time | Type | Color | Reminder |
|-------|----------|-----------|------|-------|----------|

Wait for explicit user confirmation before calling the calendar API. If the user corrects any detail, update accordingly.

### Reschedules and Vacated Deadlines

When a court order, stipulation, or other instrument **reschedules or vacates** a previously-calendared deadline or hearing, the old calendar entry must be reconciled — never leave the old date on the calendar alongside the new one.

**Before creating any new calendar entry from a scheduling or minute order, Claude must:**

1. **Search the target calendar(s) for existing entries** using the case nickname (Search, under "Calendar Tools by Provider"). Identify every event whose subject matter is addressed by the new order.

2. **Match old-to-new.** For each affected deadline, determine whether the new order:
   - (a) **Replaces it with a new date** — the typical reschedule.
   - (b) **Vacates it without replacement** — e.g., a motion is withdrawn, a hearing taken off calendar.
   - (c) **Changes its character but not the underlying obligation** — e.g., a class cert motion deadline appears as a "dispositive motions" deadline in a schedule consolidation. Flag (c) cases for the user; do not resolve them by assumption.

3. **Prefer an in-place update over delete-and-create** when the title remains accurate. Updating in place preserves the event ID, history, and any notes. Use delete-and-create only when the new event differs enough (title, calendar, or event type) that editing in place would be misleading.

4. **For vacated-without-replacement deadlines**, delete the event and log the vacatur in `07-procedural-history.md`.

5. **Do not delete past events that were correct as of their date.** The calendar is a permanent record of what was on the docket at each point in time. A past event that was later superseded may also stay as history; delete a past event only if it is duplicative. Only future events are rescheduled in place or deleted when vacated.

6. **Present the old-to-new pairing** in the confirmation table before executing:

| # | Action | Old Event | Old Date | New Event | New Date | Method |
|---|--------|-----------|----------|-----------|----------|--------|

   Action values: `UPDATE`, `DELETE`, `CREATE`, or `FLAG FOR USER`. Wait for explicit confirmation before calling the calendar API.

7. **Log the reconciliation** in the Update Log of `06-deadlines-and-tasks.md` — list each event updated or deleted and the new event(s) created, with event IDs if helpful. This creates an audit trail if the calendar and the MD file ever diverge again.

**Common failure mode to avoid:** Creating new events for a rescheduled order while leaving the old events on the calendar. This produces duplicate deadlines where the old date is still set to trigger a 3-day reminder, and the calendar stops being a reliable source of truth.

### Calendar Tools by Provider

| Step | Google (`calendars.provider: google`) | Outlook (`calendars.provider: outlook`) |
|---|---|---|
| Search a calendar | `list_events` with `calendarId`, `fullText: "[Nickname]"`, `startTime`/`endTime`, `orderBy: startTime` | `outlook_calendar_search` with `query: "[Nickname]"` (or `"*"`), `calendarName` (omit for the default calendar), `afterDateTime`/`beforeDateTime`, `order: "oldest"`; 25 results per call — page with `offset`/`nextOffset` until none remains |
| Read one event | `get_event` | `read_resource` with `calendar:///events/<id>` |
| Create | `create_event` with `calendarId`, all-day `start.date`/`end.date` or timed `start.dateTime`, `colorId`, `reminders` | `outlook_create_event` with `calendarId` (the calendar's id; omit for the default calendar), `subject`, `start`/`end` as `{dateTime, timeZone}` (`calendars.time_zone`), `body`, `importance` |
| Update | `update_event` | `outlook_update_event` with `eventId`; send only the changed fields |
| Delete | `delete_event` | `outlook_delete_event` with `eventId` (the event goes to Deleted Items) |

Resolve each tool's exact name from the live tool list; never copy a connector id from a document or transcript.

**Outlook rules.** The Microsoft 365 connector cannot set all-day events, colors, or reminders, so:

- **Deadline events** are timed events from 9:00 to 9:15 AM in `calendars.time_zone` on the due date, `showAs: "free"`, with "Due" in the title as usual. When a rule or order sets the time of day (e.g., 5:00 PM), use that time instead and say so in the body.
- **Color** is replaced by `importance`: `high` for our deadlines, `low` for the opposing side's. A user who wants colors can add an Outlook conditional-formatting rule on importance or on "(Defense)" in the subject.
- **Reminders** are the calendar's default; the confirmation table shows "Outlook default". For a statute-of-limitations deadline, also create a warning event 30 days earlier (`[Nickname] - SOL in 30 days: [claim] (deadline [date])`, `importance: high`) so the lead time survives without a reminder. The daily brief lists every deadline in the next seven days.
- **Never add attendees** unless the user asks: the connector emails an invitation to each attendee on create, and a cancellation on delete.
- **Calendar ids.** Search finds calendars by name; create needs the calendar's id. To get it, search the calendar by name for any event and read that event (`read_resource`); its `calendar.id` is the id. Record both name and id in the Calendar Selection table above. If the calendar has no events yet, ask the user to add one placeholder event to it, then read it.
- **Team mode.** Each user's connector writes to calendars in that user's own mailbox. A deadlines calendar shared from another person's mailbox can be searched (`calendarOwnerEmail`), but the connector may not create events in it; if a create fails, write nothing else, report it, and give the user the entries to add by hand (or use a Microsoft 365 group calendar the user owns).
- **Time zones.** Search results give `start`/`end` as `{dateTime, timeZone}`: a wall-clock time in the named zone (often UTC). Convert before comparing with case-file dates; read an all-day or deadline event's date from its `YYYY-MM-DD` part.

**Google date shape.** The Google Calendar connector returns all-day event dates as full ISO strings at UTC midnight (`start: { date: "2026-04-27T00:00:00Z" }`), not the plain `YYYY-MM-DD` form of the native API. Parsing that value with `new Date(...)` renders the **previous calendar day** anywhere west of UTC. In any code that consumes these events (the Case Dashboard included), detect `start.date`, extract the `YYYY-MM-DD` portion, and construct the date in local time. Timed events arrive on `start.dateTime` with an offset and are unaffected.

**Calendar and email on the web (no connector).** A user whose profile sets `calendar_access: web` or `email_access: web` has no working connector for that service (`calendars.access: web` in firm settings makes the web the default for every profile that does not say otherwise). Claude then works in the service's web page (Outlook on the web, Google Calendar, or Gmail) through Claude in Chrome, in a tab of its own:

- **Read only what the page shows.** Take each event's title, date, all-day or start and end time, and organizer, or each message's sender, subject, time, and preview, from the page's accessible labels. Never call the service's internal APIs, and never read, copy, or reuse sign-in tokens, cookies, or request headers.
- **Search** can fail in a web calendar. Read the week view instead, moving week by week, and keep the events whose titles start with a case nickname.
- **Create, update, delete** only after the user confirms the protocols table, in the web event form, one event at a time. Never add attendees or send an invitation, a reply, or a "propose new time." The web form allows all-day events and reminders, so the connector's 15-minute-event rule above does not apply: deadlines are all-day events in the firm's title format.
- **Invitations from others** cannot be changed by an attendee. When one needs a change, tell the user and suggest asking the organizer; never edit the attendee's copy.
- **Email** is read, never changed: the message list first, a message opened only when the list does not show what is needed, an opened unread message marked unread again, and never a link or an attachment opened. Single-key shortcuts may be on: click into a field and confirm it has focus before typing, and discard any compose window that opens by accident.
- **Sign-ins.** Click through sign-in steps that need no password (an account picker, "Continue" on a single-sign-on page, "Stay signed in?"). Never type or submit a password, a code, or a CAPTCHA; stop, skip that source, and tell the user.
- If the browser or the service cannot be reached, say so and work from the case files. Never guess a calendar date.

### The Calendar Is the System of Record for Dates

The user works from the calendar (Google or Outlook) directly, including when not working in Cowork, adding, moving, and annotating entries there. The calendar is therefore the authoritative record of **dates, times, and settings** — hearing dates, filing deadlines, continuances, and vacaturs — and it is frequently ahead of the case-analysis files.

**The rule:**

1. **Where the calendar and a case-analysis file disagree about a date, time, or setting, the calendar controls.** Update the case file to match, and log the reconciliation in the Update Log.

2. **The calendar governs dates. The case files govern everything else** — phase, strategic posture, claim status, party and counsel information, and the substance of what a deadline requires. Do not overwrite narrative analysis with a calendar description.

3. **A calendar entry is not a primary source.** Adopt its date, and carry forward any `{verify}` flag in the entry's description. Where the entry cites a hearings schedule or a chambers list rather than an order, flag the underlying order for retrieval into `docket/` rather than treating the date as documented.

4. **Never silently overwrite a case file with a newer fact from the calendar.** Record what changed, the calendar event ID, and the source the entry cites.

5. **A calendar entry that is contradicted by an order in `docket/` is an error to surface, not a conflict to resolve by rule.** Present both to the user and wait.

### Weekly Calendar Audit

The weekly dashboard refresh audits the calendar against the case files; a user who takes the morning run (morning-run skill) also gets the audit every morning for their daily cases. Modification-time scanning alone is not sufficient — it misses cases whose calendar entries have moved while their files sat untouched.

Every weekly pass must:

1. Pull all events from the deadlines and personal calendars for the next 120 days.

2. Diff each event against the corresponding case's `06-deadlines-and-tasks.md` and `00-master-summary.md`.

3. For every mismatch, reconcile the case file to the calendar and log it.

4. Report in the run summary, in both directions:
   - **Calendar ahead of files** — case files corrected.
   - **Files ahead of calendar** — proposed calendar corrections, presented for confirmation under the workflow above. Do not write to the calendar without it.
   - **Deadlines on the calendar with no case-file counterpart**, and the reverse.

## 12. Task Protocol

All commands and skills that create tasks must follow these standards. **Always pause and present proposed tasks to the user for confirmation before creating them.**

### Task App

`tasks.app` in `_system/firm-settings.md` names where tasks live:

- **`todoist`** — Todoist, through the Todoist connector. Each case has its own Todoist project (table below).
- **`tasklist`** — the built-in Task List: the tasks live in the Case Dashboard's own database (task-list skill), and people add, edit, complete, and reschedule them on the dashboard's Tasks page, where a task can also have a start date, repeat, and carry a label. One list for the firm; each task carries its case folder name. Dashboard URL: `{task-list-page-url}`
- **`none`** — no task app. Report the proposed tasks to the user in the chat and in the run report; do not record them anywhere.

"Create a task" anywhere in the plugin means: in the app named here, after the confirmation table below. Where a skill says "project," read "the case's list" for the Task List.

### Case Lists

Tasks are classified by case — a Todoist project per case, or the `case` field on the Task List — never by tags.

| Case Short Name | Todoist Project Name | Todoist Project ID |
|-----------------|----------------------|--------------------|
| *(Todoist firms: add project IDs as cases are created)* | | |

Todoist: when creating a new case, create a corresponding Todoist project and add its ID to this table. Task List: nothing to create; the case folder name is the list.

Firm-level tasks that belong to no case (plugin maintenance, timesheet follow-ups, admin) go in the firm's own Todoist project (`tasks.firm_project` / `tasks.firm_project_id`) or, on the Task List, with an empty `case`. Do not put firm tasks in a case's list.

### Priority Levels

**P2 is the default.** Assign P2 unless the task meets the P1 or P3 criteria below. Do not use P1 merely because a task has a near-term due date; a due date already conveys urgency. Only one or two P1 tasks should exist per case at a time.

| Priority | Criteria |
|----------|----------|
| **P1** | Exceptionally urgent only — a task that must be done immediately, where delay causes real prejudice (a deadline about to run, a filing that cannot be cured, a court-ordered obligation coming due) |
| **P2** | **Default.** Tasks assigned to you — important, to be done when you have time |
| **P3** | Tasks delegated to someone else, and tasks you do not need to begin working on yet |
| **P4** | Not used |

### Subtasks

For tasks related to a brief or other major deliverable, use subtasks under a parent task for that deliverable. For example, a parent task "Draft Opposition to Motion to Sever and Stay" may have subtasks for research, outline, drafting sections, and cite-checking. (Task List: set each subtask's `parent` to the parent task's id.)

### Tags and Labels

Classify tasks by case through the case's list, never by a tag or label. Claude adds no tag or label to a task unless the user asks for one. A firm that wants them may use them to mark the kind of work ("Brief," "Discovery"): Todoist's labels, or the Task List's single label field, which the dashboard's saved views can filter on.

### Start Dates and Repeating Tasks (Task List)

- **Start date.** A task may have a start date as well as a due date. It then shows as in progress every day from the start date through the due date, so a brief due in two weeks stays on the day's list while it is being written. Give a task a start date when the user says when work on it begins.
- **Repeating tasks.** A task may repeat daily, every weekday, weekly, monthly, or yearly. The next occurrence is created when the current one is checked off, never on a schedule (task-list skill).
- **Reminders.** A task may ask for a desktop reminder, which appears only on a computer where the dashboard is installed as a desktop app and that app is running. Court deadlines are never left to a reminder; they go on the deadlines calendar (Section 11).

### Task Creation Rules

- **The task app is the single system of record for tasks.** Do not write parallel task lists into case analysis files; `06-deadlines-and-tasks.md` carries deadlines and a task reference only.
- Every task goes in the list for its case
- Include a due date when one exists (filing deadlines, hearing dates, or reasonable target dates)
- Do NOT create tasks for opposing party deadlines (those are tracked on the Deadlines calendar only)
- When a document intake creates both a calendar deadline and a related action item, the task should reference the deadline (e.g., "Draft Opposition to Motion to Sever and Stay — due June 8, 2026")
- Before creating a task, check the case's list for an open task describing the same action; report it instead of adding a duplicate

### Confirmation Workflow

Before creating any task, present a summary table to the user:

| # | Task | Case | Priority | Due | Parent Task |
|---|------|------|----------|-----|-------------|

Task List: add a Start column when any proposed task has a start date.

Wait for explicit user confirmation before writing to the task app. If the user corrects any detail, update accordingly.


## 13. Plugin Build and Install Audit Protocol

Two failure modes have corrupted plugin builds in the past. First, Cowork's installer overwrites existing files in place without truncating, so any file that grew between versions is silently clipped at the prior byte length while the install reports success (bug reported to Anthropic May 19, 2026). Second, building from a stale source silently regresses files — the defective legal-v3.3.1 build sourced convert-to-word from the outdated standalone `.claude/skills` duplicate. Every plugin build and install must follow this audit protocol.

### Queueing changes between builds

This section applies only to a firm that maintains its own copy of the plugin (`plugin.updates: developer` in `_system/firm-settings.md`). A firm that installs BartleBot from GitHub builds nothing and has no queue: the learn skill changes the firm's own protocols and settings, and offers to draft an email to hello@bartlebot.com when the plugin itself would have to change.

Plugin changes are queued in `_system/plugin-builds/pending-plugin-edits.md` (the `/bartlebot:learn` command writes there) and applied in batches. A build session applies every queued entry, then moves the consumed queue file to `plugin-builds/Archive/`. Firm Word-formatting rules that must apply before the next build go in `_system/word-conventions-pending.md`, which the Word skills read at runtime.

### Before building

1. Read the installed `plugin.json` version from the active plugin directory and bump from that number, never from memory. Confirm work from other sessions is present in the source before building on it. A firm build of an upstream release takes that release's number with a `-local.N` suffix (2.12.0-local.1, then 2.12.0-local.2), so it never collides with the plugin author's numbers. Keep each upstream release the firm merged in `_system/plugin-builds/upstream/`: the next merge is three-way, from that release (the base) to the firm's build and to the new release. When a release took a file from the firm's own build, merge that file with that firm build as the base; with the earlier release as the base, the firm's text comes through twice. Firm Word-convention sections are numbered from §101 for the same reason.
2. Build from the installed plugin files or the most recent verified archive in `_system/plugin-builds/`. Never source skill files from the standalone `.claude/skills` copies — they lag the plugin.
3. Compare every file's size in the new source against the same file in the two most recent archived builds. Any file smaller than a prior version must be explained by an intended change; otherwise the source has inherited a clip or a stale copy. Reconstruct from the prior fuller version before building.

### After building

4. Verify every text file in the archive ends cleanly: trailing newline, complete final section (`unzip -p archive.plugin path | tail -3`).
5. Save the artifact as `_system/plugin-builds/bartlebot-vX.Y.Z.plugin` and move the superseded build to `Archive/`. Label any defective build as such when archiving it.

### After installing

6. Audit every installed file against the build artifact by size (and hash where possible). Any mismatch means silent truncation; do not run downstream automations until resolved.
7. If truncation is detected: uninstall the plugin completely and reinstall fresh. If that fails, install under a new plugin name. Manual file replacement in the plugin directory is blocked by Windows permissions.

### Constraints

- Frontmatter. A skill's `name` equals its folder name (lowercase letters, digits, hyphens; 64 characters at most). A `description` is 1,024 characters at most and has no angle brackets; the `plugin.json` description stays under 500 characters. A description may change when an approved edit calls for it; list each changed description in the build's history entry. A firm that merges new releases into its own build takes the release's description unless it has its own reason to differ.
- Write large files (over roughly 15 KB) via a Python heredoc rather than the Write tool, and verify line count and final line afterward.

## 14. Complex Filings and Document Shells

### Filing Checklist System (bartlebot:filing-checklist skill)

Any filing composed of multiple documents (motion + declarations + exhibits + proposed orders) gets its own folder inside the case's `drafts/` folder, named `YYYY-MM_<Filing-Name>` (e.g., `2026-07_PA-Filing`). Within it:

- `00_Filing-Checklist.docx` — a No. | Title | Status table listing every document in the filing. The checklist is the single source of truth for filing status.
- Working drafts named with two-digit serial prefixes matching the checklist (`01_`, `02_`, ...), so the folder sorts in checklist order. Once a markdown draft has been converted, the `.docx` is canonical and the `.md` moves to the folder's `_archive/` subfolder.
- `Filing/` subfolder — finalized documents in PDF, same serial prefix and name. A document moves here only when signed (if a declaration), assembled with its exhibits, OCR'd (if a scan), and caption-verified. Update the checklist status when it moves.
- `_superseded/` subfolder — superseded drafts, defective executions, and wrong-signer versions, moved out of the root and `Filing/` so they never get filed by mistake. Rename to say why it was superseded.
- **Unredacted executed originals do not belong in the filing folder.** E-sign envelopes with audit trails, unredacted signature pages, and executed declarations that reveal a pseudonymous plaintiff's true name (in the signature script, audit trail, or metadata) stay out of the filing folder: the unredacted signature pages destined for the final executed agreement go in `settlement/executed-originals_DO-NOT-FILE/` (that folder holds nothing else — no superseded versions, no envelopes), and e-sign envelopes, audit trails, and as-received executed declarations go in `settlement/e-signature-records_DO-NOT-FILE/` (use equivalent folders beside the filing folder in a non-settlement matter). The filing folder holds only drafts and file-ready versions — redacted where a true name would otherwise appear. Signature pages sent to opposing counsel are the unredacted originals; only the version filed with the court is redacted.

Consistency checks on every document added: party names and singular/plural usage against the operative complaint; case number, court, judge, and department against the docket; exhibit and Bates cross-references; unresolved placeholders.

### Document Shells (bartlebot:word-templates skill)

Each case's `templates/` folder holds Word shells — documents containing everything constant about the case's filings (attorney block, caption, case number, judge/department, signature block or jurat, firm paragraph styles) with `{PLACEHOLDER}` markers for everything that varies. Naming: `<CaseNickname>-<Type>-Shell.docx` (Declaration, Pleading, Proposed-Order).

- Source shell captions from filed documents in `docket/`, never from memory; confirm with the attorney before saving.
- Check `templates/` for a suitable shell before creating any court-filed `.docx`; copy the shell (never edit it in place) and fill placeholders via run-level edits that preserve styles.
- When a constant changes (judge reassignment, party changes, consolidation), update the shell first and flag pending drafts built from the old shell.
- Firm-wide (non-case-specific) templates remain in `_system/templates/`.
- **Correspondence template**: Use `_system/templates/{your-letterhead}.dotx` as the template for the firm's letters and correspondence (demand letters, meet-and-confer, client communications). Copy it; never edit the template in place.

## 15. Pre-Filing Final Checks

Run these checks before ANY filing is finalized — a single document or a complex package. (For complex filings, the filing-checklist skill incorporates them.)

1. **Confidentiality review.** Two layers. (a) Rule-mandated redactions: material designated confidential under a protective order, personal identifying information restricted by court rules (e.g., Fed. R. Civ. P. 5.2; Cal. R. Ct. 1.201; Tex. R. Civ. P. 21c), medical information, financial account numbers, trade secrets, or minors' names — always redact, retaining trailing digits as permitted. (b) Client privacy beyond the rules: unrelated transaction history, counterparty names, payroll deposits, age-revealing entries, and similar personal detail in exhibits. File only what the claim needs — excerpt or line-redact statements and records to the relevant entries. Use true redactions (underlying text removed and verified by post-redaction extraction), retain unredacted originals in the case file, and prepare any required sealing motion before filing — do not file first and fix later.
2. **Case number check.** Verify the case number is correct everywhere it appears — caption, page footers, notices, proposed orders, exhibit slipsheets, and the headers and footers of attachments. Documents adapted from another case, a related or consolidated case, or an earlier phase of the same case are the common source of stale case numbers.
3. **Current-date check.** Before dating any document or letter, verify today's date with a live check (shell `date`), never from earlier conversation context. Long-running threads span days; a date carried forward from earlier in a conversation is presumptively stale.
4. **Irreversible electronic submissions.** Before any irreversible submission (e-filing, regulator portal, agency form), capture the full review screen text into the record and verify every field against the case file. After submission, capture the confirmation — ID numbers, response deadlines — and log both in the case's Mailing Log the same day. Portal-specific mechanics live in the plugin's `references/regulator-complaints/` (e.g., `cfpb-portal-mechanics.md`).

Report the results to the user before filing. A signed document with an error must be flagged for correction and re-execution.

## 16. Record on Appeal Cite Crosswalk

When the clerk serves only a Record on Appeal *index* (not a paginated record), build a crosswalk so record cites can be generated and verified:

1. Extract the index's instrument list — each entry carries the instrument's R-page range.
2. Filed document PDFs map page-for-page onto the range: **R = range start + PDF page − 1** (the e-filing header pages count).
3. Validate the arithmetic against known cites in the opposing brief before relying on it (confirm at least three independent cites).
4. Consolidated records list many documents twice (once per lower-tribunal case number). Cite the range the opposing brief used, for consistency.
5. Save the crosswalk as a work-product reference (e.g., `work-product/Record-Cite-Crosswalk.md`).

When the opponent may be recycling arguments from a prior appeal, obtain the prior appellate briefing early — it supplies both the responsive structure and pre-verified record citations (in prior-appendix format needing conversion).

## 17. Tagging Chronology and Docket Entries (Filtered Views)

The case-analysis files stay in Markdown. Filterable, formatted views — a mini-chronology on one issue or witness, a docket summary limited to dispositive motions — are generated **ad hoc** from the tagged tables by the case-view skill and are never saved as a second source of truth. What makes filtering possible is the tags, so tagging is part of intake, not an optional extra.

### 17.1 `07-procedural-history.md` — Category column

Every row of the Docket Summary table carries a `Category` cell using **only** this vocabulary:

| Category | Covers |
|----------|--------|
| `pleading` | Complaints, answers, amended pleadings, cross-complaints, stipulations or motions for leave to amend |
| `dispositive` | Motions to dismiss, demurrers, judgment on the pleadings, summary judgment/adjudication, motions to strike claims, and rulings on them |
| `class-cert` | Class certification motions, oppositions, replies, and orders; motions to strike class allegations; decertification |
| `discovery` | Non-motion discovery activity on the docket: stipulated protective orders, ESI protocols, deposition notices, discovery referee appointments, discovery plans |
| `discovery-motion` | Motions to compel, contested motions for protective order, motions to quash, discovery sanctions, IDC statements and rulings |
| `settlement` | Mediation-related filings, preliminary and final approval motions and orders, court checklists, notice-plan filings, administrator declarations, fee and service-award motions, cy pres |
| `scheduling` | CMC statements, scheduling orders, continuances, briefing schedules, minute orders whose only effect is to set or move a date |
| `venue` | Removal, remand, transfer, coordination/consolidation, related-case notices, forum non conveniens, motions to compel arbitration |
| `trial` | Pretrial statements, motions in limine, exhibit and witness lists, trial briefs, jury instructions, verdicts, judgment |
| `appeal` | Notices of appeal, writ petitions, appellate briefing and orders, remittitur |
| `admin` | Appearances, substitutions, pro hac vice, proofs of service, notices of unavailability, sealing motions, judicial assignments, § 170.6 challenges |

Rules:
- One primary category, listed first. Add a secondary after `; ` only when the entry genuinely does two things (a minute order continuing the preliminary-approval hearing is `settlement; scheduling`). Never more than two.
- Classify by **function**, not by document type. An opposition to a motion to compel is `discovery-motion`; a court checklist for preliminary approval is `settlement`; a stipulation to file an amended complaint is `pleading`.
- Do not invent categories. If nothing fits, use the closest category and flag `{category?}` in the Significance cell so it surfaces for review. Proposals to extend the vocabulary go in `_system/plugin-builds/pending-plugin-edits.md`, not into a case file.
- `Filed By` is also a filter axis — use the fixed short form (`Plaintiffs`, `Defendants`, `Court`, `Joint`, or a named third party). Judicial officer, department, and service details go in `Significance`.
- `Docket Entry` is a **one-line title** (≤ ~80 characters), the way the document would read on a docket sheet. Everything else — service time, page count, what it does, what it changes — goes in `Significance`, which the generated view collapses behind a disclosure arrow. A `Dkt.` column carries the docket/ECF number where the court assigns one; `—` otherwise.

### 17.2 `02-chronology.md` — Issues and Witnesses columns

Every row of the Timeline table carries `Issues` and `Witnesses` cells:
- **Issue slugs** mirror the headings in `04-legal-issues.md` where the fact bears on a contested legal issue (lowercase, hyphenated, e.g. `release-scope`). Where `04` has no matching heading — typical for liability facts in a case whose live issues are procedural — use factual-topic slugs tied to the claims and elements in `01` (e.g. `meta-pixel`, `consent`, `targeted-ads`). They are case-specific.
- `02` holds **liability facts only**: defendant conduct, plaintiff conduct and disclosures, consequences, and claim-bounding dates. Filings, orders, mediation, and settlement events belong in `07`, whatever their significance. A row sourced only to a pleading is marked `{TAC only}` (or the pleading's short name) in Significance until a discovery source is added.
- **Witness slugs** mirror the people in `03-witness-summaries.md` — last name, lowercase (`smith`, `jones`); disambiguate collisions with a first initial (`j-doe`, `jn-doe`). Tag a witness when the event is something that person did, said, received, or would be examined about — not merely because they are the declarant cited in Source.
- Separate multiple slugs with `; `. Use `—` when nothing applies. Never leave the cell blank.
- Every slug in use appears once in the file's **Tag Legend** with what it refers to. Add to the legend the first time a slug is used. Slugs are stable: rename by find-and-replace across the file, never by adding a synonym.
- When a new heading is added to `04` or a new person to `03`, add the matching slug to the legend and tag any existing rows it applies to.

### 17.3 Intake

The intake matrix (Section 4, Step 3) already routes documents to `02` and `07`. When adding a row, fill the tag cells in the same edit. A row without tags is an incomplete entry.

### 17.4 Generating views

Views are generated by the case-view skill on request ("mini-chron on the release-scope issue for Acme", "docket summary of discovery motions in Widget", "everything the mediator touched"). The skill parses the tagged tables, renders a self-contained HTML artifact with interactive filters, and does not write anything into the case folder unless the user asks for a saved copy (which goes to `work-product/` as an HTML file with the generation date in the name). If a requested slug does not exist in the file's legend, the skill says so rather than fuzzy-matching.

### 17.5 Backfill

Cases created before this section existed have untagged tables. Tag a case's `02` and `07` the first time any task touches either file, or on request. When backfilling, add the Tag Legend from the current `02` template. For `07`, add the one-line pointer to §17.1 for the Category vocabulary; do not copy the vocabulary table into the case file (a second table under Docket Summary can be misread as the docket).

## 18. Prospective Client Intake

A prospective client — plaintiff side or defense side, or a prospective class representative — has no case folder. Intake records live in `_intake/<Last-First>_<YYYY-MM-DD>/` (an organization uses its short name) — `intake-record.md` (the completed core questionnaire, matter module, and intake screen, plus the class-representative module and screen in class matters, marked attorney work product) with collected documents in `documents/`. The client-intake skill writes them; nothing else does.

- Intake creates no tasks and no calendar entries. Engagement decisions are the attorney's; the record carries facts and screen results only.
- When the firm is retained, `/bartlebot:open-case` moves the prospect's `_intake/` folder into the case's `engagement/` (keeping the folder name) and uses the record's device list for the preservation letter.
- A prospect who is not engaged keeps their `_intake/` folder for one year, then it is moved to `_processed/` for the attorney to purge.
- The record contains personal information and, in some matters, medical, financial, or other sensitive information. It is not summarized into case-analysis files, memory, or the case index.

## 19. Closing a Case

Closing begins only when the case is over: the case has been finally disposed of — a signed dismissal order or final judgment, or the forum's equivalent (e.g., in Texas state court, a notice of nonsuit, which is effective on filing; in federal court, a Rule 41(a)(1) notice or stipulation of dismissal) — and no appeal, post-judgment motion, or settlement obligation remains open. Work the steps in order. Every step that deletes, sends, or publishes something waits for the attorney's approval under the confirmation workflows in §§ 11–12.

### Step 1: Confirm the case is over

- The signed dismissal order or judgment, or the forum's equivalent (e.g., a file-stamped notice of nonsuit in Texas), is in `docket/`.
- Deadlines for a new-trial motion, appeal, or certiorari have run, or were waived in the settlement.
- Every settlement obligation is performed and recorded in the case files. Examples are payment, the nonsuit or dismissal filing, and any agency withdrawal.
- Trust disbursement and the billing-system project are handled by the firm's accounting staff outside this system. Record the date they confirm disbursement; do not perform either step.

### Step 2: Protective orders, confidentiality agreements, and produced documents

1. Search `docket/`, `discovery/`, `settlement/`, and `engagement/` for every protective order, confidentiality stipulation, clawback or ESI order, and settlement clause that addresses the handling of documents at the end of the case.
2. For each one, record in `05-discovery-status.md` what it requires: return or destruction, the deadline, whether certification is required, and whether counsel may keep an archival copy of pleadings and work product.
3. **Material we received.** Identify every document designated under the order, including copies held by experts, vendors, and co-counsel. Return or destroy it by the deadline. Send any required certification.
4. **Material we produced.** Prepare a letter to opposing counsel requesting return or destruction of our client's produced documents under the order, if the order allows the request.
5. If no protective order or document-handling clause exists, say so in the closing log entry.
6. Separately, note any continuing confidentiality obligation on the firm or the client, for example a settlement confidentiality clause, for use in Steps 3 and 6.

### Step 3: Termination-of-engagement letter to the client

Drafted from `_system/templates/Termination of Engagement Letter.dotx` (firm letterhead; bracketed labels mark optional paragraphs, braces mark fill-ins, and every optional paragraph that does not apply is deleted) and sent by the attorney. The letter:

1. encloses the signed dismissal order, judgment, or filed notice of nonsuit and explains its effect in plain terms (with or without prejudice; whether the client can refile);
2. states that the firm's representation ends as of the letter's date, and that any new or related matter would require a new engagement;
3. summarizes the outcome: settlement payment or judgment, and the date of disbursement once accounting confirms it;
4. reminds the client of continuing obligations, such as settlement confidentiality, and of the claims the client released;
5. recommends that the client consult a tax adviser about the recovery, without giving tax advice;
6. notes anything still open outside the case that the firm is not handling (for example, a pending regulator complaint or a claim against a non-party), and who is responsible for it;
7. states the file-retention commitment: **the firm will keep the client's file for at least five years from the date of the letter.** It also tells the client how to ask for a copy or the return of original documents. Do not promise a longer period, even though the firm often keeps files longer;
8. thanks the client.

The template's cc: block names the firm's partners. If a protective order applies, add a sentence saying how produced documents will be handled (Step 2). Save the letter in `correspondence/` and log it in the Mailing Log.

### Step 4: Calendar, tasks, and monitoring

1. List every future calendar event for the case on every calendar named in § 11 (deadlines, hearings, reminders). After the attorney approves, **delete** the events. Past events stay.
2. List every open task for the case. Todoist: the open tasks in the case project; after the attorney approves, **delete** them, then archive the project and remove the project's row from the § 12 table. Task List: query the open tasks whose `case` is the case folder; after the attorney approves, **delete** them in one batch (task-list skill). `none`: nothing to delete. Record the closing date beside the case in the case-index Closed row.
3. **News monitoring.** Identify any alerts, scheduled tasks, or saved searches set up for the case (for example by `/bartlebot:open-case`). Turn them off or delete them after the attorney approves. Recurring scheduled tasks tied to the case, such as a weekly docket check, are removed the same way.
4. In the case files, strike completed or vacated entries in `06-deadlines-and-tasks.md`; do not delete them (§ 11).

### Step 5: Dashboard and case index

1. In `_system/case-index.md`, move the case's row from Active to Closed with the disposition and the date closed. Remove the case from any group in the group table.
2. Rebuild the case dashboard (`/bartlebot:case-dashboard`) so the closed case no longer appears.
3. Update the folder path in `cm-lookup-data.json` only through the sync process; do not hand-edit it.

### Step 6: Firm website (flag only)

Flag for the attorney whether to add the result to the firm website. Before anything is drafted, check (a) any settlement confidentiality clause, which may bar disclosing the amount or the terms; (b) whether the client consents; and (c) the advertising rules of the governing state bar for statements about past results {verify the current rule before drafting}. Never draft or post website content without the attorney's instruction.

### Step 7: Final case-file entries and archive

1. Add a final entry to `00-master-summary.md` (Posture: CLOSED, disposition, date) and to `07-procedural-history.md`. In `06-deadlines-and-tasks.md`, add a closing log entry listing each step above and its result.
2. Process anything left in `_inbox` for the case, and move or delete working files in `drafts/` that the case no longer needs. Raise deletions with the attorney first.
3. Move the entire case folder to `zz_closed/[Case-Short-Name]/`. (The `zz_` prefix sorts the folder last in File Explorer. The weekly dashboard refresh skips `zz_closed` when it inventories cases and drops any case found there.) Do not rename or reorganize the folder's contents. Record the new location in the case-index Closed row.
4. Closed folders are read-only for ordinary work. Reopening a case (for example, to enforce a settlement) means moving the folder back and logging the reopening in the master summary.

## 20. Links in Case Files (Obsidian)

The BartleBot folder is also an Obsidian vault, used to browse the case knowledge base (the case-analysis files, deposition and case summaries, research notes) and the documents they cite. Links serve that browsing; they are never part of a work product.

**Markdown notes link; Word documents never do.** The knowledge base is every `.md` file in a case folder except under `drafts/`, `templates/`, and folders whose names start with `_`. Those notes link to the documents they cite. Letters, pleadings, and anything else drafted for use outside the vault carry no links: drafts meant for Word are written without them, and `md2docx.py` reduces any link it finds to its plain text (word-document-conventions §32).

**Link form.** A standard Markdown link with a path relative to the note, forward slashes, and spaces written `%20`. The visible text stays what the note already said:

- `[docket/2024-01-09_Complaint.pdf](docket/2024-01-09_Complaint.pdf)` (from a note at the case root)
- `[2024-04-24_Moore-Depo-Transcript.pdf](../depositions/2024-04-24_Moore-Depo-Transcript.pdf)` (from a note in a subfolder)
- `[Smith v Facebook Inc (ND Cal).pdf](../issue/Smith%20v%20Facebook%20Inc%20(ND%20Cal).pdf)`
- another case: `[Roe-v-Widget/docket/….pdf](../Roe-v-Widget/docket/….pdf)`
- a page: append `#page=N` (the PDF page, not the transcript page): `[Moore Depo 83:16](depositions/2024-04-24_Moore-Depo-Transcript.pdf#page=22)`

No wikilinks (`[[…]]`), no links into `_system/`, and no links to web pages in place of the filed copy. Relative paths keep working when a whole case folder moves to `zz_closed/`.

**When links are written.** When a document is filed (the inbox workflow) and whenever a note first cites a document. Then run the link check on that case.

**Link check.** `_system/scripts/link_case_files.py` (the plugin ships the same script at `skills/case-analysis/scripts/`). `python3 _system/scripts/link_case_files.py "<BartleBot folder>" --case <Case-Folder> --apply` links every cited path or dated file name that resolves to exactly one file, repairs links whose target moved (unique name), copies each note it changes to `_system/link-reports/backups/` first, and writes a report to `_system/link-reports/`. It never guesses: missing files, elided names, and names shared by different files are reported and left as written. Without `--apply` it is a dry run. Run it after any session that files, moves, or renames documents or edits case notes; a weekly scheduled run covers all active cases (closed cases in `zz_closed/` are skipped unless named with `--case`).

**Case summaries link their opinions.** Every case summary has a **File:** line under its title linking the Westlaw PDF of the opinion (and the highlighted copy, if any). `_system/scripts/link_summary_pdfs.py` adds the line to summaries that lack it, matching by case name and reporting anything it cannot match; the weekly run includes it.

**Standing case views.** Each case folder keeps `_Docket and Chronology.html` at its top level (the underscore sorts it above the numbered files; pin it with Obsidian Bookmarks for one-click access), a local, filterable page built from `02-chronology.md` and `07-procedural-history.md` by `_system/scripts/case-view/build_case_views.py` (case-view skill). Each entry's source links open the cited document (notes open in Obsidian). It is never published to claude.ai and loads nothing from the network. Rebuild it (`--case <Case-Folder>`) after any edit to either file; the weekly run rebuilds all cases. `00-master-summary.md` links to it, and the Case Dashboard's Overview tab copies its path; opening it uses the system's default browser. Its contents never go to claude.ai, the docket included.

**Moving or renaming a document** outside Obsidian breaks links to it until the next link check repairs them, so run the check right after. Inside Obsidian, renames update links automatically.

**Obsidian settings** (in `.obsidian/` at the vault root; the plugin ships them at `references/obsidian/`): Files and links → New link format "Relative path to file," "Use [[Wikilinks]]" off, "Automatically update internal links" on; Excluded files covers `_system/`, `_inbox/`, `_processed/`, `_intake/`, `_references/`, `_to_delete/`, every `_archive`, `_superseded*`, `templates`, and `drafts` folder, and production volumes (search, graph, and link suggestions skip them; links into them still open); the CSS snippet `claude-cases-hide.css` hides the same system and working folders in the file explorer.

## 21. Team Mode (Several Lawyers, One Folder)

Applies only when `_system/firm-settings.md` sets `team.mode: team`. The full rules are in the team-mode skill; this section is the firm's summary.

- **One writer per shared file.** Each case's acting manager writes its case files `00`–`08` and files its documents; the firm-wide manager writes `case-index.md`, this file, `CLAUDE.md`, `firm-settings.md`, `_system/templates/`, and `_system/intake-checklists/`. Everyone else queues suggestions: `[Case]/_queue/` for a case, `_system/_queue/` for firm-wide files. New drafts are written by anyone.
- **Profiles.** Each lawyer's cases, roles (manager, backup, subscriber), away dates, run cadence, and email settings are in `_system/users/[Initials].md`, written only by that lawyer's Claude. `_system/case-roster.md` is generated from the profiles.
- **Calendar and tasks.** Anyone may add a deadline, event, or task after the duplicate check (search the same date and case nickname first; for tasks, the case's open tasks). A non-manager's write also leaves a NOTICE in the case queue.
- **Intake.** Each user drops documents into a private inbox outside the shared folder (`inbox_folder` in their profile) or attaches them in chat. Only that user's Claude processes them, and each document is claimed first with a marker in `_system/intake-seen/`, so no document is handled twice. The shared `_inbox/` is not used in team mode.
- **Manager runs.** `/manage-cases` applies routine suggestions, flags anything that needs judgment, verifies notices, and writes a report to `_system/manager-runs/`. It can run by hand, as its own scheduled task, or as the last step of a manager's morning run (`run_cadence: morning-run` in the profile), which keeps the Decisions page current each morning. Flagged items go on the Decisions page (its URL is recorded in §11 as "Decisions page URL"), where the case's acting manager chooses Approve, Modify, Postpone, or Ignore. The page changes no file. The next run carries the answers out: an approval recorded there by the acting manager is applied even by a scheduled run; an ignored item moves to the queue's `_ignored/` folder and is never raised again. A scheduled run that starts without the folder writes only a `_FAILED.md` file.
- **Away and coverage.** A manager sets `away_until`; the backup acts until then. Items waiting more than 48 hours are reported to the backup, who takes over only by agreement, recorded as a coverage entry in the backup's own profile.

## 22. Forum Rules

The plugin states general principles and uses California, Texas, and federal rules only as labeled examples. This section records the rules of the courts where this firm litigates, so every skill applies them. Where a skill needs a forum's rule (a response deadline, a motion deadline, a conferral requirement, a filing or caption format, a citation manual), look here first, then in the case's `court-procedures/` folder and `_references/`; if the rule is not recorded, research it or ask, flag it `{verify}`, and offer to add it here once confirmed. A court's own rule, local rule, or order always governs a case. The firm's usual forums and citation manual are in `practice` in `_system/firm-settings.md`.

| Forum | Rule | Source | Notes |
|---|---|---|---|
| *(Add rows as the firm confirms its forums' rules, e.g., "Texas state court — discovery responses due 30 days after service; Tex. R. Civ. P. 196.2, 197.2, 198.2")* | | | |
