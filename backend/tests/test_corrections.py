import json
import os
import subprocess
import sys
from app.extraction import extract
from tests.test_flow import client, send, pdf, BASE


def payload(revision=0):
    invoice,_=extract(BASE)
    return {'invoice':invoice.model_dump(mode='json'),'expected_revision':revision,'reason':'Checked against original PDF'}


def test_correction_preserves_original_and_reruns_rules(client):
    original=send(client,pdf(BASE.replace('24.12','240.12'))).json()
    response=client.put(f"/api/invoices/{original['id']}/corrections",json=payload())
    assert response.status_code==200
    result=response.json()
    assert result['revision']==1 and result['issues']==[]
    assert result['status']=='needs_review'
    history=client.get(f"/api/invoices/{original['id']}/history").json()
    assert history[0]['before']['invoice']['total']=='240.12'
    assert history[0]['after']['invoice']['total']=='24.12'
    assert client.get(f"/api/invoices/{original['id']}").json()['revision']==1
    assert client.put(f"/api/invoices/{original['id']}/corrections",json=payload()).status_code==409


def test_manual_entry_and_duplicate_recheck(client):
    first=send(client,pdf(BASE)).json()
    second=send(client,pdf('Unreadable invoice with missing required fields')).json()
    result=client.put(f"/api/invoices/{second['id']}/corrections",json=payload()).json()
    assert result['duplicate_ids']==[first['id']]
    assert any('duplicate' in issue for issue in result['issues'])


def test_invalid_correction_never_persists(client):
    original=send(client,pdf(BASE)).json()
    bad=payload();bad['invoice']['total']='NaN'
    assert client.put(f"/api/invoices/{original['id']}/corrections",json=bad).status_code==422
    assert client.get(f"/api/invoices/{original['id']}/history").json()==[]
    assert client.get('/api/invoices/999999').status_code==404


def test_missing_fields_are_explained(client):
    result=send(client,pdf(BASE.replace('Vendor: Acme Supplies\n',''))).json()
    assert result['field_errors'][0]['field']=='Vendor'


def test_agent_cli_exit_codes_and_history(tmp_path):
    invoice=tmp_path/'invoice.json';history=tmp_path/'history.json'
    value=payload()['invoice']
    invoice.write_text(json.dumps(value));history.write_text(json.dumps([value]))
    def run(*args):
        return subprocess.run([sys.executable,'-m','app.cli',str(invoice),*args],capture_output=True,text=True)
    result=run();assert result.returncode==0
    assert json.loads(result.stdout)['status']=='checks_passed'
    result=run('--history',str(history));assert result.returncode==1
    assert json.loads(result.stdout)['duplicate_indexes']==[0]
    invoice.write_text('{}');assert run().returncode==2
