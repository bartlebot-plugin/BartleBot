---
name: case-evaluation
description: Evaluate a new civil litigation matter for a plaintiff (should we take this case) or a defendant (exposure, defenses, and strategy). Interactive evaluation of contractual barriers, liability, defenses, venue, damages or exposure, collectibility and insurance, the client as witness, expert costs, evidence gaps, and related litigation — plus class certification, class-representative adequacy, competing class litigation, and class damages when the matter is or may be a class, collective, or representative action. Ends in a memo with a recommendation. MANDATORY TRIGGERS — case evaluation, evaluate a case, evaluate this case, new case intake, should we take this case, case assessment, viability analysis, potential case, prospective case, is this case worth pursuing, case screening, pre-filing evaluation, intake evaluation, evaluate exposure, new matter assessment, defense assessment. Use whenever the user is deciding whether to take or how to handle a new matter.
---

# Case Evaluation Skill

Evaluate a new matter through structured information gathering, legal research, and systematic analysis. The goal is an evaluation memo that supports a well-reasoned decision: for a plaintiff, whether to take the case; for a defendant, how large the exposure is, which defenses are strongest, and what the strategy should be.

## Why This Skill Exists

Evaluation is the highest-leverage decision in litigation. A plaintiff-side evaluation prevents two costly mistakes: passing on a strong case and investing in a weak one. A defense-side evaluation sets the client's expectations, the budget, the early motions, and the settlement range before positions harden. Either way, every critical factor is examined before the decision, and the analysis is kept as a reference for the life of the case.

The evaluation is interactive. The skill does not guess at facts or assume legal conclusions. It asks questions, requests documents, identifies the legal research needed, and pauses for the user's input at each stage. The memo is only as good as the information that feeds it.

## When to Use This Skill

- A prospective client asks the firm to bring a claim (individual, class, collective, or representative)
- A prospective or existing client has been sued, served, or threatened with suit, and the firm needs an assessment of exposure, defenses, and strategy
- The user asks whether a case is worth pursuing or defending a particular way
- The user wants to formalize an existing informal evaluation, or update one on new information

## Step 0: Set the Frame

Settle two questions before the interview and state the answers at the top of the memo. Then check for the firm's screening criteria.

**1. Posture.** Plaintiff side or defense side?
- If a case folder exists, use the **Posture** field in `00-master-summary.md`.
- Otherwise read `practice.posture` in `_system/firm-settings.md`. `plaintiff` or `defense` sets the default; `both`, a missing setting, or anything ambiguous means ask.
- Plaintiff side: the question is "should we take this case, and on what terms?"
- Defense side: the question is "what is the client's exposure, what are its defenses, and what should the strategy be?" Follow protocols §8 (Posture Flexibility): attack elements rather than prove them, and treat defenses as affirmative positions.

**2. Class track.** Is the matter pleaded or proposed as a class, collective, or representative action (or might it become one)?
- Yes, or possibly: run the **class modules** marked below. A matter that might become a class action (a plaintiff weighing class allegations, or a defendant facing an individual suit that could be amended into one) counts.
- No: skip the class modules, and write "Not applicable — individual matter" in those memo sections.
- Unclear: ask. If `practice.class_actions` is `false` and nothing in the facts suggests aggregate claims, assume an individual matter and say so in the memo; otherwise ask.

"Collective" and "representative" actions follow their own rules, which can differ from Rule 23 (for example, the "similarly situated" standard for an FLSA collective action under 29 U.S.C. § 216(b), or a state representative-action statute such as California's Private Attorneys General Act). Use the governing procedure's requirements where they differ, and identify which one applies in the research questions.

**Firm screening criteria.** If `practice.screening_criteria` in `_system/firm-settings.md` names a file, read it now. It holds the firm's own threshold screens for new matters (for example, a minimum class size or recovery, or which defendants are worth suing) and how the firm wants them applied. Run those screens first, on the facts in hand and quick public research, before the interview rounds, before asking the prospective client for documents, and before Phase 2. Report each screen as pass, fail, or cannot tell, with what would settle an open point. If a screen fails, stop and ask the user whether to decline; go on only if the user says to. Where the firm's file and this skill differ on the order of steps or on a step to skip, the firm's file controls. With no key or no file, skip this paragraph. Never write a firm's criteria into this skill.

## Workflow Overview

1. **Information Gathering** — interactive Q&A to collect facts, identify documents, and surface threshold issues
2. **Legal Research** — web search for orientation, then Westlaw queries via the legal-research skill for governing law and key authorities
3. **Evaluation Memo** — structured written analysis with a recommendation

Do not skip to the memo. The quality of the output depends on the thoroughness of Phases 1 and 2.

---

## Phase 1: Information Gathering

### Step 1: Load Existing Context

If a case folder already exists in the BartleBot folder:
1. Read `00-master-summary.md` (Posture, and Class Action Status if any)
2. Read `01-claims-and-elements.md`
3. Read any existing work product in `work-product/`
4. Read `04-legal-issues.md` if it exists
5. Read the intake record in `engagement/` or `_intake/<Last-First>_<YYYY-MM-DD>/` if the client-intake skill has run
6. Identify what is already known and what gaps remain

If no case folder exists, proceed directly to the interview. If the client has not been through intake, suggest `/bartlebot:client-intake` before the client-evaluation section relies on the person.

### Step 2: Interview

Ask targeted questions to build a complete picture. Group them into rounds and wait for answers before proceeding. Adapt follow-up questions to what the user says.

`references/question-bank.md` holds the full question bank by category, with defense-side and class-module questions marked. It is a resource, not a script: choose the questions that fit the case type and posture, and skip anything already answered.

**Round 1 — The basics (all matters):**
- What happened? (the core facts in the user's own words)
- Who is the client, and who is on the other side? (all parties, for the conflicts check)
- What type of claim is this? (contract, tort, consumer, employment, privacy, antitrust, securities, etc.)
- Is there a contract between the parties? Does it contain an arbitration clause, class-action waiver, forum-selection clause, choice-of-law clause, fee-shifting clause, or limitation of liability?
- *Defense side:* Has a complaint or demand been served? When? What is the response deadline? Is there insurance that may cover the claim, or a right to indemnity from someone else?

The contract question is threshold for both sides. If the answer is yes or unknown, flag it and ask the user to obtain the contract before going further. An enforceable arbitration clause can be dispositive for an individual claim as well as a class one, and in a class matter a class-action waiver can end the class case. For a defendant, the same clause may be the first motion.

A defense-side response deadline is urgent. If one is identified and not yet calendared, tell the user at once and point to process-inbox or the calendaring protocol (protocols §11); do not wait for the memo.

**Round 2 — Depth on facts and theory (all matters):**
- What documents and witnesses support or undercut each side's account?
- What are the client's damages (plaintiff), or what does the other side claim (defense)?
- What is the limitations period, and when did the claim accrue?
- *Defense side:* What are the likely defenses, counterclaims, and third-party claims? Is there an early dispositive motion (motion to dismiss, motion to compel arbitration, removal)?

**Round 2A — Class module (class track only):**
- How many people are affected? How do you know?
- What is the proposed class (or collective) definition?
- How did the client learn about the issue? Is the client's experience typical of the class?
- *Plaintiff side:* Are there other potential class representatives?
- *Defense side:* Which certification element is weakest for the plaintiff? Is removal available under the Class Action Fairness Act (28 U.S.C. § 1332(d))?

**Round 3 — Litigation landscape (all matters):**
- Is there related litigation — similar suits, prior suits between the parties, or suits against the same party?
- Is there a government investigation or enforcement action?
- Are there related proceedings (bankruptcy, regulatory, criminal)?
- *Class track:* Has anyone filed a competing class action? Is MDL consolidation or a first-to-file fight likely?

**Round 4 — Practical considerations (all matters):**
- *Plaintiff side:* Can the defendant pay a judgment? (public company, insured, assets)
- *Defense side:* What insurance, indemnity, or reserves are available? What is the client's budget and tolerance for risk and publicity?
- What venue options exist, and which are favorable? (Defense side: is transfer or removal available?)
- What experts will be needed, and what will they cost?
- Does the firm have the subject-matter expertise, or is co-counsel needed?

After each round, summarize what you've learned and identify gaps. Ask for documents the user can provide (contracts, communications, the complaint or demand letter, public filings, complaints from related cases, news articles). Read and analyze each document as it arrives.

### Step 3: Request Documents

Prepare a specific document request list. Common items:

- The contract between the parties (arbitration, waiver, forum, choice-of-law, fee, and limitation clauses)
- Communications between the parties
- The client's records (employment records, account statements, purchase history, invoices, internal policies — depending on case type and side)
- *Defense side:* the complaint or demand letter, proof of service, insurance policies and any tender correspondence, indemnity agreements, and the client's litigation hold notice (or a note that one must issue)
- Public filings (SEC filings, regulatory filings, PACER and state dockets for related cases)
- News articles or press releases about the conduct at issue
- Government enforcement actions or investigation documents
- Complaints from related litigation

Present the list and explain why each item matters. Wait for the user to provide what they can before Phase 2.

---

## Phase 2: Legal Research

### Step 1: Identify Research Questions

Frame the legal questions that will decide the matter. Common categories:

- **Governing legal standard**: What statute or common-law doctrine applies? What are the elements? Which state's law governs? Is there a circuit split?
- **Threshold issues**: arbitration enforceability, preemption, standing, personal jurisdiction, statute of limitations
- **Defenses** (both sides): affirmative defenses, immunities, contractual limitations, and how courts in the forum treat them
- **Damages or exposure**: measure of damages, statutory and punitive damages, fee-shifting
- **Class module (class track only)**: how courts in the target jurisdiction treat certification (or conditional certification) of this type of class or collective, and what class-wide damages models they have accepted

Present the questions to the user for confirmation and prioritization.

### Step 2: Preliminary Web Research

Use web search to orient yourself before Westlaw. This is background only, never for citation in the memo.

Search for:
- Recent news about the conduct or related litigation
- Federal and state agency enforcement actions or guidance (e.g., DOJ, FTC, CFPB, EEOC, a state attorney general)
- Law firm blogs or legal publications on the issues
- Docket results for related cases (and, on the class track, competing class actions)

Summarize findings for the user. This often surfaces related cases, investigations, or recent developments that reshape the evaluation.

### Step 3: Westlaw Research via Legal-Research Skill

For each question that needs authoritative case law or statutory analysis, invoke the **legal-research** skill and follow its full protocol.

The memo cannot reach reliable conclusions on legal questions without actual case law. Do not substitute web results or general knowledge for Westlaw research. If the user cannot run queries now, flag the research as an open item and mark those conclusions preliminary.

Areas that almost always need Westlaw:
- The governing legal standard and its application to analogous facts
- Statute of limitations and tolling doctrines
- Enforceability of any arbitration clause or class-action waiver
- The strongest defenses and how the forum treats them
- Damages measures courts have accepted or rejected for this claim
- *Class track:* certification precedent in the target jurisdiction for this type of claim

---

## Phase 3: Evaluation Memo

When Phases 1 and 2 are sufficiently complete (the user and Claude agree there is enough to write a meaningful evaluation), draft the memo.

Save it to `[Case-Folder]/work-product/YYYY-MM-DD_case-evaluation-memo.md`. If no case folder exists, create one following the case-analysis skill, record the Posture in `00-master-summary.md`, and save the memo there.

### Memo Structure

Follow `references/evaluation-template.md`. Sections, in order:

1. **Question Presented** — one sentence framing the decision (take the case; or the client's exposure and the strategy)
2. **Short Answer** — 2–4 sentences: the recommendation and key reasons
3. **Factual Background** — the core facts, sourced to documents
4. **Threshold Issues** — arbitration, class-action waiver (class track), forum selection, standing, limitations; on the defense side also service, the response deadline, removal, and insurance tender. Any can be dispositive. If the contract has not been reviewed, say so and make it a condition.
5. **Liability Analysis — Facts** — evidence mapped to each element (plaintiff: what proves it; defense: what defeats it), with gaps
6. **Liability Analysis — Legal Standard** — governing law, the threshold legal question, leading and adverse authority, and the defenses, cited to Westlaw research
7. **Class Certification** *(class module)* — each Rule 23 requirement (or the state rule or collective/representative procedure that governs): numerosity, commonality, typicality, adequacy, predominance, superiority; strongest and weakest elements. Plaintiff side: certification prospects. Defense side: the best opposition and its odds.
8. **Client Evaluation** — the client as a party and witness: credibility, capacity, vulnerabilities. Defense side: the client's witnesses, corporate representative, and document custodians. *Class module:* the potential class representative's adequacy and typicality, and whether to seek more representatives (plaintiff side) or how to attack the named plaintiff (defense side).
9. **Venue Analysis** — available venues and their favorability; defense side, transfer and removal options
10. **Damages or Exposure** — theory, measure, multipliers, fee-shifting, and a range with stated assumptions. *Class module:* whether damages can be measured class-wide and the aggregate class figure.
11. **Collectibility and Insurance** — plaintiff side: the defendant's ability to pay; defense side: the client's insurance, indemnity, and capacity to fund defense and settlement
12. **Expert Expenses** — experts needed, cost, and timing
13. **Available Evidence and Discovery Gap Analysis** — evidence in hand, evidence needing discovery, and preservation (defense side: the client's own litigation hold)
14. **Related Litigation** — related suits, investigations, regulatory proceedings. *Class module:* competing class actions, MDL, first-to-file, and the effect on timing and value.
15. **Overall Risk Assessment and Recommendation** — plaintiff: proceed, decline, or proceed with conditions; defense: recommended strategy (early motion, aggressive defense, early resolution) with a budget and settlement range if the facts allow. Top 3 risks, top 3 strengths, next steps.

On the individual track, sections 7 and the class parts of 8, 10, and 14 read "Not applicable — individual matter." Keep the numbering so memos line up across cases.

### Writing Standards

Follow the voice, tone, and credibility standards in `CLAUDE.md`:
- Authoritative but not overstated. Let facts and law speak for themselves.
- Write for an attorney who has not read the source documents, a co-counsel's memo, or the opinions, unless the user says otherwise. Start with what the defendant does, what happened, and what the theory is. Introduce each case where it first matters: who sued whom, what the court decided, and what it means for this matter. Explain each statute and technical term in plain words the first time.
- Apply the same rule to the summary given in chat. Give the background before the conclusions that depend on it.
- Every factual assertion sourced to a document. Every legal proposition cited to authority.
- Use `{verify}` placeholders for facts that cannot be confirmed from available sources.
- Use `{cite}` or `{find authority}` placeholders for legal propositions not yet supported by Westlaw research. Do not invent citations.
- Flag gaps explicitly rather than papering over them. A gap identified is more useful than a gap hidden.

### After the Memo

1. If a case folder was created, populate the standard case analysis files (master summary, claims and elements, etc.) with the case-analysis skill, including Posture and, on the class track, the Class Action Status section (protocols §7).
2. Add the engagement-decision deadline (and, defense side, the response deadline) to `06-deadlines-and-tasks.md` if one exists.
3. Present any follow-up actions needed before the decision (documents to obtain, research to complete, experts to consult).

---

## Integration with Other Skills

- **client-intake**: Produces the intake record that the client-evaluation section relies on, including the class-representative screen on the class track.
- **case-analysis**: After a decision to proceed, sets up the case folder and populates case files from the evaluation.
- **legal-research**: Invoked in Phase 2 for all Westlaw research. This skill identifies the questions; legal-research handles queries, case processing, and gap analysis.
- **opinion-summary**: Used within legal-research to summarize authorities.
- **draft-memo**: Formats the finished memo with the firm's memorandum template when the user wants a Word version.
- **process-inbox**: If the user drops evaluation documents into the inbox, process them as part of the evaluation. On the defense side, a served complaint goes through process-inbox for calendaring.
