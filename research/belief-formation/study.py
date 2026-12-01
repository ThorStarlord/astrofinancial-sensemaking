"""Independent unadjusted aggregate reanalysis; no respondent records emitted."""
from collections import Counter
import hashlib, io, json, math, re, statistics as st
from pathlib import Path
import pandas as pd
from probe import acquire
HERE=Path(__file__).resolve().parent
PREFIX="ReplicationDirectory/"
EXPECTED_SHA="88064ca96747255697e518f9ea6b4267b3c0a0a3271dd9c0deb679ea0c46e8e0"
def member(z, name):
    path=PREFIX+name
    info=z.getinfo(path)
    if info.file_size>30_000_000: raise ValueError("Member size limit")
    raw=z.read(info)
    return raw, {"member":path,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def source(z,name):
    raw,rec=member(z,name)
    return raw.decode("utf-8",errors="replace"),rec
def data(z,name,columns):
    raw,rec=member(z,name)
    with pd.io.stata.StataReader(io.BytesIO(raw), columns=columns) as reader:
        labels=reader.variable_labels()
        frame=reader.read()
    rec.update(rows=len(frame),columns=columns,labels={k:labels.get(k,"") for k in columns})
    if set(columns)!=set(frame.columns): raise ValueError("Unexpected columns")
    return frame,rec
def group_label(x):
    return str(x).strip().lower() if not pd.isna(x) else None
def cell(values,total):
    v=[float(x) for x in values if not pd.isna(x)]
    if len(v)<30 or not all(map(math.isfinite,v)): raise ValueError("Insufficient/nonfinite outcomes")
    return {"assigned":int(total),"n":len(v),"missing":int(total-len(v)),"mean":st.mean(v),"sd":st.stdev(v),
            "zero_count":sum(x==0 for x in v),"twenty_count":sum(x==20 for x in v)}
def contrast(cells,weights):
    value=sum(w*c["mean"] for c,w in zip(cells,weights))
    se=math.sqrt(sum(w*w*c["sd"]**2/c["n"] for c,w in zip(cells,weights)))
    return {"difference":value,"se":se,"normal_95":[value-1.96*se,value+1.96*se]}
def factorial(z):
    code,src=source(z,"analysis/table6.do")
    clean,cs=source(z,"cleaning/clean_dag_updating_govspend.do")
    print("TABLE6_SOURCE "+json.dumps({"analysis":code.splitlines()[:38],"cleaning":[line for line in clean.splitlines() if any(k in line.lower() for k in ("govspend_12","inflation_12","treatment_info","treatment_narrative","tr_information","tr_narrative"))]}),flush=True)
    cols=["Tr_narrative","Tr_information","govspend_12","inflation_12"]
    df,rec=data(z,"processed/dag_updating.dta",cols)
    narrative=df.Tr_narrative.map(group_label).astype(object)
    info=df.Tr_information.map(group_label).astype(object)
    narr=set(narrative.dropna()); infos=set(info.dropna())
    print("FACTORIAL_SCHEMA "+json.dumps({"receipt":rec,"narrative_labels":sorted(narr),"info_labels":sorted(infos),"missing_narrative":int(narrative.isna().sum()),"missing_info":int(info.isna().sum())}),flush=True)
    if narr!={"govspend","energy"}: raise ValueError("Unknown narrative labels")
    # Only unambiguous decoded labels that explicitly identify the high/low assignment.
    low=[x for x in infos if "low" in x and "high" not in x]; high=[x for x in infos if "high" in x and "low" not in x]
    if len(infos)!=2 or len(low)!=1 or len(high)!=1: raise ValueError("Unknown information labels")
    result={"analysis_source":src,"cleaning_source":cs,"data":rec,"groups":{},"contrasts":{},"assignment_labels":{"low":low[0],"high":high[0]},"unassigned":int((narrative.isna()|info.isna()).sum())}
    for n in ("govspend","energy"):
        result["groups"][n]={}
        for k,label in (("low",low[0]),("high",high[0])):
            subset=df[(narrative==n)&(info==label)]
            result["groups"][n][k]={v:cell(subset[v],len(subset)) for v in ("govspend_12","inflation_12")}
    for v in ("govspend_12","inflation_12"):
        g=[result["groups"][n][k][v] for n in ("govspend","energy") for k in ("high","low")]
        result["contrasts"][v]={"govspend":contrast(g[:2],[1,-1]),"energy":contrast(g[2:],[1,-1]),"interaction":contrast(g,[1,-1,-1,1])}
    return result
def narrative(z):
    code,src=source(z,"analysis/table4.do")
    print("TABLE4_SOURCE "+json.dumps(code.splitlines()[:53]),flush=True)
    w1=re.findall(r"(?im)^\s*local\s+outcomes_w1\s+([^\r\n]+)",code)
    w2=re.findall(r"(?im)^\s*local\s+outcomes_w2\s+([^\r\n]+)",code)
    def parse(matches):
        if len(matches)!=1: raise ValueError("Unresolved outcome macro")
        s=matches[0].split("//")[0].strip().strip('"').strip()
        result=s.split()
        if not result or not all(re.fullmatch(r"[A-Za-z_]\w*",x) for x in result): raise ValueError("Unresolved outcome names")
        return result
    a,b=parse(w1),parse(w2)
    columns=list(dict.fromkeys(["Tr"]+a+b))
    df,rec=data(z,"processed/dag_pooled.dta",columns)
    tr=df.Tr.map(group_label).astype(object)
    labels=set(tr.dropna())
    print("NARRATIVE_SCHEMA "+json.dumps({"receipt":rec,"w1":a,"w2":b,"labels":sorted(labels)}),flush=True)
    if labels!={"control","energy","pudem"}: raise ValueError("Unresolved narrative arm labels")
    groups={}
    for label in ("control","energy","pudem"):
        subset=df[tr==label]
        groups[label]={v:cell(subset[v],len(subset)) for v in columns[1:]}
    return {"analysis_source":src,"data":rec,"outcomes_w1":a,"outcomes_w2":b,"unassigned":int(tr.isna().sum()),"groups":groups,"contrasts_vs_control":{label:{v:contrast([groups[label][v],groups["control"][v]],[1,-1]) for v in columns[1:]} for label in ("energy","pudem")}}
def main():
    z,receipt=acquire()
    if receipt["sha256"]!=EXPECTED_SHA: raise ValueError("Archive SHA changed")
    result={"archive":receipt,"method":"Unadjusted aggregate reanalysis of author-processed experimental records; independent cell variances; approximate normal intervals; same sample, not replication","pandas":pd.__version__,"factorial":factorial(z)}
    print("FACTORIAL_RESULT "+json.dumps(result["factorial"],sort_keys=True,allow_nan=False),flush=True)
    try:
        result["narrative"]=narrative(z)
    except (ValueError,KeyError,TypeError) as exc:
        result["narrative"]={"status":"not_evaluable","reason":str(exc)[:500]}
    print("BELIEF_RESULT "+json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
