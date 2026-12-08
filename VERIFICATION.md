# Phase 1 verification — 8 December 2026

**Later update:** Working local OCR and receipt recognition were authorized and implemented after this checkpoint. See [OCR update](verification/OCR-UPDATE.md) for 17 passing tests, real OCR results and remaining limits. The original run below is retained as historical evidence.

This is a local prototype checkpoint, not a finished challenge submission. All invoices below are synthetic. No customer accuracy rate is claimed.

## Executed checks
- Python API tests: **13 passed, 1 warning**, 1.23 seconds on the final run. Raw output: `verification/pytest.txt`.
- React: `npm run build` passed TypeScript checking and Vite bundling (28 modules). Raw output: `verification/frontend-build.txt`.
- Seven sample PDFs were processed through FastAPI TestClient, real PyMuPDF extraction, the demo parser, Decimal validation and temporary SQLite storage. Every request returned HTTP 200 with the outcomes below. Full fields/source text: `verification/sample-results.json`.
- Browser check at `http://127.0.0.1:5173`: selected `01-clean.pdf`, clicked Extract and check, and observed vendor Acme Supplies, INV-001, GBP 24.12 and passed checks. Submitted the same file again and observed Human review needed / Possible duplicate of upload(s): 1. The UI -> Vite proxy -> running FastAPI -> SQLite flow worked. Local preview database now contains those two synthetic uploads and is excluded from Git.
- No live AI endpoint was called. AI request/response wiring was tested with HTTPX MockTransport only. OCR success behavior was mocked; actual OCR success is unverified.

## Invoice verification log
Expected monetary values were set in `backend/make_samples.py` and compared with the API's extracted values/rule messages. Automated assertions additionally cover arithmetic and duplicate behavior in `backend/tests/test_flow.py`.

| PDF | Expected check | Observed result | What went wrong / how checked |
|---|---|---|---|
| 01-clean | 2 × 10.05 = 20.10; + 4.02 = 24.12 | checks_passed | Correct demo fields and amounts; also checked in browser. |
| 02-wrong-total | Printed total 240.12 contradicts subtotal + tax 24.12 | needs_review | Total mismatch detected from extracted Decimal values. |
| 03-missing-vendor | Vendor required | needs_review; no structured invoice | Missing-field extraction failure surfaced; no invented vendor. |
| 04-messy-spacing | Irregular spaces around labels, same valid arithmetic | checks_passed | Whitespace handled; this is a narrow formatting test, not real-world layout accuracy. |
| 05-wrong-line | 3 × 10.05 = 30.15, printed line amount 20.10 | needs_review | Line 1 mismatch detected even though printed subtotal/total agree. |
| 06-scanned | Raster-only invoice needs OCR | needs_review; no structured invoice | Actual OCR unavailable/failed on this machine; warning and manual review preserved. Cannot claim scan extraction works here. |
| 07-business-duplicate | Acme name case/spacing differs; same invoice ID | needs_review | Matched upload 1 despite different PDF bytes. |

Additional tests cover exact-byte duplicates, malformed/non-PDF input, non-finite and extreme numeric values, half-up Decimal rounding, missing AI configuration, mocked structured AI response, and mocked OCR success/failure. PDF upload limits exist but oversized files and 20-page boundary were not exercised in this checkpoint. No load, security, mobile or accessibility audit was performed.

## Failures encountered and corrections
1. System `python` resolved to an unusable Windows Store alias. Created an isolated `.venv` using `C:\Users\Rams ASUS\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` (Python 3.12 runtime).
2. Dependency downloads were blocked by sandbox network permissions; retried through approved escalation. No paid service was used.
3. First pytest run could not access the shared temporary directory. Retried with a workspace temporary path; that attempt initially lacked its parent directory. Created the parent and used a fresh `--basetemp=../work/pytest-run3` for the final run. Initial failures retained in `verification/pytest-initial-failed.txt` and `verification/pytest-temp-path-failed.txt`.
4. Sample verification exposed an open SQLite connection preventing temporary database cleanup on Windows. SQLite's transaction context does not close the connection. Added `contextlib.closing`, then reran successfully. Initial failure retained in `verification/samples-initial-failed.txt`.
5. Frontend build could not resolve ancestor paths under the sandbox. The approved build outside that restriction passed; initial error retained in `verification/frontend-build-initial-failed.txt`.
6. OCR-success mock incorrectly reused a TextPage from a different PDF page. Corrected the mock to provide text through the expected API boundary; actual OCR implementation was not bypassed in the seven-sample run. Initial test failure retained in `verification/pytest-ocr-mock-failed.txt`.
7. Remaining warning: the installed Starlette version deprecates HTTPX for TestClient in favor of HTTPX2. Tests pass with the locked versions; migration is deferred.

## Reproducibility and remaining evidence
`backend/requirements.lock.txt` and `frontend/package-lock.json` record installed versions. README gives install/run/test commands. Sample generation creates new PDF bytes, so hashes vary while fields stay the same. Use a fresh database for the sample order; `verify_samples.py` does this automatically.

Live provider accuracy, successful real OCR, customer invoices, reviewer sign-off, a GitHub remote and the required live link or 3–5 minute recording remain pending. The localhost preview is not a public live submission link. No deployment or external communication was attempted. Phase 1 ends for user review here.
