---
name: discovery-meet-and-confer-letter
description: Draft a discovery meet-and-confer letter to opposing counsel about the other side's deficient written discovery responses — boilerplate objections, missing or unverified responses, privilege and confidentiality objections, withheld documents, ESI and production failures. Sets up the required conference, meets the forum's conferral rule, calendars the motion deadline, and preserves a motion to compel. Use after responses come in and before any discovery motion.
argument-hint: '<case and the responses at issue, e.g. "Smith v. Acme — Acme''s responses to our First RFPs and First Interrogatories">'
---

# Discovery Meet-and-Confer Letter

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`. "Conventions §N" means `../convert-to-word/references/word-document-conventions.md`: open that file directly, find the sections for the document type in its Contents table, and read each cited section in full.

Invocation: `/bartlebot:discovery-meet-and-confer-letter <instructions>`. The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

The letter does three jobs: it tells opposing counsel exactly what is wrong and what will cure it; it opens (or confirms) the conference the forum requires before a discovery motion; and it becomes Exhibit A to the motion if the dispute does not resolve. Write it for the judge who will read it later.

## Team Mode

When `_system/firm-settings.md` sets `team.mode: team`, run the team-mode skill's "Before Any Write" check for the case before calendaring or updating `05` and `06`. If the user is not the case's acting manager, queue each case-file update and document filing instead, add calendar entries and tasks only after the duplicate check with a NOTICE, and tell the user what was queued and who will apply it. The letter itself is a new file and is written as usual. Solo mode: no change.

## Step 1: Gather

1. Load the case context (case-analysis skill): `00-master-summary.md`, `05-discovery-status.md`, `06-deadlines-and-tasks.md`, `08-contacts.md` (every counsel of record for the responding party, with emails).
2. Read **our requests and their served responses** in full, from the case's `discovery/` folder — every set at issue, with service dates, verification status, and any production cover letters. Never work from a summary of the responses.
3. Read the operative complaint (for the allegations section), the protective order, any ESI protocol, the scheduling order, and the judge's procedures and standing orders in `court-procedures/`.
4. Read prior meet-and-confer correspondence in `correspondence/` so the letter does not repeat a resolved issue or contradict an earlier position.
5. **Firm models:** if `_system/templates/models/meet-and-confer/` exists, read the letters there for the firm's structure and voice. Never carry a fact, party, or request number from a model into the new letter.
6. Ask who signs (default: `templates.default_signer` in `_system/firm-settings.md`), who is copied, and whether a conference is already scheduled.

## Step 2: Deadlines Before Drafting

Compute and confirm these first; put them in the issue table (Step 3) and calendar them per protocols once the attorney approves.

- **Motion deadline:** determine the forum's deadline, if any, for a motion to compel (or to compel further responses) and whether missing it waives the motion. Look in the case's `court-procedures/` folder, the scheduling order, `_system/protocols.md`, and `_references/`; research the rule or ask the user if it is not there. Add time for the method of service the forum allows. Examples follow.
- **E.g., California state court — motion to compel further responses:** notice of motion must be given within **45 days** of service of the verified response or supplemental verified response, or by a later date agreed **in writing** (Code Civ. Proc. §§ 2030.300(c), 2031.310(c), 2033.290(c)); otherwise the right is waived. Add time for the method of service per protocols. If the conference cannot finish in time, the letter asks for a written extension of that date. Missing or untimely responses are a motion to compel *initial* responses (§§ 2030.290, 2031.300 — untimely responses waive objections), not a motion to compel further; unverified responses get flagged as such.
- **E.g., federal court:** no rule-based 45-day clock, but the motion must fit the scheduling order (discovery cutoff, any motion deadline) and the magistrate judge's procedures.
- **E.g., Texas state court:** check the county's local rules and the docket control order.
- **Cure date:** set it early enough to leave time to prepare the motion before the deadline — usually 10–14 days after the conference.

## Step 3: Issue Table — Attorney Approval Before Drafting

Build a table and stop for approval:

| # | Requests (by number) | Response / objection, quoted or precisely summarized | Deficiency | Authority | Cure requested | Priority |
|---|---|---|---|---|---|---|

Group requests that share a subject or a defect (e.g., "RFP Nos. 126–28 — bill-payment data"). Flag what not to raise (weak issues, issues better left to a later set). Ask the attorney to confirm the cure date, the conference dates to propose, and any issue that touches work product (consultant findings, investigation results) before it goes in the letter.

## Step 4: Forum Requirements

The letter must satisfy the conferral rule for the court. Find the rule for this forum (the case's `court-procedures/` folder, the firm's `_system/protocols.md`, `_references/`, or research), and confirm the current rule text and the judge's procedures; local rules and standing orders change. The table gives examples for forums the plugin was built in; a court not listed has its own rule.

| Forum | Requirement |
|---|---|
| California state | Meet-and-confer declaration must show "a reasonable and good faith attempt, either in person, by telephone, or by videoconference, to informally resolve each issue presented by the motion" (Code Civ. Proc. § 2016.040(a)); it must also say whether the parties conferred about retaining a court reporter for the hearing (§ 2016.040(b)). A letter alone does not satisfy the statute — the letter proposes the conference. A separate statement (Cal. Rules of Court, rule 3.1345) follows with the motion. |
| C.D. Cal. (L.R. 37-1) | The letter **is** the rule's trigger: it "must identify each issue and/or discovery request in dispute, state briefly as to each such issue/request the moving party's position (and provide any legal authority the moving party believes is dispositive of the dispute as to that issue/request), and specify the terms of the discovery order to be sought." Opposing counsel must confer within ten days after service of the letter — in person at the moving party's counsel's office if both are in the same county, otherwise by telephone. A joint stipulation (L.R. 37-2) follows, quoting each request and response verbatim. Say "pursuant to Local Rule 37-1" and state, for each issue, the order our client will seek. |
| N.D. Cal. (Civ. L.R. 37-1(a)) | No request or motion is heard unless counsel "have previously conferred for the purpose of attempting to resolve all disputed issues." Most judges' standing orders add requirements (lead-counsel conference in person or by video, a joint discovery letter brief); follow them. |
| E.D. Cal. (L.R. 251) | The parties must confer before the motion is heard and file a Joint Statement re Discovery Disagreement; moving counsel arranges the conference. Check the magistrate judge's discovery procedures. |
| S.D. Cal. (Civ. L.R. 26.1) | Counsel with offices in the same county meet in person; otherwise by telephone. "Under no circumstances may the parties satisfy the meet and confer requirement by exchanging written correspondence." The motion carries a certificate of compliance (26.1(b)). Check chambers rules. |
| Federal, all districts | The motion must certify a good-faith conference or attempt (Fed. R. Civ. P. 37(a)(1)). Scope is relevance **and proportionality** (Rule 26(b)(1)) — do not argue the pre-2015 "reasonably calculated to lead to the discovery of admissible evidence" standard in federal court. Objections must be specific (Rules 33(b)(4), 34(b)(2)(B)) and must state whether responsive materials are being withheld on the basis of the objection (Rule 34(b)(2)(C)); withheld privileged material requires a privilege log (Rule 26(b)(5)(A)). |
| Texas state | Every discovery motion must carry a certificate that "a reasonable effort has been made to resolve the dispute without the necessity of court intervention and the effort failed" (Tex. R. Civ. P. 191.2). A party withholding privileged material must say so in a withholding statement (Rule 193.3(a)); on written request it must describe the withheld material and the privilege within 15 days (Rule 193.3(b)) — make that request in the letter where a withholding statement was served. |

State the forum's scope-of-discovery standard. E.g., California state letters may state the scope under Code Civ. Proc. § 2017.010 (relevant to the subject matter; reasonably calculated to lead to admissible evidence). Every authority in the letter goes through the legal-research skill and cite-check before it is sent.

## Step 5: Structure

Follow the firm's pattern:

1. **Letterhead** of the signing attorney (`_system/templates/<Initials> Letterhead.dotx`), date, `VIA ELECTRONIC MAIL` (with the addressees' emails), every counsel of record for the responding party, and a **Re:** line with the caption, case number, court, and "— Discovery Deficiencies."
2. **Opening:** "I write to meet and confer regarding serious deficiencies in [Party]'s responses to Plaintiffs' [sets], served [date]." State the conference date if scheduled, or propose two or three dates within the forum's window (C.D. Cal.: within ten days of the letter). Ask that any written response be served before the conference so the call can be substantive.
3. **Procedural defects first**, when present: responses overdue (objections waived), responses unverified, documents promised but not produced.
4. **Plaintiffs' allegations** — two or three paragraphs with ¶ cites to the operative complaint, then the governing scope-of-discovery standard for the forum.
5. **General objections** — the responding party's burden to support specific objections; objections to definitions and instructions that neither propose a definition nor say what is withheld; objections repeated verbatim across requests.
6. **Privilege and confidentiality** — blanket privilege objections without a log (demand a log by the cure date); confidentiality and privacy objections answered by the protective order.
7. **Issue sections** by subject, each naming the requests by number, stating the response accurately, explaining the deficiency with authority, and ending with the cure and the consequence: "Please [amend the response / state whether documents are being withheld / produce …] by [date]. If [Party] will not, [our client] will move to compel [the order sought]." Common sections: undefined terms; custody or control; relevant time period; specific subject-matter requests; interrogatories; ESI and production format.
8. **Conclusion** — what the responding party must be prepared to discuss at the conference, the cure date, and the motion that follows if the issues are not resolved (to compel, to strike objections, and for sanctions where warranted); close with "I hope that this will not be necessary."
9. Signature, `{Attorney Initials}/{Typist Initials}`, and `cc:` co-counsel. Ask who gets a copy; if no one does, the letter carries no cc: line (conventions §44).

## Step 6: Drafting Rules

- Quote or describe every response exactly; cite request numbers for every point. A misquoted response in Exhibit A undercuts the motion.
- Firm, specific, professional. No sarcasm, no characterizations of counsel, no threats beyond the motion the rules allow.
- Disclose nothing privileged or strategic: no internal assessments, no consultant findings, no case theory beyond the complaint, unless the attorney approves the specific sentence. Consider what opposing counsel will infer from what the letter emphasizes and from what it leaves out.
- For each issue, say what will cure it. A deficiency without a cure is not a meet-and-confer point.
- Use the defined terms of the requests and responses; one name per party throughout.
- Draft in markdown, then produce the Word letter with the convert-to-word skill on the signing attorney's letterhead (`--fill` for `{METHOD}`, `{addressee}`, `{subject}`, `{Name}`; the Publish Date control and Recipient control per conventions §24 and §28). Run the proofread command before it goes out.

## Step 7: Save, Calendar, and Follow Up

- Save as `correspondence/YYYY-MM-DD_Meet-and-Confer-Letter_[Party].docx` in the case folder (the markdown draft beside it in `drafts/`).
- Update `05-discovery-status.md` (status "Meet and confer," letter date, conference date, cure date) and `06-deadlines-and-tasks.md` (conference, cure date, motion deadline); calendar and create tasks per protocols once the attorney approves.
- After the conference, offer a short confirming letter that records each agreement, each remaining dispute, and any agreed extension of the motion deadline — in writing, as § 2030.300(c) and its counterparts require.
