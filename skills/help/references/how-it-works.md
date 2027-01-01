# How BartleBot Works

A plain-language guide for new users. Commands are typed as `/bartlebot:<name>` (or just `/<name>` when no other plugin uses the same name); skills start on their own when a request matches and can also be named. `GETTING-STARTED.md` has the full catalogs and setup steps; each tool's own file has the detail.

## What Claude Can Do — a Tour by Stage of a Case

**Before engagement**
- Screen a prospective client (plaintiff or defense side, or a prospective class representative) through the intake questionnaire — `/bartlebot:client-intake`.
- Evaluate a new matter — whether a case is worth bringing, or a defendant's exposure, defenses, and strategy (liability, venue, damages, collectibility, and class certification for class matters) — and write the evaluation memo — the case-evaluation skill ("evaluate this case", "evaluate exposure").
- Prepare the fee agreement — class action, individual contingent, or hourly — the fee-agreement skill ("prepare a fee agreement for …"). The shipped templates carry Texas provisions; replace them with your state's in `_system/templates/`.

**Opening a case**
- Set up a newly engaged matter: initial tasks, limitations deadlines, client preservation letter, news alerts, case files — `/bartlebot:open-case`.
- Build and keep current the case files (master summary, claims and elements, chronology, witnesses, legal issues, discovery status, deadlines, procedural history, contacts) — the case-analysis skill.
- File incoming documents from `_inbox/`, update the case files, and calendar deadlines — `/bartlebot:process-inbox`.

**Research and writing**
- Run structured legal research: Westlaw search strings for you to run, analysis of what you download, a research memo — the legal-research skill.
- Summarize judicial opinions into the firm's case-summary format and file them — `/bartlebot:summarize-authorities` or the opinion-summary skill.
- Draft a motion, opposition, or reply brief under the drafting protocol — `/bartlebot:draft-brief`.
- Draft an internal memo on the firm's memo template — the draft-memo skill.
- Check every citation and quotation in a brief — `/bartlebot:cite-check`. Proofread a document — `/bartlebot:proofread`.
- Mark citations and build an automatic Table of Authorities in Word — the table-of-authorities skill.
- Convert any draft into a properly formatted Word document on the firm's templates — the convert-to-word skill ("convert this to Word").

**Discovery and depositions**
- Draft requests for production, interrogatories, or requests for admission — `/bartlebot:discovery-draft`.
- Analyze discovery served on us, calendar the response date, chart each request with suggested objections, then draft responses — `/bartlebot:discovery-respond`.
- Write a meet-and-confer letter about the other side's deficient responses, following the court's conferral rule — `/bartlebot:discovery-meet-and-confer-letter`.
- Review a set of documents and build a coding log with proposed chronology rows: a second pass over documents exported from a review platform, or the whole review of a small set from a folder, including email files, with no platform — the document-review skill.
- Prepare a client's documents for production in a small matter with no review platform (the attorney's decisions, redactions, a check against producing privileged material by mistake, Bates numbers, and a privilege log) — the document-production skill.
- Prepare a deposition outline for a named witness — `/bartlebot:draft-deposition-outline`.

**Hearings, filings, and trial**
- Assemble a print-ready hearing notebook (documents and authorities binders, indexes, tabbed slipsheets, cover and spine inserts) — `/bartlebot:hearing-notebook`.
- Run a multi-document filing with the filing checklist system — the filing-checklist skill ("set up the filing checklist for our preliminary approval motion").
- Build a proof outline for either side of an individual or class trial (the legal test for each element, the evidence for it, and the discovery still needed) and a deposition plan from it — `/bartlebot:proof-outline`.
- Plan trial preparation and assemble trial and deposition notebooks — `/bartlebot:trial-prep`.

**Keeping clients and the team informed**
- Draft a periodic client update letter in the style of the last one — `/bartlebot:client-update`.
- Write a status briefing on all cases or a case group — `/bartlebot:status-briefing`.
- Build the live Case Dashboard (every active case, with calendar and tasks) — `/bartlebot:case-dashboard`.
- Show a filtered chronology or docket — everything on one issue or witness, or only the discovery motions — `/bartlebot:case-view`.

**Time and closing**
- Draft time entries from email, calendar, files, tasks, and your chats with Claude — the timesheets skill ("draft my time entries for today"). Standing rules in `_system/timesheet-rules-<Initials>.md` can send entries straight to your own timesheet and combine same-day entries each week.
- Close a finished case: confirm finality, protective-order returns, termination letter, calendar and task cleanup — `/bartlebot:close-case`.

**Working as a team**
- Process the suggestion queues for the cases you manage — `/bartlebot:manage-cases`. Decide what it could not decide for you on the Decisions page, or say "review flagged items."
- Have your recorded decisions carried out now — "apply my decisions."
- Join a team, change the cases you follow or your role on each, or mark yourself away — `/bartlebot:setup`, or just say "I'm out until …" (the team-mode skill).
- Get one morning report in place of separate daily tasks — the morning-run skill ("run my morning run"): calendar and deadlines checked against the case files, documents waiting, an email scan, and your tasks, organized by topic with each item listed once; setup can schedule it, with a catch-up check (the catch-up-check skill) that starts any run your computer missed. It changes no case file without approval unless you set `case_file_updates` in your profile to `routine` or `direct`. If you manage cases, it can end with the manager run (`run_cadence: morning-run` in your profile), so the Decisions page is current each morning and the report lists what is waiting there.
- Get a morning brief in chat for the cases you follow — the daily-brief skill ("brief me").
- Scan your email for court notices, deadlines, and correspondence, turned into suggestions for the case manager to review — the email-scan skill ("scan my email").

**Improving the system**
- Teach the plugin a correction or a better way of doing something — `/bartlebot:learn` at the end of a session. It changes your firm's own protocols and settings where that fixes the problem; where the plugin itself would have to change, it offers to draft an email with the suggestion to hello@bartlebot.com (a firm that maintains its own copy of the plugin queues the change for its next build instead).

## The Firm's Systems

### The BartleBot folder
Everything lives in the **BartleBot folder**. Each case has a folder named `Plaintiff-v-Defendant` holding the numbered case files (`00-master-summary.md` through `08-contacts.md`) and subfolders such as `docket/`, `correspondence/`, `discovery/`, `drafts/`, `legal-research/`, and `templates/`. New documents go into `_inbox/`; `/bartlebot:process-inbox` files them. `_system/` holds the working rules (`protocols.md`), the firm settings, the firm's Word templates, and the case index. The Markdown case files are the source of truth: Claude reads them before working on a case and updates them as things happen.

### The drafting protocol (briefs)
`/bartlebot:draft-brief` never produces a whole brief in one pass. It works in four phases:
1. **Prepare:** identify the brief type and local-rule limits, read the case file, the firm's brief exemplars, and the key authorities, and ask for any opinions it doesn't have.
2. **Outline for approval:** the theme, the equities framing, and the argument structure. Nothing is drafted until the attorney approves the outline.
3. **Draft section by section:** each section is checked by two critics, one for the firm's writing conventions and one reading as the judge or clerk who will decide the motion. The attorney approves each section before the next.
4. **Assemble and check:** quality-control the complete brief, then cite-check and proofread.

It is slow on purpose: the attorney's judgment shapes the brief at every turn, and a mistake costs far more than a pause.

### The filing checklist system
Any filing with several documents (motion, memorandum, declarations, exhibits, proposed order) gets one folder in the case's `drafts/`, named `YYYY-MM_<Filing-Name>`.
- **The checklist is document 00:** `00_Filing-Checklist.docx`, a No. | Title | Status table. Every document gets a serial number, and every working draft carries it as a filename prefix (`01_`, `02_` …), so the folder sorts in checklist order.
- **Exhibit levels:** checklist styles show each exhibit's level ("> Ex. 1," ">> Ex. A").
- **Finished documents:** a document moves to the `Filing/` subfolder as a PDF only when it is truly ready (signed, exhibits attached, caption verified). Superseded drafts go to `_superseded/`.

Ask "what's left for the filing?" and Claude reads the checklist.

### The Word templates
Claude drafts in Markdown and produces Word documents on the firm's templates, so captions, signature blocks, line-numbered pleading paper, styles, and letterheads come out right.
- **Where templates come from:** the firm's templates live in `_system/templates/`. Setup fills them from the plugin's generic templates with the firm's names and address, and a firm may replace any of them with its own. A case that has filed papers gets **case shells** in its own `templates/` folder (caption, counsel block, and judge already in place).
- **Two sets:** an unlined set for federal courts and most state courts, and a California-specific line-numbered set, because California courts require pleading paper (C.D. Cal. at 14 point). A court with another required format needs the firm's own template in `_system/templates/`.
- **What's included:** letterheads (one per attorney), memo, fax, filing checklist, three fee agreements, termination letter, and Hearing Notebook models.
- **The order Claude uses:** the case shell first, then the firm's template, then the plugin's generic template. A blank still in braces, like `{Signing Date}`, is reported until it is filled.

### Team mode
When several lawyers share the folder (`team.mode: team` in firm settings), each shared file has one writer. Each case has a **manager** (with a **backup** who acts while the manager is away) who writes its case files and files its documents; **subscribers** and anyone else get their changes queued as suggestions in the case's `_queue/`, which the manager's `/bartlebot:manage-cases` run applies or flags. A flagged item appears on the **Decisions page**, a private page that states each pending decision in plain words, with the full proposed text and four buttons: **Approve** (the next run does it, a scheduled run included), **Modify** (say what to do differently; a live session applies it, a scheduled run rewrites the proposal and shows it again), **Postpone** (it comes back after every run), and **Ignore** (nothing changes, it is logged, and it is never raised again). The page changes no file; the next manager run, or "apply my decisions," carries the answers out. A **firm-wide manager** keeps the case index, protocols, firm settings, and templates. Each lawyer's cases and roles are in their own profile, `_system/users/<Initials>.md`. Documents come in through each lawyer's private `BartleBot Inbox` (a folder outside the shared folder that only they can see; right-click a file > Send to > BartleBot Inbox) or their chat, never the shared `_inbox/`, and each is claimed with a marker so no document is filed twice. Why: two people's Claude writing the same file at once would silently lose one person's work; a single writer and a queue make that impossible.

### Calendar and tasks
Court deadlines go on the firm's deadlines calendar, in Google Calendar or Outlook (`calendars.provider`; with Outlook, deadlines are short events marked free, because the connector cannot make all-day events or set colors and reminders); to-dos go into the task app setup chose (`tasks.app` in firm settings): Todoist, with one project per case; the built-in Task List, kept in the Case Dashboard, where each task carries its case; or none, in which case commands list the tasks they would add and you track them yourself. Claude always shows proposed tasks in a table and waits for your OK before adding them. The calendar is the system of record for dates: when a case file and the calendar disagree, Claude reports it rather than guessing. Commands that add deadlines or tasks (inbox processing, open-case, discovery) say what they added.

### Firm settings
`_system/firm-settings.md` holds the firm's facts: name, address, practice areas, posture, usual jurisdictions, citation manual, attorneys and bar numbers, calendars, task app, billing system, default signer, and fee terms. Skills read it instead of assuming. To change something firm-wide, change it there; to refill a template, delete the filled copy in `_system/templates/` and rerun setup's template step.

## Common Questions

- **Where does a finished document go?** In the case folder: filed papers in `docket/`, letters in `correspondence/`, working drafts in `drafts/`. Claude ends with the file's full path so you can open it in place.
- **Can I edit a Word document Claude made?** Yes. Once a draft is in Word, the Word file is the working copy; tell Claude you've edited it so it works from your version.
- **How do I change a firm template (new address, new attorney)?** Update `_system/firm-settings.md`, delete the affected template in `_system/templates/`, and ask Claude to rerun setup's template fill. Or replace the template with your own file of the same name.
- **Does BartleBot work in my state?** Yes. The skills state the general rule and tell Claude to find the forum's rule — in the case's `court-procedures/` folder, `_system/protocols.md`, or by research — and use California, Texas, and federal rules only as examples. Record your forums' rules in `_system/protocols.md` and your usual courts in `practice.jurisdictions` in firm settings. Only the line-numbered Word templates are California-specific.
- **Who drafts my time?** Everyone drafts their own by default. Assistants who draft time for an attorney are listed in `_system/timesheet-assistants.md`.
- **Is my work stored on claude.ai?** Case views and case files stay in your folder. The Case Dashboard is a private claude.ai page with case summaries; case views of chronologies and dockets are local files and are never published. On a Task List firm, task titles and short notes live in the Case Dashboard's database, so keep them factual and free of privileged detail.
- **Do I need Todoist?** No. Setup asks where tasks should live. Todoist needs an account and the Todoist connector, and it sends reminders to your phone. The built-in Task List needs no new account: the tasks live in the Case Dashboard (shared with the team in team mode), where you add, edit, check off, and reschedule them on its Tasks page. There you can also give a task a start date, so it stays on each day's list while you work on it; make a task repeat; assign it to someone on the team; and save your own filtered views. It sends no phone reminders. If you install the dashboard as a desktop app, you can turn on desktop reminders, which appear only while that app is running. The daily brief lists what is due. You can also choose no task app. To switch later, rerun `/bartlebot:setup`; open tasks are not moved automatically, so Claude lists them and adds them to the new app after you confirm.
- **How do I suggest an improvement?** Say what should change, then run `/bartlebot:learn` at the end of the session. If your firm's protocols or settings can make the change, Claude proposes it there; if the plugin has to change, Claude offers to draft an email to hello@bartlebot.com for you to send.
- **How do I get support?** Email support (hello@bartlebot.com) is provided to registered users. Registration is free: https://tally.so/r/J1lJ1J. It is optional, and BartleBot works the same whether or not you register.
- **Why does setup ask me to accept a license?** Setup asks each user, once, to read the BartleBot license and type "I accept" before it writes anything; the record stays in your own profile in the firm's folder, and setup asks again only if the license version changes.

## Troubleshooting

- **"Placeholders still open: {Firm Name} …"** — the generic plugin template was used because the firm has no filled copy. Run setup's template step (`/bartlebot:setup`, Step 5A) or fill the listed values.
- **A letter shows the wrong date on page 2** — fill the letterhead's Publish Date control (convert-to-word conventions §24), not the visible text.
- **The timesheet says the lookup data is stale or missing** — the billing sync hasn't run; run it, or ask the person who manages billing.
- **A command name didn't work** — check the spelling against the command catalog in GETTING-STARTED. The `bartlebot:` prefix can be dropped only when no other installed plugin has a command of the same name.
- **Every command appears twice** — two copies of the plugin are installed (for example, one from a file and one from the GitHub marketplace). Remove one on the **Plugins** page.
- **"No profile carries your email"** — team mode, and you have not joined yet. Run `/bartlebot:setup`.
- **"Queued for [initials]"** — you are not the acting manager of that case, so the change waits in its `_queue/` for the manager's next run. Nothing is lost.
- **Copy path on the Case Dashboard pastes as a search** — set your **Folder location** (the button beside Show all cases) to the full path of the case folder on your computer, copied from File Explorer's address bar. It is saved for you only; Copy path then copies a full path you can paste into File Explorer.
- **I approved something on the Decisions page and nothing happened** — the page only records the answer. The next manager run carries it out; say "apply my decisions" to do it now. If the item came back with "The file changed after this was proposed," the file was edited after the suggestion was made, so the page shows the new current text for a fresh decision.
- **The Decisions page shows nothing** — it shows only the cases you are acting manager of today, and only to people it is shared with as Contributor.
- **A scheduled manager run did nothing** — look for `_system/manager-runs/…_FAILED.md`; the run started without the BartleBot folder attached. Run `/bartlebot:manage-cases` by hand.
