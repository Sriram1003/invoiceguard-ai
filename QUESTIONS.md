# Questions & assumptions

Status: proposed questions only. None sent; none answered. Carrying on with the explicit provisional assumptions below.

| Question for the council | Why it matters | Phase 1 assumption |
|---|---|---|
| Which fields are mandatory before a clerk can proceed? | Missing data should block review, not be invented. | Vendor, invoice ID/date, currency, lines, subtotal, tax and total required; due date optional. |
| Which currencies, languages and tax/rounding rules apply? | Arithmetic policies vary. | English, four two-decimal currencies, half-up per line, explicit tax amount. |
| What caused the previous duplicate payment? Can we access payment history? | Upload history alone cannot prove an invoice was paid. | Only local uploads checked; vendor + invoice ID or identical bytes are candidates. |
| Can two vendors share names or reuse invoice numbers? | Name matching can overflag or miss duplicates. | Whitespace/case normalization only; no punctuation removal or fuzzy decisions. |
| Are cloud AI services permitted for invoice data? What retention/security rules apply? | Invoices may include sensitive data. | Local demo mode, no external inference, loopback only. |
| What sample PDFs/scans and expected values can you provide? | Synthetic examples do not establish extraction accuracy. | Generated examples clearly marked synthetic; customer verification pending. |
| Do clerks need corrections, audit history or exports? Who approves payment? | Defines the review workflow and responsibility. | Read-only extracted fields, reasons for review, no payment action. |
| Are credit notes, discounts, multi-page tables and mixed scans common? | Affects extraction and arithmetic. | Unsupported cases require review; multi-page text read, no table reconciliation guarantees. |
| What are the exact deadline timezone and submission access requirements? | Avoid ambiguous delivery. | Friday Dec 11, 2026 supplied by user; confirm timezone and repo access before submission. |

Review checkpoint: agree the initial scope, choose a permitted runtime extraction approach, and obtain representative invoices before expanding. The challenge permits AI coding agents; disclose their use and personally review the implementation.
