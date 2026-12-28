---
name: client-update
description: Generate a draft client update letter using the most recent client update letter in the case file as a template. Includes recent developments, current status, and upcoming deadlines and hearings at a high level of generality appropriate for client communication. Use when it's time to send clients a periodic update on case progress.
argument-hint: '<optional: case name, or specific topics to include/exclude>'
---

# Draft Client Update Letter

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`. "Conventions §N" means `../convert-to-word/references/word-document-conventions.md`: open that file directly, find the sections for the document type in its Contents table, and read each cited section in full.

Generate a draft update letter to clients based on the most recent client update letter in the file.

The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

## Team Mode

When `_system/firm-settings.md` sets `team.mode: team`, run the team-mode skill's "Before Any Write" check for the case before updating any case file. If the user is not the case's acting manager, queue each case-file update and document filing instead, add calendar entries and tasks only after the duplicate check with a NOTICE, and tell the user what was queued and who will apply it. The letter draft is a new file and is written as usual. Solo mode: no change.

## Step 1: Locate Prior Update Letter

1. Search the case working directory for the most recent client update letter.
   - Check folders like "correspondence," "client communications," or "letters"
   - Look for files with names containing "client update," "status update," or "client letter"
2. If no prior letter exists, note this and proceed with a standard format.
3. Read the prior letter to understand:
   - The format and tone used
   - Level of detail provided
   - How legal concepts are explained for a lay audience
   - Salutation and sign-off conventions
   - Distribution list (if apparent)

## Step 2: Gather Current Information

Review the case analysis files to compile:

1. **Recent developments since the last update**:
   - New filings (motions, responses, orders)
   - Court rulings
   - Discovery activity
   - Settlement discussions (only if appropriate to share with clients — check with user if unsure)
   - Depositions taken or scheduled
2. **Current case status**: Where things stand procedurally
3. **Upcoming deadlines and hearings**: Dates and brief descriptions
4. **Next steps**: What will happen next in the case

## Step 3: Draft the Letter

Using the prior letter as a format reference, draft the update with these guidelines:

### Tone and Style
- **High level of generality** — Clients don't need (or want) every procedural detail
- **Plain language** — Minimize legal jargon; explain terms when necessary
- **Confident but honest** — Don't overstate the strength of positions or make promises
- **Accessible** — Write for a reader who is not a lawyer
- **Professional** — Maintain appropriate attorney-client formality

### Content Structure (adapt to match prior letter format)
1. **Opening** — Brief statement of purpose ("We are writing to provide you with an update on the status of your case")
2. **Recent developments** — Summarize key events in chronological order, explained simply
3. **Current status** — Where the case stands now
4. **Upcoming events** — Hearings, deadlines, or milestones to expect
5. **What this means for you** — Brief, plain-language explanation of significance
6. **Closing** — Invitation to contact with questions, next expected update timing

### Important Restrictions
- Do NOT include privileged strategy discussions or work product analysis
- Do NOT carry over internal notes: open questions, placeholders, the firm's deliberations, or anything in the case files that was written for the team
- Do NOT discuss specific settlement numbers unless instructed
- Do NOT make predictions about outcomes
- Keep descriptions of legal arguments at a summary level

### Headings
- Write each section heading as a Markdown `##` heading; the letterhead's Heading styles supply the lettering. Never type a letter or number before a heading, and never apply a numbering or list style (such as one named "Letter Headings") to a heading.
- Before presenting the draft, check every heading against word-document-conventions §27. A heading that is a complete sentence takes sentence case and ends with a period ("The Court has asked for revisions before approving the settlement."). A topic label takes Chicago headline style ("What Happens Next"). The prior letter's headings are not a model for capitalization; correct them in the new letter.

## Step 4: Save and Deliver

1. Save the draft as a Markdown file in the case working directory:
   - Filename: `YYYY-MM-DD_Draft_Client_Update.md`
2. Present the draft to the user for review
3. Note any areas where user input is needed (e.g., settlement status, specific client questions to address)
4. Once approved, produce the letter on the signing attorney's letterhead with the convert-to-word skill — `--reference` the signing attorney's `<Initials> Letterhead.dotx` in `_system/templates/` (the plugin's generic `Letterhead.dotx` only if the firm has none, filling its firm placeholders), `--fill` for `{METHOD}`, `{addressee}`, `{subject}`, and `{Name}`; the body replaces `{BODY}` after the salutation. Fill the date through the letterhead's bound "Publish Date" content control (custom XML `PublishDate` plus the cached text of every "Publish Date" control in the body and header parts — word-document-conventions §24; there is no `{Date}` token, and the control is never replaced with plain text). Pass `--recipient "<client's name>"` to fill the continuation header's Recipient control (conventions §28). Render page 2 and check the continuation header before delivering, confirm that every section heading came through in a Heading style (not bold Body Text and not a list style) and prints flush left, and run the §24 finalization check — extract the text of every page, body and headers, and confirm one date appears throughout; apply the docx-canonical rule once the `.docx` exists (convert-to-word skill, Step 5). Ask who gets a copy and fill `{cc}` with the names; if no one does, pass `--fill "{cc}="` so the letter carries no cc: line (conventions §44).
