---
name: cite-check
description: Verify every citation in a legal brief for correct form, accurate quotation, proper support, and correct citation order. Inventories all cited authorities and record documents, requests copies of any missing sources, checks every quote against the primary source, confirms that cited pages support the propositions asserted, and flags anything that could be attacked as incorrect or misleading. Iterates until no errors remain. Use after drafting a brief and before filing.
argument-hint: '<path to the brief to cite-check, or "inbox" to check the most recent document in _inbox>'
---

# Cite Check Command

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`.

Verify every citation in a legal brief for correct form, accurate quotation, proper support, and correct ordering.

The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

---

## Before You Begin

1. Locate the target brief. If the user specified a path, use that. If the user said "inbox" or did not specify, look for the most recent brief in `_inbox/`.
2. Read the full brief into memory.
3. Read the citation format reference, `../../references/brief-writing/basic_citation_formats.pdf` (paths here start from this skill's base directory; the plugin root is two levels up), and the Citations and Using Authorities sections of `../../references/brief-writing/brief-writing-conventions.md`, to refresh citation form rules.
4. Determine the citation format in use — the manual the court requires (check the court's rules, the case's `court-procedures/` folder, and `practice.citation_manual` in `_system/firm-settings.md`; a court's own rule governs):
   - **Bluebook** — the default: federal courts and state courts that do not require their own manual
   - **California Style Manual** — if the brief is filed in a California state court (Superior Court, Court of Appeal, Supreme Court)
   - **Another state's manual** — where that state's courts require one (e.g., the Texas Rules of Form for Texas state courts, where the court follows it). Apply that manual's rules; the house rules and examples below are written for Bluebook and California Style Manual form, so check each against the governing manual and flag differences.
5. Read the case's `00-master-summary.md` to understand the procedural posture and claims at issue.

---

## Working Documents

This command uses two working documents throughout the cite-check process. Create both in the same directory as the target brief.

### 1. Markdown Working Copy (`[BriefName]_working.md`)

A plain-text Markdown version of the brief being checked. This is the text that gets edited and re-read in each iteration. It exists so that each round of review agents reads a clean, corrected version — not the original with errors still in it.

Create the initial working copy by converting the brief's text into Markdown. Preserve paragraph structure, heading levels, footnotes, and — critically — all citations exactly as they appear. Citation formatting (italics, punctuation, parentheticals) must be accurately represented. Use Markdown italics for case names and signals. Do not worry about reproducing page layout or visual formatting beyond what is needed to preserve citation context.

### 2. Cumulative Change Log (`[BriefName]_cite_changes.md`)

A running record of every correction made across all iterations. Each entry includes the original text, the corrected text, the location in the brief, the error type, the severity, and which iteration caught it. This is the final deliverable — the user will use it to enter corrections into the original document.

Initialize the change log with a header and empty body:

```markdown
# Cite Check Change Log: [Brief Title]

| # | Location | Severity | Error Type | Original | Corrected | Iteration |
|---|----------|----------|-----------|----------|-----------|-----------|
```

---

## House Citation Rules

These rules supplement the governing citation manual (examples below are in Bluebook and California Style Manual form) and take precedence where they differ:

### 1. Page Numbers
Page numbers are preceded by "at" — never by "p." in Bluebook format.
- **Correct (Bluebook):** *Smith v. Jones*, 758 F.3d 30, 34 (9th Cir. 2014). Pinpoint: 758 F.3d at 34.
- **Wrong:** 758 F.3d at p. 34.
- **California exception:** California Style Manual uses "at p." — e.g., (*Smith v. Jones*, *supra*, 45 Cal.App.4th at p. 562.)

### 2. Page Ranges
Page ranges use en dashes (–), not hyphens (-).
- **Correct:** 758 F.3d at 34–37.
- **Wrong:** 758 F.3d at 34-37.

Page ranges follow the firm convention in `references/brief-writing/brief-writing-conventions.md`: collapse repeated hundreds digits ("1273–74," "987–88," "575–76"). Do not convert to all-digit ranges on the strength of the California Style Manual or Bluebook. If a brief already uses one form throughout, do not change it; flag the inconsistency only where the brief mixes forms.

### 3. Citation Order
Authorities must be cited in this order within each citation string:
1. **Controlling authorities** or authorities from the same jurisdiction — in reverse chronological order (most recent first)
2. **Persuasive authorities** or authorities from other jurisdictions — in reverse chronological order (most recent first)

Within each group, higher courts precede lower courts at the same date.

### 4. Signal Usage
- **No signal** — the cited authority directly states or supports the proposition. The reader can find the proposition on the cited page without drawing inferences.
- **"See"** — the cited authority supports the proposition, but the support requires an inference or the authority does not state the proposition directly. If a reader would need to reason from the cited language to reach the stated proposition, use "See."
- Do not use "See" for authorities that directly support the proposition.
- Do not omit "See" for authorities that require an inference.

### 5. Italicization
- Case names are italicized: *Smith v. Jones*
- Signals are italicized (Bluebook): *See*; *But see*; *Cf.*
- Signals are not italicized (California Style Manual)
- *Id.*, *supra*, and *ibid.* are italicized in both formats

### 6. Quotation Marks
Quotation marks are used only for language that appears verbatim in the primary source cited. Paraphrases and summaries must never be placed in quotation marks, even if they closely track the original language.

### 7. Full Citation vs. Short Form
The **first time** a case is cited anywhere in the brief, it must appear in **full citation form** including:
- Both party names (e.g., *Smith v. Jones* — not just *Smith*)
- The full reporter citation with volume number, reporter abbreviation, and first page of the case (e.g., 758 F.3d 30)
- A pinpoint page number if citing a specific page (e.g., 758 F.3d 30, 34)
- The court parenthetical (e.g., 9th Cir.)
- The year of decision (e.g., 2014)
- **Full form example (Bluebook):** *Smith v. Jones*, 758 F.3d 30, 34 (9th Cir. 2014).
- **Full form example (California):** *Smith v. Jones* (2014) 45 Cal.App.4th 554, 562.

**All subsequent citations** of the same case must use **short form**:
- A single party name (e.g., *Smith*)
- The volume number and reporter abbreviation
- A pinpoint page number preceded by "at" (Bluebook) or "at p." (California)
- **Short form example (Bluebook):** *Smith*, 758 F.3d at 36.
- **Short form example (California):** *Smith*, *supra*, 45 Cal.App.4th at p. 565.

Common errors to catch:
- First citation uses only one party name (short form) instead of both
- First citation omits the court or year parenthetical
- First citation omits the first page of the case (gives only the pinpoint page)
- Subsequent citation uses full form when short form is appropriate (flag as advisory)
- Short form citation appears before any full citation of that case in the brief

---

## Phase 1: Build the Citation Inventory

### Step 1: Extract All Citations

Read the brief and compile a complete inventory of every authority and record document cited. Organize into two lists:

**A. Case and Authority Citations:**

| # | Authority | Full Citation | Type | Pages Where Cited in Brief |
|---|-----------|--------------|------|---------------------------|
| 1 | *Smith v. Jones* | 758 F.3d 30 (9th Cir. 2014) | Federal appellate | pp. 5, 12, 18 |
| 2 | Cal. Civ. Code § 56.05 | Cal. Civ. Code § 56.05 | Statute | pp. 8, 14 |

Include every case, statute, regulation, rule, treatise, and secondary source cited in the brief.

**B. Record Document Citations:**

| # | Document | Citation in Brief | Pages Where Cited |
|---|----------|------------------|-------------------|
| 1 | Complaint | Compl. ¶¶ 15–22 | pp. 3, 7 |
| 2 | Declaration of Smith | Smith Decl. ¶ 5 | p. 11 |

Include every docket entry, declaration, exhibit, deposition transcript, and discovery document cited.

### Step 2: Confirm Source Availability (MANDATORY STOP)

Search the case files for copies of every cited authority and record document.

**For cases:** Search `legal-research/` subfolders, `legal-research/case-summaries/`, and any other locations where case PDFs are stored.

**For record documents:** Search `docket/`, `discovery/`, `depositions/`, `key-documents/`, `drafts/`, and any other case subfolders.

**Check record citations against the record document itself.** Verify every record citation against the cited exhibit, declaration, transcript, discovery response, or docket entry. Never verify a record citation against a brief that quotes or describes the document. If the document is not in the case files, list it as missing and report the citation as not verified.

**For statutes and regulations:** These can generally be verified from the text without a separate PDF, but note if any cited version is historical (a specific effective date) and may need confirmation.

**If ANY case authorities are missing, you MUST stop here and ask the user to retrieve them before proceeding.** Do not skip ahead. Do not proceed to Phase 2 without all sources in hand.

Present the missing authorities in this format:

1. **Westlaw search string** — a single semicolon-delimited string of all missing citations, formatted for cutting and pasting directly into the Westlaw search bar. Use the official reporter citation for each case. Example:

   ```
   758 F.3d 30; 45 Cal.App.4th 554; 53 Cal.4th 1004
   ```

   If a case has only a Westlaw citation number (no official reporter), use the WL number. Validate that any `[year] WL [number]` citation falls within a plausible range for that year (e.g., 2024 WL numbers are typically between 1,000,000 and 6,000,000). Flag any suspect citation numbers.

2. **Authority list** — below the search string, list each missing authority with a brief note explaining why it is needed (i.e., what proposition it supports in the brief):

   | # | Authority | Citation | Needed For |
   |---|-----------|----------|------------|
   | 1 | *Smith v. Jones* | 758 F.3d 30 | Standing analysis, p. 12 |
   | 2 | *Doe v. Roe* | 45 Cal.App.4th 554 | Privacy claim elements, pp. 8, 14 |

3. **Missing record documents** — list any missing record documents separately by title and ask the user to provide copies.

**Ask the user to download the cases from Westlaw and place them in the case's `_inbox` folder (or wherever they prefer).**

**When the downloaded cases arrive, header-check every opinion before relying on it.** Reporter-page collisions produce false matches — a memorandum decision can share a volume and starting page with the target case. Confirm the caption of each downloaded opinion against the intended case name and citation. Unreported decisions (WL-only cites) must be pulled by Westlaw database ID, not by reporter citation.

**HARD STOP.** Do not proceed to Phase 2 until the user confirms the missing sources are available. Do not check citations against sources you do not have — the entire value of this cite check depends on verifying against primary sources.

---

## Phase 2: Parallel Citation Review

After all sources are available, launch four sub-agents in parallel using the Agent tool with `subagent_type: "general-purpose"`. Each agent reviews the **Markdown working copy**.

**Briefing a sub-agent.** A sub-agent knows only what its prompt says. Give it everything the job requires: the text, the standard to apply, the full path of every file it must read, and the form of the answer. Give it nothing that would steer its judgment: not the drafter's own view of the text, not what earlier rounds found, not what the attorney hopes to hear.

### Agent 1: Citation Form

> **Prompt:**
>
> You are a legal citation checking agent. Review the brief below and verify that every citation conforms to the applicable citation format rules.
>
> **Citation format:** [Bluebook / California Style Manual / other governing manual]
>
> **House rules (these override the style manual where they conflict):**
>
> 1. **Page numbers** — preceded by "at" (Bluebook) or "at p." (California). Never "p." alone in Bluebook format.
> 2. **Page ranges** — use en dashes (–), not hyphens (-). Page ranges follow the firm convention in `references/brief-writing/brief-writing-conventions.md`: collapse repeated hundreds digits ("1273–74," "987–88," "575–76"). Do not convert to all-digit ranges on the strength of the California Style Manual or Bluebook. If a brief already uses one form throughout, do not change it; flag the inconsistency only where the brief mixes forms.
> 3. **Citation order** — within each citation string: (1) controlling/same-jurisdiction authorities in reverse chronological order, then (2) persuasive/other-jurisdiction authorities in reverse chronological order.
> 4. **Case names** — italicized.
> 5. **Signals** — italicized in Bluebook, not italicized in California. "See" used only when support requires an inference.
> 6. **Id./supra/ibid.** — italicized in both formats. *Id.* refers only to the immediately preceding citation. *Supra* used for non-case authorities (Bluebook) or for case citations in a different paragraph (California).
> 7. **Short forms** — must be unambiguous and traceable to the full citation.
>
> For each citation in the brief, check:
> - Correct reporter abbreviation and spacing
> - Correct court and year parenthetical
> - Correct pinpoint format ("at [page]" for Bluebook, "at p. [page]" for California)
> - En dashes for page ranges; collapsed form ("1273–74") per the firm convention — never converted to all-digit ranges, and never changed where the brief is already consistent
> - Proper use of *Id.*, *supra*, short forms
> - Correct citation order within citation strings
> - Italicization of case names and signals
> - Proper parallel citations where required
> - Correct statute, regulation, and rule citation format
>
> For each error, report:
> - **Location**: Page and paragraph in the brief
> - **Original**: The citation as written
> - **Error**: What rule is violated
> - **Suggested fix**: The corrected citation
>
> **Brief:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]

### Agent 2: Quotation Accuracy and Source Verification

> **Prompt:**
>
> You are a legal citation checking agent focused on quotation accuracy and source verification. You have access to the case files and must verify every quotation and cited proposition against the primary source.
>
> For every passage in the brief that appears in quotation marks:
> 1. Identify the cited source.
> 2. Locate the cited source in the case files. Read the relevant pages.
> 3. Compare the quoted language character-by-character against the primary source.
> 4. If the quote is not verbatim, flag it. Note the exact differences.
> 5. If brackets or ellipses are used, verify that the alterations are accurate and do not change meaning.
>
> For every citation (whether or not it includes a quote):
> 1. Read the cited page(s) in the primary source.
> 2. Determine whether the cited page actually supports the proposition for which it is cited.
> 3. If the source **directly** states or supports the proposition, no signal is needed.
> 4. If the source supports the proposition only through **inference**, a "See" signal is required. Flag if "See" is missing.
> 5. If the source does **not** support the proposition, flag it as unsupported.
> 6. If the cited page does not contain the relevant language (wrong page number), flag it.
>
> Also flag:
> - Paraphrases in quotation marks (quotation marks used for non-verbatim language)
> - Misleading characterizations of a source's holding or reasoning
> - Citations where the authority is distinguishable on facts not acknowledged by the brief
> - Any citation that an opposing counsel could credibly attack as inaccurate or misleading
> - **Statutes quoted in court orders**: when the brief quotes a statute as quoted in a court order, verify the quotation and the section number against the statute itself, not just the order. Orders can miscite (e.g., citing a definition to the wrong section). The brief must cite the correct provision; if the order's citation is wrong, flag it for a deliberate decision with counsel whether to note the miscite in a footnote or paraphrase around it.
> - **Publication status**: for any opinion not yet released for publication (recent WL-only cites), note the status in the report, include any required "not yet released for publication" caveat, and recommend re-checking status immediately before filing.
>
> For each error, report:
> - **Location**: Page and paragraph in the brief
> - **Type**: Misquote / wrong page / unsupported / missing signal / misleading
> - **Brief says**: What the brief states
> - **Source says**: What the primary source actually says (quote the relevant language)
> - **Assessment**: How serious the error is and whether opposing counsel could exploit it
> - **Suggested fix**: How to correct the error
>
> **Brief:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]
>
> **Available source files:**
>
> [INSERT LIST OF SOURCE FILE PATHS]

### Agent 3: Citation Completeness and Ordering

> **Prompt:**
>
> You are a legal citation checking agent focused on citation completeness and proper ordering. Review the brief below and check:
>
> **Completeness:**
> 1. Every statement of a legal rule or standard must be supported by a citation. Flag any unsupported legal propositions.
> 2. Every factual assertion drawn from the record must cite the specific record document and location. Flag any unsupported factual assertions.
> 3. Every reference to what the opposing party argued must cite the opposing brief and page. Flag any unattributed characterizations of opponent's arguments.
>
> **Citation order (within each citation string containing multiple authorities):**
> 1. Controlling authorities or authorities from the same jurisdiction come first, in reverse chronological order (most recent first).
> 2. Persuasive authorities or authorities from other jurisdictions come second, in reverse chronological order.
> 3. Within each group, higher courts precede lower courts at the same date.
> 4. Flag any citation string that does not follow this order.
>
> **Signal correctness:**
> 1. No signal: authority directly supports the proposition on the cited page.
> 2. *See*: authority supports through inference.
> 3. *See, e.g.,*: authority is one of several that support the point.
> 4. *Cf.*: authority supports by analogy.
> 5. *But see*: authority contradicts.
> 6. Flag any signal that appears incorrect for the relationship between the proposition and the source.
>
> **Defined terms in citations:**
> 1. If the brief defines a short form for a party name or document (e.g., "the Complaint" or "the TAC"), verify that the short form is used consistently in citations.
>
> For each error, report:
> - **Location**: Page and paragraph in the brief
> - **Type**: Unsupported proposition / wrong order / wrong signal / inconsistent short form
> - **Original**: The text as written
> - **Suggested fix**: The corrected text
>
> **Brief:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]

### Agent 4: Full Citation / Short Form Consistency

> **Prompt:**
>
> You are a legal citation checking agent with a single, focused mission: verify that every case cited in the brief uses correct **full citation form** on first reference and correct **short form** on all subsequent references. This is the only thing you check — do it exhaustively.
>
> **Citation format:** [Bluebook / California Style Manual / other governing manual]
>
> **Step 1 — Build a case-by-case index.**
> Read the entire brief from beginning to end. For every case citation you encounter, record:
> - The case name as written
> - The citation form used (full or short)
> - The location in the brief (page and paragraph)
> - Whether this is the first, second, third, etc. appearance of this case
>
> Organize this into a table with one row per citation occurrence, sorted by order of appearance in the brief.
>
> **Step 2 — Check first citations.**
> For each unique case, examine the **first** citation in the brief. A correct full citation must include ALL of the following:
>
> *Bluebook:*
> - Both party names: *Smith v. Jones* (not just *Smith*)
> - Volume number, reporter abbreviation, and **first page** of the case: e.g., 758 F.3d 30
> - Pinpoint page if citing a specific page: e.g., 758 F.3d 30, 34
> - Court parenthetical: e.g., (9th Cir. 2014)
> - Year of decision inside the court parenthetical
> - Complete example: *Smith v. Jones*, 758 F.3d 30, 34 (9th Cir. 2014).
>
> *California Style Manual:*
> - Both party names: *Smith v. Jones*
> - Year parenthetical immediately after case name: (2014)
> - Volume number, reporter abbreviation, and **first page**: e.g., 45 Cal.App.4th 554
> - Pinpoint page if citing a specific page: e.g., 45 Cal.App.4th 554, 562
> - Complete example: *Smith v. Jones* (2014) 45 Cal.App.4th 554, 562.
>
> Flag as an error if the first citation of any case:
> - Uses only one party name instead of both (e.g., *Smith* instead of *Smith v. Jones*)
> - Omits the first page of the case (e.g., cites only 758 F.3d at 34 without ever giving 758 F.3d 30)
> - Omits the court parenthetical
> - Omits the year of decision
> - Is missing any other required element of a full citation
>
> **Step 3 — Check subsequent citations.**
> For each case, examine every citation after the first. These should use short form:
>
> *Bluebook short form:* *Smith*, 758 F.3d at 36.
> *California short form:* *Smith*, *supra*, 45 Cal.App.4th at p. 565.
>
> A subsequent citation using full form (both party names, court, year) is not wrong, but flag it as **advisory** — it is unnecessarily verbose.
>
> **Step 4 — Check for orphan short forms.**
> Verify that no short-form citation appears in the brief before its corresponding full citation. If a case first appears in short form (single party name, no court/year), that is an error — the reader will not know what case is being cited.
>
> For each error, report:
> - **Location**: Page and paragraph in the brief
> - **Case**: The case being cited
> - **Type**: Missing full cite on first reference / incomplete full cite (specify what is missing) / orphan short form / unnecessary full cite (advisory)
> - **Original**: The citation as written
> - **Suggested fix**: The corrected citation (construct the full citation from the citation inventory if available; if you cannot determine the correct full citation, note what information is needed)
>
> **Brief:**
>
> [INSERT FULL TEXT OF MARKDOWN WORKING COPY]

---

## Phase 3: Aggregate and Verify

After all four agents return:

1. **Combine all reported errors** into a single master list.
2. **Deduplicate**: If multiple agents flagged the same citation, keep the most detailed report.
3. **Sort by location** in the brief (page and paragraph order).

Run a verification agent to eliminate false positives:

> **Prompt:**
>
> You are a senior attorney reviewing a cite-check report. For each flagged error, determine:
> - **Confirmed**: A genuine error that must be corrected before filing.
> - **False positive**: Not actually an error. Explain why.
> - **Advisory**: Not technically wrong, but could be improved or could invite attack. Mark as optional.
>
> Apply these specific house rules:
> - Page numbers use "at" (Bluebook) or "at p." (California). Never "p." alone in Bluebook.
> - Page ranges use en dashes, not hyphens. Page ranges follow the firm convention in `references/brief-writing/brief-writing-conventions.md`: collapse repeated hundreds digits ("1273–74," "987–88," "575–76"). Do not convert to all-digit ranges on the strength of the California Style Manual or Bluebook. If a brief already uses one form throughout, do not change it; flag the inconsistency only where the brief mixes forms.
> - Citation order: same-jurisdiction reverse-chronological first, then persuasive reverse-chronological.
> - "See" required when support depends on inference. No "See" when authority directly supports.
> - Quotation marks only for verbatim language from the cited source.
> - First citation of each case must be full form (both party names, full reporter cite with first page, court, year). Subsequent citations use short form (single party name, volume, reporter, pinpoint page).
>
> For confirmed errors involving source verification (misquotes, unsupported propositions, wrong pages), assess the severity:
> - **Critical**: Opposing counsel could file a motion or raise the error at oral argument. Must fix.
> - **Significant**: The error is substantive but unlikely to be caught. Should fix.
> - **Minor**: A technicality that does not affect the brief's credibility. Fix if convenient.
>
> **Error List:**
>
> [INSERT AGGREGATED ERROR LIST]

After verification, remove false positives and tag each remaining error with its severity.

---

## Phase 4: Apply Fixes and Re-Read

This is where the iterative improvement happens. The goal is to mimic how a human cite-checker works: enter corrections, then re-read the clean copy with fresh eyes, repeating until no errors remain.

### Step 1: Apply confirmed fixes to the Markdown working copy

For each confirmed error from Phase 3 (or from a subsequent iteration), use the Edit tool to apply the correction to the Markdown working copy. Work through the list in document order.

After applying each fix, append a row to the change log:

```
| [#] | [Location] | [Severity] | [Error Type] | [Original text] | [Corrected text] | [Iteration #] |
```

### Step 2: Re-read the clean working copy

Launch a **fresh** cite-check agent that reads the updated Markdown working copy in its entirety. This agent has no knowledge of prior errors or the change log — it reads the brief cold, as if seeing it for the first time. It also has access to the source files for verification.

> **Prompt:**
>
> You are a meticulous legal citation checker reading this brief for the first time. Review the entire brief and identify every citation error in the following categories:
>
> **Citation format:** [Bluebook / California Style Manual / other governing manual]
>
> 1. **Citation form**: Correct reporter abbreviation and spacing; correct court and year parenthetical; correct pinpoint format ("at [page]" for Bluebook, "at p. [page]" for California); en dashes for page ranges; proper use of *Id.*, *supra*, short forms; italicization of case names and signals.
> 2. **Quotation accuracy**: Every quoted passage must be verbatim from the cited source. Compare against the source files provided. Flag any discrepancy, however minor.
> 3. **Source support**: Read the cited page(s) in the source. Confirm the source supports the proposition. Flag unsupported citations, wrong page numbers, and missing "See" signals.
> 4. **Completeness**: Every legal proposition needs a citation. Every factual assertion from the record needs a record cite. Every characterization of opponent's argument needs a cite to the opposing brief.
> 5. **Citation order**: Within each citation string, controlling/same-jurisdiction authorities first (reverse chronological), then persuasive (reverse chronological).
> 6. **Full cite / short form**: First citation of each case must be full form. Subsequent citations must use short form. No orphan short forms.
>
> For each error found, report:
> - **Location**: Page and paragraph in the brief
> - **Type**: Which rule is violated
> - **Severity**: Critical / Significant / Minor
> - **Original**: The text as written
> - **Suggested fix**: The corrected text
>
> If no errors are found, say "No errors found."
>
> **Brief:**
>
> [INSERT FULL TEXT OF UPDATED MARKDOWN WORKING COPY]
>
> **Available source files:**
>
> [INSERT LIST OF SOURCE FILE PATHS]

### Step 3: Verify new findings

If the re-read agent found errors, run them through the same verification process as Phase 3 — confirm each is genuine, remove false positives, assess severity.

### Step 4: Iterate or stop

- **If new confirmed errors were found**: Go back to Step 1. Apply the new fixes to the working copy, log them in the change log, and re-read again.
- **If no confirmed errors were found**: The brief is clean. Proceed to Phase 5.
- **Safety cap**: Stop after 5 iterations regardless. If errors persist after 5 rounds, note in the report that the brief may benefit from additional review and list any remaining issues.

---

## Phase 5: Deliver Report

### Change Log Report

The cumulative change log is the final deliverable. After the iteration loop is complete, finalize the change log with summary statistics and the citation inventory at the top:

```markdown
# Cite Check Report: [Brief Title]

**Date:** [date]
**Citation format:** [Bluebook / California Style Manual / other governing manual]
**Total citations checked:** [count]
**Errors found:** [count critical], [count significant], [count minor], [count advisory]
**Iterations required:** [number]

---

## Citation Inventory

### Case and Authority Citations

[Include the full case/authority table from Phase 1]

### Record Document Citations

[Include the full record document table from Phase 1]

---

## How to use this report

Work through the table below in order. Each row identifies a specific passage in your document, shows the original text, and shows the corrected version. Find each passage in the original and make the correction. Advisory entries are marked "[advisory]" — use your discretion on those.

---

## Change Log

| # | Location | Severity | Error Type | Original | Corrected | Iteration |
|---|----------|----------|-----------|----------|-----------|-----------|
| 1 | [Page/Paragraph] | Critical | [type] | "[original]" | "[corrected]" | 1 |
| 2 | [Page/Paragraph] | Significant | [type] | "[original]" | "[corrected]" | 1 |
| 3 | [Page/Paragraph] | Minor | [type] | "[original]" | "[corrected]" | 2 |
...
```

### Missing Sources

If any cited authorities or record documents were never provided despite being requested, list them at the end of the report with a note that those citations could not be verified.

### Save and Clean Up

Save the final report as `[BriefName]_Cite_Check_Report.md` in the same directory as the target brief. Delete the Markdown working copy — it has served its purpose and should not be delivered to the user.
