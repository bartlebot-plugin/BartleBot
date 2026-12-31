---
name: legal-research
description: Conduct structured legal research on a specific question or issue. Formulates Westlaw Terms & Connectors queries for the user to run, processes downloaded cases, identifies gaps, iterates until the research is complete, and produces a research memo with analysis and conclusions. MANDATORY TRIGGERS — legal research, research memo, find cases, find authority, what does the case law say, Westlaw query, Westlaw search, research [any legal topic], case law on, authorities on, is there case law, run a search, pull cases. Use for any task requiring original legal research on an open question — whether for case evaluation, brief preparation, or strategic planning. Also triggers when the user asks to build out a legal-research subfolder, investigate a legal issue, or find supporting/adverse authority on a topic.
---

# Legal Research Skill

Conduct original legal research by formulating Westlaw queries, processing the results, and iterating until you can answer the research question with well-supported analysis.

## Why This Skill Exists

Legal research is iterative. The first round of cases rarely answers the question completely — each batch of authorities reveals new threads to pull, adverse authority to address, and gaps to fill. This skill structures that iterative process so nothing falls through the cracks and the final product is a memo you can rely on.

## Step 1: Formulate the Research Question

Before touching Westlaw, define exactly what you need to know. A good research question is specific enough to guide query construction and broad enough to capture the relevant universe of authority.

Start by reading the relevant case files — the master summary, claims and elements, and legal issues files. Understand the factual context and the specific legal question at stake.

Frame the question in a single sentence:

> *Whether the 90-day no-poach agreement among subcontractors on a construction project is subject to per se condemnation or rule-of-reason analysis under Sherman Act § 1.*

Then identify sub-questions that the research will need to address:

- What is the current state of the law on this question?
- What are the leading authorities on each side?
- Are there cases with analogous facts (same industry, same type of agreement, same defense)?
- What is the trend — is the law moving in our direction or away from it?
- What adverse authority do we need to address?

Present the research question and sub-questions to the user for confirmation before proceeding.

## Step 2: Construct Westlaw Queries

Read `references/westlaw-connectors.md` for the full syntax reference.

Design 1-3 queries targeting different facets of the research question. Each query should be tailored to a specific sub-question or angle.

**Query design process:**

1. **Identify the core legal concept** and list all synonyms and variants. Lawyers, courts, and legal databases use inconsistent terminology — cast a wide net.

2. **Identify the legal framework** — the doctrinal test, statute, or standard at issue.

3. **Add factual context** — terms that anchor the search to the right area of law.

4. **Layer these with connectors** — use `/p` to keep related concepts in the same paragraph, `&` for document-level requirements, and OR (space) for synonym groups.

5. **Add date and field restrictions** if the initial query is likely to return too many results.

**Present queries in a copy-paste-ready format:**

```
Query 1 — [description of what this targets]:
("no-poach" "no-hire" "no poach" "no hire") /p ("per se" "rule of reason") /p (antitrust "sherman act" "section 1") & (employ! worker! hire!)

Query 2 — [description]:
sy,di("no-poach" "no-hire" "anti-switching") & ("ancillary restraint" "naked restraint") & da(aft 2015)
```

Tell the user approximately how many results to expect (if you can estimate based on the specificity of the query) and suggest which query to run first. Ask them to download all relevant-looking cases to the `_inbox` folder.

Wait for the user to run the queries and provide the downloaded cases.

## Step 3: Process Downloaded Cases

When the user confirms that cases are in the inbox:

1. **Scan the inbox** — list all new PDFs.

2. **Read each case** — for every opinion, extract:
   - Full case name and citation
   - Court and date
   - Key holdings
   - Which sub-question(s) it addresses
   - Whether it supports or undermines the client's position
   - Key cases it cites that we may not have yet

3. **Summarize and file** — invoke the **opinion-summary** skill to produce structured summaries. File PDFs in the appropriate `legal-research/` subfolders (creating new subfolders as needed for new issues). File summaries in `legal-research/case-summaries/`.

4. **Update case files** — update `04-legal-issues.md` with new authorities and analysis. Add verified citations to `01-claims-and-elements.md` where appropriate. Replace `{verify}` and `{cite}` placeholders with confirmed authorities.

5. **Move processed files** from `_inbox` to `_processed`.

6. **Build a working analysis** — as you process cases, begin organizing your findings into a draft analysis. Group authorities by sub-question. Note where the weight of authority falls and where there are splits or open questions. Flag adverse authority prominently.

## Step 4: Identify Gaps and Iterate

After processing the first batch, step back and evaluate what you have and what you're missing. This is the most important analytical step — it's where you add value beyond simple case retrieval.

**Gap analysis checklist:**

- **Missing cited authorities**: Cases frequently cited by the opinions you've read but not in your collection. Present these to the user as a retrieval list (volume, reporter, page — semicolon-separated).

- **Follow-up queries**: Narrower or broader searches suggested by what you've learned. For example, if the first batch revealed that courts distinguish between "naked" and "ancillary" restraints using a specific test, search for cases applying that test.

- **Adverse authority**: If you haven't found strong adverse authority, search for it deliberately. The memo is not credible unless it addresses the other side's best cases.

- **Factual analogues**: If the first batch was doctrinally on point but factually remote, design a query targeting cases with analogous facts (same industry, same type of restraint, same defense).

- **Jurisdictional gaps**: If the case will be filed in a specific circuit, check whether that circuit has addressed the issue. If not, identify the most persuasive authority from other circuits.

- **Recency**: If the most recent authorities are several years old, check whether there are newer developments (legislative changes, DOJ enforcement actions, pending cases).

Present the gap analysis to the user with specific action items:

1. **Citations to pull** — formatted for Westlaw's Find feature. A free source such as CourtListener is fine for getting a sense of the law, but every case that will be cited in a filing needs its Westlaw copy in the case's legal research folder for cite-checking: list those cases in one semicolon-separated string for the user to pull
2. **Additional queries to run** — with explanations of what each targets
3. **Open questions** — factual or strategic questions that require the user's input

Repeat Steps 2-4 until you are confident the research is complete. You will know the research is complete when:

- The leading authorities on both sides are identified and summarized
- You can state the majority rule and any circuit splits
- Adverse authority is addressed with distinguishing arguments
- You have enough to write a confident analysis

## Step 5: Write the Research Memo

When the research is complete, draft a formal research memo. Save it in the case's `work-product/` folder using the naming convention `YYYY-MM-DD_[topic]-research-memo.md`.

### Memo Structure

```markdown
# Research Memo: [Topic]

**Date**: [date]
**Case**: [case name]
**Question Presented**: [the research question from Step 1]

## Short Answer

[2-3 sentences stating the conclusion. Be direct — state whether the law favors the client's position and why. Flag significant risks.]

## Analysis

### [Sub-question 1 heading]

[Thorough analysis of this sub-question. State the rule, cite the leading authorities, apply to our facts, address counterarguments. Every legal proposition must have a citation.]

### [Sub-question 2 heading]

[Same structure.]

### Adverse Authority

[Dedicated section addressing the strongest cases against the client's position. For each: state the holding, explain why it's distinguishable or why the weight of authority runs the other way.]

## Conclusion and Recommendations

[Practical recommendations for the litigation team. What does this research mean for case strategy? Are there factual investigations that would strengthen the position? Are there arguments to avoid?]

## Authorities Cited

[Table of all authorities cited in the memo, with full citations and one-line descriptions. Organized by category (Supreme Court, Circuit Courts, District Courts, etc.).]
```

### Writing Standards

Follow the voice, tone, and citation standards in `CLAUDE.md`. In particular:

- Support every legal proposition with a citation. Use `{cite}` or `{find authority}` placeholders only as a last resort — the whole point of this skill is to fill those gaps.
- Be direct about adverse authority. The memo's credibility depends on honest assessment.
- Distinguish clearly between holdings (what courts have decided) and analysis (your application to the client's facts). The reader should always know which is which.
- Avoid repeating the same authority in multiple sections. Cross-reference instead.

## Integration with Other Skills

- **opinion-summary**: Invoke this skill to produce structured summaries of individual cases. The legal-research skill orchestrates the overall research workflow; opinion-summary handles the per-case formatting.
- **process-inbox**: If the inbox contains a mix of case law and other documents (filings, correspondence), use process-inbox for the non-case-law documents. Legal-research handles the case law.
