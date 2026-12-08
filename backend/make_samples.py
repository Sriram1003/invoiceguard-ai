"""Generate synthetic examples only; no customer data."""
from pathlib import Path
from tests.test_flow import BASE, pdf

target = Path(__file__).resolve().parents[1] / 'samples'
target.mkdir(exist_ok=True)
cases = {
    '01-clean': BASE,
    '02-wrong-total': BASE.replace('INV-001','INV-002').replace('24.12','240.12'),
    '03-missing-vendor': BASE.replace('INV-001','INV-003').replace('Vendor: Acme Supplies\n',''),
    '04-messy-spacing': BASE.replace('INV-001','INV-004').replace(':','  :   '),
    '05-wrong-line': BASE.replace('INV-001','INV-005').replace('2 | 10.05','3 | 10.05'),
    '06-scanned': BASE.replace('INV-001','INV-006'),
    '07-business-duplicate': BASE.replace('Acme Supplies','ACME   SUPPLIES'),
}
for name, text in cases.items():
    (target / (name+'.pdf')).write_bytes(pdf(text,scanned=name=='06-scanned'))
print(f'Created {len(cases)} synthetic PDFs in {target}')
