# BartleBot™ — Getting Started

*For the work you would prefer not to do.*

BartleBot is a Claude Cowork plugin for litigation attorneys and paralegals in any
state or federal court, plaintiff or defense. It gives you a structured case file system plus commands and skills that draft briefs,
summarize authorities, prepare depositions and hearings, handle discovery, track
deadlines, and keep your time. This guide walks a new firm, or a new person at a
firm, through five steps:

1. Install the companion software (Section 1).
2. Install the plugin (Section 2).
3. Connect your calendar, task, and email apps (Section 3).
4. Set the plugin up for your firm (Section 4).
5. Open your first case (Section 5).

Joining a firm that already uses BartleBot? Do Sections 1–3, then run
`/bartlebot:setup`. It sees the existing setup and only asks about you (Section 6).

---

**Questions?** Ask Claude in the BartleBot folder ("how do I…," "what can you
do," "is there a command for…"). The help skill answers from this guide and the
skill files, and points to the exact command.

## 1. Companion software

**Required**

| Software | Why |
|---|---|
| **Claude desktop app**, on a plan that includes Cowork | BartleBot runs in Cowork. Team mode needs each lawyer on their own Claude account; a Team or Enterprise plan lets the firm share the Case Dashboard inside the organization. |
| **A folder on your computer for the case files** | The BartleBot folder must be an ordinary folder on your computer. One person working on one computer needs nothing more. A synced folder (the Dropbox desktop app, or OneDrive syncing a SharePoint library) is needed only when more than one person or more than one computer will use the case files; team mode always needs one, and everyone syncs the same folder. With OneDrive, set the folder to **Always keep on this device** so Claude can read files that would otherwise be online-only. |
| **Microsoft Word** (desktop) | Briefs, letters, and discovery come out as Word documents on the firm's templates, with content controls, line-numbered pleading paper where a court requires it, and Table of Authorities fields. |

**Recommended**

| Software | Used for |
|---|---|
| **Google Calendar** or **Outlook Calendar** | Court deadlines and hearings (protocols §11), the Case Dashboard's calendar panel (either provider, `calendars.provider`), the daily brief. Either provider works for everything; with Outlook, deadlines are entered as short events marked free, because the Microsoft 365 connector cannot set all-day events, colors, or reminders (protocols §11). |
| **Microsoft 365 (Outlook)** or **Gmail** | Drafting time entries from your email (the timesheets skill reads Outlook mail and your calendar), and the daily brief's "email to act on" section (either provider). |
| **Westlaw** | The research skills write Westlaw search strings and citation lists for you to run; you download the opinions and put them in the folder. Claude does not sign in to Westlaw. |

**Optional**

| Software | Used for |
|---|---|
| **Todoist** | Tasks, if the firm chooses it in setup: one project per case (protocols §12), phone reminders, the dashboard's task panels, the daily brief. Without it, use BartleBot's built-in **Task List** (kept in the Case Dashboard; no new account; start dates, repeating tasks, and saved views; no phone reminders; the daily brief lists what is due) or no task app. |
| **Obsidian** | Browsing the case files as linked notes. Setup can install the folder settings (Section 4, Step 6). |
| **Typora** (or another Markdown editor) | Reading and editing the case files, drafts, and other Markdown files in a formatted view outside Claude. |
| **FreshBooks**, with an **n8n** (or similar) automation | Posting approved timesheets and keeping the matter and timekeeper lookup current (Section 10). Without it, timesheets drafts entries only. |

Nothing else needs installing. Python, LibreOffice, and the document libraries the
skills use come with Claude's workspace.

---

## 2. Install the plugin

1. In Claude, select **Plugins** in the sidebar.
2. Select **Add**, then **Upload plugin**, and select the `bartlebot-vX.Y.Z.plugin` file. (If your firm distributes BartleBot through a GitHub repository set up as a plugin marketplace, select **Add**, then **Add marketplace**, enter the repository, and install BartleBot from it. **Check for updates** on that marketplace then pulls new versions.)
3. Confirm BartleBot appears under your installed plugins. Commands show up as
   `/bartlebot:<command>`, and skills start on their own when a request matches. The
   `bartlebot:` prefix is optional: `/open-case` works as long as no other installed
   plugin has a command of the same name.

**Updating from a file:** remove the old version first (on the **Plugins** page, open BartleBot and remove it), then install the new file. An in-place overwrite can
silently clip a file that grew between versions.

---

## 3. Connect your tools

### Step 1 — Connect the BartleBot folder

Create (or locate, if your firm already has one) the folder that will hold all your
cases. For one person on one computer, any folder on that computer works. If more than
one person or more than one computer will use the case files, put it inside your synced
Dropbox or SharePoint folder. Naming it `BartleBot` is
suggested, but any name works; setup records the name you choose. This guide calls it
the **BartleBot folder** whatever its name. In Cowork, connect that folder to your work
session. Claude reads and writes the case files there, on your computer.

### Step 2 — Add connectors

A connector signs Claude in to one of your apps with your own account. For each app
you use:

1. Select **Plugins** in the sidebar, then the **Connectors** tab.
2. Select **Discover**, search for the app, and open it.
3. Select **Connect to Claude**, sign in to the app in your browser, and approve access.
4. Confirm it shows **Connected** under **Your connectors**.

On a Team or Enterprise plan, an organization Owner must add a connector for the
organization before members can connect it; if you see **Request** instead of a
connect button, ask the Owner.

| Connector | What uses it |
|---|---|
| Google Calendar (Google firms) | Timesheets (your meetings and calls); calendaring in process-inbox, open-case, discovery-respond, and other commands; the dashboard; the daily brief |
| Todoist | Only if the firm chose Todoist for tasks: tasks in the same commands; the dashboard; the daily brief. The built-in Task List needs no connector |
| Microsoft 365 | Timesheets (Outlook mail); the daily brief for Outlook users; for Outlook calendar firms, all calendaring (the same commands as Google Calendar), the dashboard, and the daily brief |
| Gmail | The daily brief for Gmail users |
| Dropbox (or Microsoft 365 for SharePoint) | A fallback when a scheduled task starts without the folder attached: reading for the daily brief, and recording a failed manager run. Never used to edit case files |
| n8n | The firm's billing automation, if it has one |

### Step 3 — Turn connectors on and set permissions

In a chat, select **+** in the message box, then **Connectors**, and make sure the
ones you need are on. The first time Claude uses a tool, it asks for approval:
**Allow once** or **Always allow**. For tools a scheduled task uses (the daily brief,
the time write-up), set them to **Always allow** on the connector's page under
**Tool permissions**, or the unattended run will stop and wait for an approval.

---

## 4. Set up for your firm

Run:

```
/bartlebot:setup
```

Setup checks the folder first. In an empty folder it builds the system for a new
firm, the steps below. In a folder that already has `_system/protocols.md` it joins
you to the existing setup or edits your own settings instead (Section 6), and never
overwrites the firm's files without asking.

Before it writes anything, setup asks each user to read the BartleBot license and type
**I accept**, once per user, and records the acceptance in that user's own profile in the
firm's folder. When setup finishes, it points you to the registration form:
https://tally.so/r/J1lJ1J. Registration is free and optional.

### Step 1 — Folder structure

Setup creates:

- `_inbox/` — drop new documents here for processing (solo mode)
- `_processed/` — processed documents move here
- `_intake/` — prospective-client intake records
- `_system/` — protocols, firm settings, templates, intake checklists, the case index,
  and scripts
- a project `CLAUDE.md` with the firm's voice, tone, credibility, and citation rules

### Step 2 — Firm information

Setup asks, in short rounds, for:

- **Firm:** name as it appears on pleadings; short name; address; telephone and fax;
  website; general email; the county and city where fees are payable; the state whose
  law governs the contingent fee agreements; and the firm's standard contingency
  percentages.
- **People:** each attorney's name as signed, initials, email, and bar admissions
  (state and number for each); paralegals and staff; titles and hourly rates if the
  firm bills by the hour.
- **Systems:** the deadlines calendar and the billing system (`freshbooks` or
  `none`).
- **Task app:** where tasks live: Todoist (needs a Todoist account and the Todoist
  connector; setup also asks for the firm-level Todoist project), the built-in Task
  List (setup creates a private claude.ai page for it; in team mode, share it with
  each colleague as Contributor), or none (commands list proposed tasks in chat).
- **Template defaults:** which attorneys appear in court-filing counsel blocks, and in
  what order; who signs filings and letters by default; who signs fee agreements.
- **Practice:** practice areas; whether the firm represents plaintiffs, defendants,
  or both; whether it handles class or representative actions; the states and federal
  districts where it usually litigates; and the citation manual its courts require
  (Bluebook unless a court requires its own). Skills use these instead of assuming a
  forum; the rules of each case's court still govern.

The answers go into `_system/firm-settings.md`. Every skill reads that file instead of
assuming. Anything you don't know yet stays `{verify}`; Claude reports it when a
document needs it. To change a firm fact later, edit that file, or say "update the
firm settings."

### Step 3 — Word templates

Setup fills the plugin's generic templates with your firm's information and saves the
filled copies in `_system/templates/`:

- court and discovery templates: an unlined set for federal courts and state courts
  that do not require pleading paper, and a California-specific line-numbered set
  (California state courts and the California federal districts). If your courts
  require another format, save your own templates (below);
- one letterhead per attorney, the fax cover, and the memo;
- the termination-of-engagement letter and the Hearing Notebook models;
- three fee agreements: class action, individual contingent, and hourly.

Review them before first use. In particular:

- **Use your own templates where you have them.** Save your firm's file under the same
  name in `_system/templates/` (for example, a letterhead with an embedded signature
  image). Claude always uses the firm's copy before the plugin's.
- **Fee agreements need a lawyer's review for your state.** The generic agreements
  keep Texas-specific provisions (the State Bar of Texas notice; in the hourly
  agreement, also a California notice and the Texas Lawyers' Creed).
- **To regenerate a template** after changing firm settings, delete the filled copy in
  `_system/templates/` and run `/bartlebot:setup` again (template step). Setup never
  overwrites a file already there.

### Step 4 — Calendar and task IDs

Open `_system/protocols.md` and fill in:

- **Section 11 (Calendaring):** the deadlines calendar ID (Outlook: name and id), color
  preferences (Google) or the importance convention (Outlook), and the
  case nickname table (add a nickname as you open each case).
- **Section 12 (Tasks):** Todoist firms list each case's Todoist project ID
  (open-case adds them as cases open). Task List firms need only the Case Dashboard URL,
  which setup records. Firms with no task app have nothing to fill.

With the connectors from Section 3, Claude can look these up: say "fill in our
calendar IDs in the protocols" (and, for Todoist, "and the Todoist project IDs").

### Step 5 — House style and working rules

- **`CLAUDE.md`** (in the BartleBot folder) sets voice, tone, citation, and
  collaboration rules for every session. Edit it to match your firm's style.
- **`_system/protocols.md`** sets the folder structure, intake procedures, calendaring
  and task conventions, and closing procedures. Change anything that doesn't fit how
  your firm works. Record your forums' rules here (response deadlines, conferral
  requirements, motion deadlines, filing formats) so every skill applies them. The
  plugin states general principles and uses California, Texas, and federal rules only
  as examples; each case's `court-procedures/` folder holds that court's local rules
  and judge's procedures.
  It is an index: the short sections every task needs, plus a table saying which
  file in `_system/protocols/` holds each longer section (calendaring, intake,
  filings, closing a case). Section numbers stay the same wherever a section is kept.
- **`_system/intake-checklists/`** holds the document intake checklists; add your own.
- **Timesheets:** list anyone who drafts time for an attorney in
  `_system/timesheet-assistants.md`. Firm-specific matching rules (how to recognize a
  client or matter in an email) go in `_system/timesheet-matching-rules.md`.

### Step 6 — Scripts and Obsidian

Setup copies the link-check, case-view, team-mode, and template-fill scripts into
`_system/scripts/`. If you browse the folder in Obsidian, setup also installs the
folder settings; reload Obsidian afterward.

### Step 7 — Solo or team

Setup asks whether one lawyer will use this folder (**solo**, the default) or
several lawyers, each on their own Claude account (**team**). It then writes your
profile, `_system/users/<Initials>.md`, which holds your email folders and daily-brief
settings and, in team mode, your cases and roles (Section 6). A solo firm can switch to
team mode later by re-running `/bartlebot:setup`.

### Step 8 — Optional scheduled tasks

Setup offers to schedule a morning run (one report covering the calendar, deadlines,
tasks, documents waiting, and an email scan), a nightly time write-up, a manager run
(team mode), a dashboard refresh (solo mode), and a catch-up check that starts any run
missed while the computer was off. You choose which, when, and how often.
If you manage cases, the morning run can include the manager run, so you need one task instead of
two and the Decisions page (Section 6), where you answer what the run could not decide for you,
is up to date each morning.
Claude writes each task's instructions and saves them in `_system/scheduled-task-prompts/`;
you create the task yourself in the Claude desktop app (Scheduled tasks), attach the
BartleBot folder, turn on "Require this computer," and run it once, approving any folder
prompt. Tasks created from chat can lose their folder access, so setup doesn't create them.

---

## 5. Open your first case

Provide the complaint or other case documents (attach them in chat, or, in solo mode,
drop them in `_inbox/`) and run `/bartlebot:process-inbox`, or ask Claude to build the
case files (the case-analysis skill). When the firm is retained on a new matter, run
`/bartlebot:open-case` to set up its tasks (and Todoist project), limitations deadlines, client
preservation letter, and news monitoring.

---

## 6. Working as a team

In team mode several lawyers share one BartleBot folder (Dropbox, or a
SharePoint library synced to each computer) without overwriting each other's work.

- **Roles.** For each case you follow, you are its **manager**, **backup**, or a
  **subscriber**. Your choices live in your own profile, `_system/users/<Initials>.md`;
  only your Claude writes it. One person is also the **firm-wide manager**, who keeps
  the case index, protocols, firm settings, and templates.
- **One writer per file.** The case's acting manager writes its case files and files
  its documents. Everyone else's Claude leaves **suggestions** in the case's `_queue/`
  folder and tells you what it queued. Drafts, research, and new letters are written by
  anyone, as always.
- **Deadlines and tasks.** Anyone may calendar a deadline or add a task, after Claude
  checks for a duplicate; a subscriber's addition leaves a notice for the manager.
  On a Task List firm, the dashboard's owner shares the dashboard with you as
  Contributor so you can add and check off tasks.
- **Your own inbox.** Each person has a private `BartleBot Inbox` folder that only they
  can see, outside the shared folder. Right-click a file > **Send to > BartleBot Inbox**
  (or attach it in chat), then run `/bartlebot:process-inbox`. Claude checks the document
  hasn't already been handled by someone else, then files it (if you manage the case) or
  queues it for the manager. Setup creates the shortcut with you.
- **Manager runs.** `/bartlebot:manage-cases` applies routine suggestions, puts the ones
  that need your judgment on the Decisions page, and writes a run report. Run it by hand,
  schedule it, or have the morning run include it (`run_cadence: morning-run` in your profile).
- **The Decisions page.** A private page that lists each decision waiting for you in plain
  words, with the full proposed text and, where text is replaced, the full current text.
  Each item has four buttons. **Approve**: the next manager run does it, a scheduled run
  included. **Modify**: you type what to do differently; a live session applies it, and a
  scheduled run rewrites the proposal and shows it to you again. **Postpone**: it comes back
  after every run until you decide. **Ignore**: nothing changes in the files, it is logged
  with your initials and the date, and it is never raised again. The page changes no file.
  The next run carries out your answers; to have that done now, tell Claude "apply my
  decisions." The firm-wide manager builds the page once and shares it with case managers
  and backups only, because it holds the full text of proposed changes.
- **Away.** Tell Claude "I'm out until November 20." Your backups act for your cases
  until then. Nobody takes over a case without agreeing to.

**Joining a team:** install BartleBot, connect the shared BartleBot folder, and run
`/bartlebot:setup`. It creates your profile and asks which cases to follow and in what
role. Nothing else is changed. Re-run setup any time to change your cases or roles.

---

## 7. How the file system works

Everything lives under your connected BartleBot folder.

- Each matter is a subfolder named by its **short name** (e.g., `Smith-v-Acme`).
- Inside a case folder, the **case analysis files** (numbered `00`–`07`) hold the
  master summary, claims and elements, chronology, witness summaries, legal issues,
  discovery status, deadlines and tasks, and procedural history.
- `docket/` holds pleadings and filings. `key-documents/` is reserved for
  discovery-produced evidence — keep filings out of it.
- `work-product/meeting-notes/` holds meeting notes. Drop notes in any format
  (Word, PDF scan, email, transcript, photo) in the inbox; Claude files the original
  and writes a Markdown summary beside it.
- `_system/protocols.md` is the roadmap. When a command needs a fact, it looks in
  the appropriate case file rather than guessing. Verify against primary sources.

`_system/protocols.md` is the single source of truth for folder structure, intake
procedures, context-loading rules, and calendaring/task standards. Read it once.

---

## 8. Command catalog

Commands are run explicitly with `/bartlebot:<name>`.

**Setup & intake**

- `/bartlebot:setup` — create the BartleBot folder structure (first user), join a team, or
  change your own cases, roles, away dates, and scheduled tasks.
- `/bartlebot:open-case` — convert a signed matter into an active case: initial tasks
  (and a Todoist project for Todoist firms), limitations calendaring, client
  preservation letter, news monitoring, FreshBooks + firm lookup registration.
- `/bartlebot:process-inbox` — process new documents in `_inbox/`: identify, file to the
  right case, update case files, create todos and calendar deadlines, archive.
- `/bartlebot:client-intake` — vet a prospective client, plaintiff or defense side: core
  questionnaire (including conflicts information) plus a matter module (general-claim,
  defense-matter, pixel-healthcare, vppa), the intake screen, the class-representative
  screen when the matter is a class action, and an intake record in `_intake/`.
- `/bartlebot:close-case` — close a case that is over (protocols §19): confirm finality,
  protective-order returns, termination-of-engagement letter, delete future calendar
  events and open tasks after your approval, case index and dashboard, move the
  folder to `zz_closed/`.

**Drafting**

- `/bartlebot:draft-brief` — draft a brief via the outline → approve → draft protocol
  (auto-selects motion, response, or reply); pauses for your approval between sections.
- `/bartlebot:discovery-draft` — draft requests for production, interrogatories, or
  requests for admission to propound on opponents.
- `/bartlebot:discovery-respond` — analyze incoming discovery, calendar response dates,
  produce a request-by-request chart with suggested objections, then draft responses.
- `/bartlebot:discovery-meet-and-confer-letter` — draft a meet-and-confer letter on the other
  side's deficient responses; calendars the motion deadline and follows the court's conferral rule.
- `/bartlebot:draft-deposition-outline` — draft a deposition outline for a named deponent.
- `/bartlebot:client-update` — draft a periodic client update letter from the most
  recent one in the case file.

**Research & review**

- `/bartlebot:summarize-authorities` — pull authorities from the inbox and produce structured
  case summaries, filed per protocol.
- `/bartlebot:cite-check` — verify every citation in a brief for form, accurate quotation,
  and support; iterates until clean.
- `/bartlebot:proofread` — three parallel review passes (grammar/punctuation, defined
  terms/consistency, style) following Chicago Manual of Style.

**Hearings & trial**

- `/bartlebot:hearing-notebook` — assemble a print-ready binder of documents and
  authorities with tabbed slipsheets, cover, and spine.
- `/bartlebot:proof-outline` — build a proof outline for either side of an individual or class
  trial: the legal test for each element, the evidence for it, and the discovery still needed.
- `/bartlebot:trial-prep` — Phase 1 builds the trial-prep task list; Phase 2 assembles
  the Trial and Deposition Notebooks.

**Team mode**

- `/bartlebot:manage-cases` — process the suggestion queues for the cases you manage or
  back up: carry out your recorded decisions, apply routine items, put judgment items on
  the Decisions page, verify notices, report problems.
  `/bartlebot:manage-cases review flagged` walks through the waiting decisions with you in chat.
  "Apply my decisions" carries out what you answered on the Decisions page without waiting
  for the next run; "show my decisions" gives the page link.

**Status & dashboards**

- `/bartlebot:status-briefing` — short status memo across cases (or a named group); in
  team mode, the cases you follow.
- `/bartlebot:case-dashboard` — build/refresh the live Case Dashboard artifact with
  Google Calendar or Outlook integration and, for Todoist firms, live Todoist tasks.
- `/bartlebot:case-view` — an ad hoc, filterable chronology or docket view for one case
  (mini-chron by issue or witness; docket by category), generated from the tagged
  `02`/`07` files and published as an artifact. Nothing is written to the case folder.

**Maintenance**

- `/bartlebot:learn` — at the end of a session, review what was learned and propose
  updates to skills, commands, or protocols (waits for your approval before writing).

---

## 9. Skill catalog

Skills trigger automatically when your request matches their purpose; you don't
invoke them by name. The major ones:

- **help** — answers how-to questions about the plugin and the firm's systems, gives new users a tour of what Claude can do, and points to the right command.
- **case-analysis** — create/maintain the numbered case files for a matter.
- **client-intake** — the questionnaire, modules, and screens behind
  `/bartlebot:client-intake`; feeds the client-evaluation section of case-evaluation.
- **case-evaluation** — structured evaluation of a new matter: go/no-go for a
  plaintiff, or exposure, defenses, and strategy for a defendant; class-certification
  and class-representative analysis only for class matters. Ends in an evaluation memo.
- **close-case** — the seven-step closing checklist behind `/bartlebot:close-case`;
  every deletion, the letter, and the folder move wait for your approval.
- **fee-agreement** — fill the firm's fee agreement for signature: class-action POA and
  contingent fee (class matters), individual contingent fee, or hourly. The plugin's
  templates carry Texas (and California) provisions; a firm elsewhere puts its own in
  `_system/templates/`. `/bartlebot:open-case` expects the executed copy in `engagement/`.
- **opinion-summary** — structured summaries of judicial opinions, with PDF highlighting.
- **legal-research** — formulate Westlaw Terms & Connectors queries, process the
  results you download, and produce a research memo.
- **motion-brief / response-brief / reply-brief** — the drafting engines behind
  `/bartlebot:draft-brief`.
- **deposition-outline** — examination outlines for adverse and third-party witnesses.
- **document-review** — reviews a set of documents and builds a coding log; folder mode
  reviews a small set, including PST, MSG, and EML email, with no review platform. Platform
  mode takes a second pass over documents exported from a review platform and builds the
  file that returns the coding to it (Lexbe's multidoc update, by default).
- **document-production** — prepares a client's documents for production in a small matter:
  the attorney's decision sheet, redaction, a gate against producing privileged material by
  mistake, Bates stamps, a metadata file, and a privilege log. Starts from a folder-mode
  review. Includes a form ESI protocol for small matters.
- **draft-memo** — package research or evaluation into a firm-styled internal memo.
- **convert-to-word** — convert markdown into a properly styled Word document using
  the firm's legal styles (this replaces the old paste-and-format macro).
- **case-dashboard** — the dashboard builder behind `/bartlebot:case-dashboard`. In team
  mode the dashboard is shared: each manager's runs keep their own cases current, each
  person sees the cases they follow, and anyone can pin or hide cases for themselves.
- **case-view** — the chronology/docket view builder behind `/bartlebot:case-view`. Each case
  folder also keeps `_Docket and Chronology.html` at its top level: the full
  chronology and docket with filters and clickable source links, rebuilt whenever
  either file changes, kept on your computer (not on claude.ai).
- **team-mode** — the roles, queue, chat-intake, and coverage rules for team mode;
  also handles "I'm out until …" and "who manages this case?"
- **manage-cases** — the manager run behind `/bartlebot:manage-cases`, and the builder of
  the Decisions page: one card per pending decision, with Approve, Modify, Postpone, and
  Ignore. Also answers "apply my decisions" and "show my decisions."
- **email-scan** — reads your chosen email folders for court notices, deadlines,
  correspondence, and discovery, and turns each find into a suggestion in the case's
  queue, citing the email. It proposes calendar entries and tasks and creates them only
  after you approve them in the session; a scheduled run creates nothing. It never changes
  case files; the case manager reviews each suggestion with `/bartlebot:manage-cases`.
- **daily-brief** — a short morning brief in chat for the cases you follow: today's
  events, deadlines in the next week, tasks due, and emails that need action. Writes
  nothing.
- **morning-run** — one scheduled run and one report in place of separate daily brief,
  email scan, and daily case-file update tasks. It checks the calendar and deadlines
  against the case files, lists documents waiting, scans email last, and reads your
  tasks; the report is organized by topic and each item appears once. For cases you
  name as daily cases it also audits the calendar every morning and, if the firm
  settings name a document system, pulls new filings from it. It changes no case file
  without approval unless you set `case_file_updates` in your profile to `routine` or
  `direct`; calendar entries and tasks always wait for you. Setup can schedule it.
- **catch-up-check** — starts any scheduled task your computer missed while it was off
  or asleep, from the table in `_system/scheduled-task-prompts/README.md`. Setup can
  schedule it a few times a day.
- **task-list** — the built-in Task List for firms that chose it instead of Todoist: the
  case tasks live in the Case Dashboard's own database. Other skills add, find,
  complete, and delete tasks there; you add, edit, check off, and reschedule them on
  the dashboard, with arrows to hide or show subtasks. The dashboard's Tasks page adds
  start dates (a task stays on each day's list from its start date through its due
  date), repeating tasks, assignees, labels, saved views, and, in the installed
  desktop app, reminders.
- **timesheets** — draft time entries from email, calendar, and daily
  activity, your own or (for a listed assistant) an attorney's (see Section 10). A
  timekeeper's rules file can cover everything since the last run, read your chats
  with Claude, write to your own timesheet, and combine same-day entries each week.

---

## 9A. For paralegals

The shared BartleBot folder already exists, so just connect the folder; in team
mode, also run `/bartlebot:setup` to create your profile. The commands paralegals use most:

- `/bartlebot:process-inbox` — file incoming documents and update the case files
- `/bartlebot:cite-check` and `/bartlebot:proofread` — check a brief before filing
- `/bartlebot:hearing-notebook` and `/bartlebot:trial-prep` — assemble notebooks and trial lists
- `/bartlebot:summarize-authorities` — summarize authorities and link each summary to its PDF
- `/bartlebot:case-view` — filtered chronology and docket views
- `/bartlebot:client-intake` and `/bartlebot:close-case` — intake records and case closing

The Word skills (convert-to-word, word-templates, filing-checklist,
table-of-authorities) and the timesheets skill trigger on their own. The timesheets skill
drafts your own time by default. If you draft time for an attorney from a copy
mailbox, ask your plugin administrator to add you to `_system/timesheet-assistants.md`; the skill then starts
in Assistant Summary mode for you.

---

## 10. Firm billing integration (timesheets)

The timesheets skill drafts time entries from your email, calendar, files, and tasks.
How far it goes depends on the `billing:` block of `_system/firm-settings.md`:

- **`system: none`** — Claude drafts the entries in a workbook for your review. You
  enter them in your billing software yourself.
- **`system: freshbooks`** — the firm keeps a lookup spreadsheet of projects, services,
  and people, synced to a local lookup file by an automation (the `sync` setting,
  e.g., n8n). Claude matches each entry to a FreshBooks project and service, and an
  approved workbook is posted to FreshBooks by the firm's submit path
  (`submit_path`; for users without the synced app folder, a Dropbox File Request link
  in `file_request_url`). `/bartlebot:open-case` walks you through adding a new matter
  to FreshBooks and the lookup sheet.

Who drafts whose time: everyone drafts their own by default. People who draft time for
an attorney are listed in `_system/timesheet-assistants.md` (assistant, account email,
attorney, copy mailbox); for them the skill starts in Assistant Summary mode. Other
billing systems are not yet supported for automatic posting; the drafting half works
with any of them.

---

## 11. House style and conventions

The project `CLAUDE.md` and `_system/protocols.md` enforce the firm's standards.
Highlights worth knowing on day one:

- **Voice:** authoritative, confident, concise. Say it once; cut filler.
- **Credibility:** verify every figure, defined term, and procedural detail against
  source documents. A `{verify}` placeholder or a question is always better than an
  invented fact or citation.
- **Line spacing in court papers:** exactly 24 pt by default. A firm that prefers Word's
  "Double," or the spacing of its own templates, sets `word.court_line_spacing` in
  `_system/firm-settings.md` (`exact`, `double`, or `template`). Line-numbered pleading
  paper stays at exactly 24 pt.
- **Court filings:** the skills draft body text in markdown; the convert-to-word skill
  drops it into the firm's Word templates (`_system/templates/` first, then the plugin's generic `references/templates/` — unlined
  pleadings, declarations, and proposed orders for most courts plus a California line-numbered set, written discovery and deposition
  notices (federal forms, with California-district variants), initial disclosures, letterheads, fax, memo) at each template's `{BODY}`
  placeholder, keeping the caption and signature block, and fills the rest from
  `--fill` flags. Don't hard-code outline numbers (`I.`, `A.1`) in headings — Word
  styles supply them.
- **Word format rules:** Times New Roman throughout, heading numbers included;
  preliminary matter (notice, TOC/TOA) numbered i, ii, … with the memorandum restarting
  at 1 and a caption-only cover unnumbered; Table of Authorities left-aligned; signature
  lines are underlined tabs at exact 15 pt, never underscores. Details in
  `skills/convert-to-word/references/word-document-conventions.md` §§15–18.
- **Punctuation:** em dashes take no surrounding spaces; periods and commas go inside
  closing quotation marks; use en dashes for number ranges.

---

## 11A. Teaching BartleBot your firm's brief style

Briefs are drafted under the plugin's brief-writing conventions, which ask for formal,
complete sentences, every step of the reasoning written out, sections that open with the
ruling requested, and defined terms that tell your side's story. Your firm's own writing
is the better guide. Setup offers to take two to five briefs your firm filed and save
short passages from them to `_system/brief-style-exemplars.md`; ask Claude to "add a
brief exemplar" at any time to add more. When you rewrite a drafted passage, run
`/bartlebot:learn` and Claude will offer to save the drafted sentence beside yours. After a
brief is filed, `/bartlebot:learn mine [case] [brief]` compares the archived draft with
the filed version and proposes pairs from every edit you made.
Those before-and-after pairs are the strongest teaching material the system has.

## 11B. Choosing a model

BartleBot works with whichever Claude model you select. As a starting point: use the most
capable model available to you for brief drafting, case evaluation, research memos, and
cite checking, where judgment and accuracy matter most; a mid-tier model is enough for
the daily brief, email scan, timesheets, Word conversion, tables of authorities, and
case views, which follow scripts or fixed formats. Anything that calendars a deadline
deserves a capable model. These are suggestions, not tested results; judge by your own
drafts.

## 12. Keeping the system current

As you and Claude work, use `/bartlebot:learn` at the end of a session to capture
corrections and improvements. Claude changes your firm's own protocols and settings
where that fixes the problem. Where the plugin itself would have to change, Claude offers
to draft an email with the suggestion to hello@bartlebot.com for you to send. Over time
the system gets more accurate to how your practice actually runs.

Email support (hello@bartlebot.com) is provided to registered users. Registration is
free: https://tally.so/r/J1lJ1J.

For questions about a specific command or skill, open its file inside the installed
plugin (`skills/<name>/SKILL.md`) — each documents its own
steps in detail.
