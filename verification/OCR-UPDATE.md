# Local OCR update — 8 December 2026

User authorized working OCR and layout support after phase 1. The supplied PDF was visually inspected and is an application payment-status receipt, not a supplier invoice. It lacks invoice fields. It was not copied into source code or synthetic fixtures.

## Actual results
- Installed official free Tesseract English `tessdata_fast` data locally, SHA-256 `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`. No paid service, AI inference or external document upload occurred.
- Real OCR on the supplied one-page PDF recovered text. Local receipt extraction recovered amount, payment status, transaction date, transaction number and reference. Values were compared to the rendered page. Currency was absent and remains null.
- Exercised the supplied document through FastAPI TestClient using a temporary SQLite database: HTTP 200, receipt fields present, `invoice=null`, `status=needs_review`. Personal identifiers are deliberately omitted from this log.
- A real rasterized synthetic invoice now yields Acme Supplies / total 24.12 after OCR. Initially OCR returned `ltem` and a wrapped pipe-delimited row; added narrow normalization for these cases. OCR results always retain a human-review warning.
- Final tests: **17 passed, 1 deprecation warning, 1.90 seconds**. Includes real OCR integration (not skipped), synthetic receipt classification, invalid receipt date/amount, and OCR row normalization. See `pytest-ocr-update.txt`.
- Updated frontend passes TypeScript and production build. See `frontend-ocr-build.txt`.
- Restarted FastAPI on local port 8000 to load this change. React development server serves the new receipt display.

## Limits
OCR English only; accuracy may degrade on poor scans. Layout-specific rules are not general AI extraction. Recognized receipts cannot pass invoice validation. No customer requirements were assumed answered. No public deployment or final recording exists yet. Earlier verification files describe the earlier code and OCR-unavailable environment; this note supersedes those OCR limitations only.
