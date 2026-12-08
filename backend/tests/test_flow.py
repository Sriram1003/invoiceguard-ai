from decimal import Decimal
import pymupdf as fitz
import pytest
from fastapi.testclient import TestClient
from app.main import app


def pdf(text=None, scanned=False):
    doc = fitz.open()
    page = doc.new_page()
    if text:
        page.insert_text((50,60), text, fontsize=11)
    if scanned:
        pix = page.get_pixmap()
        scan = fitz.open()
        scan.new_page().insert_image(page.rect, pixmap=pix)
        data = scan.tobytes()
        scan.close()
    else:
        data = doc.tobytes()
    doc.close()
    return data


BASE = 'Vendor: Acme Supplies\nInvoice: INV-001\nDate: 2026-12-01\nCurrency: GBP\nItem: Paper | 2 | 10.05 | 20.10\nSubtotal: 20.10\nTax: 4.02\nTotal: 24.12'


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv('INVOICE_DB', str(tmp_path/'test.db'))
    monkeypatch.setenv('EXTRACTION_MODE', 'demo')
    return TestClient(app)


def send(client, data):
    return client.post('/api/invoices',files={'file':('invoice.pdf',data,'application/pdf')})


def test_clean_and_exact_duplicate(client):
    data = pdf(BASE)
    result = send(client,data).json()
    assert result['status'] == 'checks_passed'
    assert result['invoice']['total'] == '24.12'
    assert send(client,data).json()['duplicate_ids'] == [result['id']]


def test_reformatted_business_duplicate(client):
    send(client,pdf(BASE))
    result = send(client,pdf(BASE.replace('Acme Supplies','ACME   SUPPLIES').replace('INV-001','inv-001'))).json()
    assert result['duplicate_ids'] == [1]


def test_wrong_total(client):
    result = send(client,pdf(BASE.replace('24.12','240.12'))).json()
    assert result['status'] == 'needs_review'
    assert 'Subtotal + tax does not equal total.' in result['issues']


def test_wrong_line(client):
    result = send(client,pdf(BASE.replace('2 | 10.05','3 | 10.05'))).json()
    assert any('Line 1:' in x for x in result['issues'])


def test_missing_vendor(client):
    result = send(client,pdf(BASE.replace('Vendor: Acme Supplies\n',''))).json()
    assert result['invoice'] is None
    assert result['status'] == 'needs_review'


def test_messy_spacing(client):
    result = send(client,pdf(BASE.replace(':', '  :   '))).json()
    assert result['status'] == 'checks_passed'


def test_scan_fails_closed_when_ocr_unavailable(client,monkeypatch):
    def fail(*a,**kw): raise RuntimeError('OCR not installed')
    monkeypatch.setattr(fitz.Page,'get_textpage_ocr',fail)
    result = send(client,pdf(BASE,scanned=True)).json()
    assert result['status'] == 'needs_review'
    assert any('OCR unavailable' in x for x in result['warnings'])


def test_reject_non_pdf_and_corrupt_pdf(client):
    assert send(client,b'not a PDF').status_code == 415
    assert send(client,b'%PDF-corrupt').status_code == 422


def test_non_finite_amount_rejected(client):
    result = send(client,pdf(BASE.replace('24.12','NaN'))).json()
    assert result['status'] == 'needs_review'
    assert result['invoice'] is None


def test_ai_missing_configuration_fails_closed(client,monkeypatch):
    monkeypatch.setenv('EXTRACTION_MODE','ai')
    monkeypatch.delenv('AI_BASE_URL',raising=False)
    result=send(client,pdf(BASE)).json()
    assert result['status']=='needs_review'
    assert result['invoice'] is None


def test_decimal_rounding_and_precision(client):
    text = BASE.replace('2 | 10.05 | 20.10','1 | 0.105 | 0.11').replace('Subtotal: 20.10','Subtotal: 0.11').replace('Tax: 4.02','Tax: 0.00').replace('Total: 24.12','Total: 0.11')
    assert send(client,pdf(text)).json()['status'] == 'checks_passed'
    assert send(client,pdf(BASE.replace('24.12','1e999'))).json()['invoice'] is None


def test_ai_adapter_with_mock_transport(client,monkeypatch):
    import httpx
    from app import extraction
    expected, _ = extraction.extract(BASE)
    real_client = httpx.Client
    def respond(request):
        import json
        body = json.loads(request.content)
        assert body['response_format']['type'] == 'json_schema'
        assert body['model'] == 'test-only'
        return httpx.Response(200,json={'choices':[{'message':{'content':expected.model_dump_json()}}]})
    monkeypatch.setenv('EXTRACTION_MODE','ai')
    monkeypatch.setenv('AI_BASE_URL','http://test.invalid/v1')
    monkeypatch.setenv('AI_MODEL','test-only')
    monkeypatch.setattr(extraction.httpx,'Client',lambda **kw:real_client(transport=httpx.MockTransport(respond),**kw))
    result=send(client,pdf(BASE)).json()
    assert result['extraction_mode']=='ai'
    assert result['invoice']['total']=='24.12'
    assert result['status']=='checks_passed'


def test_ocr_success_branch_is_still_review(client,monkeypatch):
    original_get_text=fitz.Page.get_text
    marker=object()
    monkeypatch.setattr(fitz.Page,'get_textpage_ocr',lambda *a,**kw:marker)
    monkeypatch.setattr(fitz.Page,'get_text',lambda self,*a,**kw:BASE if kw.get('textpage') is marker else original_get_text(self,*a,**kw))
    result=send(client,pdf(BASE,scanned=True)).json()
    assert result['invoice']['total']=='24.12'
    assert result['status']=='needs_review'
    assert any('OCR used' in x for x in result['warnings'])
