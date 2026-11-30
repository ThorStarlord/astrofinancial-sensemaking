"""Run the frozen official BCB SGD 1 reference-rate inquiry; aggregate outputs only."""
import hashlib
import json
import math
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, date, timedelta
from pathlib import Path
import sys
import numpy as np
import swisseph as swe
import astronomy as a
from astrofinancial.study import fit_predict

assert swe.version == "2.10.03"
assert np.__version__ == "2.3.5"
assert hashlib.sha1(b"blob " + str(len(Path(a.__file__).with_name("astronomy.py").read_bytes())).encode() + b"\0" + Path(a.__file__).with_name("astronomy.py").read_bytes()).hexdigest() == "1a48fdf620540df22fcf421d0df0c2c016999e52"

def retrieve():
    data = {}
    receipts = []
    for start, end in (("01/01/2016","31/12/2020"),("01/01/2021","31/12/2025")):
        url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?" + urllib.parse.urlencode(
            {"formato":"json","dataInicial":start,"dataFinal":end})
        req = urllib.request.Request(url, headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingResearch/0.4.2"})
        with urllib.request.urlopen(req, timeout=40) as response:
            raw = response.read(2_000_001)
            if len(raw)>2_000_000: raise ValueError("unexpected payload size")
            status = response.status
        arr = json.loads(raw)
        if not isinstance(arr,list): raise ValueError("unexpected BCB payload")
        lo,hi = [datetime.strptime(x,"%d/%m/%Y").date() for x in (start,end)]
        prev = None
        for row in arr:
            d = datetime.strptime(row["data"],"%d/%m/%Y").date()
            v = float(row["valor"])
            if not lo<=d<=hi or d in data or (prev is not None and d<=prev) or d.weekday()>4 or not math.isfinite(v) or v<=0:
                raise ValueError("invalid, repeated or unordered rate")
            data[d] = v
            prev = d
        receipts.append({"url":url,"status":status,"rows":len(arr),"sha256":hashlib.sha256(raw).hexdigest()})
    dates = sorted(data)
    years = Counter(d.year for d in dates)
    gaps = Counter((b-a).days for a,b in zip(dates,dates[1:]))
    if any(years[y]<220 for y in range(2016,2026)) or max(gaps)>7:
        raise ValueError("coverage sanity screen failed")
    return dates,np.array([data[d] for d in dates]),receipts,dict(years),dict(gaps)

def sky(dates):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    rows=[]; errors=[]; sign_disagreements=0
    for d in dates:
        jd=swe.julday(d.year,d.month,d.day,15.0,swe.GREG_CAL)
        t=a.Time.Make(d.year,d.month,d.day,15,0,0)
        vals=[]
        for b,sid in [(swe.SUN,False),(swe.MOON,False),(swe.MOON,True)]:
            p,flags=swe.calc_ut(jd,b,swe.FLG_MOSEPH | (swe.FLG_SIDEREAL if sid else 0))
            if not flags&swe.FLG_MOSEPH or bool(flags&swe.FLG_SIDEREAL)!=sid: raise ValueError("unexpected engine flag")
            vals.append(p[0]%360)
        for v,body in zip(vals[:2],[a.Body.Sun,a.Body.Moon]):
            q=a.Ecliptic(a.GeoVector(body,t,True)).elon%360
            errors.append(abs((v-q+180)%360-180)*3600)
            sign_disagreements+=int(v//30 != q//30)
        rows.append(vals)
    return np.array(rows),{"max_error_arcsec":max(errors),"comparisons":len(errors),"within_60_arcsec":sum(e<=60 for e in errors),"sign_disagreements":sign_disagreements}

def compare(base,extra,y,tr,ho,binary):
    pred=fit_predict(base[tr],y[tr],base[ho])
    aug=np.column_stack([base,extra])
    alt=fit_predict(aug[tr],y[tr],aug[ho])
    if binary: pred,alt=np.clip(pred,0,1),np.clip(alt,0,1)
    x=(y[ho]-pred)**2; z=(y[ho]-alt)**2; diff=x-z
    n=len(diff); rng=np.random.default_rng(7129)
    starts=rng.integers(0,n,size=(4000,(n+9)//10))
    idx=((starts[:,:,None]+np.arange(10))%n).reshape(4000,-1)[:,:n]
    ci=np.quantile(diff[idx].mean(axis=1),[.00625,.99375]).tolist()
    rel=float(diff.mean()/x.mean()) if x.mean()>0 else None
    exposed=extra[ho].astype(bool)
    return {"baseline_loss":float(x.mean()),"augmented_loss":float(z.mean()),"relative_improvement":rel,
            "paired_loss_difference_interval_98_75":ci,"meets_5pct_threshold":rel is not None and rel>=.05,
            "fixed_n":int(exposed.sum()),"nonfixed_n":int((~exposed).sum()),
            "fixed_mean":float(y[ho][exposed].mean()),"nonfixed_mean":float(y[ho][~exposed].mean())}

def main():
    dates,p,receipts,years,gaps=retrieve()
    s,check=sky(dates)
    r=np.diff(np.log(p),prepend=np.nan); i=np.arange(20,len(p)-6); j=i+1
    cutoff=date(2021,12,31)
    tr=np.array([dates[k+5]<=cutoff for k in j]); ho=np.array([dates[k]>cutoff for k in j])
    assert tr.sum()>1000 and ho.sum()>800
    phase=(s[j,1]-s[j,0])%360; rad=np.deg2rad(phase); tithi=np.floor(phase/12).astype(int)
    year=np.array([2*math.pi*(dates[k].timetuple().tm_yday-1)/365.2425 for k in i])
    base=np.column_stack([r[i],[np.abs(r[k-19:k+1]).mean() for k in i],
        [r[k-4:k+1].sum() for k in i],[(dates[k]-dates[k-1]).days for k in i],
        *[[float(dates[k].weekday()==w) for k in i] for w in range(4)],
        np.sin(year),np.cos(year),np.sin(rad),np.cos(rad),
        *[(tithi==k).astype(float) for k in range(29)]])
    peaks=np.array([float(p[k]>np.r_[p[k-5:k],p[k+1:k+6]].max()) for k in j])
    results={}
    for name,y in [("strict_peak",peaks),("absolute_log_change",np.abs(r[j]))]:
        results[name]={}
        for frame,col in [("tropical",1),("lahiri",2)]:
            fixed=(np.floor(s[j,col]/30).astype(int)%3==1).astype(float)
            results[name][frame]=compare(base,fixed,y,tr,ho,name=="strict_peak")
    arow={"source":"Banco Central do Brasil SGS 1 / ODbL","data_class":"real_reference_rates",
          "first_date":str(dates[0]),"last_date":str(dates[-1]),"observations":len(dates),"years":years,"gap_days":gaps,
          "acquisition":receipts,"eligible":len(i),"train":int(tr.sum()),"purged":int((~(tr|ho)).sum()),"holdout":int(ho.sum()),
          "train_last_target":str(dates[j[tr][-1]]),"holdout_first_target":str(dates[j[ho][0]]),"holdout_last_target":str(dates[j[ho][-1]]),
          "holdout_peak_count":int(peaks[ho].sum()),
          "astronomy_crosscheck":check,"holdout_near_sign_boundary_60_arcsec":{f:int((np.minimum(s[j[ho],c]%30,30-s[j[ho],c]%30)<=1/60).sum()) for f,c in [("tropical",1),("lahiri",2)]},
          "results":results,"evidence_status":"retrospective exploratory historical reference-rate inquiry; not the equity study"}
    print("PTAX_RESULT "+json.dumps(arow,allow_nan=False,sort_keys=True))

if __name__=="__main__":
    main()
