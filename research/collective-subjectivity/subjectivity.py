"""Descriptive weighted adult self-report statistics; no person-level output or linkage across waves."""
import csv, hashlib, io, json, math, re, tempfile, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
from openpyxl import load_workbook
from hps_probe import fetch

HERE=Path(__file__).resolve().parent
WAVES={61:{"n":68454,"sha256":"25f0fc46daa838af026485a10a43f8645a54c483504f569460374995a62fe177","period":"2023-08-23 to 2023-09-04","response_rate_pct":6.4},
       63:{"n":79371,"sha256":"74e0f6a49b35504aeadd495f2e69f72b235e48b2fe4d7f39d58f0fef7e6e69b4","period":"2023-10-18 to 2023-10-30","response_rate_pct":7.3}}
ORD={"PRICECHNG":("1)","increased","2)","3)","4)"),
     "PRICESTRESS":("1) Very stressful","2) Moderately stressful","3) A little stressful","4) Not at all stressful"),
     "EXPNS_DIF":("1) Not at all difficult","2) A little difficult","3) Somewhat difficult","4) Very difficult"),
     "PRICECONCRN":("1) Very concerned","2) Somewhat concerned","3) A little concerned","4) Not at all concerned")}
MULT={"PRICECOPE8":"Delay major purchases","PRICECOPE12":"Increase use of credit cards","PRICECOPE15":"Ask friends and/or family for help",
      "SPND_SRCRV4":"Borrowing from friends or family"}
FIELDS=list(ORD)+list(MULT)
KEY="SCRAM"
def flat(row):return " | ".join(str(v).strip() for v in row if v is not None)
def normal(s):return re.sub(r"\s+"," ",s).casefold().strip()
def dictionary(z,name):
    raw=z.read(name);wb=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    rows=list(wb["Data Dictionary"].iter_rows(values_only=True))
    selected={}; warnings=[]
    for field in FIELDS:
        hits=[i for i,row in enumerate(rows) if any(str(v).strip().upper()==field for v in row if v is not None)]
        # A description row immediately followed by the Values row qualifies the code.
        hits=[i for i in hits if "description" in normal(flat(rows[i])) and "values" in normal(flat(rows[i+1]))]
        if len(hits)!=1:raise ValueError(f"Ambiguous or absent codebook item {field}")
        i=hits[0]; desc=flat(rows[i]);values=flat(rows[i+1]);nv=normal(values)
        required=ORD[field] if field in ORD else ("1)",MULT[field],"-99)","not selected","-88)")
        if not all(normal(x) in nv for x in required):raise ValueError(f"Unexpected value coding for {field}: {values}")
        if field=="PRICESTRESS" and "3.10" not in desc:
            warnings.append("PRICESTRESS description phase-list omits 3.10; column and value labels exist in both phase-3.10 PUFs; official phase questionnaire and published stress table corroborate item. Actual response counts checked.")
        selected[field]={"description":desc,"values":values}
    # Verify the public, opaque record ID is documented for replicate-weight joining.
    key_rows=[i for i,row in enumerate(rows) if any(str(v).strip().upper()==KEY for v in row if v is not None)]
    key_confirmed=any("linking replicate weights" in normal(" ".join(flat(x) for x in rows[max(0,i-1):i+5])) for i in key_rows)
    wb.close()
    return {"sha256":hashlib.sha256(raw).hexdigest(),"items":selected,"warnings":warnings,"replicate_join_key_confirmed":key_confirmed}
def integer(value,allowed):
    v=value.strip()
    if not v:return -777
    f=float(v)
    if not math.isfinite(f) or not f.is_integer() or int(f) not in allowed:raise ValueError("Unexpected item code")
    return int(f)
def estimate(mask,success,w):
    n=int(mask.sum())
    if n<100:return {"status":"suppressed_insufficient_records","n":n}
    den=float(w[mask].sum());num=float(w[mask&success].sum())
    if den<=0:raise ValueError("Nonpositive estimate denominator")
    return {"n":n,"weight_sum":den,"weighted_numerator":num,"pct":100*num/den}
def analyse(week,path,receipt):
    cfg=WAVES[week]
    if receipt["sha256"]!=cfg["sha256"]:raise ValueError("Archive bytes differ from schema probe")
    with zipfile.ZipFile(path) as z:
        data=f"pulse2023_puf_{week}.csv";rep=f"pulse2023_repwgt_puf_{week}.csv";book=f"pulse2023_data.dictionary_CSV_{week}.xlsx"
        schema=dictionary(z,book)
        print("HPS_CODEBOOK "+json.dumps({"week":week,**schema},sort_keys=True),flush=True)
        weights=[];items={k:[] for k in FIELDS};keys=[];can_join=False
        with z.open(data) as stream:
            reader=csv.reader(io.TextIOWrapper(stream,encoding="utf-8-sig"));cols=next(reader)
            index={k:cols.index(k) for k in ["WEEK","PWEIGHT"]+FIELDS}
            can_join=schema["replicate_join_key_confirmed"] and KEY in cols and rep in z.namelist()
            if can_join:index[KEY]=cols.index(KEY)
            for row in reader:
                if len(row)!=len(cols) or integer(row[index["WEEK"]],{week})!=week:raise ValueError("PUF row/week mismatch")
                w=float(row[index["PWEIGHT"]])
                if not math.isfinite(w) or w<=0:raise ValueError("Invalid person weight")
                weights.append(w)
                if can_join:keys.append(row[index[KEY]].strip())
                for field in FIELDS:
                    allowed={1,2,3,4,-99,-88} if field in ORD else {1,-99,-88}
                    items[field].append(integer(row[index[field]],allowed))
        if len(weights)!=cfg["n"]:raise ValueError(f"Official response count mismatch for wave {week}: {len(weights)}")
        w=np.asarray(weights);v={k:np.asarray(x,dtype=np.int16) for k,x in items.items()}
        inc=v["PRICECHNG"]==1;stress=v["PRICESTRESS"];expense=v["EXPNS_DIF"]
        validstress=inc & np.isin(stress,[1,2,3,4])
        joint=validstress & np.isin(expense,[1,2,3,4])
        if int(validstress.sum())<100 or int(joint.sum())<100:raise ValueError("Insufficient valid stress/expense records")
        masks={"all_eligible":validstress,**{str(i):joint&(expense==i) for i in range(1,5)}}
        groups={k:estimate(m,stress==1,w) for k,m in masks.items()}
        # The four expense groups are the denominator groups; cell proportions use each expense group's denominator.
        joint_table={}
        for i in range(1,5):
            group=joint&(expense==i)
            if group.sum()<100:raise ValueError("Insufficient expense group")
            joint_table[str(i)]={str(j):estimate(group,stress==j,w) for j in range(1,5)}
        stress_dist={str(i):estimate(validstress,stress==i,w) for i in range(1,5)}
        coping={}
        for i in range(1,5):
            base=validstress&(stress==i);cg={}
            for field in ["PRICECONCRN"]+list(MULT):
                valid=np.isin(v[field],[1,2,3,4] if field=="PRICECONCRN" else [1,-99])
                cg[field]=estimate(base&valid,v[field]==1,w)
                cg[field]["missing_or_ineligible_n"]=int((base&~valid).sum())
            coping[str(i)]=cg
        # SDR standard errors use an ephemeral join only; no public record keys retained or emitted.
        rep_status="not available: documented join key or replicate member missing"
        if can_join:
            if len(set(keys))!=len(keys) or any(not k for k in keys):raise ValueError("Invalid opaque PUF key")
            lookup={k:i for i,k in enumerate(keys)}
            sums={k:np.zeros(80) for k in masks};nums={k:np.zeros(80) for k in masks}
            seen=set()
            with z.open(rep) as stream:
                rd=csv.reader(io.TextIOWrapper(stream,encoding="utf-8-sig"));cols=next(rd)
                candidates={int(m.group(1)):i for i,name in enumerate(cols) if (m:=re.fullmatch(r"PWEIGHT_?([1-9][0-9]*)",name,re.I))}
                if KEY not in cols or set(candidates)!=set(range(1,81)):
                    rep_status="not available: exact public key or 80 person replicate-weight columns not found"
                else:
                    ki=cols.index(KEY);ix=[candidates[i] for i in range(1,81)]
                    for row in rd:
                        key=row[ki].strip()
                        if key not in lookup or key in seen:raise ValueError("Replicate join mismatch")
                        seen.add(key);i=lookup[key];rw=np.asarray([float(row[j]) for j in ix])
                        if not np.isfinite(rw).all() or (rw<0).any():raise ValueError("Invalid replicate person weights")
                        if validstress[i]:
                            sums["all_eligible"]+=rw
                            if stress[i]==1:nums["all_eligible"]+=rw
                            if joint[i]:
                                k=str(expense[i]);sums[k]+=rw
                                if stress[i]==1:nums[k]+=rw
                    if len(seen)!=len(keys):raise ValueError("Incomplete replicate join")
                    for k,x in groups.items():
                        if x.get("pct") is None:continue
                        if (sums[k]<=0).any():raise ValueError("Zero replicate denominator")
                        p=100*nums[k]/sums[k];x["sdr_standard_error_pp"]=float(np.sqrt(4/80*np.sum((p-x["pct"])**2)))
                    rep_status=f"80 person replicate weights joined to all {len(seen)} opaque records; SDR 4/80"
        return {"week":week,"period":cfg["period"],"response_rate_pct":cfg["response_rate_pct"],"archive":receipt,"members":[data,rep,book],
                "dictionary":schema,"records":len(w),"person_weight_total":float(w.sum()),
                "valid_price_increase_n":int(inc.sum()),"valid_stress_among_price_increase_n":int(validstress.sum()),"joint_valid_n":int(joint.sum()),
                "code_counts":{k:{str(a):int(b) for a,b in Counter(x.tolist()).items()} for k,x in v.items()},
                "stress_distribution":stress_dist,"very_stressed_by_expense_difficulty":groups,"weighted_joint_by_expense":joint_table,
                "concern_and_coping_by_stress":coping,"replicate_status":rep_status}
def main():
    with tempfile.TemporaryDirectory() as tmp:
        for week in WAVES:
            path=Path(tmp)/f"{week}.zip";rec=fetch(week,path);o=analyse(week,path,rec)
            o.update({"protocol_sha256":hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
            print("HPS_RESULT "+json.dumps(o,sort_keys=True,allow_nan=False),flush=True);path.unlink()
if __name__=="__main__":main()
