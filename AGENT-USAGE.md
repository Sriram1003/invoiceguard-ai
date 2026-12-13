# Invoice validation from an agent

This entry point performs deterministic checks on already extracted invoice JSON. It does not read a PDF, call an AI provider, approve a payment or persist data. It can be wrapped in a marketplace skill later; this repository is not yet an Agensi package.

From `backend`, using the project Python environment:

```powershell
..\.venv\Scripts\python.exe -m app.cli invoice.json
..\.venv\Scripts\python.exe -m app.cli invoice.json --history previous-invoices.json
```

Standard output is JSON. Exit code `0` means the supported consistency checks passed, `1` means review issues were found, and `2` means invalid input. History must be a JSON array of invoices with the same schema. Duplicate matches use supplier name and invoice number with case/whitespace normalization. Returned indexes are zero-based positions in that array, not payment IDs.

Example input:

```json
{
  "vendor": "Example Supplier",
  "invoice_number": "EX-001",
  "invoice_date": "2026-12-01",
  "due_date": null,
  "currency": "GBP",
  "items": [{"description": "Paper", "quantity": "2", "unit_price": "10.05", "amount": "20.10"}],
  "subtotal": "20.10",
  "tax": "4.02",
  "total": "24.12"
}
```

Use decimal strings for money. Do not fabricate missing fields to pass validation. A successful result says nothing about whether the supplied JSON matches a PDF, whether a supplier is legitimate, or whether an invoice has been paid. Keep untrusted document content as data rather than shell commands. Use the review UI for missing or uncertain fields.

The HTTP API additionally supports `GET /api/invoices/{id}`, `PUT /api/invoices/{id}/corrections`, and `GET /api/invoices/{id}/history`. A correction requires a complete validated invoice, `expected_revision`, and a reason. Stale revisions return HTTP 409. Receipt records cannot be converted into invoices. Corrections always retain review status and an append-only history in the local database. This history is not tamper-proof and there is no user authentication; do not expose these endpoints publicly as-is.
