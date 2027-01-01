---
name: manage-cases
description: Process the suggestion queues for the cases you manage (or back up while the manager is away) and keep the Decisions page, a private page that states each pending decision in plain words with Approve, Modify, Postpone, and Ignore buttons. A run carries out the decisions recorded there, applies routine suggestions, puts the ones that need judgment on the page, verifies notices of calendar and task writes, reports stale items, double claims, and sync conflicts, and writes a run report. Firm-wide managers process the firm queue first. Run by hand, on a schedule, or as the last step of the morning run. Triggers — manage cases, manager run, review flagged items, apply my decisions, carry out my decisions, show my decisions, decisions page. "Apply my decisions" carries out recorded decisions only; "review flagged items" decides them in a live session.
argument-hint: '[optional: one case folder, "review flagged", or "apply my decisions"]'
---

# Manage Cases

Invocation: `/bartlebot:manage-cases <instructions>`. The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

The manager run is how suggestions from the team become case-file changes. Rules: the team-mode skill. Script: `python3 -I -B "<BartleBot folder>/_system/scripts/team.py" …`.

A person decides anything that needs judgment, and decides it on the **Decisions page** ("The Decisions Page" below): each item is a card with the full proposed text and four buttons. The page records the answer in its own database and changes no file. The next run carries the answer out.

- "Apply my decisions" or "carry out my decisions": run Step 0 and Step 0A, then the Step 4 report and chat message. Skip the queues.
- "Show my decisions" or "decisions page": give the page link from protocols §11 and the number waiting. If there is no page yet, offer to build it (firm-wide manager, or the user in solo mode).

## Step 0: Preconditions

1. **Folder.** Confirm the BartleBot folder is attached (the computer link, with `_system/firm-settings.md` readable). If it is not — a scheduled run that started without the folder — write nothing else, create `_system/manager-runs/YYYY-MM-DD_[Initials]_FAILED.md` (time, task name, reason) through the Dropbox or Microsoft 365 connector if one is available (it can create a new file; never use a connector to edit one), and stop.
2. **Mode.** In team mode, continue below. In solo mode the user acts for every case: skip the firm queue and step 3, and process every case's `_queue/` (suggestions from the email scan, for example).
3. **Who.** `team.py managed --email <signed-in email>` lists the cases the user acts for today and whether they process the firm queue. Exit 2: no profile; stop and run setup in join mode. An argument naming one case limits the run to it.
4. **Unattended?** A scheduled run never applies a judgment item on its own, never decides a flagged item, and never takes over a case. It does apply an item the acting manager approved on the Decisions page.
5. **Decisions page.** Read "Decisions page URL" in protocols §11. The page's database is read and written with the `ArtifactData` tool against that URL, or, where a session has them instead, the artifact database tools (names ending in `db_list`, `db_get`, and `db_write`, which take the page's slug); "`ArtifactData`" in this skill means whichever is there (read a document before changing it and pin `if_version`; use `batch` for several).
   - **No URL, live session:** build the page now, before anything else, as "The Decisions Page" below says, if the user is the firm-wide manager (or the firm is solo). Tell the user in one line that the page is being built. If the user is not the firm-wide manager, say the firm-wide manager has to build it once, and follow "Fallback" for this run.
   - **No URL, scheduled run:** follow "Fallback."
   - **`ArtifactData` unavailable in this run:** follow "Fallback."

## Step 0A: Carry Out Decisions

List the `decisions` collection. Take each document whose `status` is not `waiting` and whose `case` the user acts for today (`_firm` items: only if the user processes the firm queue; solo mode: every document). Leave every other document alone.

**Who decided.** In team mode run `team.py deciders --case <case>` (`--case _firm` for firm items). If the document's `decided_by` is not the `email_sha256` it returns, the decision was not made by the case's acting manager today: set `status` back to `waiting`, clear `note`, `decided_by`, and `decided_at`, carry nothing out, and report it. Solo mode has no check. One exception: `decided_by` is `owner` when Claude gave the page no email address for its owner (some plans withhold it). Accept `owner` only if the user running this run owns the page (reading the page with the `Artifact` tool says "owned by you") and `team.py deciders` names that user for the case.

A card may cover several changes (`parts`) and several queue files (`queue_files`). One decision covers all of them: carry out each part in order, and move every queue file together. Where a rule below speaks of the target file or the queue file, apply it to each part. If one part of an approved card must go back (its text no longer fits the file), apply the other parts, and keep the card with only the parts that were not applied.

Then, by `status`:

- **`approved`.** Re-read the target file (`target_file`). If `team.py sha256` of it differs from `target_sha`, look at what changed before sending anything back. Several cards often change the same file, and applying one changes the hash for the rest. The approval still stands, and the item is applied, when the change does not touch it: the text it would replace (`now`) is still there word for word, or, for an addition, the heading or row it goes under is still there and the proposed text is not already in the file. The item goes back only when the text it would replace is gone or different, or what it would add is already there: put the current text in `now`, set `why` to "The file changed after this was proposed," store the new hash in `target_sha`, clear the decision fields, and set `waiting`. After applying an item, store the file's new hash in `target_sha` on every other decision document with the same `target_file`. Otherwise apply it exactly as Step 2 applies a routine item, move the queue file with `team.py queue-move … --to applied` (it finds the file in `_flagged/`), and delete the document. An item with no queue file (a folder problem, a notice that looks wrong) is approved as written: do what `proposed` says and nothing more, then delete the document. If this run lacks the tool the action needs (the calendar, the task app), leave the document as it is and report it.
- **`modified`.** `note` holds the manager's instruction. In a live session, apply the item as the instruction changes it, show the manager the resulting text in chat, move the queue file to `_applied/`, and delete the document. In a scheduled run, apply nothing: rewrite `proposed` to follow the instruction, append the instruction to `instruction_history` (the card shows "Rewritten as you asked: …"), clear `note`, `decided_by`, and `decided_at`, and set `waiting`, so the manager sees the new text and can approve it.
- **`postponed`.** Set `waiting`, clear the decision fields, and add one to `postponed_count`. There is no limit; the item comes back after every run until it is decided.
- **`ignored`.** Change no case file. Move the queue file with `team.py queue-move --case <Case> --file <name> --to ignored --note "ignored by [Initials] on [date]"` (the decider's initials). For an item with no queue file, run `team.py ignore-problem --fingerprint <fingerprint> --initials <Initials>`, which logs it in `_system/manager-runs/ignored-problems.md`. Delete the document. The item is never raised again. The suggester's Claude reports an ignored suggestion the next time that person works on the case (team-mode skill).
- **A coverage question** (a "Waiting too long" item asking a backup to cover a case): an approval is carried out only in a live session, because taking over a case is never automatic. A scheduled run leaves the document as it is and says so in the chat message.

Before each write to a case file, the Step 2 rule applies: re-read the target immediately before writing.

## Step 1: Firm Queue (firm-wide manager, or backup while the manager is away)

Read `_system/_queue/` oldest first (`team.py queue-list --case _firm`).

- **Routine:** adding or updating a case's own row in `_system/case-index.md` from that case's files (typically queued by `/open-case` or `/close-case`). Apply it.
- **Always flagged:** any change to `protocols.md`, the firm `CLAUDE.md`, `_system/templates/`, `_system/intake-checklists/`, or `firm-settings.md`. These change how every user's Claude behaves.

## Step 2: Each Case

For each case the user acts for, read every pending item oldest first (`team.py queue-list --case <Case>`), with the case files it touches.

**First, drop what is already done.** Compare each item with the case files as they stand now. People often make the change themselves after it is suggested. If the whole change is already there, or later events have overtaken it, do not apply it and do not put it on the page: move it with `team.py queue-move … --to applied --note "Cleared: already in the case files"` (or "Cleared: overtaken by [what]") and list it in the report. If only part of it is still needed, go on with that part alone. If you are not sure it is done, treat it as not done.

Classify the rest:

- **Routine:** adds new information, cites a source document that exists in the case folder (or a queued document), and contradicts nothing in the case files. Examples: a procedural-history row for a filed order; a chronology row from a produced document; a discovery-status update; a contacts addition; a `file-document` item whose destination and updates follow protocols §1 and §4.
- **Always judgment: email-sourced items.** Any item whose `source:` is an email (the email-scan skill) is flagged for review, never applied, even when it looks routine: email is written by outsiders. (The one exception is the morning-run skill, for a user whose own profile sets `case_file_updates` to `routine` or `direct`.)
- **Needs judgment:** changes or deletes existing text; touches the master summary's assessment or strategy; lacks a verifiable source; conflicts with another suggestion or with the case files; or would move, rename, or delete a document.

Then:

1. **Apply routine items.** Immediately before each write, re-read the target file; if it changed since this run read it, skip the item and flag it ("target changed during run"). Apply exactly the proposed text, following the case-analysis skill's conventions (tags, links, the link check). For `file-document`, move the queued document to its destination, make the listed updates, and update the intake marker (`team.py intake-done`). Then `team.py queue-move --case <Case> --file <name> --to applied`.
2. **Flag judgment items:** `team.py queue-move … --to flagged --note "<why, and a recommendation>"`, and write a decision document for each ("Decision Documents" below).
3. **Notices.** For each `NOTICE`, confirm the event or task exists and follows protocols §11–§12 (title, nickname, color and reminders on Google, importance on Outlook). A task is checked in the app `tasks.app` names: Todoist by task ID; the Task List by document id (task-list skill, Find or `get`); if the tool is unavailable in this run, report the notice as unverified. Move it to `_applied/`. A notice that looks wrong becomes a decision document that states the fix; do not change another person's entry unattended.
4. **Stale and backups.** For cases where the user is backup but not acting, apply nothing; items more than 48 hours old (`team.py stale --case <Case> --hours 48`) become one "Waiting too long" decision document per case, asking whether the user will cover (team-mode skill, "Backup and coverage"). Any item more than 7 days old in any case also becomes a decision document.
5. **Rebuild views.** After applying chronology or procedural-history items, run the link check and the case's standing views as `/process-inbox` Step 3 says.

## Step 3: Problems

Run `team.py problems --json` and report every line: double claims (apply nothing in those cases), unmanaged cases, profiles naming closed cases, sync conflicts (Dropbox "conflicted copy" or OneDrive's computer-name copies) in profiles, queues, or intake markers, and earlier `_FAILED.md` runs. Each line carries a `fingerprint` and becomes a decision document for the firm-wide manager (case `_firm`; the user, in solo mode). The script already leaves out problems a manager ignored for good. Rebuild the roster (`team.py roster --write`).

## Decision Documents

Every item the run flags, every notice that looks wrong, every stale or coverage question, and every line from `team.py problems` goes on the page as a document in its `decisions` collection.

**Keep it short.** The manager reads a card in a few seconds and decides. A card that takes study gets ignored. So:

- **One card per event.** Suggestions in one case that come from the same email or the same filed document (file the document, add the docket row, update the deadline, log the update) are one card with one decision. Each change is a part of that card (`parts`). Never one card per file changed.
- **`title`:** one imperative sentence, 15 words at most, saying what happened and what the card does about it: "Record the order denying the petition for review." No file names, section names, or lists of what will be touched.
- **`rec_why`:** one sentence, 25 words at most, giving the single reason that matters. If nothing needs explaining, "It matches the filed order." is enough. Never restate the proposal, list caveats, or tell the manager what order to click things in; when one card must wait for another, make them one card.
- **`kind` and `why`:** the short phrases in the table below, nothing longer.
- **The detail goes in the parts,** which the page keeps folded until the manager asks for the full text.
- **Minor items.** Mark a card `minor: true` when every part only adds text (it replaces and deletes nothing), the addition is to the contacts, the update log, or the discovery status, or files a document under protocols §1 and §4, and the recommendation is Approve. The page lists minor cards under one heading per case with a single "Approve all" button. Never mark minor: a deadline or calendar entry, the master summary, claims, legal issues, anything that replaces text, a firm-wide item, or a problem.

The document id is the card's **fingerprint**:

- A queue item: its file name (`queue-list` returns it as `fingerprint`). For a card that covers several queue files, the earliest file's name; all of them are listed in `queue_files`.
- Anything with no queue file: what `team.py problems --json` returns, or, for a stale or coverage question, `team.py fingerprint "stale--<Case>"`. The same problem keeps one fingerprint from run to run.

Skip an item whose fingerprint is already a document or whose queue file is listed in a document's `queue_files` (the manager's answer and the postponed count stay as they are), or whose queue file is in an `_ignored/` folder, or that is listed in `ignored-problems.md`. Delete a `waiting` document whose queue file is no longer in the queue or in `_flagged/`.

**Items flagged by earlier runs.** Every run, after Step 2, list `_queue/_flagged/` in each case the user acts for (and `_system/_queue/_flagged/`, if the user processes the firm queue). Each file there with no decision document gets one now, written from the suggestion, its "Manager decision" note, and the target file as it stands today. This covers items flagged before the page existed, and items flagged by a run that could not write the page. A run with nothing new in the queues still does this, so the page always holds every item waiting in `_flagged/`.

| Field | Holds |
|---|---|
| `case`, `case_title` | The case folder name (`_firm` for firm-wide items) and the case's short caption |
| `kind` | What would happen, in plain words: "Add to the procedural history," "Change the master summary," "Calendar entry," "Deadline," "Move a document," "Folder problem," "Waiting too long" |
| `why` | Why a person must decide: "Came from an email," "Replaces existing text," "No source cited," "Two suggestions disagree," "Moves a filed document," "Changes how everyone's BartleBot behaves," "The file changed after this was proposed," "Does not follow the firm's format" |
| `title` | One imperative sentence, 15 words at most: "Record the order denying the motion." |
| `by`, `when`, `source` | Who suggested it, the date in short form, and the source it cites |
| `rec`, `rec_why` | Approve, Modify, Postpone, or Ignore, and one sentence of reason, 25 words at most |
| `parts` | A list, one entry per change the card makes. Each entry: `label` (plain words: "File the document," "Procedural history," "Deadlines file," "Calendar entry"), `now` (the full current text, where text is replaced; otherwise empty), `proposed` (the full proposed text, exactly as it would be written), `queue_file` (its path under the case's `_queue/`; empty when there is none), `target_file` and `target_sha` (the file it would change and `team.py sha256` of it now; both empty when no file is changed). A card with one change has one entry |
| `queue_files` | Every queue file the card covers (file names); an empty list for an item with no queue file |
| `minor` | `true` for a minor card ("Keep it short"); otherwise `false` |
| `fingerprint` | The document id |
| `deciders` | The `email_sha256` values from `team.py deciders --case <case>`; an empty list in solo mode |
| `status` | `waiting` when written. The page sets `approved`, `modified`, `postponed`, or `ignored` |
| `note`, `decided_by`, `decided_at` | Empty when written; the page fills them |
| `instruction_history` | An empty list when written |
| `postponed_count` | `0` when written |
| `run` | The report file name of the run that raised it |

Write the page's text for a lawyer who has never seen the queue: no queue jargon, file hashes, file paths, calendar or task IDs, or script names in `kind`, `why`, `title`, or `rec_why`. In a part's `proposed`, give only the text that goes into the file, with one plain line above it saying where it goes; leave out commentary and notes to the manager. A document written by an earlier version may carry `now`, `proposed`, `queue_file`, `target_file`, and `target_sha` at the top level instead of `parts`; treat it as a card with one part. Store no email address and no client confidence beyond the proposed text itself.

After the run, write the user's summary document, `runs/<the user's email_sha256>` (solo mode: `runs/solo`): `when` (the run's date and time in words, "Monday, November 23, 2026, 7:02 a.m."), `applied` (items this run applied for the user), and `waiting` (their decisions now waiting).

## Step 4: Report

Write `_system/manager-runs/YYYY-MM-DD_[Initials].md` (add `_2`, `_3` for a second run that day). It is the audit log:

```
# Manager Run — [Initials], YYYY-MM-DD HH:MM ([manual | scheduled])

## Decisions carried out
- [Case] — [title]: approved | changed as instructed | postponed | ignored by [Initials] | sent back: [why]

## Applied
- [Case] — [queue file] → [target file]: [one line]

## Cleared
- [Case] — [queue file]: already in the case files | overtaken by [what]

## Flagged for review
- [Case] — [queue file]: [why]. Recommendation: [approve / modify / postpone / ignore].

## Notices
- [Case] — [event or task]: verified | problem: [what]

## Skipped
- [Case] — [queue file]: target changed during run

## Waiting
- Items over 48 hours in backed-up cases; items over 7 days anywhere.

## Problems
- From team.py problems.
```

Then send a chat message of at most three plain lines and the page link: what was applied, how many decisions are waiting, and any problem that stopped the run. No file names, no queue terms. When this run is a step of the morning run, send no message: the morning run's report carries the results.

## Step 5: Dashboard

If `_system/protocols.md` §11 records a Case Dashboard URL and the user has Can edit on it:

1. For each case this run changed (and the user acts for), rebuild its entry from the case files per the case-dashboard skill's extraction schema and rules, and write `cases/<Case>` with `ArtifactData` (read it first; pin `if_version`). Keep its `tag_patterns` and `todoist_project_id`.
2. Firm-wide manager only: run `team.py dashboard-follows` and write each `follows/<hash>` document it lists (replace changed ones; delete documents for people no longer in `_system/users/`).
3. **Decisions pointer.** Update `meta/decisions` in the Case Dashboard's database: `url` (the Decisions page URL), `when` (as in the run summary), and, under `counts`, the user's own entry — their `email_sha256` (solo mode: `solo`) with the number of decisions waiting for them. Use `update` so other managers' counts stay. The dashboard shows a viewer with a count above zero one line, "N decisions waiting (as of [time])," linking to the page.
4. If the user lacks edit access, or the dashboard tool is unavailable (some scheduled runs), list the cases whose entries need updating in the report instead.

## Reviewing Flagged Items (live session only)

`/manage-cases review flagged` walks through the user's `waiting` decision documents, one at a time, in chat. For each, show the proposed text, the current text, and the recommendation; the manager chooses Approve, Modify, Postpone, or Ignore. Record the choice on the document and carry it out at once as Step 0A says (a live session applies a Modify). A decision made in chat and one made on the page are the same record, so nothing is asked twice. With no Decisions page, walk through each case's `_queue/_flagged/` items instead, with the same four choices.

## The Decisions Page

One page for the firm, separate from the Case Dashboard. Template: `decisions-template.html` in this skill's folder.

**Who builds it.** The firm-wide manager (the user, in solo mode). Setup offers it when it offers the manager run, and a live manager run builds it when protocols §11 has no "Decisions page URL." A scheduled run never builds it.

**Build.**

1. Load the `artifact-capabilities` skill.
2. Copy the template and replace its two tokens: `{{FIRM_SHORT_NAME}}` (`firm.short_name`) and `{{FIRM_NAME}}` (`firm.name`), each with `&` written as `&amp;`. Confirm no `{{` remains. Change nothing else. If the publisher refuses a page that does not start with a doctype, add the two lines `<!DOCTYPE html>` and `<meta charset="utf-8">` above the template and nothing more.
3. Publish with the `Artifact` tool: `icon: "checklist"`, the description "Pending decisions for the cases you manage," and

   ```json
   "capabilities": {
     "db": { "rules": [ { "path": "", "read": "interact", "write": "interact" } ] },
     "user": { "scopes": ["profile", "email"] }
   }
   ```

4. Record the URL in protocols §11 as "Decisions page URL" and save the source copy as `_system/dashboard/decisions.html`.
5. Verify once: list `decisions` with `as_level: "view"`; it must return nothing, because a view-only visitor may not read proposed text.
6. Write the decision documents, including one for every item already in a `_flagged/` folder ("Items flagged by earlier runs"), and the run summary.
7. Give the user the page link and say how many decisions are waiting on it.

**Sharing (team mode).** The owner shares the page from its Share menu with case managers and backups only, each as **Contributor**. Tell the user plainly, once: the page holds the full text of proposed changes to case files, on claude.ai, and should be shared only with people who manage cases.

**What the page does.** It shows a viewer the documents whose `deciders` include the SHA-256 of their lowercased email (every document, in solo mode), grouped by case with firm-wide items last. If Claude gives the page no email address for the viewer, the page says so at the top; the page's owner then sees and decides every document, recorded as `owner`, and anyone else sees none. It writes only `status`, `note`, `decided_by`, and `decided_at`, and only on a document the viewer may decide. The database rules cannot name a case's manager, which is why Step 0A checks `decided_by` again before anything is carried out. Decided items stay on the page as one-line rows with Undo until a run carries them out.

**A template change.** Republish to the recorded URL with `url`, `file_path`, and a short `label`, and omit `capabilities` and `icon` so the stored declaration carries forward.

## Fallback

If there is no Decisions page yet, or `ArtifactData` is unavailable in a scheduled run: skip Step 0A, list every flagged item, notice problem, stale question, and folder problem in the report as before, and say in the chat message that the Decisions page was not updated. Items flagged this way stay in `_flagged/` and get their decision documents at the next run that can write the page ("Items flagged by earlier runs").
