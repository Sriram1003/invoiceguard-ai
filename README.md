# The Invoice That Almost Got Paid — InvoiceGuard AI

Phase 1 plus user-requested local OCR improvement for the SmartDocs Associate Developer challenge. Author: Sriram (confirm submission name). Deadline supplied: Friday, 11 December 2026. Expected overall effort: 4–6 hours; no claim that this checkpoint completes the challenge.

**Public prototype status:** OCR and deterministic checks run locally; 17 tests pass. Runtime AI extraction is implemented as a configurable adapter but has not been verified with a real model. No local language model is required by the brief, and none has been downloaded. The default is a limited demo parser. A demo recording and real-model verification remain outstanding, so this repository is not represented as a completed submission.

## The problem, in my words
A council clerk needs structured invoice data and clear reasons to pause before payment. This local prototype uploads a PDF, extracts text, produces validated fields, checks arithmetic and previous uploads, and displays review reasons. It never authorizes payment.

## Questions I asked (and the answers), and questions I'd still ask
No questions have been sent and no customer answers received. See [QUESTIONS.md](QUESTIONS.md) for proposed questions and provisional assumptions. The attached challenge screenshots were inspected; no customer invoices were supplied.

## Assumptions I made
English PDFs, up to 10 MB / 20 pages; positive invoices; two-decimal currencies GBP, EUR, USD, INR; line rounding is half-up. Discounts, credit notes, complex tax and exchange rates are outside phase 1. Duplicate candidates are identical bytes or normalized vendor plus invoice number. A matching upload is a warning, not proof of a payment. Human source verification remains mandatory.

## What I built and how to run it
Requires Python 3.11+ and Node 22+. Run from this repository in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.lock.txt
cd frontend
npm ci
cd ..\backend
..\.venv\Scripts\python.exe setup_ocr.py
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository:

```powershell
cd frontend
npm run dev
```

Open http://127.0.0.1:5173. Vite forwards `/api` to FastAPI on port 8000. Development servers bind to loopback. The UI is not production hosting. Upload `samples/01-clean.pdf`, then upload it again to see a duplicate warning.

If `python` is only a broken Windows Store alias, use the full path to an installed Python executable for the first command. The verification here used Codex's bundled Python, documented in the verification log.

### Files and design
- `backend/app/main.py`: upload endpoint, deterministic Decimal rules and transaction-protected SQLite duplicate lookup/insert. The database is created in the backend working directory unless `INVOICE_DB` is set.
- `backend/app/extraction.py`: PyMuPDF text extraction, page-level OCR fallback, demo parser and configurable structured AI adapter.
- `backend/app/models.py`: strict field shape, dates and finite Decimal validation.
- `frontend/src/main.tsx`: React/TypeScript upload and results screen, including source text and issues.
- `backend/tests/test_flow.py`: API integration and failure tests with isolated temporary databases.
- `backend/make_samples.py`: reproducible, synthetic examples. Never represented as real customer invoices.

The default `EXTRACTION_MODE=demo` is a deliberately narrow label-based parser, **not AI extraction**. Supported sample lines use `Vendor:`, `Invoice:`, ISO `Date:`, `Currency:`, `Item: description | quantity | unit_price | amount`, `Subtotal:`, `Tax:`, `Total:`. Unknown layouts fail closed for human review. Missing due dates stay null.

### Optional AI configuration — not enabled or live-tested
After explicit user approval of the selected service and data handling, configure `EXTRACTION_MODE=ai`, `AI_BASE_URL` (OpenAI-compatible base URL ending in `/v1`), `AI_MODEL`, and optionally `AI_API_KEY` in the backend process environment. No provider, account, key or paid service is assumed. No `.env` loader is included. The adapter sends extracted text, requests JSON schema output, then validates it locally. Provider schema compatibility is unverified; failure returns review status. Never put keys in frontend variables. Do not send real invoices without permission. Document text is treated as untrusted input, and the model cannot make payment decisions.

### OCR
PyMuPDF calls local Tesseract OCR at 200 DPI when a page has fewer than 40 text characters. `setup_ocr.py` downloads and SHA-256 verifies the official free English language model into `backend/tessdata`; no document is uploaded. This model is installed and real scan extraction has been tested on this machine. PyMuPDF's bundled OCR engine did not require a separate Tesseract executable. Set `TESSDATA_PREFIX` to override the data directory. OCR output always requires human verification. Mixed text/image pages may escape the heuristic; this needs improvement.

The supplied application payment receipt is now recognized separately from supplier invoices. Its amount, payment status, transaction ID/date and reference can be shown, but currency remains unknown and invoice checks remain blocked. Recognition supports this specific table-header ordering, not arbitrary receipts. Missing or shifted values are left blank. The personal document is not bundled in the repository. Supplier invoice extraction still uses the limited demo layout; OCR support does not establish general invoice-layout understanding.

## How I checked it works
```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe make_samples.py
..\.venv\Scripts\python.exe verify_samples.py
cd ..\frontend
npm run build
```
`pytest` exercises actual PDFs through FastAPI; the build checks TypeScript and bundles React. See [VERIFICATION.md](VERIFICATION.md) and `verification/` for actual output, limitations and invoice-by-invoice results. Dependency versions used are locked in `backend/requirements.lock.txt` and `frontend/package-lock.json`.

## How I used AI tools
Codex inspected the brief screenshots, scaffolded the implementation, wrote synthetic fixtures/tests/documentation, and ran checks. The author must review and understand every submitted line. Runtime AI inference has not been exercised. Test outputs are reported from execution, not invented.

## Known limits / what I'd do next with more time
No authentication, payment-system integration, editable corrections, vendor master matching, source bounding boxes, fuzzy duplicate detection, malware scanning, production resource isolation, retention controls or deployment. SQLite stores extracted invoice data and source text locally; original PDFs are not retained by the service. All uploads, including unsuccessful extraction, are retained as review history and can trigger byte-duplicate warnings. API performs synchronous extraction inside a request: suitable only for a single-user local prototype. Before hosting, move processing to bounded workers, enforce request-body limits ahead of multipart parsing, add access control and data lifecycle rules. Numeric validation is a consistency check, not verification that extraction matches the document or that the vendor is legitimate. Synthetic label-based fixtures do not establish accuracy on real invoices.

## Demo
Pending after phase 1 user review: live link or 3–5 minute screen recording. No deployment, remote GitHub repository, external paid services, or customer messages were created. Next phase should establish a permitted AI/OCR configuration, verify messy real-world layouts, improve source review, then capture an honest demo. Stop here for user review before expanding scope.
