## The problem, in my words

The council already has a payment system. The problem happens before an invoice gets there: staff have to read documents, retype details and spot mistakes while handling a large volume of work. A duplicate or incorrect amount can slip through that process.

InvoiceGuard focuses on that review step. It puts the extracted details in front of the clerk and explains anything that needs attention. Passing the checks does not authorize payment; the clerk still needs to compare the result with the original invoice.

## Questions I'd ask the council

Before relying on this in day-to-day work, I'd want to understand how the previous duplicate payment happened, which invoice fields are mandatory, and whether the tool can check against payment history. I'd also ask for representative invoices, the applicable tax and rounding rules, and permission requirements for processing documents with an AI service.

These questions have not been sent, and no customer answers have been received. The [questions and assumptions note](QUESTIONS.md) records each question, why it matters and the assumption used in the meantime.

## Assumptions I made

For this version, invoices are English-language PDFs with positive amounts. The rounding policy covers GBP, EUR, USD and INR, with line amounts rounded to two decimal places using half-up rounding. Credit notes, discounts and more complex tax arrangements need further work.

The tool only knows about documents uploaded to its own local database. An identical file, or a matching supplier name and invoice number, is treated as a possible duplicate. That does not prove that either invoice has been paid.

When information is missing or extraction fails, the document needs review. The tool should not fill in a plausible value just to produce a complete-looking result.

## The solution and approach

The workflow starts with a PDF upload. InvoiceGuard reads any text already in the document and uses local OCR when a page appears to be scanned. It then tries to turn that text into invoice fields that the clerk can inspect.

The checks are kept separate from extraction. They compare each line's quantity and unit price with its amount, add up the lines, compare subtotal plus tax with the total, and look for earlier matching uploads. Correctly reading an invoice does not mean the invoice itself is correct. A wrong printed total should be flagged, not silently repaired.

The result screen shows the extracted fields alongside specific warnings. The clerk can enter missing details or correct invoice fields and line items, explain the change, and rerun the checks. Each correction keeps the previous result in a dated history. Stale edits are rejected rather than overwriting newer corrections. The clerk can open the original PDF from the same screen and compare it with the result. OCR output always carries a review warning because misread characters can change an amount or an invoice number.

A payment receipt also came up during testing. The tool can recognize that particular layout and show its payment details, but it does not treat the receipt as a supplier invoice. Missing invoice fields remain missing.

### Why this design

React and TypeScript provide the upload and review screen. Python with FastAPI handles document processing and validation, while PyMuPDF reads PDFs and provides the OCR path. SQLite keeps upload history without requiring a separate database service. Money calculations use Decimal so the checks do not depend on floating-point approximations.

This keeps the prototype small enough to run locally and makes the decision rules easy to inspect. A configurable AI adapter is available, but the default currently uses a limited label-based parser. Supporting varied invoice layouts through a verified model is still an important gap.

## Running it locally

The project needs Python 3.11 or later and Node.js 22 or later. The [setup guide](SETUP.md) contains the installation commands, local OCR setup, server startup instructions and optional AI configuration.

Once it is running, open [the local app](http://127.0.0.1:5173/) and upload an invoice from the [sample folder](samples). Start with `01-clean.pdf`, then upload the same file again to see the duplicate warning. The upload limit is 10 MB and 20 pages.

The default setup does not require an AI API key. It reads documents locally, but its invoice-layout coverage is limited. Configuring an external AI provider would send extracted text to that provider, so that decision needs to follow the council's data-handling requirements.

## How it has been checked

The latest automated run passed **22 tests**, and the frontend production build passed. The tests cover valid invoices, inconsistent totals, incorrect line amounts, missing fields, duplicate uploads, invalid files, Decimal rounding and local OCR. The AI adapter tests use mocked responses; they do not establish real-model extraction accuracy.

Seven synthetic invoices were processed through the API, including irregular spacing, missing information, a scan and a duplicate. A browser check also confirmed that a clean upload showed its fields and a repeated upload produced a duplicate warning. Later OCR testing confirmed that a rasterized invoice could be read while still being flagged for human verification.

Testing exposed problems worth keeping in the record: a database connection stayed open on Windows, and OCR confused “Item” with “ltem” and split a line across two rows. Those cases were corrected and covered by tests. The [verification log](VERIFICATION.md), [OCR update](verification/OCR-UPDATE.md) and [review update](verification/REVIEW-UPDATE.md) contain results and limitations. Tests also cover corrections, stale revisions, duplicate rechecks and command-line execution.

Six additional fixtures with varied layouts are prepared for model testing. They have not yet been verified with real AI extraction. All supplied invoice fixtures are fictional; they are useful for repeatable checks, but they do not prove accuracy on the council's invoices.

## How AI tools were used

Codex helped interpret the brief, write the implementation, create fictional test invoices, add tests, investigate failures and draft the documentation. The reported test results come from executed checks.

AI assistance in building the tool is separate from AI extraction inside the tool. The latter still needs a real-model verification run. Responsibility for understanding and reviewing the submitted code remains with the applicant.

## Known limits and next steps

The biggest remaining task is reliable extraction across varied invoice layouts. The next step is to connect a permitted model, compare every extracted field with the original documents, and record failures as carefully as successes. Poor scans, mixed text-and-image pages and unfamiliar layouts can still fail.

Duplicate checks also need more context. Supplier names can vary, invoice numbers can be reused, and upload history is not payment history. Access to a supplier register and the council's payment records would make these checks more useful.

This is a single-user local prototype. It has no sign-in, payment integration or production data-retention controls. Correction history is local and is not a tamper-proof audit trail. Extracted fields and source text are stored locally; original PDFs are not retained by the backend. Before hosting it for real users, access control, processing limits and document retention would need attention.

## Demo and submission status

The code is available in this public repository. A live deployment or a short screen recording is still outstanding, along with real-model extraction verification. No paid AI service or public deployment has been used.

The [submission checklist](SUBMISSION-CHECKLIST.md) tracks the remaining work. The prototype should not be presented as a finished solution until those gaps are addressed.

## Using the checks from an agent

An agent can submit already extracted invoice JSON to a local command-line tool and receive structured validation results. See [agent usage](AGENT-USAGE.md) for the input contract and examples. It makes no network calls and does not approve payments. Agensi packaging, hosting and pricing remain separate work; this is not yet a published marketplace skill.
