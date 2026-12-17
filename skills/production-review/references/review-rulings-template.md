# Review rulings: {Case Name}, {name of the document set}

*Kept in the case's `work-product/` folder as `review-rulings.md`. The production-review skill reads this file before coding anything and adds to it after every batch. Case-specific rulings live here, never in the skill. Use this template when the skill reviews a whole set from a folder; use the hot-document template when it takes a second pass over documents a platform already holds.*

## The set

- What it is and who produced or collected it: {for example, the defendant's first production; documents the client gathered}
- How it arrived: {a folder of PDFs; screenshots sent by text; email files}
- Numbers: {the producing party's Bates numbers | none, so the review's control numbers (DOC-000001 and up) are used and recorded in register.csv}
- What is missing or unread: {email files not yet converted; native files; anything the attorney knows was withheld}

## Codes

- **Relevant:** {the attorney's definition. Default: bears on a claim or defense still in the case.}
- **Not relevant:** {default: everything else, with the reason stated in the basis column}
- **Hot (flag):** {default: a document the team would cite in the proof outline or use as a deposition or trial exhibit}
- **Possibly privileged (flag):** the other side appears to have produced a privileged or work-product document, or a client-collected document appears to be a communication with counsel. The reviewer stops reading at the point it becomes apparent, does not quote or summarize the document, and tells the attorney at once. The attorney decides what the rules of professional conduct and any clawback order require. {Name the order or agreement that governs, if one exists.}

## Tags

Tags are listed in the settings file so that each is always spelled the same way. Add a tag here and there before using it.

- Issue tags: {tag: what it covers}
- Witness tags: a witness tag marks a document to use as an exhibit with that witness, at deposition or trial. {witness: role}

## What is in the case, and what is out

- In: {claims, parties, classes, or subclasses still at issue}
- Out: {what has been dismissed, settled, or not certified}

## Standing choices for this review

- Time zone for email and message times: {zone, and why}
- Counsel list for the email screen: {the addresses, domains, or names in the settings' `counsel_addresses`, and who supplied them}
- Messages the screen set aside: {how many, and the attorney's decision: leave aside | release the attachments only (`counsel_release`: `attachments`), decided before the set is numbered}
- Clearing for production: a document with a privilege caution or the Possibly privileged flag is not produced until the attorney clears it here, by number: {numbers cleared, who, date}
- Undated documents: {leave undated | date from the file name, and say so in the date basis}
- Screenshots of messages: read from the image; record who sent each message only when the image shows it
- Title length: {80 characters unless the attorney says otherwise}
- Batch size: {30 to 60 documents, with a pause after each}

## Rulings

Newest first. Each ruling names who made it, the date, and the documents that prompted it. When a later ruling changes an earlier one, say so in both places; do not recode earlier documents silently.

- {date} ({attorney}): {ruling} ({document numbers})

## Open questions for the attorney

- {question} ({document numbers})

## Not to be raised again

{Issues the attorney has said were already resolved.}
