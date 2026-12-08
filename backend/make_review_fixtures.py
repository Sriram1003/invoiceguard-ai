"""Varied fictional supplier invoices with independent expected values.

These are test fixtures, not customer data or proof of general accuracy.
"""
import json
from pathlib import Path
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'samples' / 'review'
OUT.mkdir(parents=True, exist_ok=True)

CASES = [
    dict(file='01-office-supplies.pdf', vendor='Northfield Office Supplies', invoice_number='NFS-1042', invoice_date='2026-12-01', due_date='2026-12-31', currency='GBP', items=[dict(description='Printer paper boxes',quantity='4',unit_price='12.50',amount='50.00'),dict(description='Blue pens packs',quantity='3',unit_price='4.00',amount='12.00')],subtotal='62.00',tax='12.40',total='74.40'),
    dict(file='02-maintenance.pdf', vendor='Harbour Maintenance Ltd', invoice_number='HM-308', invoice_date='2026-11-28', due_date='2026-12-28', currency='GBP',items=[dict(description='Site inspection hours',quantity='2',unit_price='45.00',amount='90.00'),dict(description='Replacement filter',quantity='1',unit_price='30.00',amount='30.00')],subtotal='120.00',tax='24.00',total='144.00'),
    dict(file='03-it-services.pdf',vendor='Cedar IT Services',invoice_number='CIT-901',invoice_date='2026-12-02',due_date='2026-12-16',currency='USD',items=[dict(description='Network support hours',quantity='3',unit_price='60.00',amount='180.00')],subtotal='180.00',tax='0.00',total='180.00'),
    dict(file='04-scanned-catering.pdf',vendor='Meadow Catering',invoice_number='MC-220',invoice_date='2026-12-03',due_date='2026-12-17',currency='GBP',items=[dict(description='Lunch portions',quantity='20',unit_price='8.50',amount='170.00'),dict(description='Delivery',quantity='1',unit_price='15.00',amount='15.00')],subtotal='185.00',tax='37.00',total='222.00'),
    dict(file='05-wrong-total.pdf',vendor='Oak Safety Equipment',invoice_number='OSE-77',invoice_date='2026-12-04',due_date='2027-01-03',currency='EUR',items=[dict(description='Safety vests',quantity='10',unit_price='7.20',amount='72.00')],subtotal='72.00',tax='14.40',total='864.00'),
    dict(file='06-faint-scan.pdf',vendor='Willow Cleaning',invoice_number='WC-66',invoice_date='2026-12-05',due_date='2026-12-19',currency='GBP',items=[dict(description='Cleaning visits',quantity='2',unit_price='85.00',amount='170.00')],subtotal='170.00',tax='34.00',total='204.00'),
]

for i, c in enumerate(CASES):
    doc=fitz.open(); p=doc.new_page(width=595,height=842)
    accent=[(0.08,0.28,0.25),(0.20,0.25,0.45),(0.35,0.20,0.12)][i%3]
    def put(x,y,text,size=11,bold=False):
        p.insert_text((x,y),text,fontsize=size,fontname='hebo' if bold else 'helv',color=accent if bold else (0.1,0.1,0.1))
    put(40,40,'FICTIONAL TEST INVOICE - NOT FOR PAYMENT',9)
    if i%3==0:
        put(40,82,c['vendor'],21,True); put(410,120,'INVOICE',20,True)
        put(40,115,'Supplier: '+c['vendor']); put(40,140,'Bill to: Example Borough Council')
        put(40,170,'Invoice number: '+c['invoice_number']); put(340,170,'Currency: '+c['currency'])
        put(40,195,'Invoice date: '+c['invoice_date']); put(340,195,'Due date: '+c['due_date'])
    elif i%3==1:
        put(40,85,'TAX INVOICE',24,True);put(40,120,'From: '+c['vendor'],16,True)
        put(40,155,'To: Example Borough Council');put(40,185,'Document no. '+c['invoice_number'])
        put(320,155,'Issued '+c['invoice_date']);put(320,185,'Pay by '+c['due_date']);put(40,215,'All amounts in '+c['currency'])
    else:
        put(40,80,c['vendor'],23,True);put(40,115,'INVOICE #'+c['invoice_number'],17,True)
        put(40,150,'Customer: Example Borough Council');put(40,180,'Date issued '+c['invoice_date'])
        put(320,180,'Due '+c['due_date']);put(40,210,'Billing currency '+c['currency'])
    p.draw_rect(fitz.Rect(38,245,557,275),fill=(.93,.95,.94),color=None)
    for x,t in [(45,'Description'),(315,'Qty'),(385,'Unit price'),(480,'Amount')]: put(x,265,t,11,True)
    y=300
    for item in c['items']:
        for x,k in [(45,'description'),(315,'quantity'),(385,'unit_price'),(480,'amount')]:put(x,y,item[k])
        p.draw_line((40,y+12),(555,y+12),color=(.8,.8,.8));y+=45
    for label,key in [('Subtotal','subtotal'),('Tax','tax'),('Total due','total')]:
        put(345,y+20,label,12,True);put(465,y+20,c[key],12,True);y+=30
    put(40,y+80,'Please quote '+c['invoice_number']+' on correspondence.')
    put(40,795,'Synthetic verification fixture. No bank details; no real supplier.',9)
    if i in (3,5):
        pix=p.get_pixmap(matrix=fitz.Matrix(1.4,1.4),colorspace=fitz.csGRAY)
        if i==5:
            pix.gamma_with(.45)
        scan=fitz.open();scan.new_page(width=595,height=842).insert_image(p.rect,pixmap=pix)
        scan.save(OUT/c['file']);scan.close()
    else:doc.save(OUT/c['file'])
    doc.close()

(OUT/'expected.json').write_text(json.dumps(CASES,indent=2),encoding='utf-8')
print(f'Wrote {len(CASES)} varied fictional invoice fixtures and expected values.')
