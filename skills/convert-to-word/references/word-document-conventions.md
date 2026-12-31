# Word Document Conventions (house style)

Read this before ANY Word-document work in the BartleBot folder — convert-to-word conversion, shell fills, declarations, letters on letterhead, footers, signature blocks, list styles, tracked-change edits. It is the single source of truth for firm Word conventions; the project CLAUDE.md covers only the general rules (ASCII quotes in markdown source; never type outline numbers into heading text). If `_system/word-conventions-pending.md` exists, read it too — it carries rules announced since this plugin version was built; fold them in here at the next plugin build. (v2.19.0, 2026-12-10: §43 revised. v2.18.0, 2026-12-09: §49 added; §15 template set revised. v2.10.1, 2026-12-02: §15 Memorandum headings. v2.10.0, 2026-12-01: §42 added; §§15, 22, and 40 revised. v2.7.0, 2026-11-20: §§37–41 added; §§4, 9, 16, 18, 19, 20, and 22 revised. Earlier, through legal v4.7.0, 2026-09-29: §23 added; §§14, 15, 18 and 22 revised. v4.5.0: §22 added; §§4 and 21 revised. v4.3.0: §§19–21 added, §16 revised. v4.0.0: §§15–18 added; §§2, 4, 9, 12, 13 and Part B revised.)

## Contents — find your document type, then read those sections in full

Section numbers are permanent IDs in order of adoption, not a reading order. Other files cite them ("conventions §24"), so they are never renumbered. Use this index to pick the sections for the document in hand, and read each one completely.

| Working on | Read |
|---|---|
| Any Word document | §1 headings as true Heading paragraphs · §2 fonts · §14 Subject and Title properties · §15 frames, fills, and the template set · §30 fill-in blanks · §32 no links · §33 style hierarchy · §34 template fonts · Operational notes |
| Pleadings, motions, and briefs | §3 footers · §5 Numbered Paragraph indents · §6 footer title line · §7 brief footer layout · §8 list styles · §13 recycled-shell footer audit · §16 pagination with preliminary matter · §17 Table of Authorities · §19 caption tables · §22 heading, list, block, and table spacing · §27 heading capitalization · §31 numbered paragraphs vs. numbered lists · §35 court title line · §36 footer color and rule · §37 cover page unnumbered, text numbered from 1 · §38 counsel blocks and caption capitals · §41 filling `{BODY}` · §42 answers · §43 line spacing is a firm setting · §45 lists · §46 page-by-page check · §50 cover-page "[Additional Counsel on Signature Page]" line |
| Signature blocks | §4 declarations · §9 motions · §10 firm names in small caps · §11 bar numbers · §18 signature lines · §20 attorney blocks · §38 space between firms, firm names · §39 the `/s/` line · §40 "Attorneys for" line, "Respectfully submitted" line, Keep lines together · §47 last paragraph kept with the signature block · §51 declarant's "Dated:" line |
| Declarations, proofs of service, and certificates | §4 · §5 · §18 · §39 · §41 · §50 · §51 |
| Tables | §21 · §22 · §26 |
| Discovery requests, notices, and proposed orders outside California | §23 · §43 · §46 · §52 written discovery: section headings and numbering |
| California state-court written discovery | §49 requests number themselves · §43 · §46 |
| Letters on letterhead | §12 second-page header · §24 date control · §25 bottom margin and signature images · §28 continuation header · Part B letterhead templates · §44 cc: lines · §45 lists · §48 styles the template lacks |
| Memos and deposition outlines | §2 (font exception) · §15 · §44 cc: lines · §45 lists · §48 |
| Redlines and tracked changes | §29 · Part C |

## Part A — Formatting conventions

## 1. Section labels must be true Heading paragraphs, not bold body text

Write `## Section Title`. Do **not** write `**Section Title**`. Bold-body section labels convert to Body Text with bold runs and won't pick up the firm template's Heading 2 style when pasted in.

## 2. Font sweep after filling a shell (8/4/2026)

All text in every firm Word document is Times New Roman. Exception (10/23/2026; fonts revised 11/4/2026): internal memos built from Memorandum.dotx keep the template's own fonts and are not swept. The plugin's Memorandum.dotx and Depo Outline.dotx use Times New Roman text and Arial headings, so no licensed font is required; a firm that keeps its own memo template in `_system/templates/` may use its licensed faces there. When text is inserted into a shell's placeholder runs (e.g., replacing `{Declarant}` in a caption), the new text inherits the placeholder run's font, which in some shells is not Times New Roman. After filling any shell or transplanting a converted body into one, sweep **every run** in the document — body, tables, headers, and footers — and set `w:rFonts` (ascii/hAnsi/cs/eastAsia) to Times New Roman explicitly.

**Trial-court pleadings are Times New Roman throughout, including headings and heading/outline numbers (9/3/2026).** Heading numbers take their font from `word/numbering.xml` (`w:lvl/w:rPr/w:rFonts`), not from the heading style, and theme-font references (`w:asciiTheme="minorHAnsi"`) resolve through `word/theme/theme1.xml` — so the sweep covers three more places: every `w:rFonts` in `styles.xml`, every `w:lvl` rPr in `numbering.xml`, and the theme's major/minor Latin fonts. Delete any stray **Equity Text B / Equity Caps B** (or any other Equity face) from styles and numbering formats; where Equity Caps B carried small caps, keep the small-caps effect with `w:smallCaps` on Times New Roman. A grep of every part of the package for `Equity` must return nothing before delivery. `md2docx.py` does the styles/numbering sweep on every conversion and the theme sweep when the reference is a court template or case shell; the v4.0.0 plugin templates ship clean.

## 3. Footers: lead case number only (8/4/2026)

The case-number footer carries only the lead case number (e.g., `Case No. 4:26-cv-01234` or `Case No. 30-2026-01234567-CU-NP-CXC`) — never the consolidated case number, "(Lead Case)" designation, or the "Assigned for all purposes to ..." line. Those belong in the caption box only. **All footer text is 10 pt** (body text stays 12 pt). Also audit `first_page_footer` and `even_page_footer` of every section when building from an existing shell — shells derived from other cases carry stale footers there (e.g., a Prime-era "MPA ISO Motion for Class Certification" first-page footer) that Word can display even when the visible footer looks right.

**Tracked-change strays invisible to python-docx.** Shell parts can contain runs wrapped in `w:ins` (tracked insertions) that `paragraph.runs`/`paragraph.text` do not return but Word displays — e.g., a stray case number from another matter sat beside the shell's own case number in `footer2.xml`, in the **caption box in `word/document.xml`**, and in **`docProps/core.xml`** (document metadata); an old C.D. Cal number (`2:09-cv-06786-DDP-AJW`) lived in an orphaned `footer3.xml`. Word re-saves also renumber footer parts, so a part cleaned once can reappear under a new name after attorney edits. After building any document from a shell — and again before circulating for signature — grep **every `.xml` part in the zip** (not just footers) for foreign case-number patterns and clean at the XML level; a python-docx paragraph sweep is not sufficient. This bit us: an expert signed a declaration (8/12/2026) on a pre-cleanup copy with a stray case number in the caption and page 2–3 footers, forcing re-execution.

## 4. Declaration signature block (8/4/2026)

The declarant signature block is indented **3.5 inches** from the left margin, with the signature line and the declarant's name **single-spaced** (line spacing 1.0, space before/after 0) so the name sits directly below the line:

```python
for q in (line_para, name_para):
    pf = q.paragraph_format
    pf.left_indent = Inches(3.5)
    pf.line_spacing = 1.0
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
```

**The line itself (9/7/2026, supersedes the 35-underscore rule):** a signature line is never a run of underscore characters. It is a paragraph at **exactly 15 pt** line spacing (`w:spacing w:line="300" w:lineRule="exact"`, 0 pt before/after) whose line is drawn by a single **underlined tab character** (`<w:r><w:rPr><w:u w:val="single"/></w:rPr><w:tab/></w:r>`) that runs to a **fixed tab stop** at the line's end — for a declarant line, from the 3.5" indent to a left tab stop at 6.25" (`w:tab w:val="left" w:pos="9000"`; until 11/19/2026 the stop was the right margin, 9360); for a `Dated:` line, the label at the margin and the tab stop 3.0" in (4320). Because a custom tab stop clears Word's default stops to its left, any plain tabs that position "By:" on the same line need explicit stops too (firm layout until 9/22/2026: "By:" at 3.5" = 5040, signature at 4.0" = 5760; **superseded by §22 for pleading signature blocks: "Respectfully," and "By:" at 3.25" = 4680, the `/s/` signature and the block at 3.5" = 5040**). The declarant's name sits on the next paragraph, single-spaced, same indent. In markdown, write the line as 10+ underscores on its own line (`____________`, or `Dated: ____________`) and `md2docx.py` renders it this way (see §15); when filling or auditing a shell, replace any underscore run in a signature block with the underlined-tab construction. See §18.

**Conformed and typed signatures (11/19/2026).** Where the line carries `/s/ [Name]`, build it per §39: the `/s/ [Name]` text and one tab after it are both italic and underlined, the tab runs to the 6.25" stop, and the printed name sits on the next line in roman. The declaration templates carry `Dated: {Signing Date}`, a plain tab to the 3.5" stop (5040), then the underlined italic `/s/ {Declarant}` and tab. A line to be signed by hand is the same construction with the name omitted: an underlined italic tab from the 3.5" stop to the 6.25" stop.

## 5. Numbered Paragraph style indents (8/4/2026)

The "Numbered Paragraph AET" style uses **0.0" left indent and 0.5" first-line indent** — the paragraph number prints at the 0.5" first-line position and the text wraps flush to the left margin, like ordinary body text. The Prime-era shells carry `left=1440, hanging=360` (1.0" hanging indent) instead. Two places must be fixed, because Word gives the numbering definition's indents precedence over the style's: (1) the style's `w:pPr/w:ind`, and (2) the linked numbering level's `w:ind` in `word/numbering.xml` (`w:left="0" w:firstLine="720"`, removing `w:hanging`). Setting only the style is not sufficient. Every plugin template with a Numbered Paragraph style meets this rule (11/4/2026: "indent the first line only in all templates"). Hanging indents belong to Numbered List, never Numbered Paragraph.

## 6. Footer document-title line in small caps (8/4/2026)

The document-title line in the footer (e.g., "Declaration of Jane Smith," "[Proposed] Order Granting ...") is formatted in **small caps** (`run.font.small_caps = True` on every run of that paragraph). The case-number footer line stays regular. Apply to every section's footer, including first-page and even-page footers if populated.

## 7. Footer layout for briefs (8/18/2026)

One paragraph **above the horizontal line**: the case number at the left margin and the page number ("– PAGE –" field) at a center tab (3.25" for a 6.5" text block), on the **same line**; the paragraph carries a bottom border (the line). The small-caps document title sits below the line. One PAGE field per footer — check the raw footer XML for pre-existing page-number fields (they can hide in parts a python-docx paragraph scan reports as empty) before adding one, or you will double-number.

## 8. List styles in briefs (8/18/2026)

Two distinct numbered styles: **"Numbered Paragraph AET"** is for numbered paragraphs in the body (0" left indent, 0.5" first-line indent). **"123 List"** is for enumerated lists within a brief (e.g., relief requested): number at 0.75" left indent, 0.5" right indent, hanging indent to the first tab stop after the number (text at 1.0", hanging 0.25"), 24 pt exact spacing. Each separate list needs its own numbering instance with a startOverride so numbering restarts at 1. The style lives in the firm's pleading shells.

## 9. Motion signature blocks (8/18/2026)

Signature blocks on motions list **all counsel of record for our side** (all class counsel in a class action) — every attorney with bar number where the forum requires one (or pro hac vice designation), firm name, address, and telephone — pulled from the most recent filed pleading's signature block (e.g., the operative complaint), ending with that pleading's representation line (e.g., "Counsel for Plaintiffs, Individually and on Behalf of All Others Similarly Situated" in a class action). Dated line at the left margin; block at 3.5" indent, single-spaced. Before including a pro hac vice attorney, confirm the admission was granted on the docket; before adding any attorney not on the last filed pleading, confirm a bar admission in the forum (e.g., a California SBN) or a granted PHV application exists.

The **full block appears twice** in a combined notice-of-motion-plus-memorandum filing: once at the end of the Notice of Motion and Motion, and again at the end of the Memorandum of Points and Authorities. The **/s/ signature line** is formatted: "By:" in regular type, then " /s/ [Name]" in *italics and underlined*, followed by **one underlined tab** to a left tab stop at 6.25" (`w:pos="9000"`) that extends the signature line beyond the end of the signatory's name (never several default-stop tabs, never underscores — §§18, 39); the paragraph is exactly 15 pt. Every firm's `/s/` line is built this way, co-counsel's included. When one block has been formatted (e.g., by the attorney), clone its XML verbatim for the other location rather than rebuilding it.

Where one firm's block follows another's, the first line of the added firm's block carries 12 pt of space before, and every firm's name is in small caps (§38). A page break may fall between two firms' blocks but never inside one; the Keep with next settings are in §§20 and 40.

## 10. Firm names in small caps (8/18/2026)

Firm names — in signature blocks, attorney blocks, and anywhere else they appear as standalone lines — are formatted in **small caps**: type the name in mixed case ("Smith & Jones LLP", "Co-Counsel Firm, PLLC") and apply `run.font.small_caps = True`. Do not type them in all caps, which defeats the large-initial small-caps rendering.

In a counsel block or a signature block, only the firm name is in small caps. The attorneys' names are in normal type (11/10/2026). The plugin templates carry small caps on the firm-name line since v2.4.0.

## 11. Attorney bar numbers for signature blocks (8/13/2026)

Bar numbers live in the People table of `_system/firm-settings.md` (each admission as `ST 12345678`). Use the one for the court's state in signature blocks (e.g., the Texas number for Texas state-court filings). If a number is not there, ask or leave a `{placeholder}` rather than guessing.

## 12. Letterhead second-page header (8/21/2026)

Applies to letters built on an attorney's letterhead in `_system/templates/`.

**Recipient line (since 11/2/2026).** The continuation header reads recipient / date / page. The recipient is a content control bound to the core Category property; fill it per §28 in the same pass as the §24 date fill.

**Three-part gotcha when generating a letter .docx outside Word.** A letter assembled by converting markdown, or by patching a copy of another document, can silently lose the header. A `.docx` needs all three of these or the second-page header simply does not appear — with no error:

1. `word/header1.xml` present in the package;
2. a relationship in `word/_rels/document.xml.rels` pointing to it (`Type=".../header"`);
3. an `<Override PartName="/word/header1.xml" ContentType="...wordprocessingml.header+xml"/>` in `[Content_Types].xml`; and
4. a `<w:headerReference w:type="default" r:id="..."/>` as the **first child** of each `<w:sectPr>`.

Keep `<w:titlePg/>` in the sectPr — that is what suppresses the header on page one, where the engraved letterhead already carries the firm information.

**Date in the header renders as `[Publish Date]` — the date control is unfilled.** Since 10/15/2026 (plugin v4.11.0) the letterheads again carry a date content control (tag "Publish Date") in the body and in the continuation header, bound to the `CoverPageProperties/PublishDate` custom XML property, so one fill sets every page. Fill it per §24; never replace the control with plain text. The legal v4.0.0–v4.10.0 letterheads (9/8/2026 through 10/14/2026) used a plain `{Date}` placeholder instead; a letter built from one of those copies has no control and is filled with `--fill "{Date}=…"`.

**Always render and look at page 2.** Convert to PDF and view the second page before delivering any multi-page letter. A missing header produces no validation error and is invisible in the XML unless specifically checked.

## 13. Recycled-shell footer audit (8/10/2026)

When filling or fixing any case pleading/declaration shell, audit the parts python-docx's paragraph view hides: (1) footers — the document-title line may be hard-coded plus an SDT content control tagged "Title" that renders "[Relief Requested]", and first-page footers may be table-based with stale text from the source template (a 2009 federal case number and a class-cert MPA title survived in one shell); (2) sectPr `w:pgNumType` — CAND-derived shells used `lowerRoman` with per-section restarts; body text is continuous Arabic, and roman numerals belong only to preliminary matter under §16 (one continuous roman sequence, never restarted at the TOA); (3) run colors — replace `themeColor="text1"` and gray (808080) runs with explicit black 000000, but keep the PlaceholderText style gray so placeholders stay visually distinct. After building any court .docx from a shell, dump all footer/header parts (including table cells and SDTs — `p.text` misses SDT content) and grep the package for old placeholder strings, `lowerRoman`, `themeColor`, `808080`, and highlight marks. LibreOffice cannot render pleading-paper shells (blank numbered pages) — verify structure at the XML level and have the attorney eyeball pagination in Word.

## 14. Two document properties drive every shell: Subject = case number, Title = document-title fragment (2026-09-02)

Every case shell (`<case>/templates/`) and firm-wide court template (`_system/templates/CAND *.dotx`; plugin `CA *.dotx` and `Pleading.dotx`) now uses exactly two data-bound content controls, and nothing else is bound:

- **`Case No.`** controls (tag/alias `Case No.`) bound to core `Subject` (`dc:subject`) — caption, cover-page footer, every page-2+ footer.
- **`Title`** controls (tag/alias `Title`) bound to core `Title` (`dc:title`) — the *variable fragment* of the document title, wherever it recurs: declarations = the declarant's name (`DECLARATION OF {Declarant}`, `I, {Declarant},`, signature line, footer `Declaration of {Declarant}`); CA-style pleadings = the relief requested (`Notice of Motion and Motion to {Relief Requested}`); proposed orders = the motion title after `[Proposed] `; State-court and older case shells = the footer title (`{FOOTER TITLE}` / `{DOCUMENT TITLE}`), with the long caption title left as a plain placeholder where it differs from the footer form.

Word refreshes bound controls from the property on open; cached control text is NOT authoritative. Rules that follow:

- **When building any .docx from a shell, set the two properties** — python-docx `doc.core_properties.subject = "<lead case no.>"` and `doc.core_properties.title = "<fragment>"`. Never edit control text in place; an empty property blanks the control on open (the 9/2/2026 Janice Doe footer defect).
- Case shells carry `Subject` = lead case number already; `Title` is preset to the placeholder (`{Declarant}`, `{Relief Requested}`, `{DOCUMENT TITLE}`, `{FOOTER TITLE}`, `{Brief Title}`, `{Title}`). Templates with no case yet carry `Subject = {Case No.}`. So an unfilled copy shows the braces everywhere until the property is set.
- **Consolidated cases**: only the lead number is in the control; `(Lead Case); 30-2026-07654321-CU-BT-CXC` is plain text beside it. Footers show the lead number only.
- **Every other former binding was removed** (Hearing Date / Action Filed / Trial Date all pointed at `Category`; Hearing Time → Description; Department/Courtroom → Company; Judge → CompanyAddress; Attorney → Manager; Granting/Denying → Keywords; Signing/Filing/Publish Date → CoverPageProperties customXml; declarant signature → Author). They are now ordinary `{Hearing Date}`, `{Hearing Time}`, `{Department}`, `{Courtroom}`, `{Judge}`, `{Action Filed}`, `{Trial Date}`, `{Attorney}`, `{Granting/Denying}`, `{Signing Date}`, `{Filing Date}` placeholders — fill by run-aware text replacement. Do not set Category/Description/Company/Manager/Keywords properties; nothing reads them.
- After filling: dump every document/footer/header part; confirm `Subject` and `Title` are populated, every `Case No.`/`Title` control carries a `w:dataBinding` to `ns0:subject`/`ns0:title`, no control is bound to anything else, and no `{...}` or `[...]` placeholder remains.
- Every `Case No.`/`Title` control sits inside a paragraph (run-level `sdt`), or is a block-level `sdt` whose content is a paragraph. A body-level `sdt` holding bare runs renders merged into the next paragraph (a pleading shell, 9/24/2026: the title replaced the "Introduction" heading; `md2docx.py` now wraps such a control in a paragraph and warns, but fix the shell). No bound control carries `w:highlight`.
- Stale first-page/even-page footers inherited from a 2009 federal template (`2:09-cv-06786-DDP-AJW`, `CBM-PRODUCTS\SF512505.3`) were purged from the firm's CAND template and three case shells on 9/2/2026; keep the shell-footer audit in place for any shell created from an older file.

## 15. md2docx.py frames, fills, and the v4.0.0 template set (2026-09-08)

**Template lookup (11/5/2026).** Every skill takes a firm template from `_system/templates/` when that file exists — the firm's own template, or the copy `/bartlebot:setup` filled from the plugin — and falls back to the plugin's `references/templates/` version only when it does not. The plugin's templates are generic: counsel and signature blocks, letterheads, and the fax footer carry firm placeholders (`{Counsel}`, `{Signing Attorney}`, `{Firm Name}`, `{Firm Street}`, `{Firm City, State ZIP}`, `{Firm Phone}`, `{Firm Fax}`, …) that `skills/convert-to-word/scripts/fill_firm_templates.py` fills from `_system/firm-settings.md`; a placeholder in all caps takes an all-caps value. If a plugin template is used directly, resolve every firm placeholder the converter reports as open.

Every `.dotx` in the plugin's `references/templates/` (and every case shell derived from one) carries a paragraph whose text is exactly **`{BODY}`**. `md2docx.py --reference <template-or-shell>` treats such a file as a *frame*: everything before and after `{BODY}` (caption, notice text, definitions, signature block, jurat, certificate of service) is kept, and the converted markdown replaces the placeholder. A reference without `{BODY}` still gets the old behavior (body cleared; styles, section properties, and footers kept). Footers that already carry a PAGE field are left alone — never rebuilt.

- `--fill "{Placeholder}=value"` (repeatable) replaces placeholders in document, header, and footer parts, run-aware (split placeholders are re-joined into the run holding the opening brace). Use it for `{County}`, `{Hearing Date}`, `{Signing Date}`, `{Date}`, `{Recipient}` … — anything that is not the two bound properties. `Case No.` and `Title` are still set with `--case-no` / `--title` (§14); the script fails loudly if a bound control would be left empty.
- After conversion the script prints any `{…}` placeholder still open (text cached inside bound controls is ignored) and warns about underscore signature lines (§18).
- Template set (two sets, 11/4/2026: California line-numbered; unlined for every other court): court — `CA Pleading`, `CA Declaration`, `CA Proposed Order`; `Pleading`, `Declaration`, `Proposed Order` (non-California); `Answer` (paragraph-by-paragraph responses; federal and most other courts) and `Answer - Texas` (Texas state court), both built from `Pleading` and edited in place, with no `{BODY}` paragraph (§42); discovery — `Written Discovery` (+ `- CAND`, `- CACD`), `CA Written Discovery` (California state court), `Depo Notice` (+ `- CAND`, `- CACD`), `CA Depo Notice` (California state court), `30(b)(6) Notice` (+ `- CAND`, `- CACD`), `Initial Disclosures` (+ `- CAND`). The `- CAND` variants serve every California federal district except the Central District (change the court name); `- CACD` is 14 pt for C.D. Cal.; correspondence — `Letterhead` (generic; setup makes one `<Initials> Letterhead.dotx` per attorney in `_system/templates/`), `Fax`, `Termination of Engagement Letter` (a complete letter on firm letterhead with bracketed optional paragraphs, braced fill-ins, and the §28 Recipient control, edited in place — not a `{BODY}` frame; close-case skill, protocols §19); internal — `Memorandum`; deposition outline — `Depo Outline` (outline headings 1–6, shaded `Text` exhibit box; `md2docx.py` outline mode keeps its styles and fonts (Arial and Times New Roman since 11/4/2026) as found; `--title` sets the header's case–deponent line; `{Date}` is a plain placeholder); filing — `FilingChecklist`. The `- CAND`/`- CACD` variants are line-numbered pleading paper with the district baked into the caption; the plain versions have a federal-style caption with `{Insert}`/`{State}` placeholders. All court and discovery templates bind only `Case No.`→Subject and `Title`→Title; the discovery templates' `{Signing Date}` (signature block) and `{Service Date}` (certificate of service) are plain placeholders. Where `{BODY}` sits: pleading → the memorandum; declaration → after the standing intro paragraph ("I, {Declarant}, am counsel…"), so the markdown body starts with the numbered paragraphs; proposed order → the findings; proposed order (non-California) → the findings, after the standing "Having considered…" paragraph; written discovery → after Definitions and Instructions, under the heading over the requests (`Written Discovery`, §52) or the repeated document title (`- CAND`, `- CACD`); 30(b)(6) → the topics list after the intro; depo notice → the duces tecum list; memo → after the RE: line; letters → after the salutation.
- Memorandum.dotx placeholders: `{Recipient}`, `{Author}`, `{Date}`, `{Subject}`, `{Initials}` (the old dropdowns and the Manager/PublishDate bindings are gone); the continuation header repeats `{Recipient}` and `{Date}`, so fill those keys and both parts resolve. **Headings (12/2/2026):** Heading 1–4 are linked to levels 1–4 of the Memo Headings list style (I., A., 1., a.), one list for all four, each level restarting after the level above. Headings and their numbers are bold, 12 pt. Levels 2–4 hang the text at the number's tab stop so a second line lines up under the first: level 2 number at the margin, text at 0.3"; level 3 number at 0.3", text at 0.6"; level 4 number at 0.6", text at 0.9" (the tab stop and "text indent at" equal). The RE: line has one tab, so its text lines up with the TO, FROM, and DATE text; the continuation header is 11 pt.
- **Correspondence and internal references (9/14/2026).** When `--reference` is a letterhead (`Letterhead.dotx` or an attorney's `<Initials> Letterhead.dotx`), `Fax.dotx`, `Memorandum.dotx`, or a case letter built from one (auto-detected from the filename, or from a header-numbered frame with no bound Case No./Title control; force with `--correspondence` / `--no-correspondence`), the script (a) leaves the reference's `Body Text`, `Heading 1–3`, and list style definitions as they are, apart from the Times New Roman font sweep — a letter is 1.2-line, 12 pt after, no first-line indent, not the pleading's exact 24 pt; (b) adds no footer (the page number lives in the continuation header); (c) keeps every `sectPr` as found, `titlePg` and header references included, so the "date / Page N" header stays off the engraved first page; and (d) splits `{addressee}` and any other fill value on newline (`\n` in the shell argument) into `<w:br/>` line breaks. Letters and memos use `## ` headings for their section titles, never bold body text (`**1. Title**` renders as literal asterisks in the frame; §1). Heading 2 in the letterheads is auto-numbered "1., 2., …".

## 16. Pagination of pleadings with preliminary matter (9/3/2026)

When a pleading has a notice of motion and/or a table of contents / table of authorities before the Memorandum of Points and Authorities, the **preliminary matter is paginated in lowercase roman numerals (i, ii, …)** and **arabic numbering restarts at 1 on the first page of the memorandum**. Notice, TOC, and TOA are one continuous roman sequence.

**Cover pages (9/14/2026; supersedes the earlier "every page that contains text is numbered" sentence, which is withdrawn).** A cover page carries **no page number**, whether or not it also carries text — a caption page with the counsel block above it is still a cover. Where the body of the motion or brief does not begin until the following page, **page numbering starts at 1 on the first page of body text**. Where the body does begin on the caption page, numbering starts at 1 on that page. §37 restates the rule and gives the construction used since 11/18/2026.

Implementation note (learned 9/14/2026, from a set of case shells): suppressing the cover number means `<w:titlePg/>` on the caption section plus a first-page footer with no PAGE field (`footer6.xml` in `CA Pleading.dotx`). But `titlePg` also switches the section to its **first-page header**, and in `CA Pleading.dotx` that is a *different part* (`header3.xml`) from the default (`header2.xml`) — the pleading-paper line numbers live in the headers, not in a `lnNumType` setting. Point the `first` headerReference at the same rId as the `default` one before setting `titlePg`, so only the footer changes and the caption page renders exactly as it did. Then set `pgNumType w:start="1"` on the body section.

Implementation: three kinds of section. (1) cover — `<w:titlePg/>` with a first-page footer that keeps the Case No. and title lines but has no PAGE field (and the `first` header pointed at the default header, above); (2) preliminary matter — `<w:pgNumType w:fmt="lowerRoman" w:start="1"/>`; (3) memorandum — `<w:pgNumType w:start="1"/>` (decimal). Never restart the roman count at the TOA. Keep the `Case No.`/`Title` footer controls in every footer part.

`md2docx.py` builds this itself: a title paragraph reading "Memorandum of Points and Authorities" (or a `<!-- section: memorandum -->` line) starts the memorandum; anything converted before it is preliminary matter; `--cover-page` (or `<!-- section: cover -->` after a markdown caption) makes the caption a cover. `--single-section` opts out. `CA Pleading.dotx` carries the four sections (caption, notice, TOC/TOA, memorandum) with the right formats, and since v2.7.0 its caption section is a cover as shipped: no page number on the caption page, the notice on the next page at i (§37); `Pleading.dotx` is single-section and numbered from page 1, and gains sections only when the markdown calls for them. With `--cover-page` on a frame that carries its own sections (`CA Pleading.dotx`), the caption section becomes the cover: `titlePg` is set, the `first` header reference is pointed at the default header so the line numbers stay, the first-page footer is the one with no PAGE field, and the next section starts on a new page numbered from 1 in its own format (11/10/2026). Since v2.7.0 `CA Pleading.dotx` has that layout with or without `--cover-page`; the option still matters for a case shell or an older copy of the template whose notice runs on from a numbered caption page. Whenever the converter makes a cover, the section after it starts with a `nextPage` break, never a `continuous` one. Check the exported PDF: cover unnumbered (if any), preliminary i, ii, …, memorandum restarting at 1.

## 17. Table of Authorities is left-justified (9/3/2026)

The `Table of Authorities` style (and `TOA Heading`) is left-aligned — `w:jc w:val="left"` — never justified. The templates ship that way, `md2docx.py` sets it on every conversion, and `toa_helpers.ensure_toa_styles()` sets it (and Times New Roman) when the table is inserted or regenerated. Justified TOA entries stretch the dot leaders unevenly; that is the tell.

## 18. Signature lines — exact 15 pt, underlined tab, never underscores (9/7/2026)

On every template — court, discovery, case shells, letterheads, memo — a signature line is a paragraph at exactly 15 pt line spacing whose line is a single underlined tab to a fixed tab stop at the line's length (construction in §4). A line that carries a conformed or typed signature (`/s/ [Name]`) ends at a left tab stop at 6.25" (`w:pos="9000"`), with the text and the tab both italic and underlined (§39). Exception: the non-California proposed-order Dated/signature line is single-spaced with 24 pt before (§23), still drawn with underlined tabs. Underscore characters are never used to draw a line: they render unevenly across fonts and zoom levels and break when the text before them changes length. The v4.0.0 templates were converted (the proposed order's `Dated:` and judge lines, the `By: /s/` lines in every pleading and discovery template); `md2docx.py` renders markdown underscore lines this way and warns if an underscore run survives in a signature-style paragraph. Shell audit item: no run of three or more underscores in any signature block. A declarant's "Dated:" line is at exactly 15 pt even in a shell where the line is still drawn with underscores (§51).

## 19. First-page caption tables: one row, two columns (9/14/2026)

First-page caption tables are one row, two columns — party block left, case number/title/hearing block right. The vertical divider comes from the table's inside borders (`tblBorders insideV`), the party cell carries a bottom border (single, sz 4) marking the end of the caption, and no stray rows exist below the caption. The hearing-information lines (Date, Time, Crtrm, Judge) use uniform exact line spacing matching one another (e.g., all exact 14 pt); mixed spacing reads as stray line breaks. If merging a legacy multi-row caption, merge to one row and two cells. (Source: the Prime cy pres declaration caption corrections, 8/25–9/3/2026.) Only the party names are in all caps; fill a caption run by run (§38).

## 20. Attorney signature blocks: keep-with-next within a firm, 12 pt after the last line (9/14/2026)

Applies to every case, every shell, every filing. In an attorney signature block, each paragraph carries **Keep with next**, **except** the last line of each firm's block (usually the fax number; otherwise the telephone number or the last address line). That last line has Keep with next **off** and **space after 12 pt**. The effect: a single firm's block can never be split across a page break, but a page break may fall between one firm and the next. Apply it to the counsel block under the signature line and to any repeated signature block in the same document (joint filings carry one per signing party). The trailing "Attorneys for ..." (or "Counsel for ...") line, where present, is the end of the block above it (11/18/2026; §40): that line has Keep with next **off**, set on the paragraph itself, and the line above it has Keep with next **on**, so the line stays with its firm's block and the next block can start a new page. It takes the 12 pt space after. An empty spacer paragraph between two firms also has Keep with next off.

## 21. Tables: exactly 15 pt line spacing, 3 pt before and after, left-aligned (9/14/2026; spacing revised 9/22/2026 — see §22)

Every paragraph inside a content table is set to **line spacing exactly 15 pt**, **3 pt before and 3 pt after** (§22; until 9/22/2026 this section said 18 pt / 6 pt after), and **left-aligned — never justified**. Table columns are narrow enough that justification opens awkward gaps between words. This matches the heading-level spacing in §2 and keeps a table from inheriting Body Text's 24 pt double spacing, which makes even a short table run long. Applies to tables in the body of a filing — schedules, chronologies, comparison charts, exhibit and authority lists. It does **not** apply to the caption table in a pleading shell (§19), which carries its own layout. `md2docx.py`'s `build_table()` applies all three to every cell paragraph it creates; tables added by hand get them by hand.

## 22. Heading, list, block, table, and signature-block spacing (9/18 and 9/22/2026)

Announced in `plugin-builds/Claude Template Updates.md` (9/18) and resolved against §§4, 18, and 21 on 9/22. Where this section and an earlier section disagree, this section controls.

- **No heading style has a first-line indent** (12/31/2026), in any template, shell, or converted document. A heading sits flush left (Heading 1 centered) or hangs under its outline number. `md2docx.py` writes no first-line indent on a heading and removes one it finds in the reference's heading styles.
- **Heading 1** (California templates; other courts, §23): line spacing exactly 24 pt; **0 pt before and 0 pt after**.
- **Heading 2**: line spacing exactly 18 pt; 0 pt before and **6 pt after** (California templates, state and federal; 12 pt after until 12/31/2026; other courts, §23). With 18 pt lines, 6 pt after fills one 24 pt line, so the text below a one-line heading stays beside its line number. A longer heading needs its space after adjusted by hand to bring the text back to the numbers: 12 pt for two lines, 18 pt for three. Headings 3–5 (California templates): exactly 18 pt, 0 before, 6 pt after (unchanged; the discovery templates, which had 12 pt exact / 12 pt after on Heading 3, are brought to it in v4.5.0). Where a template gives Heading 3, 4, or 5 its own indent (in `CA Pleading.dotx`, a hanging indent under the outline number: Heading 3 `left=1080 hanging=360`, Heading 4 `left=1440 hanging=360`), `md2docx.py` keeps the template's indent and alignment for that heading and writes no justification over it (11/10/2026). Heading 2 in `CA Pleading.dotx` also hangs under its outline letter: `left=720 hanging=360` (v2.5.0; it had a 0.5" first-line indent).
- **Section signs (§) and pilcrows (¶)** are followed by a **non-breaking space** (U+00A0), never an ordinary space, so a line break can never separate the sign from its number. `md2docx.py` makes the substitution on conversion; when filling or auditing a shell, search for "§ " and "¶ " followed by a digit and replace the space.
- **Footnote separator** paragraph: 0 pt space after.
- **Bulleted List** style, in every court paper, letter, and memo (12/31/2026): line spacing exactly 18 pt; 6 pt after; **right indent 0.5"**. The left indent is unchanged.
- **ABC List** style (lettered lists): line spacing exactly 18 pt; 6 pt after; **left indent 0.8", right indent 0.75", hanging indent 0.3"**.
- **Block Text** style (block quotations): line spacing exactly 18 pt; 6 pt after.
- **Table Text** (every paragraph inside a content table): line spacing **exactly 15 pt; 3 pt before and 3 pt after**; left-aligned, never justified. **Supersedes the 18 pt / 6 pt after figures in §21**; §21's scope (body tables only, not the caption table of §19) and the left-alignment rule stand. `build_table()` applies these values to every cell paragraph it creates.
- **Claim for Relief** style (the prayer): line spacing exactly 15 pt; **indented 1" left and 1" right**.
- **Body Text** (11/24/2026): in every court-filing template and case shell, line spacing is exactly 24 pt (`w:line="480" w:lineRule="exact"`), never "double" (`w:lineRule="auto"`). A shell built from an older shell can carry double spacing; check it. Exactly 24 pt is the default; a firm may choose Word's "Double" or its own templates' spacing instead, and then the check is against the firm's setting (§43).
- **Title** in pleadings outside California (12/31/2026): single-spaced (`w:line="240" w:lineRule="auto"`) in every non-California court and discovery template and the case shells built from them; the space before and after stays as the template sets it. Until 12/31/2026 it was exactly 15 pt.
- **Title** on California paper (12/31/2026; the `CA`, `- CAND`, and `- CACD` templates and case shells built from them): line spacing exactly 15 pt (`w:line="300" w:lineRule="exact"`), **9 pt after** (`w:after="180"`), **nothing before**. The two together fill one 24 pt line, so the text below a one-line title stays beside its line number. Space before the title would push it off. A paragraph in the Title style ("Certificate of Service," "Subpoena Duces Tecum") carries no spacing of its own.
- **Signature blocks on pleadings**: the "Respectfully submitted," line and the "By:" line each carry a **tab stop at 3.25"** (4680 twips) so "Respectfully," and "By:" align exactly; the attorney signature-block lines and the "Attorneys for …" line are **indented 3.5"** (5040 twips) so they line up with the `/s/` signature that follows "By:". The signature line itself is still an underlined tab to a fixed stop at exactly 15 pt (§§4, 18); since 11/18/2026 that stop is a left tab at 6.25" (9000 twips), not the right margin (§39). **Supersedes §4's "By:" at 3.5" / signature at 4.0" stops** for pleading signature blocks; the declarant block of §4 (3.5" indent, single-spaced) is unchanged.

Implementation (legal v4.5.0, 2026-09-22): the 14 court and discovery `.dotx` frames and `_system/templates/CAND Motion.dotx` / `CAND Declaration.dotx` carry these values in `styles.xml` (Heading 1–5, Block Text/Block Quote, ABC List, Claim for Relief), `document.xml` ("Respectfully submitted," at 3.25"; the `Dated: … By: /s/ Name` line's stops at 3.25" / 3.5" / right margin (6.25" since v2.7.0, §39); every signature-block and "Attorneys for" line at 3.5"), and `footnotes.xml` (separator paragraphs 0 pt after). `md2docx.py` sets the same style values in `ensure_styles()`, formats table cells at 15 pt / 3 / 3 in `build_table()`, writes 0-pt-after separator stubs, and substitutes the non-breaking space after § and ¶. Letterheads, `Fax.dotx`, `Memorandum.dotx`, and `FilingChecklist.dotx` are correspondence/internal frames and are not touched (§15). Case shells built from the old templates (every active case) still carry the old values — correct them by hand when next used, or rebuild the shell from the v4.5.0 template.

## 23. Non-California discovery requests, notices, and proposed orders (9/25/2026)

Applies to every non-California case template and shell: `Pleading`, `Written Discovery`, `Depo Notice`, `30(b)(6) Notice`, `Proposed Order` (new), and each case's pleading, discovery, and proposed-order shells. California templates (`CA …`, `- CAND`, `- CACD`) are unchanged.

- **Headings** (every level, all non-California templates; 12/31/2026): **single-spaced** (`w:line="240" w:lineRule="auto"`), **6 pt after**. The space before is unchanged: 6 pt on Heading 2, 0 on Headings 1 and 3–5. Answer Heading and Affirmative Defense (§42) follow. Rog, RFP, RFA, and the Response styles are based on Heading 1 but are request text, not headings: they stay at exactly 24 pt with nothing after. Until 12/31/2026 Heading 1 was exactly 24 pt and the others exactly 18 pt. California keeps §22.
- **Document title** (discovery requests, deposition and 30(b)(6) notices, proposed orders): **18 pt before and 18 pt after, single-spaced, no rule lines above or below.** Set in the Title style of those templates. The pleading and motion title keeps its rule lines; in a case where one shell serves both, the discovery and order shells carry the no-lines Title style and the pleading shell keeps the lined one.
- **TO: line** (discovery requests and notices): single-spaced, a 0.5" left tab stop, and a 0.5" hanging indent (`ind left=720 hanging=720`, one tab after "TO:").
- **Instructions and definitions** in the **Numbered Paragraph** style, never Numbered List. In written discovery, their headings and the numbering restart follow §52.
- **Interrogatories** in the **Rog** style, linked to the **Rogs** list style, numbered automatically by the style ("INTERROGATORY No. 1:"); never type the number. The paragraph after each interrogatory is **Response - Rog**.
- **Requests for production** in the **RFP** style, linked to the **RFPs** list style, numbered automatically ("REQUEST No. 1:"); never type the number. The paragraph after each request is **Response - RFP**.
- **Proposed order signature line:** one paragraph, **single-spaced, 24 pt before**, with left tab stops at **2", 3.75", and 6.4"** (2880, 5400, 9216). "Dated:" at the margin, an underlined tab to 2" (the date blank), a plain tab to 3.75", and an underlined tab to 6.4" (the judge's signature blank). Exception to §18's exact-15-pt rule for this line only; the underlined-tab construction still applies. The judge's name and title follow on separate paragraphs, **single-spaced, 0 pt before and after, indented 3.75"** to line up with the start of the signature blank; the title line in small caps.

Implementation (legal v4.7.0, 2026-09-29): `Pleading.dotx`, `Written Discovery.dotx`, `Depo Notice.dotx`, and `30(b)(6) Notice.dotx` replaced with the firm's conformed versions of 9/25; `Proposed Order.dotx` added (built from `Pleading.dotx`: federal caption, `Case No.`→Subject and `Title`→Title bindings, footers; "[Proposed] " + the bound `Title` control; "Having considered {Party's} {Motion Title}…hereby is {GRANTED/DENIED}."; `{BODY}` for the findings; "It is therefore ORDERED that {…}."; the signature line above; "Hon. {Name}" / "United States District Judge" at 3.75"). The replacement `Pleading.dotx` also wraps its `Title` control in a Title-style paragraph (§14).

## 24. Letterhead date: fill the bound "Publish Date" control, then confirm one date on every page (10/15/2026)

The correspondence templates (`Letterhead.dotx` in the plugin and each attorney's `<Initials> Letterhead.dotx` in `_system/templates/`) carry a date content control instead of a `{Date}` token, so that changing the page-1 date also changes the continuation-page header. A 10/15/2026 preservation letter showed why: its page-2 and page-3 headers still said "October 14" after the first page was changed. Every skill that builds a letter from a letterhead fills the date this way:

1. **Custom XML part.** Create or update the `CoverPageProperties` custom XML part so it carries `<PublishDate>YYYY-MM-DDT00:00:00</PublishDate>` (the Word namespace `http://schemas.microsoft.com/office/2006/coverPageProps`). If the package has no such part (some letterheads ship without one): add `customXml/item1.xml` with the `CoverPageProperties` root, `customXml/itemProps1.xml` with a `ds:datastoreItem` whose `ds:itemID` is `{55AF091B-3C7A-41E3-B477-F2FDAA23CFDA}` and whose schema reference is that namespace, `customXml/_rels/item1.xml.rels` pointing item1 at itemProps1, a `customXml` relationship in `word/_rels/document.xml.rels`, and the `itemProps` content-type Override in `[Content_Types].xml`. The control's `w:dataBinding` already points at `/ns0:CoverPageProperties[1]/ns0:PublishDate[1]` with that storeItemID.
2. **Cached text.** In `word/document.xml` and in every `word/header*.xml`, set the text run inside each `w:sdt` whose `w:tag` is "Publish Date" to the formatted date ("October 15, 2026" — the control's `w:date` format is `MMMM d, yyyy`; also set the `w:date w:fullDate` attribute to the ISO value), and remove `w:showingPlcHdr` and the `PlaceholderText` run style so the date no longer renders as a gray placeholder. Word re-renders the cached text from the bound property on open; the cached text is what every other renderer (and the text check below) sees.
3. **Never replace the control with plain text**, and never search-and-replace a `{Date}` token — the 10/15/2026 templates have none. `md2docx.py --fill "{Date}=…"` has no effect on them (the script lists no open placeholder because there is none).

**Finalization check for every letter.** Before delivery, extract the text of every page — body and headers (`word/document.xml` plus each `word/header*.xml`, or the rendered PDF) — and confirm that exactly one date appears throughout. Any mismatch between the first page and a continuation header is a defect: fix it and re-check before the letter goes out.

## 25. Letterhead first-page bottom margin is 1 inch; signature images (10/14/2026)

Correspondence on firm letterhead uses a **1-inch bottom margin on the first page** (`w:bottom="1440"` in the first section's `w:pgMar`). The firm's letterheads in `_system/templates/` (and the plugin's generic `Letterhead.dotx`) carry this setting; the firm's attorney letterheads were updated 10/14/2026 — each was 0.5 inch. Letters built from an earlier letter rather than the template must carry the same setting. Continuation-page margins are each letterhead's own.

An attorney's signature image for letters is kept as `_system/templates/<Initials>_Signature.png` (the People table's Signature image column in `_system/firm-settings.md` names it). A firm's own letterheads may embed each signer's image already (Part B); use the file when a letter is assembled without the template frame. The plugin's generic letterhead has no signature image.

## 26. First paragraph after a table takes 12 pt space before (10/23/2026)

The first paragraph after a table takes 12 pt space before (`w:spacing w:before="240"`), with its other spacing values unchanged. This applies to every template, court and correspondence alike; `md2docx.py` sets it on every conversion. Without it the paragraph sits flush against the table's bottom border (found on a research memo, 10/23/2026).

## 27. Heading capitalization (10/23/2026; Chicago Manual of Style, 18th ed.)

Apply one test to every heading: is it a complete sentence, with a verb, ending in a period?

- Yes, it is a sentence (an argumentative heading): use sentence case. Capitalize only the first word and proper nouns. Example: "The release does not reach Acme's offline data."
- No, it is a topic label, however long: use Chicago headline style. Capitalize every word except:
  - articles (a, an, the);
  - coordinating conjunctions (and, but, or, nor, for, so, yet);
  - prepositions of four or fewer letters (of, in, on, to, by, at, for, from, into, with, upon, via);
  - "to" in infinitives and "as."

  Capitalize prepositions of five or more letters (Against, About, Under, Between, Through, Without). Always capitalize the first and last words. Capitalize both parts of a hyphenated compound. Examples: "Class Certification and Structure"; "Claims Against First-Party Data Sources"; "Pleading-Stage Prospects"; "Standing of the Named Plaintiffs."

Never use sentence case for a topic label. Before delivering, check each heading against this test. This rule covers briefs, memos, and letters.

## 28. Letterhead continuation header: recipient / date / page (2026-11-02)

Resolves the open defect in conventions §12. The attorney letterheads in `_system/templates/` (updated 11/2/2026; prior versions in `_system/templates/_superseded-2026-11-02/`) now open every continuation-page header with a **Recipient** content control above the Publish Date control and "Page N" — three lines: recipient name, date, page.

- The control (alias/tag "Recipient", plain text) is bound to the core document property **Category** (`/ns1:coreProperties[1]/ns1:category[1]`, storeItemID `{6C3C8BC8-F283-45AE-878A-BAB7291924A1}`), so the copies in every header part stay in sync. Unfilled, it renders a gray `[Recipient]`. In Word, the user edits it by clicking the header field (it also appears under File > Info as "Categories").
- **Fill it every time a letter is built from a letterhead**, in the same pass as the §24 date fill. When converting with `md2docx.py`, pass `--recipient "<name>"`, which does both steps below and warns if a Recipient control is left unfilled. When editing a letter in place (the termination letter, or a .docx already built), do them by hand: (1) set `<cp:category>` in `docProps/core.xml` to the recipient's name as it appears on the first line of the addressee block (e.g., "Mr. James Reed"; for multiple addressees, the first addressee or a short collective name, e.g., "Counsel of Record"); (2) in every `word/header*.xml`, set the cached text of each `w:sdt` tagged "Recipient" to the same name and remove `w:showingPlcHdr` and the `PlaceholderText` run style. Never replace the control with plain text.
- **Finalization check** (extends §24): extract every header part and confirm each continuation header reads recipient / date / "Page" with no `[Recipient]` or `[Publish Date]` left.
- **Every letter template carries the Recipient control** (11/3/2026): the attorney letterheads since 11/2/2026 and `Termination of Engagement Letter.dotx` since 11/3/2026. Any new letter template must include it, bound the same way.
- Letters built before 11/2/2026 have no Recipient control; they are not retrofitted unless asked.

## 29. Redlines mark only the changed characters (2026-10-30)

Tracked changes must show the smallest change, at the character level, so the reader can see exactly what changed.

- **Mark only the characters that differ.** Before writing `w:del`/`w:ins`, diff the old and new text character by character (for example, `difflib.SequenceMatcher(None, old, new, autojunk=False)`) and write a separate deletion or insertion for each span that differs. Leave unchanged characters as ordinary runs. Examples: "mean" → "means" is an inserted "s"; "Manger" → "Manager" is an inserted "a"; "your" → "Your" is a deleted "y" and an inserted "Y"; adding a missing opening quote is a one-character insertion.
- **A word replaced by a different word is marked as a whole word** ("Requests" → "Notice", "Lawsuit" → "action", "Related" → "Consolidated"), because character marks inside an unrelated word are unreadable. Corrected words are still marked character by character ("these" → "this" is a deleted "e", an inserted "i", and a deleted "e").
- **Never strike and retype a whole word, phrase, or paragraph to change part of it.** This applies to every edit, including find-and-replace passes.
- **Joining paragraphs:** delete only the paragraph mark (a `w:del` in `w:pPr/w:rPr`), leaving the text in place. Do not delete the following paragraph and re-insert its text.
- **Exception, passages that are rewritten rather than corrected:** when a sentence or passage is substantially rewritten and a character diff would break into many scattered fragments, replace the passage as a whole. When unsure, use the character diff.

## 30. Fill-in blanks go in curly braces (11/3/2026)

Every fill-in blank in a draft (a value not yet known: an amount, a date, a name, a section number, a cite) goes inside curly braces — `{$__}`, `{date}`, `{name}`, `{Section __}`, `{cite}` — never bare underscores or square brackets, so every gap is found by searching for `{` and a blank is never filed by accident. Signature lines are not blanks (§18), and the citation-form blank for an unreported volume or page (`___ F.R.D. ___`) is a citation convention, not a fill-in. Before delivering any draft, search it for `{` and list every remaining blank in the report.

## 31. Numbered paragraphs vs. numbered lists (11/3/2026)

In markdown, `1.` marks a numbered paragraph and `1)` marks a numbered list item. `md2docx.py` applies **Numbered Paragraph** (or a case shell's **Numbered Paragraph AET**) to every `1.` line in a court document — pleadings, declarations, proposed orders, discovery, and case shells — and **Numbered List** to `1)` lines. Memos, letters, deposition outlines, and documents converted without a reference have no Numbered Paragraph style, so `1.` stays Numbered List there. Write declaration paragraphs, discovery definitions and instructions, and other body paragraphs as `1.`; write a short enumerated list inside a brief (relief requested, a list of elements) as `1)`. Word supplies the numbers in both styles, so the typed digits are only markers.

## 32. Word documents carry no links (11/4/2026)

Word documents are letters to be sent and pleadings to be filed; they are drafted for use outside the BartleBot folder and contain no hyperlinks or vault links. Links belong only in the Markdown knowledge-base notes (protocols §20). Drafts meant for Word are written without links; if one slips in, `md2docx.py` keeps only the visible text: `[text](path)` becomes `text`, `[[path|text]]` becomes `text`, `[[path]]` becomes the file name, and an embed `![[file]]` is dropped. A URL the reader needs (a settlement website) is written out as plain text.

## Part B — Letterhead templates

The plugin ships one generic letterhead, `references/templates/Letterhead.dotx`, plus `Fax.dotx`, with firm placeholders (`{Firm Name}`, `{ATTORNEY NAME}`, `{Attorney Email}`, `{Attorney Licensure}`, `{Firm Phone}`, …) and no signature image. `/bartlebot:setup` fills it once per attorney into `_system/templates/<Initials> Letterhead.dotx` (the fill script never overwrites a firm's existing file); a firm may replace any of those with its own letterhead, which may embed the attorney's signature as a PNG in `word/media/image1.png`. Pick the signer's letterhead from `_system/templates/`, copy it, never edit it in place; use the plugin's generic one only when the firm has none, and fill its placeholders.

**Structure.** All three are full letter skeletons: date control ("Publish Date", §24) → Recipient control (continuation header, §28) → `VIA {METHOD}` → `{addressee}` → `Re: {subject}` → `Dear {Name}:` → `{BODY}` → `Sincerely,` → signature image → name → initials → `Enclosure` → `cc:` block. Body Text is Times New Roman 12 pt, justified, 12 pt after, 1.2 line. The fastest correct path is `md2docx.py letter.md out.docx --reference "…/_system/templates/<Initials> Letterhead.dotx" --fill "{METHOD}=EMAIL" --fill "{addressee}=…" --fill "{subject}=…" --fill "{Name}=…"`, then the date-control fill of §24, then fill the Recipient control per §28 — the frame (letterhead boxes, signature image, cc block) is kept and the body replaces `{BODY}` (§15). The letterhead text boxes are Arial (they were the firm's Concourse faces until 11/5/2026; see §34).

**Gotchas when populating programmatically:**

1. `.dotx` cannot be opened by python-docx. Rewrite `[Content_Types].xml`, replacing `wordprocessingml.template.main+xml` with `wordprocessingml.document.main+xml`, then open the copy (md2docx.py does this automatically for `--reference`).
2. (10/15/2026 templates, plugin v4.11.0+) the date is a "Publish Date" content control in both `word/document.xml` and the continuation header, bound to `CoverPageProperties/PublishDate`; there is no `{Date}` token. Fill it per §24. An unfilled control renders as literal `[Publish Date]` (see §12). The v4.0.0–v4.10.0 copies used a plain `{Date}` placeholder in both parts instead — fill both with `--fill`.
3. The attorney block and phone block are floating text boxes (`w:drawing`), not paragraphs — python-docx reports those paragraphs as empty. Expect 3 drawings total in a finished letter: 2 letterhead boxes + 1 signature.
4. `d.paragraphs.index(p)` raises ValueError — Paragraph objects aren't identity-comparable. Walk siblings with `p._p.getnext()` instead.
5. Long letters orphan the `cc:` block onto its own page. Fix by deleting the blank paragraph between `Enclosure` and `cc:`, cutting `Sincerely,` spacing-before from 480 to 240 twips, and adding 120 twips before `cc:`. Verify by converting to PDF with `soffice --headless --convert-to pdf`.
6. Markdown source keeps straight ASCII quotes; convert to curly on the way into Word.
7. First-page bottom margin is 1 inch (§25); do not inherit the 0.5-inch setting from a letter built before 10/14/2026.

**Template history.** 10/15/2026 (plugin v4.11.0): the `{Date}` placeholder replaced by the bound "Publish Date" date control in the body and every continuation header (alias/tag "Publish Date", format "MMMM d, yyyy", `CoverPageProperties/PublishDate`, storeItemID `{55AF091B-3C7A-41E3-B477-F2FDAA23CFDA}`); a stale custom XML date cleared from one letterhead. 10/14/2026: first-page bottom margin set to 1 inch in all three (§25). The 9/8/2026 originals are in `_system/templates/_superseded-2026-10-15/`. 11/2/2026: Recipient content control added to each continuation header (bound to core `category`); prior copies in `_system/templates/_superseded-2026-11-02/`.

## Part C — Tracked-change (redline) editing via XML surgery

- **Character-level marks**: every redline marks only the characters that changed (§29).
- **Self-closing `<w:ins/>`**: when computing whether a text node sits inside a `<w:ins>` block, exclude self-closing `<w:ins .../>` (paragraph-mark insertions in `rPr`) or the depth count breaks and tracked edits silently become direct text replacements. Regex opens with `<w:ins [^>]*[^/]>`.
- **Paragraph-mark ins order**: in an inserted paragraph's `pPr/rPr`, `<w:ins/>` must come BEFORE `<w:rFonts/>` or XSD validation fails.
- **Always add `xml:space="preserve"`** to any `w:t`/`w:delText` with leading/trailing spaces.
- **Verify visually**: render to PDF and view a page containing the edits — text-level "accepted output" checks pass even when markup was silently wrong.
- **Dropbox-synced mounts**: existing synced files often cannot be `rm`'d or overwritten in place from the shell, and `zip` cannot replace a file in place there. Do all unzip/edit/rezip work in `/tmp`, then copy the finished file to the mount (creating new files works).
- **Slice anchors must be tight**: when slicing target text between two anchor strings, a short start anchor can first-match a DIFFERENT section and silently swallow thousands of characters. Cap slice length (assert < ~2,500 chars) and verify the accepted-changes text afterward against a must-have/must-not-have list.
- **Never "clean up" with non-greedy regex across single-line OOXML**: a pattern like `<w:r>(<w:rPr>.*?</w:rPr>)?</w:r>` backtracks across element boundaries and can delete huge spans. Empty run shells are valid OOXML — leave them.
- **Targets spanning multiple w:t nodes in ONE run**: rebuild the run once with all portions, never per-node — per-node rewrites of the same run collide and drop insertions.
- **Recycled pleading templates**: check `word/footer*.xml` for stale footer titles/case numbers from prior matters, and check which footers are active (`evenAndOddHeaders` in settings.xml, `titlePg` in sectPr) before fixing.

## Operational notes

- If the target .docx is open in Word, the save fails with `PermissionError`. Save under a `_v2` suffix and tell the user to close the original.
- OOXML child order matters (Word enforces it; python-docx and LibreOffice do not): e.g., in `rPr`, `w:i` precedes `w:vanish`; style `pPr` spacing has a fixed position. Validate against Word, not LibreOffice, for anything Word-authored.

## 33. Style hierarchy: one place to change the font (11/4/2026)

In every plugin template, Body Text, Numbered Paragraph, and Heading 1 are based on Normal, and each heading level is based on the one above it (Heading 2 on Heading 1, Heading 3 on Heading 2, through Heading 9). A style sets a property only where it differs from its parent, so a font set on Normal carries to Body Text, Numbered Paragraph, and the headings; a font set on Heading 1 carries to the lower headings. When a template is edited or a new one is added, keep this chain, and don't restate a font a style already inherits. Exceptions that set their own font on purpose: the Memorandum headings (Arial; change Heading 1 and the rest follow) and, in the court and discovery templates, Heading 7 (Arial; Headings 8–9 follow it).

## 34. Template fonts: Times New Roman and Arial only (11/5/2026)

Every plugin template uses only Times New Roman and Arial for text, theme fonts included ("change all fonts to Times New Roman and Arial"). No licensed or unusual faces (Equity, Concourse, Copperplate, Tahoma, Calibri, Cambria, Aptos, Arial Unicode MS) and no embedded fonts. The only other fonts are the standard symbol fonts that draw bullets and checkboxes (Symbol, Wingdings, Courier New "o" bullets, MS Gothic and Segoe UI Symbol checkboxes). A template added later follows the same rule.

## 35. Pleading paper: court title no higher than line 8 (11/10/2026)

On line-numbered pleading paper, the court title on the caption page begins on line 8 or lower. After building or converting a caption page, check the line the court title falls on; if the counsel block is short and the title rises above line 8, add blank lines above it.

## 36. Footers: black text, and a rule that clears the case number (11/10/2026)

Footer text is black, never gray. Where a footer has a rule above the document-title line, that paragraph carries 3 pt of space before (`w:spacing w:before="60"`) so the rule does not touch the case-number line above it and exactly 10 pt line spacing (`w:spacing w:before="60" w:line="200" w:lineRule="exact"`). Text inside the footer's `Case No.` and `Title` controls carries its own 10 pt small-caps run formatting (`w:smallCaps`, `w:sz 20`, `w:szCs 20`); the control's own properties do not format its contents (v2.5.1). Every plugin court and discovery template is built this way since v2.5.0; check a firm's own templates and case shells for gray footer runs (`w:color w:val="808080"`) and a rule paragraph with no spacing.

## 37. Cover page unnumbered; text numbered from 1; notice of motion on a new page (11/18/2026)

A caption-only cover page carries no page number. When the text begins on the page after the cover, numbering starts at 1 on that first page of text: decimal, or i for a notice of motion, with arabic numbering restarting at 1 on the memorandum (§16). When the text begins on the caption page itself (declarations, discovery requests and notices, initial disclosures, non-California pleadings and proposed orders), that page keeps its number. Only cover pages go unnumbered.

In a California motion with a notice of motion, the caption page is a cover, and "To All Parties and their Attorneys of Record:" starts on a new page, with no extra space before it. The notice is numbered from i.

Construction:

- Section 1 (the caption) has a default footer, and an even footer, with no PAGE field. The Case No. and title lines stay.
- The text section starts with a `nextPage` section break and carries `w:pgNumType w:start="1"` (`w:fmt="lowerRoman"` for a notice).
- Start the notice with the `nextPage` break, not a `continuous` break plus `w:pageBreakBefore` on the first paragraph. Some renderers number the continuous version wrong (the second page prints "2" instead of "i"); the `nextPage` form is unambiguous in Word too.
- Never make the caption section `continuous` when the text section has a different top margin.

`CA Pleading.dotx` is built this way since v2.7.0: section 1's default and even footers are the footer with no PAGE field (`footer6.xml`), the notice section has no `w:type` (so it starts on a new page) and is `lowerRoman` from 1, and "To All Parties" has no space before. `md2docx.py` uses the same construction whenever it makes a cover. No other plugin court template has a caption-only cover: in the declaration, proposed-order, discovery, and non-California templates the text begins on the caption page. A firm template or case shell built before 11/18/2026 needs the same change when it is next used.

## 38. Counsel blocks, captions, and firm names (11/18/2026)

- **12 pt before each new firm's counsel block.** Wherever one firm's counsel block follows another's (the cover-page counsel block and every signature block), the first line of the added firm's block carries 12 pt of space before (`w:spacing w:before="240"`). On the cover page, "[Additional Counsel on Signature Page]" also carries 12 pt before, follows the last counsel block with no blank paragraph between, and is set at exactly 12 pt line spacing with no space after (§50).
- **Only party names are in all caps in the caption.** "individually and on behalf of all others similarly situated," "Plaintiffs," "v.," and "Defendants." are not capitalized. When filling a caption, replace placeholder text run by run. Do not collapse a caption paragraph into one run, which carries the capitals formatting onto the whole line.
- **Firm names are in small caps in every signature block,** co-counsel's firms included: the `Firm Name` paragraph style, or `w:smallCaps` on the run (§10). Type the firm name in ordinary capitalization ("Co-Counsel Firm PLLC," not "CO-COUNSEL FIRM PLLC") and let the formatting supply the small caps.

## 39. Signature lines with a conformed signature: underlined italic text plus an underlined tab to 6.25" (11/18 and 11/19/2026)

Applies wherever a signature line carries a conformed or typed signature: the `/s/` line at the top of each firm's block in a motion or discovery signature block (co-counsel's included), declarations, proofs and certificates of service, certificates of conference, and any other "/s/" line.

- The line reads `/s/ [Name]` followed by **one tab character**.
- Both the `/s/ [Name]` text and the tab are **italic and underlined**, so the underline runs on past the name as the signature line.
- The paragraph has a **left tab stop at 6.25 inches** (`w:tab w:val="left" w:pos="9000"`), which is where the underline ends. One tab only: never several default-stop tabs, never underlined spaces, never underscore characters (§18).
- **In a counsel block** the line is `Dated: {date}`, a tab, "By:" in roman at 3.25", a tab, then the underlined italic `/s/ [Name]` and tab at 3.5" (§§9, 22); the paragraph is exactly 15 pt.
- **Outside a counsel block** (declarations, proofs of service, certificates) the block is indented 3.5 inches (`w:ind w:left="5040"`), so the line spans 3.5" to 6.25"; first-line indent 0; single-spaced (`w:line="240"`) or the exact 15 pt of §18. The printed name goes on the next line, same indent, roman, not underlined. A declaration's `Dated: {date}` sits at the margin on the same line, followed by a plain tab to a stop at 3.5".
- **Signed by hand:** the same construction with the name omitted, an underlined italic tab from the 3.5" stop to the 6.25" stop.

This replaces the earlier description of the stop as "a fixed stop at the right margin" (§§4, 9, 18, 22) and the older 35-underscore instruction for declaration signature lines. Every plugin court and discovery template is built this way since v2.7.0: the stop is 9000 in each `Dated: … By: /s/` line, and the declaration, certificate-of-service, and certificate-of-conference lines, which used several default tabs, underlined spaces, or a stop at the right margin, are one underlined italic tab to 9000 with the block at 3.5". A firm's own templates in `_system/templates/` and its case shells are conformed when next used.

## 40. "Attorneys for . . ." line: not Keep with next (11/18/2026)

Page breaks may fall between signature blocks, never within one firm's block. The "Attorneys for . . ." (or "Counsel for . . .") line under a signature block is the end of that block: it has **Keep with next off** and the line above it keeps with next, so the line stays with its firm's block but the next firm's block, or whatever follows, can start on a new page. The same applies to the last line of a firm's block followed by another firm, and to any empty spacer paragraph between firms (Keep with next off).

A `Signature Block` style often has Keep with next on, so each of these lines inherits it unless it is turned off on the paragraph itself. Set it explicitly: `<w:keepNext w:val="0"/>` on the "Attorneys for" line, the last line of a firm followed by another firm, and each spacer; `<w:keepNext/>` on the line above the "Attorneys for" line. Do this whenever a signature block is built or cloned, in each signing party's block in a joint filing. Every plugin court and discovery template carries these settings since v2.7.0, and `md2docx.py` sets them on the frame's signature blocks at each conversion of a court document.

**The "Respectfully submitted," line and the block itself (11/24/2026).** The "Dated: … Respectfully submitted," line has **Keep with next on** (`<w:keepNext/>` on the paragraph), so it never separates from the signature block below it. The `Signature Block` paragraph style has **Keep lines together on** (`<w:keepLines/>` in the style), so a block built of line breaks inside one paragraph does not split across a page. The plugin's pleading, declaration, proposed-order, and answer templates carry both since v2.10.0; the discovery templates are unchanged.

## 41. Filling a shell's `{BODY}` placeholder: keep the page break on the first paragraph only (11/19/2026)

In a shell whose caption page is a cover, the first paragraph of text after the caption may carry **Page Break Before** so the text starts on the page after the caption page: "To All Parties and their Attorneys of Record:" in a firm's older California pleading template, `{BODY}` in a case pleading shell, the "I, {Declarant}, hereby declare as follows:" paragraph in a declaration shell. Do not remove it.

When a body of several paragraphs is built by cloning the `{BODY}` paragraph, the clone copies `w:pageBreakBefore` into every paragraph. Two failures have followed from this: a proof of service with a page break before each of its 37 paragraphs, and, after the over-correction of stripping the property everywhere, a notice whose text ran on from the caption page. **Rule: the first body paragraph keeps `w:pageBreakBefore`; strip it from every clone.** After building, count `w:pageBreakBefore` in `word/document.xml`; the count should equal the number of intended page breaks, normally one. `md2docx.py` follows the rule when it replaces `{BODY}`: a page break on the placeholder moves to the first converted paragraph and to no other.

Case-shell captions (11/19/2026, from one case's shells): no 12 pt space before the "Case No." paragraph, and no empty paragraph above the document title in the right-hand caption box. The plugin's California templates have a different caption layout and keep their own spacing.

## 42. Answers: numbered paragraphs and ordinal affirmative-defense headings (11/25/2026)

An answer is built from `Answer.dotx` (paragraph-by-paragraph responses) or `Answer - Texas.dotx` (general denial, verified denials, affirmative defenses), edited in place. Every paragraph of the answer proper is in the Numbered Paragraph style, numbered continuously under section headings in the Answer Heading style. Each affirmative defense has its own heading in the Affirmative Defense style, which prints "FIRST AFFIRMATIVE DEFENSE," "SECOND AFFIRMATIVE DEFENSE," and so on automatically; type only "Affirmative Defense" and never the ordinal, so adding, deleting, or moving a defense renumbers the rest. The text under each defense heading is Body Text, unnumbered. A case shell that lacks the two styles takes them, and the ordinal list, from the template. The style has no left or right indent; in a shell where it is based on Section Title or Title, set the right indent to 0.

- **Styles.** `Answer Heading` (`AnswerHeading`): based on Heading 1 with the numbering removed (`numId 0`), next style Numbered Paragraph; the centered, bold, all-caps section heading without an outline number. `Affirmative Defense` (`AffirmativeDefense`): based on Answer Heading, outline level 2, next style Body Text, linked to its own single-level list.
- **The list.** One `w:abstractNum` with `numFmt ordinalText`, `lvlText "%1"`, `suff space`, `pStyle AffirmativeDefense`, indent `left=0 firstLine=0`, and bold, all-caps run properties; one `w:num` points to it and is named in the style's `numPr`. Word supplies "FIRST," "SECOND," and so on.
- **Neither template is a `{BODY}` frame.** Every optional sentence or section is in curly braces (§30): delete it or replace it. An answer is drafted in the template, not converted from markdown; `md2docx.py` has no marker for a defense heading.
- **`Answer.dotx`**: opening sentence; a drafting note to delete; a heading repeated from the complaint; four Numbered Paragraph model responses (admitted; denied; admitted in part; lacks knowledge); response to the prayer for relief; "Affirmative Defenses" with a lead-in sentence and three defense headings, each followed by a Body Text paragraph; "Prayer"; jury demand. The Title property is "Defendant {Name}’s Answer and Affirmative Defenses." The signature block reads "Attorneys for Defendant{s}."
- **`Answer - Texas.dotx`**: caption "In the District Court of {County} County, Texas / {Number} Judicial District," with no class language after the plaintiff's name; "General Denial" (Rule 92); verified denials (Rule 93); specific denial of conditions precedent (Rule 54); "Affirmative Defenses" (Rule 94) with the same three headings; "Prayer"; a certificate of service under Rule 21a with braces for the person served and the method. The Title property is "Defendant {Name}’s Original Answer and Affirmative Defenses." In the counsel block each attorney's name is followed by "State Bar No." and the number; `fill_firm_templates.py` fills it from the People table's `TX` admission.

## 43. Court-paper line spacing is a firm setting (12/4/2026; `template` revised 12/10/2026)

Text in court papers is exactly 24 pt by default (§22). Line spacing varies by firm and by lawyer, so the firm chooses it once, in `_system/firm-settings.md` under `word.court_line_spacing`, and every conversion passes it to the script as `--court-spacing`.

- **`exact`** (the default, and the value when the key is missing). The converter applies the house spacing: Body Text and the other 24-pt styles at exactly 24 pt (`w:line="480" w:lineRule="exact"`).
- **`double`**. The same, except that on papers without line numbers every paragraph style set to exactly 24 pt becomes Word's "Double" (`w:line="480" w:lineRule="auto"`). Styles at other spacings (18-pt headings, block quotes, signature lines) are unchanged.
- **`template`**. The converter leaves the paragraph spacing, indents, and alignment of the firm's own court templates as it finds them, and still applies the font rule (§2). A firm that wants its own heading, title, or signature-block spacing sets this and edits its templates in `_system/templates/`. A style the template lacks takes its spacing from the template, never from the letter values in §48: a list or Flush Body Text follows the template's Body Text with nothing added, and a heading takes the line spacing and the space before and after of the nearest heading the template defines (Heading 4 for a missing Heading 5). The converter names each style it created this way; to set a style's values yourself, add the style to the template.

Line-numbered pleading paper (the California templates and shells built from them) stays at exactly 24 pt under every setting, `template` included, so each line sits beside its number; the converter says so when it sets `template` aside. On papers without line numbers, under `double` or `template`, the Body Text check in §22 and the shell audit compare a shell with the firm's setting, not with exactly 24 pt. Follow the same setting when filling a shell by hand.

## 44. Copy (cc:) lines (12/4/2026)

Before producing a letter or memo, ask who gets a copy, unless the user has said or the template names its copy recipients. Fill `{cc}` with the names. If no one gets a copy, the cc: line is removed, never left empty: `--fill "{cc}="` deletes the paragraph that holds `{cc}`. When removing it by hand, delete the whole paragraph, and one of the empty paragraphs around it if that leaves two in a row.

## 45. Lists: definitions and restarts (12/4/2026)

- Every list style prints its marker. When a reference's Bulleted List, Numbered List, or ABC List style has no list definition, the converter adds one (a bullet; `1.`; `a.`) and names it in the style. A style that already has numbering keeps the template's.
- A numbered or lettered list that starts again at 1 or a. in the markdown restarts in Word: its paragraphs carry their own `w:num` with a `w:startOverride` of 1. A list resumed at a later number continues the list before it.
- Numbered Paragraph numbers continuously and is never restarted (§31).
- When building a list by hand in a shell, restart it the same way (right-click the number, Restart at 1). Never type the number.

## 46. Court papers are checked page by page before delivery (12/4/2026)

Before a pleading, motion, brief, declaration, proposed order, discovery paper, or notice is delivered, every page is looked at as a page (a PDF rendering), not sampled and not judged from the XML alone. The check covers headings, signature blocks and certificates, tables, lists, stray spaces and marks, and page breaks; Step 3A of the convert-to-word skill has the list. What the rendering cannot show (line-numbered pleading paper in LibreOffice) is checked in the XML and reported to the user as not checked on the page.

## 47. The last paragraph stays with the signature block (12/4/2026)

A signature block never starts a page alone. When a court paper is converted into a frame whose signature section follows the body ("Dated: … Respectfully submitted," a declaration's "I declare under penalty of perjury," a `/s/` or "By:" line), the converter sets Keep with next on the last body paragraph, so at least that paragraph moves to the next page with the block. When filling a shell by hand, set Keep with next on the last paragraph of text the same way. Letters, faxes, memos, and outlines are not changed.

## 48. Letters, faxes, and memos: styles the template lacks (12/4/2026)

A correspondence template keeps its own spacing (§15). When it lacks a style the converted text needs, the new style follows the template, never the pleading values: a missing Body Text takes the template's Normal style, and a missing Flush Body Text, Bulleted List, Numbered List, or ABC List is based on the template's Body Text, with 6 pt after each list item. The Bulleted List is the exception (12/31/2026): in letters, faxes, and memos too, whether the template defines it or not, it is exactly 18 pt, 6 pt after, with a 0.5" right indent (§22). (`Fax.dotx` defines no Body Text; before this rule its text came out at the pleading's exactly 24 pt.)

## 49. California state-court written discovery (12/8/2026)

Applies to `CA Written Discovery.dotx` and any case shell built from it.

- **Requests number themselves.** Production requests are in the **RFP** style ("REQUEST FOR PRODUCTION NO. 1:"), special interrogatories in **Rog** ("SPECIAL INTERROGATORY NO. 1:"), and admissions in **RFA** ("REQUEST FOR ADMISSION NO. 1:"). Never type the label or the number. Each request is followed by one empty paragraph in **Response - RFP**, **Response - Rog**, or **Response - RFA**, which prints `RESPONSE:` and nothing more; `discovery_styles.py` adds it. Keep the label short: Word cuts a list-level label off at about 31 characters.
- **Numbers in the markdown draft are working labels only.** They are dropped at conversion (`discovery_styles.py`), so a set that was cut or reordered still comes out numbered consecutively. Check every typed cross-reference to another request after conversion.
- **Definitions and instructions** are in Numbered Paragraph. Section headings ("Definitions," "Instructions," "Requests for Production of Documents") are in Title, centered and unnumbered.
- **Opening lines.** "PROPOUNDING PARTY," "RESPONDING PARTY," and "SET NO." each on its own line, flush left, before the opening paragraph.

## 50. Cover page: the "[Additional Counsel on Signature Page]" line (12/18/2026)

On the cover page of a pleading or declaration, the "[Additional Counsel on Signature Page]" line follows the last line of the last counsel block directly, with no blank paragraph between them. The line is set at exactly 12 pt line spacing with 12 pt before and no space after (`w:spacing w:before="240" w:after="0" w:line="240" w:lineRule="exact"`). This applies to every case shell that carries the line; check it when creating a shell and after filling one. `md2docx.py` checks for the line on every conversion: it removes an empty paragraph before the line, sets the spacing, and says what it changed. It warns, and leaves the paragraph, when the paragraph before the line is blank but cannot be removed (it holds a section break, a field, or a bookmark).

## 51. Declarant "Dated:" signature line at exactly 15 pt (12/18/2026)

In a declaration, the "Dated: {tab} ____________" signature line is set at exactly 15 pt line spacing (`w:line="300" w:lineRule="exact"`), per §18, including in a case shell whose signature line was built before §18 and still uses underscore characters. Do not leave that line at Body Text's 24 pt. When a conversion leaves a frame's own underscore "Dated:" line in place, `md2docx.py` sets that paragraph to exactly 15 pt and says so. The line is still drawn with underscores until the shell is rebuilt with an underlined tab (§18).

## 52. Written discovery outside California: section headings and numbering (12/28/2026)

Applies to `Written Discovery.dotx` and any case shell built from it: requests for production, interrogatories, and requests for admission outside California. The California state, `- CAND`, and `- CACD` discovery templates are unchanged.

- "Definitions," "Instructions," and the heading over the requests ("Requests for Production," "Interrogatories," "Requests for Admission") are in the **Section Title** style, not Heading 2.
- The **Section Title** style is **bold** (Times New Roman with bold turned on in the style). It starts a new page, so the definitions, the instructions, and the requests each begin one.
- Paragraph numbering **restarts at 1** under "Instructions." It does not continue from "Definitions."

To restart the numbering, give each paragraph under "Instructions" its own `w:num` on the Numbered Paragraph list, with a `w:startOverride` of 1, and a direct indent of `w:left="0" w:firstLine="720"`. Without the direct indent, the list level's own indent can override the style's. In `Written Discovery.dotx` the instructions already carry both; a paragraph added there copies them from the paragraph beside it.
