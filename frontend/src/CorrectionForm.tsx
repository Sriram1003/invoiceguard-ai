import {useState} from 'react';

type Item = {description:string;quantity:string;unit_price:string;amount:string};
type Draft = {vendor:string;invoice_number:string;invoice_date:string;due_date:string|null;currency:string;subtotal:string;tax:string;total:string;items:Item[]};
const blankItem=():Item=>({description:'',quantity:'',unit_price:'',amount:''});
const blank=():Draft=>({vendor:'',invoice_number:'',invoice_date:'',due_date:null,currency:'',subtotal:'',tax:'',total:'',items:[blankItem()]});

export function CorrectionForm({id,revision,invoice,onSaved}:{id:number;revision:number;invoice:Draft|null;onSaved:(value:any)=>void}){
 const [draft,setDraft]=useState<Draft>(()=>invoice?structuredClone(invoice):blank());
 const [reason,setReason]=useState(''),[error,setError]=useState(''),[saving,setSaving]=useState(false);
 async function save(e:React.FormEvent){e.preventDefault();setSaving(true);setError('');
  try{const response=await fetch(`/api/invoices/${id}/corrections`,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({invoice:draft,expected_revision:revision,reason})});
   const data=await response.json();if(!response.ok){const detail=Array.isArray(data.detail)?data.detail.map((x:{loc:string[];msg:string})=>`${x.loc.slice(1).join('.')}: ${x.msg}`).join('; '):data.detail;throw new Error(detail||'Could not save corrections');}onSaved(data);
  }catch(e){setError(e instanceof Error?e.message:'Could not save');}finally{setSaving(false);}}
 return <details><summary>Correct fields or enter missing invoice details</summary><p>Copy values from the original PDF. Saving keeps an audit record and reruns the checks; it does not approve payment.</p>
 <form onSubmit={save} className="correction"><fieldset disabled={saving}><legend>Invoice fields</legend><div className="field-grid">
 {(['vendor','invoice_number','invoice_date','due_date','currency','subtotal','tax','total'] as const).map(key=><label key={key}>{key.replaceAll('_',' ')}<input required={key!=='due_date'} type={key.endsWith('date')?'date':'text'} value={draft[key]??''} onChange={e=>setDraft({...draft,[key]:key==='due_date'?(e.target.value||null):e.target.value})}/></label>)}
 </div><h4>Line items</h4>{draft.items.map((item,i)=><div className="field-grid" key={i}>{(['description','quantity','unit_price','amount'] as const).map(key=><label key={key}>{`Line ${i+1} ${key.replaceAll('_',' ')}`}<input required value={item[key]} onChange={e=>setDraft({...draft,items:draft.items.map((row,index)=>index===i?{...row,[key]:e.target.value}:row)})}/></label>)}<button type="button" disabled={draft.items.length===1} onClick={()=>setDraft({...draft,items:draft.items.filter((_,index)=>index!==i)})}>Remove line {i+1}</button></div>)}
 <button type="button" onClick={()=>setDraft({...draft,items:[...draft.items,blankItem()]})}>Add line</button>
 <label>Reason for correction<textarea required minLength={3} maxLength={500} value={reason} onChange={e=>setReason(e.target.value)}/></label><button type="submit">{saving?'Saving…':'Save corrections and recheck'}</button></fieldset><p role="alert">{error}</p></form></details>;
}
