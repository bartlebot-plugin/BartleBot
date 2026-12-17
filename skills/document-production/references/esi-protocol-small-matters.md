# Form ESI protocol for small matters

*A starting draft for the attorney, not a finished stipulation. It is written for a federal civil case with a modest volume of documents, where neither side needs single-page images or a hosted platform. Every bracketed item is a choice or a fact to fill in. Check each rule cited, the court's local rules, and the judge's standing orders before proposing it; nothing here has been checked against a particular court's requirements. {verify}*

*The provisions were chosen so that a production can be made, and received, with ordinary PDF software and a spreadsheet. Convert to Word with the firm's pleading shell and caption before use.*

---

## Stipulation and [Proposed] Order Regarding the Production of Documents and Electronically Stored Information

{Party A} and {Party B} (the "Parties") stipulate as follows, subject to the Court's approval.

## Purpose and Scope

This Order governs the form in which the Parties produce documents and electronically stored information ("ESI") in this action. It does not enlarge or limit the scope of discovery under Federal Rule of Civil Procedure 26(b)(1), and it does not waive any objection to a discovery request. The Parties will cooperate in good faith, and they may modify any provision by written agreement without leave of Court.

## Proportionality

The Parties agree that the volume of documents in this action is modest and that the procedures below are proportional to the needs of the case. Neither Party is required to retain an electronic-discovery vendor or to use a hosted review platform. A Party that believes a particular source or request calls for a different procedure will raise it with the other Party before seeking relief.

## Preservation

Each Party has taken reasonable steps to preserve documents and ESI relevant to the claims and defenses, including {email accounts, text messages, and other sources identified by the Parties}. A Party need not preserve {deleted or fragmented data recoverable only by forensic means; backup media that substantially duplicate more accessible sources}.

## Form of Production

**Documents and email.** Documents, including email, will be produced as text-searchable PDF files, one file for each document. Single-page image files are not required.

**Native files.** Spreadsheets, audio files, and video files will be produced in native form, each with a one-page PDF placeholder stating that the file was produced natively. A Party may request the native form of any other document on a showing of particular need, and the request will not be unreasonably refused.

**Messages and screenshots.** Text messages and other messages may be produced as images or PDF files of the messages as they appear on the device, with the device or account identified, when the underlying data is not reasonably available in another form. On request, the producing Party will identify, to the extent it reasonably can, the participants and the date range of a produced exchange.

**Paper.** Paper documents will be scanned and produced as text-searchable PDF files, each document as a separate file.

**Color.** A document will be produced in color when color is needed to understand it.

## Numbering and Designations

Each page will bear a unique production number, with a prefix identifying the producing Party, in the lower right corner. Each file will be named for the production number of its first page. A confidentiality designation under the Protective Order, if any, will appear in the lower left corner. Neither stamp will obscure any part of the document. The producing Party will identify any gap in its numbering.

## Families

An email and its attachments will be produced together, the email first and each attachment immediately after it. If any part of a family is responsive, the whole family will be produced, except for a part withheld or redacted as privileged or otherwise protected.

## Information Produced with the Documents

Each production will include a delimited text file (CSV, UTF-8), with one row for each document, containing the following fields to the extent the information exists and is reasonably available: beginning and ending production numbers; the beginning and ending production numbers of the document's family; custodian or source; for email, the author, recipients, copyees, blind copyees, subject, and date and time sent; file name; file extension; page count; whether the document is redacted; any confidentiality designation; and the path to any native file and to the document's text file. A Party is not required to create information that does not exist.

Each production will also include a text file for each document containing its extracted or recognized text. For a redacted document, the text file will not contain the redacted text.

{Optional, if a Party's software requires it: The producing Party will also provide a Concordance-format data file and an Opticon-format cross-reference file.}

## Dates and Times

All dates and times in the delimited text file will be stated in {Coordinated Universal Time (UTC)}, and the file will say so.

## Duplicates

A Party may produce a single copy of documents that are exact duplicates, as determined by hash value, and will identify each custodian or source from which a copy was collected. An attachment will not be withheld as a duplicate of a stand-alone document.

## Redactions

A Party may redact information that is privileged or otherwise protected, and {the personal identifiers listed in Federal Rule of Civil Procedure 5.2(a); other categories the Parties agree on}. Each redaction will be made so that the redacted information cannot be recovered from the produced file, and will be labeled on its face with the reason where space permits. The delimited text file will identify each redacted document.

## Privilege Logs

A Party that withholds a document as privileged or protected will describe it as Federal Rule of Civil Procedure 26(b)(5)(A) requires, in a log served within {30} days after the production from which it was withheld. The log will state, for each document, its date, author, recipients, type, the privilege or protection claimed, and a description sufficient to assess the claim without revealing the protected information.

The following need not be logged: {communications between a Party and its litigation counsel in this action, and the work product of that counsel, created on or after the date the complaint was filed}. A document produced with a redaction for privilege need not be logged if the reason for the redaction appears on its face and its unredacted information is otherwise produced.

## Protection Against Waiver

Under Federal Rule of Evidence 502(d), the production of a privileged or protected document in this action, whether inadvertent or not, is not a waiver of the privilege or protection in this action or in any other federal or state proceeding. A Party that learns it has produced such a document may give written notice, and the receiving Party will then follow Federal Rule of Civil Procedure 26(b)(5)(B). Nothing in this Order limits a Party's right to review documents for privilege before producing them.

## Delivery

Productions will be delivered by {secure file transfer}, in a single compressed file named to identify the producing Party, the date, and the volume. A cover letter or email will state the range of production numbers. Any password will be sent separately.

## Documents from Non-Parties

A Party that serves a subpoena for documents will provide a copy of this Order with it and request production in this form. The Party will provide the other Party with a copy of what it receives, in the form received, within {7} days.

## Disputes

The Parties will confer in good faith before bringing a dispute about this Order to the Court, and will follow {the Court's procedure for discovery disputes}.

IT IS SO STIPULATED.

{Signature blocks}

IT IS SO ORDERED.

{Date and judge's signature line}

---

## Notes for the attorney (not part of the stipulation)

- **Why these terms.** PDFs with a CSV can be made and read without a platform; one stated time zone avoids disputes about when a message was sent; production numbers as file names let either side find a page; the Rule 502(d) paragraph is the main protection if a privileged document is produced by mistake.
- **Privilege-log method and the Rule 26(f) conference.** Amendments to the Federal Rules of Civil Procedure that took effect December 1, 2025 direct the parties to discuss, at the Rule 26(f) conference, the timing and method for complying with Rule 26(b)(5)(A), and allow the scheduling order to address it. Raise the Privilege Logs section of this form at that conference. {verify against the current text of Rules 26(f)(3)(D) and 16(b)(3)(B)(iv); this note rests on a secondary source}
- **What was checked.** On 12/16/2026 the text of Federal Rule of Evidence 502(d) and the requirement of Rule 26(b)(5)(A) were compared with published copies of the rules. Rules 26(b)(1), 26(b)(5)(B), and 5.2(a) were cited from memory and not checked. No local rule or model order was consulted.
- **What to check first.** The court's local rules and model ESI orders, if any; the judge's standing order on discovery; whether a protective order exists or is needed; whether the other side's software needs the optional load files.
- **State court.** Federal Rule of Evidence 502(d) binds other federal and state proceedings only when a federal court enters the order. In a state case, replace that paragraph with the forum's clawback rule or an agreement, and replace each federal rule cited with the state's. {verify for the forum}
- **Screenshots.** The messages paragraph accepts what clients usually have. If the other side holds the underlying data in a better form, ask for it in that form.
- **Volume.** If the case turns out to involve many thousands of documents, this form is too light; negotiate search methods, custodians, and a fuller metadata list.
