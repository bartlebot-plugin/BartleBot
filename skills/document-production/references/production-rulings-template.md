# Production rulings: {Case Name}

*Kept in the case's `work-product/` folder as `production-rulings.md`. The document-production skill reads this file before proposing anything and adds to it as the attorney rules. The gate reads the "Cleared for production" section by its heading; do not rename that heading.*

## The production

- Requests answered: {the set of requests and the date served}
- Governing terms: {protective order; ESI protocol or agreed format; clawback order or agreement, with the rule relied on}
- Bates prefix and starting number: {prefix, number}
- Confidentiality designations in use: {none | the designations the protective order allows}
- Attorney(s) whose decisions are recorded: {names, as listed in the production settings}

## Standing choices

- What is responsive: {the attorney's working definition for this set of requests}
- Families: {produce the whole family when any member is responsive, less what is withheld | the attorney's other rule}
- Duplicates: {produce once | produce each copy}
- Privilege terms the gate searches for, beyond "attorney-client" and "work product": {terms, or none}
- Counsel names, addresses, and domains: {the list in the settings, and who supplied it}
- Communications excused from itemized logging: {post-complaint communications with litigation counsel, if the governing order allows | none}

## Cleared for production

Each line is one document the gate stopped and the attorney has cleared: its number, the reason, the attorney's name, and the date. The script writes these lines when it records a clearance the attorney typed in the decision sheet. Do not add a line by hand; a clearance counts only when the script has recorded it.

- {DOC-000000}: {reason} ({initials}, {date})

## Decisions by batch

Newest first: the date, how the attorney gave the decisions, and the count by action. The decisions themselves are in the decision sheet.

- {date}: {how given}; {counts}

## Sign-off

The attorney's sign-off before the build, in the attorney's own words, with the date: the number of documents and pages to be produced, the Bates range, and the number withheld.

- {date} ({attorney}): {sign-off}

## Open questions for the attorney

- {question} ({document numbers})
