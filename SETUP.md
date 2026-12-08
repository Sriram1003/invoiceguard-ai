# Run InvoiceGuard locally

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

## Check the installation

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe make_samples.py
..\.venv\Scripts\python.exe verify_samples.py
cd ..\frontend
npm run build
```

The test suite uses temporary databases. The sample verification script processes the generated PDFs through the API. Dependencies are pinned in `backend/requirements.lock.txt` and `frontend/package-lock.json`.

### Optional AI configuration — not enabled or live-tested
After explicit user approval of the selected service and data handling, configure `EXTRACTION_MODE=ai`, `AI_BASE_URL` (OpenAI-compatible base URL ending in `/v1`), `AI_MODEL`, and optionally `AI_API_KEY` in the backend process environment. No provider, account, key or paid service is assumed. No `.env` loader is included. The adapter sends extracted text, requests JSON schema output, then validates it locally. Provider schema compatibility is unverified; failure returns review status. Never put keys in frontend variables. Do not send real invoices without permission. Document text is treated as untrusted input, and the model cannot make payment decisions.

## Local storage and OCR

SQLite creates `invoiceguard.db` in the backend working directory unless `INVOICE_DB` is set. It stores extracted fields and source text, including unsuccessful uploads, but does not retain original PDFs.

`setup_ocr.py` downloads and verifies the official English Tesseract language data. Documents stay on this machine. PyMuPDF uses OCR at 200 DPI for pages with fewer than 40 text characters. Set `TESSDATA_PREFIX` to use another local language-data directory. Mixed text/image pages may not trigger this fallback.
