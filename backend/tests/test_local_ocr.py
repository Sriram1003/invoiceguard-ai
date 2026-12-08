from pathlib import Path
import pytest
from app.extraction import extract, extract_receipt, read_pdf
from tests.test_flow import BASE, pdf, client, send

RECEIPT = '''Application Status
Payment Details (Application Form)
Exam Name
Exam Year
Amount
Is Exempted
Example examination
2026
100
Not Exempted
Payment Status
Transaction Number
Transaction Date
Reference Number
Payment Done
TEST123456
2026-06-26
REF123456
'''


def test_receipt_is_not_an_invoice(client):
    result = send(client, pdf(RECEIPT)).json()
    assert result['invoice'] is None
    assert result['status'] == 'needs_review'
    assert result['receipt']['amount'] == '100'
    assert result['receipt']['currency'] is None
    assert result['receipt']['transaction_date'] == '2026-06-26'
    assert result['extraction_mode'] == 'local_receipt'


def test_receipt_shifted_or_invalid_values_not_guessed():
    result = extract_receipt(RECEIPT.replace('2026-06-26','2026-99-99'))
    assert result['transaction_date'] is None
    result = extract_receipt(RECEIPT.replace('100\n','unknown\n'))
    assert result['amount'] is None
    assert extract_receipt(BASE) is None


def test_ocr_item_wrap_and_letter_confusion():
    result, _ = extract(BASE.replace('Item:', 'ltem:').replace('| 10.05', '\n| 10.05'))
    assert str(result.items[0].amount) == '20.10'


@pytest.mark.skipif(not (Path(__file__).resolve().parents[1]/'tessdata/eng.traineddata').exists(), reason='Run setup_ocr.py for real OCR integration test')
def test_real_local_ocr_invoice(client):
    result = send(client,pdf(BASE,scanned=True)).json()
    assert result['invoice']['vendor'] == 'Acme Supplies'
    assert result['invoice']['total'] == '24.12'
    assert result['status'] == 'needs_review'
    assert any('OCR used' in w for w in result['warnings'])
