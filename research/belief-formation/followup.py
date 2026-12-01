"""Aggregate follow-up: documented transformation and treatment codes."""
from study import *
def read(z,name,columns):
    raw,rec=member(z,name)
    with pd.io.stata.StataReader(io.BytesIO(raw),columns=columns,convert_categoricals=False) as reader:
        labels=reader.variable_labels()
        values=reader.value_labels()
        df=reader.read()
    rec.update(rows=len(df),columns=columns,labels={k:labels.get(k,"") for k in columns},treatment_labels={int(k):str(v) for k,v in values.get("Tr",{}).items()})
    return df,rec
def narrative_followup(z):
    code,src=source(z,"analysis/table4.do")
    for s in ("foreach var in con_understanding_w2","if finished_w2==1 & Tr==1","/ r(sd)","local outcomes_w1 inflation_12","local outcomes_w2 dagcode_pudem dagcode_energy inflation_12_w2 z_con_understanding_w2"):
        if s not in code: raise ValueError("Table4 transformation differs")
    outcomes=["inflation_12","dagcode_pudem","dagcode_energy","inflation_12_w2","z_con_understanding_w2"]
    df,rec=read(z,"processed/dag_pooled.dta",["Tr","finished_w2","inflation_12","dagcode_pudem","dagcode_energy","inflation_12_w2","con_understanding_w2"])
    labels={int(k):group_label(v) for k,v in rec["treatment_labels"].items()}
    if labels!={1:"baseline",2:"energy",3:"pudem"}: raise ValueError("Unexpected narrative labels: "+str(labels))
    labels[1]="control"  # Table 4 uses Tr==1 as its reference arm; source label is baseline.
    if set(df.Tr.dropna())!={1,2,3} or df.Tr.isna().any(): raise ValueError("Unexpected treatment codes")
    reference=df.loc[(df.Tr==1)&(df.finished_w2==1),"con_understanding_w2"].dropna()
    mean=float(reference.mean()); sd=float(reference.std(ddof=1))
    if not math.isfinite(sd) or sd<=0: raise ValueError("Invalid control scale")
    df["z_con_understanding_w2"]=(df.con_understanding_w2-mean)/sd
    groups={}
    for k,name in labels.items():
        sub=df[df.Tr==k]
        paired=sub[["inflation_12","inflation_12_w2"]].dropna()
        groups[name]={"outcomes":{v:cell(sub[v],len(sub)) for v in outcomes},"finished_w2":int((sub.finished_w2==1).sum()),"paired_revision":cell(paired.inflation_12_w2-paired.inflation_12,len(sub))}
    return {"analysis_source":src,"data":rec,"control_scale":{"n":len(reference),"mean":mean,"sd":sd},"groups":groups,"contrasts_vs_control":{name:{v:contrast([groups[name]["outcomes"][v],groups["control"]["outcomes"][v]],[1,-1]) for v in outcomes} for name in ("energy","pudem")}}
def attention(z):
    code,src=source(z,"analysis/table8.do")
    print("TABLE8_SOURCE "+json.dumps(code.splitlines()),flush=True)
    if '2.Tr "Attention treatment"' not in code or "if Tr==1" not in code: raise ValueError("Unqualified treatment coding")
    macros=re.findall(r"(?im)^\s*local\s+outcomes\s+([^\r\n]+)",code)
    if len(macros)!=1: raise ValueError("Ambiguous outcome definition")
    outcomes=macros[0].strip().split()
    if not outcomes or not all(re.fullmatch(r"[A-Za-z_]\w*",v) for v in outcomes): raise ValueError("Unresolved outcomes")
    df,rec=read(z,"processed/attention_experiment.dta",["Tr"]+outcomes)
    if set(df.Tr.dropna())!={1,2} or df.Tr.isna().any(): raise ValueError("Unexpected treatment codes")
    groups={name:{v:cell(df.loc[df.Tr==k,v],int((df.Tr==k).sum())) for v in outcomes} for k,name in ((1,"control"),(2,"attention"))}
    return {"analysis_source":src,"data":rec,"outcomes":outcomes,"groups":groups,"contrasts":{v:contrast([groups["attention"][v],groups["control"][v]],[1,-1]) for v in outcomes}}
def main():
    z,receipt=acquire()
    if receipt["sha256"]!=EXPECTED_SHA: raise ValueError("Archive SHA changed")
    out={"archive":receipt,"method":"unadjusted contrasts; available cases; approximate independent-cell normal intervals"}
    for name,fn in (("narrative",narrative_followup),("attention",attention)):
        try: out[name]=fn(z)
        except (ValueError,KeyError,TypeError) as exc: out[name]={"status":"not_evaluable","reason":str(exc)[:500]}
    print("FOLLOWUP_RESULT "+json.dumps(out,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
