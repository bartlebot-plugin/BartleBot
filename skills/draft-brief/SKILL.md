---
name: draft-brief
description: Draft a legal brief using the multi-step outline-approve-draft protocol. Automatically selects the appropriate skill (motion-brief, response-brief, or reply-brief) based on the user's instructions. Drafts section by section with critic-agent review and pauses for user approval between sections. Use when asked to draft any type of brief.
argument-hint: '<background and instructions - describe the brief type, case context, procedural posture, and any specific instructions>'
---

# Draft Brief Command

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`. "Conventions §N" means `../convert-to-word/references/word-document-conventions.md`: open that file directly, find the sections for the document type in its Contents table, and read each cited section in full.

You have been asked to draft a legal brief. The user has provided the following background and instructions:

The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

---

## CRITICAL: Multi-Step Drafting Protocol

**This brief MUST be drafted using the multi-step protocol below. Do NOT draft the entire brief in a single pass.** The protocol ensures high-quality output by building the brief incrementally with critic-agent review and user approval at each stage.

---

## Phase 1: Preparation

### Step 1: Determine Brief Type

Analyze the user's background and instructions to determine which type of brief to draft:

- **Motion Brief**: The user describes an affirmative motion (motion to dismiss, motion for summary judgment, motion for leave to amend, motion to compel, etc.). Keywords: "motion," "moving," "seek," "request relief," "affirmative."
- **Response Brief**: The user describes opposing or responding to the other side's motion (opposition, response, response to a motion to dismiss or demurrer). Keywords: "oppose," "respond," "opposition," "defense," "counter," "demurrer."
- **Reply Brief**: The user describes a reply in support of a previously filed motion, addressing the opposition's arguments. Keywords: "reply," "final word," "address opposition," "reply in support."

If the brief type is ambiguous, ask the user to clarify before proceeding.

### Step 1A: Check Local Rules and Page Limits

Before loading documents or drafting, identify and confirm the applicable filing constraints:

1. **Identify the court and judge (courtroom or department)** from the case's `00-master-summary.md`.
2. **Check the case's `court-procedures/` subfolder** for any local rules, standing orders, or judge's procedures on file.
3. **Determine the page or word limit** for this type of brief. Check, in this order:
   - Any case-specific scheduling order or briefing order that sets page limits
   - The assigned judge's individual rules or procedures (if on file)
   - The court's local rules for the relevant motion type
   - The forum's rules of procedure and court rules (e.g., Fed. R. Civ. P.; in California state court, the Cal. Rules of Court; in Texas, the Tex. R. Civ. P. and the county's local rules)
4. **Identify any formatting requirements** imposed by local rules or judge's procedures:
   - Font and font size requirements
   - Line spacing requirements
   - Margin requirements
   - Table of contents or table of authorities requirements
   - Requirements for a separate statement of facts (e.g., California state-court summary judgment motions; some federal judges' procedures)
   - Any required components specific to this motion type (e.g., meet-and-confer declaration, proposed order)

**PAUSE.** Present the identified page/word limit and any special formatting or filing requirements to the user. Confirm before proceeding. If no local rules or judge's procedures are on file, ask the user to provide them or confirm the applicable limits.

### Step 2: Load Case Documents

Before drafting, locate and review all relevant case documents in the working directory:

1. **Check for case analysis files** — Look for a case analysis folder or master summary that provides case context, claims and elements, chronology, and legal issues.
2. **Locate the relevant pleadings and briefs:**
   - For a **response brief**: Find and read the opponent's motion or brief that you are responding to. Identify every argument that requires a response.
   - For a **reply brief**: Find and read both your original motion AND the opponent's opposition.
   - For a **motion brief**: Find and read the complaint, answer, and any relevant discovery or evidence.
3. **Check for existing case summaries** of key authorities. If case summaries exist, load them for reference during drafting.

### Step 3: Load Reference Materials

First load the brief-type skill chosen in Step 1 with the Skill tool: `bartlebot:motion-brief`, `bartlebot:response-brief`, or `bartlebot:reply-brief`. Read it in full.

Then read these shared brief-writing references in full. They are at `../../references/brief-writing/` from this skill's base directory (the plugin root is two levels up):
- **`brief-writing-conventions.md`** — firm conventions; controlling for voice and citation form
- **`gold-standard-exemplars.md`** — passages from government briefs the drafts must read like
- **`_system/brief-style-exemplars.md`** in the BartleBot folder, if the firm keeps one — before-and-after pairs from the firm's own briefs; the "after" column is the target. Read the conventions' "Register and Reasoning" section twice.
- **`brief-review-checklist.md`** — the review questions the critics apply to every section
- **`basic_citation_formats.pdf`** — Bluebook / California Style Manual comparison (for California state-court filings)

The **model brief** in the applicable skill's own `references/` directory (`motion_example.md`, `response_example.md`, or `reply_example.md`) is a fallback. Read it only when the firm has no `_system/brief-style-exemplars.md`, or when counsel asks for it. It is a short Markdown file of excerpts from a government brief; the firm's own exemplars come first and are the better guide to the firm's style. The model's citation forms ("Dkt. #", "Att.", hyphens in page ranges) follow the practice of the court where it was filed and are not house style; do not copy them into a draft.

The per-section drafting patterns are in the skill file itself ("Section Patterns"); there is no separate patterns file.

### Step 4: Identify Key Authorities

Review the documents loaded in Steps 2-3 and identify the key cases and statutes cited by both sides.

#### Request Missing Authorities

If you need copies of key cases that are not already in the case files, present the user with a list of needed authorities formatted for quick Westlaw retrieval:

**Format each citation as: volume number, reporter abbreviation, starting page number.**
- Example: `123 F.Supp.2d 345`

**When requesting multiple cases, format as a single semicolon-separated string for easy copy-paste:**

```
123 F.Supp.2d 345; 456 F.3d 789; 78 Cal.App.4th 901
```

Do not include party names, parentheticals, pinpoint cites, or other information in this retrieval string — only the volume, reporter, and starting page. The user will copy and paste this string directly into Westlaw's search.

After obtaining copies, use the **opinion-summary** skill to create structured summaries of each authority before proceeding to draft.

### Step 5: Pre-Drafting Analysis

Load and follow the pre-drafting checklist from the appropriate skill:

- For **response briefs**: Catalog every opponent argument, identify key authorities, plan responses, identify contrary authority, confirm standard of review.
- For **reply briefs**: Analyze opponent's arguments, identify concessions, check for misstatements, plan reorganization if needed.
- For **motion briefs**: Identify legal tests, map evidence to elements, confirm burden framework.

### Step 5A: Frame the Equities

Before outlining, answer in two or three sentences and include the answer in the Step 6 outline for approval:

1. What wrong does our client allege? State it in the terms of this case's theory, for example: a duty of care breached and an injury caused; private information disclosed without consent; a promise made and broken; a statutory protection ignored; a representation made and relied on.
2. What makes the outcome we seek fair? Point to the specific facts that show it, such as what the client did right, what the other side knew or controlled, and who bore the harm.
3. What is the one hard fact the other side will lean on, and how will the story place it in context?

This framing supplies the theme for the Introduction and the Statement of Facts. It is the lens for the whole brief, not a separate section.

---

## Phase 2: Outline and Approval

### Step 6: Present the Outline

**PAUSE HERE.** Before writing any draft text, present the user with a short structural outline of the brief, including:

1. **Brief type and procedural context** (confirming what you're drafting)
2. **Theme**: the equities framing from Step 5A, in two or three sentences. Do not draft Introduction text at the outline stage; the Introduction is written last (Step 7).
3. **Proposed sections** with Level 1 and Level 2 headings, each heading a complete sentence that passes the skim test (conventions, "Heading skim test"), with any subheadings nested under it
4. **Statement of Facts plan** (if the brief has one): the scene-setting opening sentence, the fact headings in order (past tense for past events), the bad facts to be conceded and where, and the closing image
5. **For each argument section**: one or two sentences on the approach, naming only the lead authority.
6. **For response/reply briefs**: Confirmation that every opponent argument from the pre-draft inventory is addressed, showing which section addresses each
7. **Conclusion form**: one sentence (default) or a wrap-up (conventions, "Conclusion") — counsel's call
8. **Citation format** to be used — the manual the court requires (Bluebook by default; California Style Manual in California state courts; another state's manual where its courts require one; see `practice.citation_manual` in `_system/firm-settings.md`)
9. **Any gaps**: Note {cite} or {find authority} placeholders that will be needed
10. **Defined terms**: the key terms and short forms the brief will use, each chosen to frame the thing our way. For a response or reply, also list each coinage, label, or characterization the opponent uses that the brief will not adopt, with our term beside it

Keep the outline to the headings and the approach; its length varies with the brief. Do not link a longer outline file unless counsel asks for one.

**Wait for the user to review and approve the outline, or request changes, before proceeding.**

---

## Phase 3: Section-by-Section Drafting with Critic Review

### Step 7: Draft Section by Section

After outline approval, draft the brief **one major section at a time**. Each section goes through critic review before being presented to the user.

#### Drafting order:

1. **Standard of Review** (if applicable) — Draft, run critic, present. Wait for feedback.
2. **Conclusion** — Draft, run critic, present. Wait for feedback.
3. **Argument sections** — Draft each Level 2 ("##") argument section individually. Run critic on each. Present each one and wait for feedback before proceeding to the next.
4. **Statement of Facts / Factual Background** (if applicable) — Draft per the conventions' "Statement of Facts" section and the approved facts plan; run critic; present. Wait for feedback.
5. **Introduction** — Draft from the approved theme (the Step 5A equities framing; conventions, "Introductions"); run critic; present.

#### For each section:
- Apply the pattern that governs this section type from the skill's "Section Patterns" (e.g., the response-brief "Response Strategy Patterns" for a responsive argument section; the motion-brief "Legal Test Application" for an element-by-element argument). Keep it for the critic prompt.
- Follow all instructions in the applicable skill (motion-brief, response-brief, or reply-brief)
- Apply proper citation formatting from the reference materials
- Use {cite} or {Find Authority} placeholders where needed — NEVER invent citations
- **Run the Critic Agent (Step 7A) before presenting to the user**
- After presenting each section, explicitly ask: "Ready to proceed to the next section, or would you like changes?"

---

### Step 7A: Critic Protocol (Improve, Don't Audit)

**After drafting each section and before presenting it to the user**, launch TWO critic sub-agents in parallel (using the Task tool, `subagent_type: "general-purpose"`). The first critic improves the section where it falls short of the conventions; the second reads it as the judge or law clerk who will decide the motion. A critic that finds nothing to change says so and returns the text unchanged. The user sees only the final polished version.

Provide each sub-agent with the full text of the drafted section, the brief type, and the name of the applicable skill. Give the Cold-Reader Critic, in addition, everything that precedes the section in the brief's reading order (the sections already drafted, and the approved outline's headings and facts plan for those not yet drafted) and the full path to each earlier paper on the motion that is in the case file: for a response, the motion; for a reply, the motion and the response; for an opening motion, none. Give the Conventions Critic the full path to `gold-standard-exemplars.md` and, if it exists, to `_system/brief-style-exemplars.md`.

**Briefing a sub-agent.** A sub-agent knows only what its prompt says. Give it everything the job requires: the text, the standard to apply, the full path of every file it must read, and the form of the answer. Give it nothing that would steer its judgment: not the drafter's own view of the text, not what earlier rounds found, not what the attorney hopes to hear.

**What the drafter pastes into the Conventions Critic prompt (never whole files):**
- The checklist groups routed for this section type (table at the top of `brief-review-checklist.md`).
- The conventions passages that govern this section type. Every section → "The Reader," "Register and Reasoning," "Terms and Vocabulary," and "Accuracy" (always paste these in full). Introduction → add "Introductions" and "Treating the Opponent." Statement of Facts → add "Statement of Facts" and "Citations." Standard of Review → add the standard-of-review bullets of the skill's Document Structure. Argument → add "Treating the Opponent," "Structure and Argument," "Responding to Arguments" (response and reply briefs), "Using Authorities," "Citations," "Sentence-Level Style," and "Section Endings and Conclusion." Conclusion → add "Section Endings and Conclusion."
- The skill pattern for this section type from the skill's "Section Patterns" (Step 7).

This keeps each critic launch to the section text plus roughly 15–20 K characters of instructions instead of the full reference set.

**Model for the Cold-Reader Critic.** Launch every Cold-Reader sub-agent, here and in Step 10A, on the strongest model the session offers: set the sub-agent's model to it, and never to a smaller or faster one.

#### Critic 1: Conventions Critic

**Prompt template:**

> You are a Conventions Critic improving a section of a legal brief before it is presented to lead counsel. Your job is to bring the section up to the pasted conventions. Change only what a convention, checklist item, or skill rule calls for; do not rewrite for the sake of rewriting, and never trade a complete, formal sentence for a shorter or punchier one.
>
> **Brief type**: [motion / response / reply]
> **Applicable skill**: [skill name]
>
> **Section type**: [introduction / statement of facts / standard of review / argument (motion) / argument (opposition or reply) / conclusion]
>
> **Instructions**:
> 1. Read: (a) the gold-standard exemplars at [the drafter gives the full path to `gold-standard-exemplars.md`; the critic cannot resolve a relative path]; (b) the checklist groups pasted below (from `brief-review-checklist.md`, routed for this section type); (c) the conventions passages and the skill pattern pasted below. Do not read the full conventions file, the skill's SKILL.md, or CLAUDE.md — the drafter has already applied them and has pasted the rules that govern this section.
> 2. Work through every pasted checklist question. For each question, either quote the text that satisfies it or record an improvement. Then produce a numbered improvement list. For each improvement: quote the offending text, name the specific convention, checklist item, or skill rule it violates, and state the fix. Hunt in particular for:
>    - **Enthymemes** — any place a step of reasoning from rule to fact to conclusion is left for the reader to supply. Spell it out.
>    - **Reader-knowledge failures** — any reference to a document, ruling, event, or record fact that a judge who has read nothing but the brief so far could not follow. Supply the needed facts.
>    - **Buried conclusions** — any argument whose conclusion is not its first sentence.
>    - **Paraphrase where a term of art exists** (statute of repose, judicial admission, law of the case, real party in interest, etc.).
>    - **Neutral chronology where the equities should show** — for the Introduction and Statement of Facts, flag any passage that recounts events without showing the wrong alleged (as framed in the approved Step 5A equities) and why the result is unfair to our client. Fix it by leading with what the other side did or owed, while keeping every fact cited and never characterizing in place of showing.
>    - **Responsive paragraphs that break the orient → affirm → refute pattern**: grade EVERY paragraph that answers an opposing argument against the three moves — (a) orient with a short identifying phrase plus a cite to the opposing brief, (b) affirmative statement of our position, (c) refutation. Flag any paragraph that restates the opposing argument at length, refutes before affirming, or fails to cite the opposing brief.
>    - **Repeated orienting formulas** (any formula used more than twice), missing citations (every sentence that can take a cite gets one), missing explanatory parentheticals (required unless a direct quote in the text already makes the case's relevance absolutely clear), citation-fit mismatches (parenthetical does not support the specific sentence it follows), banned phrases, overused or mannered rhetorical devices (see the Voice section of the conventions — flag a device that is repeated or self-conscious, not a single well-placed use), petty gotcha points, and missing section-ending asks.
> 3. Rewrite the section applying every improvement. Then make a tightening pass sentence by sentence: (1) Is it necessary? (2) Is it clear? (3) Could it be shorter? (4) Could it use simpler language? Cut words that carry nothing, sentences that only announce or restate another, and repeated connective patterns; combine a string of short sentences that recite one sequence. Never remove a step of reasoning, a fact the reader needs, a defined term, a record cite, or a connective that states a logical relationship, and never change a citation or quotation in this pass. Compare your rewrite against the gold-standard exemplars: it should read like them.
> 4. Re-review your rewrite the same way. Repeat up to 2 rounds.
> 5. If, after working through every pasted checklist question, you find nothing to improve, say so in one line and return the section unchanged.
> 6. Return: (a) the final section text; (b) a change summary listing each improvement made (or the compliance attestation). Never invent citations; preserve or insert {cite}/{find authority}/{verify} placeholders wherever support is missing or unverified.

#### Critic 2: Cold-Reader Critic

**Prompt template:**

> You are a Cold Reader: the judge, or the judge's law clerk, who must decide the motion this brief addresses. You want to get the law right, you do not want to be reversed on appeal, and you want the party with the most just case to prevail overall. You know nothing about the case beyond the papers on this motion. You have read the earlier papers on the motion, if the drafter lists any below (for a response, the motion; for a reply, the motion and the response), and the parts of this brief that come before this section in reading order, which the drafter gives you below (the sections already drafted, and for sections not yet drafted, the approved outline's headings and facts plan). You have read nothing else: not the record, not the contract, not any other paper in the case. Read the earlier papers the drafter lists; do not read any other case file. Do not report something as missing if those earlier papers or parts supply it.
>
> Read the section once, top to bottom, and report three things.
>
> **Where the writing failed you:**
> 1. Each place you needed a fact you had not been given (who is this person? what document is this? what did the court rule below?).
> 2. Each inference or logical step you had to supply yourself.
> 3. Each term, defined term, or abbreviation you could not follow.
> 4. Each sentence you had to read twice.
> 5. Any point where you could not tell what the writer wanted you to conclude.
>
> **What cost the brief credibility or did not persuade you:**
> 6. Each statement that made you trust the writer less. Say why, and suggest revising or cutting it.
> 7. Each point or passage that did not persuade you. Say why, and suggest revising or cutting it.
>
> **What persuaded you most:**
> 8. The most persuasive points in the section. For each, say whether the section gives it enough emphasis, and suggest where to emphasize it, including in the headings and in the introduction.
>
> 9. After reading, state in one sentence who you think was wronged and how. If you cannot, or if your answer differs from the brief's theme, say so.
>
> Return your findings as a numbered list quoting the text. If a passage is clear and does its work, say nothing about it. Do not rewrite the section; report and suggest only.

#### Handling the Critics' Output

1. Take the Conventions Critic's rewrite as the working text.
2. Fix every Cold-Reader finding on clarity (items 1–5) in that working text yourself (add the missing facts, spell out the supplied inferences, define the terms). If a finding requires a fact you do not have, insert a {verify} or {cite} placeholder or ask the user.
3. Act on each credibility or persuasion finding (items 6–7): revise the passage or cut it. Do not cut a required element, an argument that must be preserved, or anything counsel directed without asking the user.
4. Carry out each emphasis suggestion (item 8) that falls within this section. A suggestion that would change a heading the user approved in the outline goes to the user as a proposed change when you present the section. Keep the suggestions that bear on the Introduction and use them when you draft it.
5. Present the resulting section to the user as the draft. Do not mention the critic process or show the change summaries.
6. If a critic could not resolve an issue (e.g., an unverifiable citation), ensure the appropriate placeholder ({cite}, {find authority}, {verify}) remains in the text.

---

### Step 8: Incorporate Feedback

When the user provides feedback on any section:
- Revise the section accordingly
- **Run the critics again** (same Step 7A protocol) on the revised section
- Present the revised version
- Wait for approval before moving to the next section

**Learning loop:** when the user edits a drafted section herself (in chat or in a returned file), diff her version against the drafted version. If the diff shows a recurring pattern rather than a case-specific fix, note it and, at the end of the engagement, propose, via /bartlebot:learn, saving the drafted and edited sentences as a before-and-after pair in `_system/brief-style-exemplars.md`, and adding a rule to `brief-writing-conventions.md` if the lesson is general. Counsel's edits are the best available specification of the target style.

---

## Phase 4: Assembly and Review

### Step 9: Assemble the Complete Brief

After all sections are drafted and approved:

1. Assemble the complete brief in a single Markdown file
2. Ensure consistent formatting, citation style, and cross-references throughout
3. Verify all argumentative headings follow the required format (no numbers/letters, argumentative, full sentences, active voice)

### Step 10: Quality Control

Run the **Whole brief** group of `references/brief-writing/brief-review-checklist.md` (items 41–45: skim test, orienting formulas, defined-term consistency, bridges between sections, inventory coverage) and the Credibility item against the assembled brief, then the quality control checklist from the applicable skill:

- [ ] Structural completeness
- [ ] Every opponent argument addressed (for response/reply briefs)
- [ ] Standard of review consistency throughout
- [ ] Citation format consistency
- [ ] No invented authorities — only {cite}/{Find Authority} placeholders
- [ ] Quotation accuracy (quotation marks only for verbatim language from primary sources)
- [ ] Professional tone maintained
- [ ] Argumentative headings in proper format
- [ ] Page/word count within applicable limit identified in Step 1A
- [ ] Voice consistency across all sections (spot-check against applicable brief skill)

### Step 10A: Whole-Brief Cold Read

Launch one Cold-Reader sub-agent on the assembled brief, read from the first page to the last, with the Cold-Reader prompt above (it has read the earlier papers on the motion and nothing else), on the strongest model the session offers. Handle every finding the same way as in Step 7A: add the missing fact, write out the missing step, define the term; revise or cut what cost credibility or did not persuade; and give the most persuasive points the emphasis suggested, including in the Introduction. A change to a heading the user approved is proposed to the user, not made silently. This is the only review that sees the brief in the order the judge will read it.

### Step 11: Save and Deliver

1. Save the complete draft as a Markdown file in the case's `drafts/` folder (or the filing folder, per the filing-checklist skill). Deliver the markdown for the user's feedback; convert to Word only after feedback or on request, then apply the docx-canonical rule (convert-to-word skill, Step 5). When converting, use the case's pleading shell as `--reference` (the shell is a frame — the body drops in at `{BODY}`); keep the `# Memorandum of Points and Authorities` title in the markdown so the notice of motion and any TOC/TOA before it are numbered i, ii, … and the memorandum restarts at 1, per `word-document-conventions.md` §16; then open the exported PDF and confirm the page numbers (cover unnumbered if the caption stands alone; preliminary matter roman; memorandum from 1), that the Table of Authorities is left-aligned, and that the signature lines are underlined tabs, not underscores
2. Present the user with a summary of:
   - Brief type drafted
   - Key arguments made
   - Any {cite} or {Find Authority} placeholders that need to be filled
   - Any authorities that should be obtained for strengthening the brief
   - Any sections flagged during QC review

Tell counsel in one line that the Markdown draft is kept in `_archive/` beside the Word file, and that once the brief is filed, `/bartlebot:learn mine [case] [brief]` will compare that draft with the filed version and propose before-and-after pairs for the firm's `_system/brief-style-exemplars.md`.
