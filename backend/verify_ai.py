"""Run real configured AI, compare fields with fixture truth, preserve failures.

Does not use mocks. Does not include the user's personal receipt. Run only after
selecting a permitted inference endpoint. Each result is flushed for auditability.
"""
import json
import os
import tempfile
import time
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

root=Path(__file__).resolve().parents[1]
if os.getenv('EXTRACTION_MODE') != 'ai':
    raise SystemExit('Set EXTRACTION_MODE=ai and explicitly configure AI_BASE_URL and AI_MODEL first.')
cases=json.loads((root/'samples/review/expected.json').read_text())
out=root/'verification/ai-results.json'
records=[]
with tempfile.TemporaryDirectory() as temp:
    os.environ['INVOICE_DB']=str(Path(temp)/'verify.db')
    with TestClient(app) as client:
        for case in cases:
            start=time.monotonic()
            response=client.post('/api/invoices',files={'file':(case['file'],(root/'samples/review'/case['file']).read_bytes(),'application/pdf')})
            actual=response.json()
            expected={k:v for k,v in case.items() if k!='file'}
            extracted=actual.get('invoice')
            differences=[]
            for key,value in expected.items():
                if not extracted or extracted.get(key)!=value:
                    differences.append({'field':key,'expected':value,'actual':extracted.get(key) if extracted else None})
            record={'file':case['file'],'elapsed_seconds':round(time.monotonic()-start,2),
                    'http_status':response.status_code,'all_fields_exact':not differences,
                    'differences':differences,'result':actual}
            records.append(record)
            out.write_text(json.dumps({'model':os.getenv('AI_MODEL'),'base_url':os.getenv('AI_BASE_URL'),'records':records},indent=2),encoding='utf-8')
            print(case['file'],record['elapsed_seconds'],'seconds','exact:',not differences,'status:',actual.get('status'),flush=True)
        sample=root/'samples/review'/cases[0]['file']
        duplicate=client.post('/api/invoices',files={'file':(sample.name,sample.read_bytes(),'application/pdf')}).json()
        (root/'verification/ai-duplicate.json').write_text(json.dumps(duplicate,indent=2),encoding='utf-8')
        print('Repeat invoice duplicate IDs:',duplicate.get('duplicate_ids'),flush=True)
