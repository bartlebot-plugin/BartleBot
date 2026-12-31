---
name: discovery-draft
description: Generate drafts of written discovery to be propounded on opposing parties. Creates requests for production, interrogatories, and/or requests for admission as appropriate for the specified party and topics. Use when preparing offensive discovery.
argument-hint: '<party to receive discovery and topics to cover, e.g. "RFPs to Defendant Acme re tracking pixel implementation and patient data">'
---

# Discovery Draft Command

**Plugin file paths.** When this skill loads, it shows its base directory. The plugin root is two levels above it (`../..`). A plugin-level path in this file, such as `references/templates/` or `references/brief-writing/`, starts at the plugin root; another skill's files are at `../<skill-name>/`. "Conventions §N" means `../convert-to-word/references/word-document-conventions.md`: open that file directly, find the sections for the document type in its Contents table, and read each cited section in full.

Generate written discovery requests to propound on the specified party.

The user's instructions for this run are in the request that invoked this skill. When the skill is typed as a command, they appear after this file as ARGUMENTS.

## Team Mode

When `_system/firm-settings.md` sets `team.mode: team`, run the team-mode skill's "Before Any Write" check for the case before updating `05-discovery-status.md` or adding tasks. If the user is not the case's acting manager, queue each case-file update and document filing instead, add calendar entries and tasks only after the duplicate check with a NOTICE, and tell the user what was queued and who will apply it. The drafts are new files and are written as usual. Solo mode: no change.

## Step 1: Gather Context

1. **Identify the target party** from the user's instructions.
2. **Identify the topics** to be covered.
3. **Load case analysis files** — Review master summary, claims and elements, legal issues, and discovery status to understand what information is needed and what has already been obtained.
4. **Check existing discovery** — Review any prior discovery requests and responses to avoid duplication and to follow up on incomplete responses. Compare the new requests against the text of the requests already served (the served sets, or the other side's responses, which quote them) and tell the user which topics are already covered. If the served sets are not in the case file, say so and ask for them before drafting requests that may repeat them. Do not add a request on a topic the served sets already cover: a topic already asked belongs in a follow-up letter to opposing counsel (the discovery-meet-and-confer-letter skill), not in a new request.
5. **Determine applicable rules** — the forum's discovery rules, local rules, and any scheduling or case-management order (case's `court-procedures/` folder, `_system/protocols.md`, `_references/`; research or ask if missing). Examples:
   - E.g., California state: CCP §§ 2030.010-2030.410 (interrogatories), 2031.010-2031.510 (RFPs), 2033.010-2033.420 (RFAs)
   - E.g., federal: FRCP Rules 33, 34, 36
   - Note numerical limits (e.g., 25 interrogatories in federal court, 35 specially prepared interrogatories in California state court, or the limit set by the forum's rules or a discovery-level order, as in Texas) and whether a declaration, stipulation, or leave is needed to exceed them

## Step 2: Determine Discovery Types

Based on the topics and stage of litigation, recommend which types of discovery to propound:

- **Requests for Production (RFPs)**: For documents, ESI, tangible things. Best for obtaining evidence.
- **Interrogatories**: For identifying facts, witnesses, contentions, and legal theories. Best for pinning down the other side's position.
- **Requests for Admission (RFAs)**: For establishing undisputed facts and authenticating documents. Best for narrowing issues and setting up summary judgment.

Present the recommended discovery types to the user and confirm before drafting.

## Step 3: Draft Discovery Requests

### General Drafting Principles

1. **Definitions section**: Include standard definitions (e.g., "DOCUMENT," "COMMUNICATION," "YOU/YOUR," "RELATING TO") and case-specific defined terms.
2. **Instructions section**: Include standard instructions (e.g., duty to supplement, manner of production, privilege log requirements).
3. **Time period**: Define the relevant time period based on the class period or relevant events.
4. **Scope**: Draft requests broad enough to capture relevant information but specific enough to be enforceable.
5. **Track the elements**: Ensure discovery requests map to the elements of each cause of action and any affirmative defenses.

### For Requests for Production:
- Organize by topic, not by document type
- Use "all DOCUMENTS RELATING TO" formulation
- Include ESI-specific requests where appropriate (metadata, native format)
- Request both internal and external communications
- Include requests for policies, procedures, and training materials

### For Interrogatories:
- Use contention interrogatories strategically to pin down legal theories
- Include identification interrogatories (persons with knowledge, documents relied upon)
- Ask about facts supporting affirmative defenses
- Stay within numerical limits or prepare a declaration for exceeding them

### For Requests for Admission:
- Target undisputed facts that support your claims
- Request authentication of key documents
- Requests may seek the application of law to fact (e.g., Fed. R. Civ. P. 36(a)(1)(A); CCP § 2033.010), e.g., "Admit that [party] did not obtain [plaintiff]'s written authorization before disclosing the information." Avoid pure conclusions of law, which are objectionable
- Draft carefully — a denied RFA can become a basis for cost-shifting if later proven true

## Step 4: Class Action Considerations

When drafting discovery for class action cases:
- Request information about all class members, not just named plaintiffs
- Seek company-wide policies and practices
- Request data in formats suitable for class-wide analysis
- Include requests about uniformity of practices across locations/time periods
- Request information relevant to typicality, commonality, and adequacy

## Step 5: Save and Deliver

1. Save each discovery set as a separate Markdown file in the case working directory:
   - `YYYY-MM-DD_RFPs_Set[#]_to_[Party].md`
   - `YYYY-MM-DD_Interrogatories_Set[#]_to_[Party].md`
   - `YYYY-MM-DD_RFAs_Set[#]_to_[Party].md`

2. **Word version (on request, or once the requests are approved).** Convert with the convert-to-word skill using the discovery templates (firm copies in `_system/templates/` first, the plugin's `references/templates/` second) — `Written Discovery - CAND.dotx` for N.D., E.D., or S.D. Cal. (change the court name in the caption), `Written Discovery - CACD.dotx` for C.D. Cal. (14 pt; both line-numbered), `Written Discovery.dotx` for any other federal court (caption placeholders `{Insert}`/`{State}`) and for state courts outside California (rebuild the caption and rule references to the forum); California state-court discovery uses `CA Written Discovery.dotx` (`{BODY}` takes the definitions, any instructions, and the requests; fill the propounding and responding parties, the set number, and the bracketed alternative in the opening paragraph). In every discovery template the requests are numbered by the RFP, Rog, and RFA styles, never by typed numbers: after `md2docx.py`, run `scripts/discovery_styles.py` from the convert-to-word skill on the `.docx`, which also adds a `RESPONSE:` line after each request, then correct by hand each typed cross-reference it lists. Draft sets may be cut and reordered freely in markdown; do not renumber them there. The template is a frame: caption, Definitions and Instructions, counsel block, and certificate of service are kept and the markdown requests drop in at `{BODY}`, under the heading over the requests (`Written Discovery.dotx`) or the repeated title (`- CAND`, `- CACD`), so the markdown file holds only the requests themselves (and any case-specific definitions to append). In the non-California templates the requests are written in the `RFP` and `Rog` styles, which number themselves ("REQUEST No. 1:", "INTERROGATORY No. 1:") — never type the number — and each request is followed by a `Response - RFP` / `Response - Rog` paragraph; instructions and definitions use `Numbered Paragraph` (conventions §23). In `Written Discovery.dotx`, "Definitions," "Instructions," and the heading over the requests are in the bold `Section Title` style, and the numbering restarts at 1 under "Instructions" (conventions §52); fill `{Requests for Production/Interrogatories/Requests for Admission}` with the heading that fits the set. Pass `--case-no` and `--title` (e.g. `"Plaintiff's First Set of Requests for Production to Defendant Acme"`) and `--fill` for `{Defendant}`, `{Attorneys}`, `{Name}`, `{Rule(s)}`, `{Requests/Interrogatories}`, `{Short Name}`, `{Full Name}`, `{start date}`, `{Signing Date}`, `{Service Date}`, and the caption placeholders; resolve every placeholder the script reports open. Once the `.docx` exists, apply the docx-canonical rule (convert-to-word skill, Step 5).

3. Present the user with a summary of:
   - Number and type of requests drafted
   - Key topics covered
   - Any numerical limit issues
   - Suggestions for additional discovery that might be useful

## When Their Responses Come In

When the other side serves responses to these requests, use `/bartlebot:discovery-meet-and-confer-letter` to raise deficiencies; it computes the forum's motion deadline (e.g., 45 days in California state court) and meets the forum's conferral rule.
