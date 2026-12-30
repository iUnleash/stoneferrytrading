"""Builds the pouch pages at /s/<token>/ (one per pouch, opened by the QR code on each pouch).
To update: edit lots.json (lab results go under each lot's "us_lab"), put any lab PDF in /s/reports/,
then run:  python3 _tools/pouch-pages/build.py   from the repo root, and commit + push."""
import json,re,html,os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..'))
lots=json.load(open(os.path.join(HERE,'lots.json'))); pouches=json.load(open(os.path.join(HERE,'pouches.json')))
src=open(os.path.join(ROOT,'privacy/index.html')).read()
head=src[:src.index('<style>')]
head=re.sub(r'<title>.*?</title>','<title>{TITLE} | Stoneferry Trading</title>',head)
head=re.sub(r'<meta name="description"[^>]*>','<meta name="robots" content="noindex, nofollow">',head)
head=re.sub(r'<link rel="canonical"[^>]*>\n','',head)
css=src[src.index('<style>'):src.index('</style>')+8]
hdr=src[src.index('<body>')+6:src.index('</header>')+9]
E=html.escape
extra='''<style>.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px 24px;margin-top:28px;padding:20px 22px;background:#fff;border:1px solid var(--line);border-radius:6px;max-width:760px}
.kv span{display:block;font-family:var(--font-mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--stone-ink)}.kv b{font-weight:600}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;max-width:760px;margin-top:14px;font-size:15px}th{text-align:left;font-family:var(--font-mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--stone-ink);border-bottom:1px solid var(--ink);padding:6px 8px 6px 0}
td{padding:7px 8px 7px 0;border-bottom:1px solid var(--line)}td:last-child,th:last-child{text-align:right;padding-right:0}.pend{color:var(--saffron-ink);font-weight:600}.note{font-size:14px;color:var(--stone-ink)}</style>'''
UNITS={'Moisture':'%','Volatile oil':'mL / 100 g','Total ash':'%','Acid-insoluble ash':'%','Salmonella':'per 25 g','E. coli':'CFU / g','Aerobic plate count':'CFU / g','Yeast & mold':'CFU / g'}
def tbl(rows): return '<div class="tw"><table><tr><th>Test</th><th>Unit</th><th>Result</th></tr>'+''.join(f'<tr><td>{E(a)}</td><td>{E(u)}</td><td{cl}>{E(r)}</td></tr>' for a,u,r,cl in rows)+'</table></div>'
n=0
for p,v in pouches.items():
    c=v['code']; L=lots[c]; st=L.get('supplier_test'); lab=L['us_lab']
    ss=L.get('supplier_spec')
    if st and ss:
        UNIT={'Moisture':'%','Total ash':'%','Acid-insoluble ash':'%'}
        def rv(t):
            if t=='Particle size': return ss['Particle size result']
            v=st.get(t,'')
            if t=='Volatile oil' and ss[t]=='n/a': return 'n/a'
            if not v or v=='Not tested': return 'Not tested'
            return v+UNIT.get(t,'')
        rows=[(t,ss[t],rv(t),'' if rv(t) not in ('Not tested','n/a') else ' class="note"') for t in ['Purity','Moisture','Volatile oil','Total ash','Acid-insoluble ash','Particle size','Aerobic plate count','Yeast & mold','E. coli','Salmonella']]
        ct='<div class="tw"><table><tr><th>Test</th><th>Spec</th><th>Result</th></tr>'+''.join(f'<tr><td>{E(a)}</td><td>{E(s_)}</td><td{cl}>{E(r)}</td></tr>' for a,s_,r,cl in rows)+'</table></div>'+f'<p class="note">Spec: the supplier\'s spec sheet ({E(ss["source"])}). Results: {E(st["source"])}, not checked by a US lab.</p>'
    elif st:
        ct=tbl([(t,'' if t=='Salmonella' else UNITS[t],st[t],'') for t in UNITS if t in st])+f'<p class="note">Source: {E(st["source"])}. Supplier numbers, not yet checked by a US lab.</p>'
    else: ct='<p>The supplier\'s specification and certificate of analysis will be added here when received.</p>'
    res=lab.get('results',{})
    lt=tbl([(t,UNITS[t],res.get(t) or 'Pending','' if res.get(t) else ' class="pend"') for t in UNITS])
    if any(res.values()):
        meta=' · '.join(x for x in [E(lab.get('lab_name','')),('Report date '+E(lab['report_date'])) if lab.get('report_date') else ''] if x)
        lnote=f'<p class="note">{meta}.</p>' if meta else ''
        if lab.get('report_pdf'): lnote+=f'<p><a href="/s/reports/{E(lab["report_pdf"])}">Download the lab report (PDF)</a></p>'
    else: lt=''; lnote='<p>This evaluation sample has not been tested at a US lab. Before any order ships, a sealed sample from that lot is tested at an accredited US lab for Salmonella, E. coli, aerobic plate count, and yeast and mold, and the results are sent to you.</p>'
    body=f'''<body>{hdr}
<main><div class="wrap">
<div class="eyebrow">Evaluation sample · pouch {p}</div>
<h1>{E(L["product"])}</h1>
<p><i>{E(L["latin"])}</i> · {E(L["cut"])} · {E(L["steam"])}</p>
<div class="kv"><div><span>Lot code</span><b>{c}</b></div><div><span>Pouch</span><b>{p}</b></div><div><span>Origin</span><b>Egypt</b></div><div><span>Net weight</span><b>4 oz (113 g)</b></div><div><span>Packed</span><b>{E(L["packed"])}</b></div><div><span>Storage</span><b>Cool, dry place</b></div></div>
<h2>{"US lab results" if any(res.values()) else "US lab testing"}</h2>{lt}{lnote}
<h2>Supplier specification and test results</h2>{ct}
<h2>Questions or a quote</h2><p>Email omar@stoneferrytrading.com or call +1 (703) 996-9726. Price, minimum order and lead time are quoted on request.</p>
<p class="note">Evaluation sample, not for resale.</p>
</div></main>
<script src="/assets/site-analytics.js" defer></script>
</body></html>'''
    d=os.path.join(ROOT,'s',v['token']); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w').write(head.replace('{TITLE}',f'{L["product"]} sample {p}')+css+extra+'</head>\n'+body); n+=1
os.makedirs(os.path.join(ROOT,'s','reports'),exist_ok=True)
open(os.path.join(ROOT,'s','index.html'),'w').write('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/"><title>Stoneferry Trading</title>')
print(n,'pouch pages built')
