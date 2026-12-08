import hashlib
import json
import os
import sqlite3
import unicodedata
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from .extraction import extract, extract_receipt, read_pdf
from .models import Invoice

app = FastAPI(title='InvoiceGuard AI', version='0.1.0')


def normalize(value: str) -> str:
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())


def validate(invoice: Invoice) -> list[str]:
    def money(value):
        return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    issues = []
    if invoice.currency not in {'USD', 'GBP', 'EUR', 'INR'}:
        issues.append('Currency rounding policy not supported.')
    for i, item in enumerate(invoice.items, 1):
        if money(item.quantity * item.unit_price) != item.amount:
            issues.append(f'Line {i}: quantity × unit price differs from amount.')
    if sum((x.amount for x in invoice.items), Decimal('0')) != invoice.subtotal:
        issues.append('Line amounts do not sum to subtotal.')
    if invoice.subtotal + invoice.tax != invoice.total:
        issues.append('Subtotal + tax does not equal total.')
    if invoice.due_date and invoice.due_date < invoice.invoice_date:
        issues.append('Due date precedes invoice date.')
    return issues


@app.get('/api/health')
def health():
    return {'status': 'ok'}


@app.post('/api/invoices')
async def upload(file: UploadFile = File(...)):
    data = await file.read(10 * 1024 * 1024 + 1)
    await file.close()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, 'PDF must be at most 10 MB.')
    if not data.startswith(b'%PDF-'):
        raise HTTPException(415, 'Only PDF uploads are supported in phase 1.')
    try:
        text, warnings = read_pdf(data)
    except Exception as exc:
        raise HTTPException(422, 'Could not read PDF. Check that it is valid, unlocked, and within limits.') from exc
    invoice = None
    receipt = extract_receipt(text)
    mode = os.getenv('EXTRACTION_MODE', 'demo')
    if receipt:
        mode = 'local_receipt'
        warnings.append('This is an application payment receipt, not a supplier invoice. Invoice checks cannot be completed.')
        warnings.append('Receipt fields are OCR candidates. Currency is not stated; verify all values against the source.')
    else:
        try:
            invoice, mode = extract(text)
        except Exception:
            warnings.append('Structured extraction failed or fields are missing; manual review required.')
    issues = validate(invoice) if invoice else []
    digest = hashlib.sha256(data).hexdigest()
    db = Path(os.getenv('INVOICE_DB', 'invoiceguard.db'))
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.execute('CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, digest TEXT, vendor TEXT, number TEXT, result TEXT)')
        conn.execute('BEGIN IMMEDIATE')
        matches = conn.execute('SELECT id FROM invoices WHERE digest = ?', (digest,)).fetchall()
        vendor = normalize(invoice.vendor) if invoice else None
        number = normalize(invoice.invoice_number) if invoice else None
        if invoice:
            matches += conn.execute('SELECT id FROM invoices WHERE vendor = ? AND number = ?', (vendor, number)).fetchall()
        duplicates = sorted({row[0] for row in matches})
        if duplicates:
            issues.append('Possible duplicate of upload(s): ' + ', '.join(map(str, duplicates)))
        result = {'status': 'needs_review' if issues or warnings or not invoice else 'checks_passed',
                  'invoice': invoice.model_dump(mode='json') if invoice else None,
                  'receipt': receipt,
                  'issues': issues, 'warnings': warnings, 'duplicate_ids': duplicates,
                  'extraction_mode': mode, 'source_text': text[:60000],
                  'notice': 'Checks are not payment authorization. Verify every extracted field against the source.'}
        cursor = conn.execute('INSERT INTO invoices(digest,vendor,number,result) VALUES (?,?,?,?)',
                              (digest, vendor, number, json.dumps(result)))
        result['id'] = cursor.lastrowid
    return result
