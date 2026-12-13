import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
import {CorrectionForm} from './CorrectionForm';

type Invoice = {vendor:string;invoice_number:string;invoice_date:string;due_date:string|null;currency:string;subtotal:string;tax:string;total:string;items:{description:string;quantity:string;unit_price:string;amount:string}[]};
type Result = {id:number;revision:number;field_errors:{field:string;message:string}[];status:string;invoice:Invoice|null;receipt:Record<string,string|null>|null;issues:string[];warnings:string[];extraction_mode:string;source_text:string;notice:string};
function App(){
 const [file,setFile]=useState<File|null>(null),[result,setResult]=useState<Result|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const [preview,setPreview]=useState('');
 useEffect(()=>{if(!file){setPreview('');return;} const url=URL.createObjectURL(file);setPreview(url);return()=>URL.revokeObjectURL(url);},[file]);
 async function submit(e:React.FormEvent){e.preventDefault();if(!file)return;setBusy(true);setError('');setResult(null);
  try {const body=new FormData();body.append('file',file);const response=await fetch('/api/invoices',{method:'POST',body});const data=await response.json();if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:'Upload failed');setResult(data);}
  catch(e){setError(e instanceof Error?e.message:'Upload failed');}finally{setBusy(false);}}
 return <main><header><p className="eyebrow">ACCOUNTS REVIEW</p><h1>InvoiceGuard AI</h1><p>Check an invoice before it reaches the payment queue.</p></header>
 <section><h2>Upload an invoice</h2><p>PDF only · up to 10 MB and 20 pages. Local OCR reads scans. Invoice layouts are currently limited.</p><form onSubmit={submit}><label htmlFor="invoice">Invoice PDF</label><input id="invoice" type="file" accept="application/pdf" disabled={busy} onChange={e=>{setFile(e.target.files?.[0]??null);setResult(null);setError('');}}/><button disabled={!file||busy}>{busy?'Checking…':'Extract and check'}</button></form><div role="alert">{error}</div></section>
 {busy&&<p role="status">Reading the document and checking its fields. Scans and configured AI services may take longer.</p>}
 {preview&&<details className="source"><summary>View original PDF to verify extracted fields</summary><iframe title="Original invoice PDF" src={preview} width="100%" height="580"/><a href={preview} target="_blank" rel="noreferrer">Open original PDF in a new tab</a></details>}
 {result&&<section aria-live="polite"><p className="eyebrow">UPLOAD #{result.id} · {result.extraction_mode.toUpperCase()} EXTRACTION</p><h2>{result.status==='checks_passed'?'Arithmetic and duplicate checks passed':'Human review needed'}</h2><p>{result.notice}</p>{[...result.issues,...result.warnings].map((s,i)=><p className="issue" key={i}>{s}</p>)}
 {result.invoice&&<><dl>{Object.entries(result.invoice).filter(([k])=>k!=='items').map(([k,v])=><div key={k}><dt>{k.replaceAll('_',' ')}</dt><dd>{String(v??'Not extracted')}</dd></div>)}</dl><table><thead><tr><th>Description</th><th>Quantity</th><th>Unit price</th><th>Amount</th></tr></thead><tbody>{result.invoice.items.map((item,i)=><tr key={i}><td>{item.description}</td><td>{item.quantity}</td><td>{item.unit_price}</td><td>{item.amount}</td></tr>)}</tbody></table></>}
 {result.receipt&&<><h3>Payment receipt — not an invoice</h3><dl>{Object.entries(result.receipt).filter(([k])=>k!=='document_type').map(([k,v])=><div key={k}><dt>{k.replaceAll('_',' ')}</dt><dd>{v??'Not stated or not reliably extracted'}</dd></div>)}</dl></>}
 {result.field_errors?.map((e,i)=><p className="issue" key={i}>{e.field}: {e.message}</p>)}
 {!result.receipt&&<CorrectionForm key={`${result.id}-${result.revision}`} id={result.id} revision={result.revision??0} invoice={result.invoice} onSaved={setResult}/>}
 <p>Revision {result.revision??0}. <a href={`/api/invoices/${result.id}/history`} target="_blank" rel="noreferrer">View correction history (JSON)</a></p>
 <details><summary>Extracted source text</summary><pre>{result.source_text||'No text recovered.'}</pre></details></section>}
 <footer>Review aid only. No payments are approved or sent.</footer></main>;
}
createRoot(document.getElementById('root')!).render(<App/>);
