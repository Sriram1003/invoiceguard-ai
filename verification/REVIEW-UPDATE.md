# Review workflow update — 13 December 2026

- Added manual entry/corrections for invoice fields and line items. Each save requires a reason and the expected revision.
- Reruns deterministic arithmetic and duplicate checks, excluding the record being corrected. Corrected records always require human review.
- Stores before/after snapshots, reason and UTC time. Original source text is preserved. Concurrent stale edits return 409 rather than overwriting newer work.
- Reports individual validation errors for invalid extracted fields. Provider timeout/request failures have separate user-facing messages.
- Refuses AI inputs beyond the configured text cap instead of silently extracting only a truncated document. No live AI call was made.
- Added a local JSON CLI for agents, with optional supplied history and machine-readable exit codes. No network calls or database writes occur in this path.
- Moved blocking upload processing into FastAPI's synchronous worker thread path. This is still not a production worker queue or resource sandbox.

Verification: **22 tests passed, 1 warning**, including real local OCR, correction history, stale revision rejection, invalid-input rejection, duplicate rechecking and CLI execution. Raw output: `pytest-review-v2.txt`. The warning concerns Starlette's deprecated HTTPX TestClient support. Frontend TypeScript checking and Vite production build passed: 29 modules, 1.80 seconds. A browser test uploaded the wrong-total fixture, entered a clearly labeled synthetic correction, saved it, and verified total 24.12, revision 1, a remaining duplicate warning and human-review status. This test does not imply the original printed total was correct.

Real-model setup was canceled at the user's request. AI inference verification, arbitrary-layout extraction accuracy, a production hosting assessment and an Agensi package/pricing are still pending. No claim of marketplace readiness is made.
