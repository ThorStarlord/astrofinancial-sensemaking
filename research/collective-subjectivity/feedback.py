"""Descriptive quarterly material conditions, expectations, policy; no fit."""
import hashlib, importlib.util, json, math, sys, time
from datetime import date, datetime
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from urllib.parse import urlencode
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("focus",ROOT/"human-mediated"/"study.py")
focus=importlib.util.module_from_spec(spec);spec.loader.exec_module(focus)
def retry(fn):
    for i in range(3):
        try:return fn()
        except HTTPError as e:
            if e.code not in (502,503,504) or i==2:raise
            time.sleep(2*(i+1))
def inflation():
    url="https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?"+urlencode({"formato":"json","dataInicial":"01/01/2018","dataFinal":"31/12/2025"})
    def read():
        with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=45) as r:
            raw=r.read(2000001);status=r.status
        return raw,status
    raw,status=retry(read)
    if status!=200 or len(raw)>2000000:raise ValueError("Invalid monthly inflation response")
    rows=json.loads(raw);m={}
    for x in rows:
        d=datetime.strptime(x["data"],"%d/%m/%Y").date();v=float(x["valor"])
        if d.day!=1 or d in m or not math.isfinite(v) or v<=-100:raise ValueError("Invalid monthly data")
        m[d]=v
    expected=[date(y,i,1) for y in range(2018,2026) for i in range(1,13)]
    if sorted(m)!=expected:raise ValueError("Month coverage mismatch")
    return expected,m,{"url":url,"status":status,"rows":len(m),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def sign(x):return "+" if x>1e-9 else "-" if x< -1e-9 else "0"
def main():
    prev=json.loads((ROOT/"human-mediated"/"aggregate-result.json").read_text())
    dates,f,fr,_,_=retry(focus.retrieve)
    if [r["sha256"] for r in fr]!=[r["sha256"] for r in prev["survey_receipts"]]:raise ValueError("Prior Focus hash mismatch")
    pd,pv,pr=retry(lambda:focus.acquire(432))
    if [r["sha256"] for r in pr]!=[r["sha256"] for r in prev["macro_receipts"] if r["code"]==432]:raise ValueError("Prior policy hash mismatch")
    months,ipca,ir=inflation()
    pol=dict(zip(pd,map(float,pv)))
    rows=[]
    for y in range(2019,2026):
        for q in range(1,5):
            month=q*3;d=max(t for t in dates if t.year==y and t.month==month)
            k=months.index(date(y,month,1));trailing=100*(math.prod(1+ipca[m]/100 for m in months[k-11:k+1])-1)
            rows.append({"quarter":f"{y}Q{q}","reference_date":str(d),"trailing_ipca_pct":trailing,"forward_12m_focus_median_pct":float(f[dates.index(d),0]),"selic_target_pct":pol[d]})
    pair=Counter();nextpolicy=Counter()
    for i in range(1,len(rows)):
        a,b=rows[i-1:i+1];ri=sign(b["trailing_ipca_pct"]-a["trailing_ipca_pct"]);ei=sign(b["forward_12m_focus_median_pct"]-a["forward_12m_focus_median_pct"])
        pair[ri+":"+ei]+=1
        if i+1<len(rows):
            pi=sign(rows[i+1]["selic_target_pct"]-b["selic_target_pct"]);nextpolicy[ei+":"+pi]+=1
    out={"evidence_status":"retrospective descriptive quarterly co-movements, not identified feedback","protocol_sha256":hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"focus_receipts":fr,"policy_receipts":pr,"ipca_receipt":ir,"rows":rows,"realized_change:expected_change":dict(pair),"expected_change:next_policy_change":dict(nextpolicy),"limits":["Different trailing and forward horizons; no forecast error","Reference-period revised historical data, not release vintage","No causal effect, no astrology fit or participant-level inference"]}
    print("REFLEXIVITY_RESULT "+json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
