---
name: proofread
description: Proofread a document for grammar, punctuation, defined terms, and style errors following Chicago Manual of Style conventions. Runs three parallel review agents (grammar/punctuation, defined terms/consistency, and style/structure), aggregates results, and iterates until clean. Delivers a comprehensive change report and offers to fix all errors in Markdown files. Use when a draft is ready for final polish before filing or distribution.
argument-hint: '<path to the document to proofread, or "inbox" to check the most recent document in _inbox>'
---

# Proofread Command

Proofread a document for grammar, punctuation, defined terms, and style errors.

The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

---

## Before You Begin

1. Locate the target document. If the user specified a path, use that. If the user said "inbox" or did not specify, look for the most recent document in `_inbox/`.
2. Read the full document into memory.
3. If the document is a PDF, extract the text first using `pdfplumber` or `pdftotext`. Note that you will not be able to directly fix errors in PDFs — you will deliver a report only.
4. If the document is a `.docx`, use `python-docx` or `mammoth` to extract the text content. Preserve paragraph breaks, heading structure, and footnotes as Markdown equivalents. Do not attempt to preserve complex formatting — the Markdown copy is a working document only and will never be delivered to the user.

---

## Working Documents

This command uses two working documents throughout the proofreading process. Create both in the same directory as the target document.

### 1. Markdown Working Copy (`[DocumentName]_working.md`)

A plain-text Markdown version of the document being proofread. This is the text that gets edited and re-read in each iteration. It exists so that each round of proofreading agents reads a clean, corrected version of the text — not the original with errors still in it.

Create the initial working copy by converting the source document's text into Markdown. Preserve paragraph breaks, heading levels, and any list structure. Footnotes and citations should be kept inline or as Markdown footnotes. Do not worry about reproducing visual formatting — bold, italic, tables, and page layout can be approximate. The goal is an accurate, readable plain-text version of the document's content.

### 2. Cumulative Change Log (`[DocumentName]_changes.md`)

A running record of every correction made across all iterations. Each entry includes the original text, the corrected text, the location in the document, the error type, and which iteration caught it. This is the final deliverable — the user will use it to enter corrections into the original Word document.

Initialize the change log with a header and empty body:

```markdown
# Proofread Change Log: [Document Name]

| # | Location | Error Type | Original | Corrected | Iteration |
|---|----------|-----------|----------|-----------|-----------|
```

---

## Style Rules

All review agents apply the following house rules, which generally follow the Chicago Manual of Style:

### 1. Oxford Comma
The last item in a series of three or more must be preceded by a comma.
- **Wrong:** "claims, defenses and counterclaims"
- **Right:** "claims, defenses, and counterclaims"

### 2. Run-On Sentences
Any clause containing both a subject and a verb that is joined to another independent clause must be connected by a comma and a coordinating conjunction (and, but, or, nor, for, so, yet) or separated by a semicolon. Two independent clauses joined only by a conjunction with no comma, or joined by only a comma with no conjunction, are errors.
- **Wrong:** "The court granted the motion but it denied the request for fees."
- **Right:** "The court granted the motion, but it denied the request for fees."
- **Wrong:** "The court granted the motion, it denied the request for fees."
- **Right:** "The court granted the motion; it denied the request for fees."

### 3. Em Dashes
Em dashes (—) set off modifying or parenthetical phrases. They do not introduce complete sentences (use a colon or period instead). Em dashes are never surrounded by spaces.
- **Wrong:** "The court — which had broad discretion — denied the motion."
- **Right:** "The court—which had broad discretion—denied the motion."
- **Wrong:** "The statute is clear — it prohibits all unauthorized disclosures."
- **Right:** "The statute is clear: it prohibits all unauthorized disclosures."

### 4. Defined Terms
A defined term is any term that is given a specific meaning in the document (usually introduced in parentheses after the full name, e.g., "Acme Health System/West ('Acme')"). Every defined term must be:
- Defined before its first use
- Capitalized consistently throughout the document (if the definition capitalizes it)
- Used consistently (no switching between the defined short form and the full name after the definition is established)

### 5. Matched Parentheses and Brackets
Every opening parenthesis must have a corresponding closing parenthesis. Every opening bracket must have a corresponding closing bracket. Flag any unmatched delimiters.

### 6. General Chicago Manual of Style
In addition to the above specific rules, flag:
- Comma splices
- Misplaced or dangling modifiers
- Subject-verb agreement errors
- Incorrect possessive forms
- Inconsistent number style (e.g., mixing "seven" and "8" in the same context)
- Double spaces (except after periods, if the document consistently uses that convention)

---

## Phase 1: Parallel Review

Launch three sub-agents in parallel using the Agent tool with `subagent_type: "general-purpose"`. Each agent reviews the **Markdown working copy** from a different angle. The agents receive only the text of the working copy — not the change log or any prior error lists. A sub-agent knows only what its prompt says. Give it everything the job requires: the text, the standard to apply, the full path of every file it must read, and the form of the answer.

### Agent 1: Grammar and Punctuation

> **Prompt:**
>
> You are a proofreading agent focused on grammar and punctuation. Review the document below and identify every error in the following categories:
>
> 1. **Oxford comma**: The last item in a series of three or more must be preceded by a comma.
> 2. **Run-on sentences**: Any clause containing both a subject and a verb joined to another independent clause must be connected by a comma + conjunction or separated by a semicolon. Flag independent clauses joined by only a conjunction (no comma) or only a comma (no conjunction).
> 3. **Em dashes**: Must not be surrounded by spaces. Must set off modifying/parenthetical phrases only—not introduce complete sentences (use colon or period for that). Hyphens or en dashes used where em dashes are needed are also errors.
> 4. **Matched delimiters**: Every opening parenthesis/bracket must have a closing match and vice versa.
> 5. **Comma splices**: Two independent clauses joined by only a comma.
> 6. **Subject-verb agreement** errors.
> 7. **Misplaced or dangling modifiers.**
> 8. **Incorrect possessive forms.**
>
> For each error found, report:
> - **Location**: The section heading and the sentence or phrase containing the error.
> - **Error type**: Which rule is violated.
> - **Original text**: The exact text as written.
> - **Suggested fix**: The corrected text.
>
> If no errors are found in a category, say so. Do not flag style preferences—only clear rule violations.
>
> **Document:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]

### Agent 2: Defined Terms and Consistency

> **Prompt:**
>
> You are a proofreading agent focused on defined terms and consistency. Review the document below and identify every error in the following categories:
>
> 1. **Undefined terms**: Identify any abbreviation or short-form term that is used without first being defined. Defined terms are typically introduced in parentheses after the full name, e.g., "Acme Health System/West ('Acme')." If a short-form term appears before its definition, flag it.
> 2. **Inconsistent capitalization**: If a term is defined with a capital letter, every subsequent use must also be capitalized. If the same term appears with inconsistent capitalization, flag each inconsistent instance.
> 3. **Inconsistent usage**: If a defined short form exists, the document should use it consistently. Flag instances where the full name reappears after the short form has been defined (unless the full name is being used in a heading or for emphasis).
> 4. **Duplicate definitions**: Flag any term that is defined more than once.
> 5. **Number style consistency**: Flag if the document mixes spelled-out numbers and numerals in the same context without an apparent rule (e.g., "seven plaintiffs" in one paragraph and "8 defendants" in the next).
>
> For each error found, report:
> - **Location**: The section heading and the sentence containing the error.
> - **Error type**: Which rule is violated.
> - **Original text**: The exact text as written.
> - **Suggested fix**: The corrected text.
>
> At the top of your report, include a **Defined Terms Table** listing every defined term found in the document, where it is defined, and whether it is used consistently.
>
> **Document:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]

### Agent 3: Style and Structure

> **Prompt:**
>
> You are a proofreading agent focused on legal writing style and sentence structure. Review the document below and identify every error in the following categories:
>
> 1. **Run-on sentences**: Sentences that are excessively long or contain multiple independent clauses that should be separated. In addition to the grammatical rule (comma + conjunction or semicolon between independent clauses), flag sentences over 50 words that could be broken up for clarity.
> 2. **Em dash misuse**: Em dashes used to introduce a complete sentence (should use a colon or period). Em dashes with spaces around them. Hyphens or en dashes used where em dashes belong.
> 3. **Double spaces**: Flag double spaces between words (unless the document consistently uses double spaces after periods, in which case note the convention but do not flag each instance).
> 4. **Inconsistent formatting**: Inconsistent heading levels, inconsistent list punctuation, inconsistent use of bold/italic for case names.
> 5. **Headings**: Chicago headline style for topic labels (prepositions of five or more letters capitalized); sentence case only for full-sentence headings.
> 6. **Awkward or unclear phrasing**: Sentences where the meaning is ambiguous due to structure, modifier placement, or pronoun reference.
>
> For each error found, report:
> - **Location**: The section heading and the sentence containing the error.
> - **Error type**: Which rule is violated.
> - **Original text**: The exact text as written.
> - **Suggested fix**: The corrected text.
>
> **Document:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]

---

## Phase 2: Aggregate and Verify

After all three agents return:

1. **Combine all reported errors** into a single list.
2. **Deduplicate**: If two or more agents flagged the same error, keep only one entry with the best-articulated fix.
3. **Organize by location**: Sort the combined errors by their position in the document (section/paragraph order), not by error type.

Then run a single verification agent to confirm each flagged error is genuine:

> **Prompt:**
>
> You are a senior proofreader reviewing a list of errors flagged by junior reviewers. For each flagged error below, determine whether it is:
>
> - **Confirmed**: A genuine error that should be corrected.
> - **False positive**: Not actually an error (explain why).
> - **Judgment call**: Technically correct but arguably an error; note both interpretations.
>
> Apply these specific rules:
> - Oxford comma is mandatory.
> - Em dashes must not have surrounding spaces and must not introduce complete sentences.
> - Two independent clauses need comma + conjunction or semicolon.
> - Defined terms must be defined before first use and capitalized consistently.
>
> For each confirmed error, keep the suggested fix. For false positives, mark for removal. For judgment calls, keep but flag as optional.
>
> **Error List:**
>
> [INSERT AGGREGATED ERROR LIST]

After verification:
- Remove false positives from the list.
- Mark judgment calls as "[optional]" in the report.

---

## Phase 3: Apply Fixes and Re-Read

This is where the iterative improvement happens. The goal is to mimic how a human proofreader works: enter corrections, then read the clean copy again with fresh eyes, repeating until the document is clean.

### Step 1: Apply confirmed fixes to the Markdown working copy

For each confirmed error from Phase 2 (or from a subsequent iteration), use the Edit tool to apply the correction to the Markdown working copy. Work through the list in document order.

After applying each fix, append a row to the change log:

```
| [#] | [Location] | [Error Type] | [Original text] | [Corrected text] | [Iteration #] |
```

### Step 2: Re-read the clean working copy

Launch a **fresh** proofreading agent that reads the updated Markdown working copy in its entirety. This agent has no knowledge of prior errors or the change log — it reads the document cold, as if seeing it for the first time.

> **Prompt:**
>
> You are a meticulous proofreader reading this document for the first time. Review the entire document and identify every error in the following categories:
>
> 1. **Oxford comma**: The last item in a series of three or more must be preceded by a comma.
> 2. **Run-on sentences**: Independent clauses joined by only a conjunction (no comma) or only a comma (no conjunction).
> 3. **Em dashes**: Spaces around em dashes; em dashes introducing complete sentences; hyphens or en dashes used where em dashes belong.
> 4. **Matched delimiters**: Unmatched parentheses or brackets.
> 5. **Comma splices.**
> 6. **Subject-verb agreement** errors.
> 7. **Misplaced or dangling modifiers.**
> 8. **Incorrect possessive forms.**
> 9. **Defined terms**: Terms used before being defined; inconsistent capitalization; inconsistent use of defined short forms vs. full names; duplicate definitions.
> 10. **Number style consistency.**
> 11. **Double spaces** (unless the document consistently uses them after periods).
> 12. **Awkward or unclear phrasing**: Ambiguous meaning due to structure, modifier placement, or pronoun reference.
>
> For each error found, report:
> - **Location**: The section heading and the sentence or phrase containing the error.
> - **Error type**: Which rule is violated.
> - **Original text**: The exact text as written.
> - **Suggested fix**: The corrected text.
>
> If no errors are found, say "No errors found." Do not flag style preferences — only clear rule violations.
>
> **Document:**
>
> [INSERT FULL TEXT OF UPDATED MARKDOWN WORKING COPY]

### Step 3: Verify new findings

If the re-read agent found errors, run them through the same verification process as Phase 2 — confirm each is genuine, remove false positives, mark judgment calls.

### Step 4: Iterate or stop

- **If new confirmed errors were found**: Go back to Step 1. Apply the new fixes to the working copy, log them in the change log, and re-read again.
- **If no confirmed errors were found**: The document is clean. Proceed to Phase 4.
- **Safety cap**: Stop after 5 iterations regardless. If errors persist after 5 rounds, note in the report that the document may benefit from additional review and list any remaining issues.

---

## Phase 4: Deliver Report

### Change Log Report

The cumulative change log is the final deliverable. After the iteration loop is complete, finalize the change log with summary statistics at the top:

```markdown
# Proofread Change Log: [Document Name]

**Total corrections:** [count confirmed] confirmed, [count optional] judgment calls
**Categories:** [count] grammar/punctuation, [count] defined terms, [count] style/structure
**Iterations required:** [number]

---

## How to use this report

Work through the table below in order. Each row identifies a specific passage in your Word document, shows the original text, and shows the corrected version. Find each passage in the original and make the correction. Judgment-call entries are marked "[optional]" — use your discretion on those.

---

| # | Location | Error Type | Original | Corrected | Iteration |
|---|----------|-----------|----------|-----------|-----------|
| 1 | [Section/Paragraph] | [type] | "[exact original text]" | "[corrected text]" | 1 |
| 2 | [Section/Paragraph] | [type] | "[exact original text]" | "[corrected text]" | 1 |
| 3 | [Section/Paragraph] | [type] [optional] | "[exact original text]" | "[corrected text]" | 2 |
...
```

### Defined Terms Table

Append the defined terms table from the initial review (Agent 2) at the end of the report.

### Save the report

Save the final change log as `[DocumentName]_Proofread_Report.md` in the same directory as the target document. Delete the Markdown working copy — it has served its purpose and should not be delivered to the user.
