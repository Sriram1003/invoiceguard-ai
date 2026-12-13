import hashlib
import json
import os
import sqlite3
import unicodedata
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from datetime import datetime, timezone
import httpx
from pydantic import ValidationError
from fastapi import FastAPI, File, HTTPException, UploadFile
from .extraction import extract, extract_receipt, read_pdf
from .models import Invoice, Correction

app = FastAPI(title='InvoiceGuard AI', version='0.2.0')


def database():
    conn = sqlite3.connect(Path(os.getenv('INVOICE_DB', 'invoiceguard.db')), timeout=10)
    conn.execute('CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, digest TEXT, vendor TEXT, number TEXT, result TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS corrections (id INTEGER PRIMARY KEY, invoice_id INTEGER, revision INTEGER, reason TEXT, created_at TEXT, before_json TEXT, after_json TEXT)')
    return conn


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
    return {'status': 'ok', 'extraction_mode': os.getenv('EXTRACTION_MODE', 'demo'),
            'ai_configured': bool(os.getenv('AI_BASE_URL') and os.getenv('AI_MODEL'))}


@app.post('/api/invoices')
def upload(file: UploadFile = File(...)):
    # A sync route runs OCR / provider calls in FastAPI's worker thread pool.
    data = file.file.read(10 * 1024 * 1024 + 1)
    file.file.close()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, 'PDF must be at most 10 MB.')
    if not data.startswith(b'%PDF-'):
        raise HTTPException(415, 'Only PDF uploads are supported.')
    try:
        text, warnings = read_pdf(data)
    except Exception as exc:
        raise HTTPException(422, 'Could not read PDF. Check that it is valid, unlocked, and within limits.') from exc
    invoice = None
    field_errors = []
    receipt = extract_receipt(text)
    mode = os.getenv('EXTRACTION_MODE', 'demo')
    if receipt:
        mode = 'local_receipt'
        warnings.append('This is an application payment receipt, not a supplier invoice. Invoice checks cannot be completed.')
        warnings.append('Receipt fields are OCR candidates. Currency is not stated; verify all values against the source.')
    else:
        try:
            invoice, mode = extract(text)
        except ValidationError as exc:
            field_errors = [{'field': '.'.join(map(str, error['loc'])), 'message': error['msg']}
                            for error in exc.errors(include_input=False, include_url=False)]
            warnings.append('Some extracted fields are missing or invalid. Enter corrections from the original document.')
        except httpx.TimeoutException:
            warnings.append('AI extraction timed out. Retry later or enter the invoice manually.')
        except httpx.HTTPError:
            warnings.append('AI provider request failed. Check configuration; no automatic approval is possible.')
        except ValueError as exc:
            if mode == 'demo' and str(exc).startswith('Missing or unsupported field:'):
                field_errors = [{'field':str(exc).split(':',1)[1].strip(), 'message':'Missing or unsupported label.'}]
            warnings.append('Structured extraction failed or fields are missing; manual review required.')
        except Exception:
            warnings.append('Structured extraction failed or fields are missing; manual review required.')
    issues = validate(invoice) if invoice else []
    digest = hashlib.sha256(data).hexdigest()
    with closing(database()) as conn, conn:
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
                  'revision': 0, 'field_errors': field_errors,
                  'issues': issues, 'warnings': warnings, 'duplicate_ids': duplicates,
                  'extraction_mode': mode, 'source_text': text[:60000],
                  'notice': 'Checks are not payment authorization. Verify every extracted field against the source.'}
        cursor = conn.execute('INSERT INTO invoices(digest,vendor,number,result) VALUES (?,?,?,?)',
                              (digest, vendor, number, json.dumps(result)))
        result['id'] = cursor.lastrowid
    return result


@app.get('/api/invoices/{invoice_id}')
def get_invoice(invoice_id: int):
    with closing(database()) as conn:
        row = conn.execute('SELECT result FROM invoices WHERE id=?', (invoice_id,)).fetchone()
        if not row:
            raise HTTPException(404, 'Invoice not found.')
        result = json.loads(row[0])
        result.update(id=invoice_id, revision=result.get('revision', 0))
        return result


@app.get('/api/invoices/{invoice_id}/history')
def history(invoice_id: int):
    get_invoice(invoice_id)
    with closing(database()) as conn:
        rows = conn.execute('SELECT revision,reason,created_at,before_json,after_json FROM corrections WHERE invoice_id=? ORDER BY revision', (invoice_id,)).fetchall()
        return [{'revision':r[0], 'reason':r[1], 'created_at':r[2],
                 'before':json.loads(r[3]), 'after':json.loads(r[4])} for r in rows]


@app.put('/api/invoices/{invoice_id}/corrections')
def correct(invoice_id: int, correction: Correction):
    with closing(database()) as conn, conn:
        conn.execute('BEGIN IMMEDIATE')
        row = conn.execute('SELECT digest,result FROM invoices WHERE id=?', (invoice_id,)).fetchone()
        if not row:
            raise HTTPException(404, 'Invoice not found.')
        before = json.loads(row[1])
        if before.get('receipt'):
            raise HTTPException(422, 'A recognized receipt cannot be converted into an invoice here.')
        if before.get('revision', 0) != correction.expected_revision:
            raise HTTPException(409, 'This invoice changed. Reload it before saving your corrections.')
        invoice = correction.invoice
        vendor, number = normalize(invoice.vendor), normalize(invoice.invoice_number)
        matches = conn.execute('SELECT id FROM invoices WHERE id != ? AND (digest=? OR (vendor=? AND number=?))',
                               (invoice_id, row[0], vendor, number)).fetchall()
        duplicates = sorted({r[0] for r in matches})
        issues = validate(invoice)
        if duplicates:
            issues.append('Possible duplicate of upload(s): ' + ', '.join(map(str, duplicates)))
        result = dict(before)
        result.update(id=invoice_id, invoice=invoice.model_dump(mode='json'), revision=correction.expected_revision+1,
                      extraction_mode='manual_correction', status='needs_review', issues=issues,
                      duplicate_ids=duplicates, field_errors=[],
                      warnings=['Manually corrected data. Compare with the original document; this is not payment approval.'],
                      original_extraction_warnings=before.get('original_extraction_warnings', before.get('warnings', [])))
        conn.execute('INSERT INTO corrections(invoice_id,revision,reason,created_at,before_json,after_json) VALUES (?,?,?,?,?,?)',
                     (invoice_id,result['revision'],correction.reason,datetime.now(timezone.utc).isoformat(),row[1],json.dumps(result)))
        conn.execute('UPDATE invoices SET vendor=?,number=?,result=? WHERE id=?', (vendor,number,json.dumps(result),invoice_id))
    return result
