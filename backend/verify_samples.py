"""Exercise every generated PDF through the real API using a temporary database."""
import json
import os
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

root = Path(__file__).resolve().parents[1]
results = []
with tempfile.TemporaryDirectory() as directory:
    os.environ['INVOICE_DB'] = str(Path(directory)/'verify.db')
    os.environ['EXTRACTION_MODE'] = 'demo'
    with TestClient(app) as client:
        for sample in sorted((root/'samples').glob('*.pdf')):
            response = client.post('/api/invoices', files={'file':(sample.name,sample.read_bytes(),'application/pdf')})
            results.append({'file':sample.name, 'http_status':response.status_code, 'result':response.json()})
output = root/'verification'
output.mkdir(exist_ok=True)
(output/'sample-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
for row in results:
    print(row['file'], row['http_status'], row['result'].get('status'), row['result'].get('issues'), row['result'].get('warnings'))
