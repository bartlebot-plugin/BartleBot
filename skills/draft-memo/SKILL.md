---
name: draft-memo
description: Draft an internal firm memorandum using the firm's Memorandum.dotx template and style conventions. MANDATORY TRIGGERS — draft memo, draft a memo, internal memo, research memo, case evaluation memo, write a memo, memo to partners, fee split memo, work comparison memo. Use when packaging legal research findings, case evaluation analysis, or other firm-internal analysis into a polished memo. Integrates with bartlebot:legal-research and bartlebot:case-evaluation, which produce the substantive content this skill formats and styles.
---

# Draft Internal Memo

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`.

This skill produces firm-standard internal memoranda. Most memos fall into one of two categories — **legal research memos** or **case evaluation memos** — and this skill is designed to integrate with the existing skills that produce that substance. Work-attribution and other one-off memo types are also supported as secondary patterns.

## Workflow

### Step 1 — Identify memo type and audience

Use AskUserQuestion if not already clear:

- **Type:**
  - Legal research memo (most common)
  - Case evaluation memo (most common)
  - Work-attribution / fee-split memo
  - Other internal memo
- **Audience:** partners; co-counsel; file
- **What the audience has already read:** the pleadings, the opinions, a co-counsel's memo, or none of them. Ask if it is not clear. The answer sets how much background the memo gives.
- **Copies:** who gets a copy (the cc: line). If no one does, the memo carries no cc: line.
- **Output format:** Markdown only; Markdown + Word

### Step 2 — Gather data sources

The data sources depend on the memo type.

**Legal research memo** — invoke or reference bartlebot:legal-research:

- Research memo draft from `[case]/legal-research/[topic]/research-memo.md`
- Case summaries in `[case]/legal-research/[topic]/case-summaries/`
- Westlaw query log and downloaded opinions
- Any prior research notes in the case file

**Case evaluation memo** — invoke or reference bartlebot:case-evaluation:

- Evaluation framework outputs (threshold barriers, liability and defenses, venue, damages or exposure, collectibility and insurance, client evaluation, expert costs, evidence gaps, related litigation; for class matters, class certification, class-representative adequacy, and competing class litigation)
- Pre-filing investigation notes
- Intake materials from `[case]/correspondence/`
- Any case summaries of supporting/adverse authority produced via bartlebot:opinion-summary

**Work-attribution / fee-split memo:**

- Time entries CSV (if available)
- Docket sheet
- The user's calendar, the Deadlines calendar, and the firm calendar (`calendars:` in `_system/firm-settings.md`) (search for case-name entries)
- Case folder: master summary, procedural history, depositions, work-product
- Direct knowledge from the user — signature-block order is NOT reliable evidence of drafting attribution because lead counsel customarily appears first regardless of who drafted

**Other internal memos:**

- Ask the user what data sources are relevant
- Check `[case]/` first for anything responsive

### Step 3 — Confirm scoping questions

Memo-type-specific:

- **Research memo:** Question presented? Jurisdiction? Audience's familiarity with the area?
- **Case evaluation:** Plaintiff or defense side? Class matter? Threshold barriers known? Are there expert costs to factor in? Is this a go/no-go decision or a fuller analysis?
- **Work-attribution:** Who is being compared? Are co-counsel's records available? Time period?

### Step 4 — Draft section by section in Markdown

Save to `[case]/work-product/[memo-name].md` (or `legal-research/[topic]/` for research memos that fit the standard research workflow).

#### Standard structure for legal research memos

- Question Presented
- Short Answer
- Background / Facts
- Analysis (organized by issue or sub-question)
- Conclusion

#### Standard structure for case evaluation memos

- Summary and Recommendation (lead with go/no-go, or for a defendant the exposure and strategy)
- Threshold Issues (contractual barriers, SOL; defense: service, response deadline, insurance tender)
- Liability — Factual
- Liability — Legal Standard and Defenses
- Class Certification (class matters only)
- Client Evaluation (and class-representative adequacy in class matters)
- Venue
- Damages or Exposure
- Collectibility and Insurance
- Expert Costs and Evidence Gaps
- Related Litigation (competing class actions in class matters)
- Recommendation (detailed)

#### Standard structure for work-attribution / fee-split memos

- Purpose and Scope
- Summary
- Firm Work Performed (concise narrative)
- Motion Briefing (table)
- Hearings (table)
- Depositions (table)
- Written Discovery (table)
- Third-Party Subpoenas (narrative or table)
- Meet and Confer (representative bullet list, not exhaustive)
- Mediation and Settlement (if applicable)
- Conclusion

### Step 5 — Iterate with the user

Pause for review after the first draft. Apply corrections without re-revising other sections unless asked. Don't edit a file the user is still editing — wait for an explicit signal that it's safe to resume edits.

### Step 6 — Convert to Word

Use bartlebot:convert-to-word with `Memorandum.dotx`: the firm's own copy in `_system/templates/` when one exists (it may use the firm's licensed fonts), otherwise the plugin's `references/templates/Memorandum.dotx` (Times New Roman and Arial). The template is a frame: the Memorandum banner, the TO / FROM / DATE / RE block, the initials line, and the cc: line are kept and the markdown body replaces `{BODY}` after the RE: line — so the markdown holds the memo body only (headings such as Question Presented, Short Answer, Facts, Analysis, Conclusion come from the markdown, not the template). Fill the header from the command line; the continuation header repeats the recipient and date from the same keys:

```bash
python <this skill's base directory>/../convert-to-word/scripts/md2docx.py memo.md memo.docx \
    --reference "<BartleBot folder>/_system/templates/Memorandum.dotx" \
    --fill "{Recipient}=Jane Q. Roe; John Smith" --fill "{Author}=Robert Smith" \
    --fill "{Date}=September 8, 2026" --fill "{Subject}=Venue transfer exposure in Smith" \
    --fill "{Initials}=A.E.T." --fill "{cc}=John Smith"
```

Fill `{cc}` with the names of those who get a copy. When no one does, pass `--fill "{cc}="`, and the script removes the cc: line (conventions §44).

The script strips NULL bytes, converts tables (grid borders, shaded bold header row, header-row repeat), rewrites the `.dotx` content type, smart-quotes the text, and lists any placeholder still open — resolve every one before delivering. Memo fonts come from the template and the converter does not sweep memos (10/23/2026). The plugin's Memorandum.dotx uses Times New Roman text and Arial headings (11/4/2026), which every computer has. If the firm keeps its own memo template in `_system/templates/` with licensed faces, use that template and embed the fonts in Word (File → Options → Save → Embed fonts in the file; uncheck "Embed only the characters used"; check "Do not embed common system fonts") so they travel with the file.

## Firm style conventions for memos

- **Concise.** Shorter is better in legal writing. Cut anything not load-bearing.
- **No bolding or emphatic language** in body text. The memo header is fine.
- **No heading numerals** (I., II., A.) — Word styles supply numbering, and hard-coded markers cause duplication.
- **Tight em dashes** (no surrounding spaces) — Chicago/Bluebook.
- **Dates in MM/DD/YYYY** for memos shared outside the firm; ISO YYYY-MM-DD acceptable for internal-only drafts.
- **Tables for structured comparisons.** Bullet lists for representative subsets only — never exhaustive.
- **Cite-check rigor** for research memos: every quote and citation verified against the primary source.

## Pitfalls to avoid

### Research memos

- Don't fill citation gaps with invented authority. Flag with `{verify}` if uncertain.
- Don't paraphrase a holding without checking the actual language.
- Don't cite a case for a proposition the case does not support.

### Case evaluation memos

- Don't overstate the strength of liability theories. Most class actions fail on certification or named-plaintiff adequacy — give those sections the weight they deserve.
- Don't bury the recommendation. Lead with it.
- Don't ignore competing litigation or pending settlements — they materially affect viability.

### Work-attribution memos

These are uncommon, but when they come up:

- **Signature-block order is NOT evidence of drafting.** Lead counsel customarily appears first regardless of who drafted. Work attribution must come from direct user knowledge, deposition appearance pages, time entries, or work-product folder records — never signature math.
- **Don't share internal practices with co-counsel.** Examples: partners entering review correspondence at 0.0 hours, internal client-credit splits, unbilled time. These belong in a partner-only version, not a co-counsel-facing version.
- **Don't quantify what you can't quantify.** Time-entry apportionment is approximate; most entries are mixed-activity. State the methodology and present a defensible range, not a false precision.

## Quality checks before finalizing

- Dates: MM/DD/YYYY (or ISO if internal-only)
- Em dashes: no surrounding spaces
- Headings: no hard-coded outline numbers
- Bolding: only in the memo header (not body text)
- Citations (research memos): every cite checked against primary source
- Recommendations (evaluation memos): clearly stated and supported
- Tables: structured comparisons, not lists masquerading as tables
- For work-attribution memos: no claims about co-counsel work that we can't substantiate

## Output

- Markdown draft saved to `[case]/work-product/[memo-name].md` (or `legal-research/[topic]/` for research memos)
- Word version (if requested) saved alongside as `[memo-name].docx`
