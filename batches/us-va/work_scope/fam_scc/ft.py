import requests,json,sys
FT="https://www.scc.virginia.gov/DocketSearch/Home/FilterPdfSearch"
sys.path.insert(0,"scripts")
from fetch import CHROME_UA
H={"User-Agent":CHROME_UA,"Accept-Language":"en-US,en;q=0.9"}
out={}
for term in sys.argv[1:]:
    p={"keyword":term,"keyword2":"","keywordPrefix":"1","rowStart":0,"value":"5","numberRecords":100,"sort":"20","sortDir":"1","caseNum":"","caseName":"","docNum":"","docName":"","fromDate":"","toDate":"","caption":"","caseType":"","section":""}
    r=requests.get(FT,params=p,headers=H,timeout=120)
    try: d=r.json()
    except Exception: print(term,r.status_code,r.text[:100]);continue
    recs=d.get("Records") or []
    cases={}
    for x in recs: cases.setdefault(x.get("Matter_ID"),[]).append((x.get("DocName") or "")[:90])
    print(term,'total',d.get("Total"),{k:len(v) for k,v in cases.items()})
    out[term]={"total":d.get("Total"),"cases":{k:v[:2] for k,v in cases.items()}}
json.dump(out,open('batches/us-va/work_scope/fam_scc/ft_out.json','w'),indent=1)
