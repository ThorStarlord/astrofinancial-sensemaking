"""SHED annual and within-source panel analysis. Aggregate-only output."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.request import Request,urlopen
import zipfile

YEARS=(2023,2024,2025)
EXPECTED={2023:11400,2024:12295,2025:12934}
URL='https://www.federalreserve.gov/consumerscommunities/files/SHED_public_use_data_{}_%28CSV%29.zip'
MIN=30
YN={'no':0,'yes':1,'not selected':0,'selected':1}
CODES={
 'b2':{'finding it difficult to get by':1,'just getting by':2,'doing okay':3,'living comfortably':4},
 'b3':{'much worse off':1,'somewhat worse off':2,'about the same':3,'somewhat better off':4,'much better off':5},
 'i20':{'less than your income':1,'the same as your income':2,'more than your income':3},
 'i21_a':{'decreased':1,'about the same':2,'increased':3},
 'i21_b':{'decreased':1,'about the same':2,'increased':3},
 'inf4':{'much worse':1,'somewhat worse':2,'little or no effect':3,'somewhat better':4,'much better':5},
 'b0_c':{'completely':1,'very well':2,'somewhat':3,'very little':4,'not at all':5},
 'b1_b':{'always':1,'often':2,'sometimes':3,'rarely':4,'never':5},
}
COMMON=['b2','b3','i20','i21_a','i21_b','inf4','ef1','ef5c']+['inf3_'+x for x in 'abcdef']
EXTRA=['b0_c','b1_b']
BILL=['ef5d','inf5']+['ef8_'+x for x in 'abcdefghi']
BILL_LABELS=['paid a bill late','negotiated a lower payment or more time to pay','cut back on other expenses','increased income, for example, by working overtime or taking an extra job','used money from savings or a retirement account','used a credit card that i will pay off over time','borrowed or received money from friends or family','took out another type of loan, such as a payday loan or personal loan','sold or pawned something']
for x,l in zip('abcdefghi',BILL_LABELS):CODES['ef8_'+x]={**YN,l:1}
MISSING={'','.','na','n/a','nan','not asked','not applicable','missing'}
PUBLISHED={2023:[62,61,45,15,48,18],2024:[63,61,43,16,46,18],2025:[62,60,41,16,46,17]}
ATTRIBUTION='Board of Governors of the Federal Reserve System, Survey of Household Economics and Decisionmaking [dataset] (Washington: Board of Governors, 2024, 2025, 2026), https://doi.org/10.17016/datasets.002'


def numeric(s):
    s=s.strip().lower()
    if s in MISSING:return None
    x=float(s)
    if not math.isfinite(x):raise ValueError('nonfinite weight')
    return x


def parse(k,s):
    s=' '.join(s.strip().lower().replace('\u2019',"'").split())
    if s in MISSING:return None
    labels=CODES.get(k,YN)
    if s in labels:return labels[s]
    try:
        f=float(s)
        if f.is_integer() and int(f) in set(labels.values()):return int(f)
    except ValueError:pass
    # No raw record content in errors, only known field.
    raise ValueError('unqualified encoding for '+k)


def read_year(year,local=None):
    url=URL.format(year)
    if local is None:
        with urlopen(Request(url,headers={'User-Agent':'Public-SHED-research/1.0'}),timeout=90) as response:
            if response.status!=200:raise ValueError('download status')
            raw=response.read(80_000_001)
    else:raw=Path(local).read_bytes()
    if len(raw)>80_000_000:raise ValueError('archive too large')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        candidates=[x for x in z.infolist() if x.filename.lower().endswith('.csv') and not x.filename.startswith('__MACOSX/')]
        if len(candidates)!=1 or candidates[0].file_size>600_000_000:raise ValueError('unexpected CSV members')
        member=candidates[0];data=z.read(member)
    try:s=data.decode('utf-8-sig');encoding='utf-8-sig'
    except UnicodeDecodeError:s=data.decode('cp1252');encoding='cp1252'
    reader=csv.reader(io.StringIO(s));header=[x.strip().lower() for x in next(reader)]
    if len(header)!=len(set(header)):raise ValueError('duplicate fields')
    fields=COMMON+(EXTRA if year>=2024 else [])+(BILL if year==2025 else [])
    needed=['shedid','weight','panel_weight']+fields
    if not set(needed)<=set(header):raise ValueError('missing fields '+','.join(sorted(set(needed)-set(header))))
    idx={k:header.index(k) for k in needed}
    flag_fields={k:header.index(k+'_iflag') for k in fields if k+'_iflag' in header}
    rows={};marg=defaultdict_counter(fields);flag_counts=Counter()
    for row in reader:
        if len(row)!=len(header):raise ValueError('CSV width')
        key=row[idx['shedid']].strip()
        if not key or not key.isdigit() or key in rows:raise ValueError('missing/duplicate or unqualified opaque identifier')
        w,pw=numeric(row[idx['weight']]),numeric(row[idx['panel_weight']])
        if w is None or w<=0 or (pw is not None and pw<0):raise ValueError('invalid weights')
        v={k:parse(k,row[idx[k]]) for k in fields}
        if any(v[k] is None for k in COMMON+(EXTRA if year>=2024 else [])):raise ValueError('unexpected missing all-sample answer')
        flags={}
        for k,i in flag_fields.items():
            fs=row[i].strip().lower()
            if fs in ('imputed','yes'):f=1
            elif fs in ('not imputed','no'):f=0
            else:f=parse('iflag',fs)
            flags[k]=f
            if f==1:flag_counts[k]+=1
        for k in fields:marg[k][str(v[k])]+=1
        rows[key]=(v,w,pw,flags)
    if len(rows)!=EXPECTED[year]:raise ValueError('unexpected survey size')
    total=sum(r[1] for r in rows.values())
    if abs(total-len(rows))>1:raise ValueError('sample weight sum')
    # Check published rounded weighted cross-section shares, allowing a 0.6pp tolerance.
    for x,target in zip('abcdef',PUBLISHED[year]):
        rate=sum(r[1]*r[0]['inf3_'+x] for r in rows.values())/total
        if abs(rate*100-target)>.6:raise ValueError('published marginal discrepancy: '+str(year)+' '+x)
    if year==2025:
        if marg['ef5c']!=Counter({'0':1799,'1':11135}) or marg['ef5d']!=Counter({'None':1799,'0':9526,'1':1609}):raise ValueError('bill-state codebook discrepancy')
        for v,w,pw,flags in rows.values():
            if (v['ef5d'] is None)!=(v['ef5c']==0):raise ValueError('EF5D routing discrepancy')
            eligible=v['ef5c']==0 or v['ef5d']==1
            if any((v['ef8_'+x] is not None)!=eligible for x in 'abcdefghi'):raise ValueError('EF8 routing discrepancy')
            if v['inf5'] is None:raise ValueError('missing INF5')
    rec={'year':year,'url':url,'zip_bytes':len(raw),'zip_sha256':hashlib.sha256(raw).hexdigest(),'csv_member':member.filename,'csv_sha256':hashlib.sha256(data).hexdigest(),'encoding':encoding,'n':len(rows),'weight_sum':total,'unweighted_marginals':marg,'flag_fields':sorted(flag_fields),'imputation_counts':dict(flag_counts)}
    return rows,rec


def defaultdict_counter(keys):return {k:Counter() for k in keys}


def profile(v):
    return 2*int(v['inf3_c']==1 or v['inf3_d']==1)+v['inf3_f']


def metrics(v):
    r={'getting_by_or_difficult':v['b2']<=2,'worse_off_vs_year':v['b3']<=2,'price_effect_worse':v['inf4']<=2,
       'no_three_month_fund':v['ef1']==0,'noncredit_bills_unpaid':v['ef5c']==0,
       'spending_above_income':v['i20']==3,'nominal_spending_not_down':v['i21_b']>=2,'nominal_income_down':v['i21_a']==1,
       'resource_sacrifice':bool(profile(v)&2),'extra_work':bool(profile(v)&1)}
    for x in 'abcdef':r['inf3_'+x]=v['inf3_'+x]==1
    if 'b0_c' in v:
        r.update({'strong_money_worry':v['b0_c']<=2,'finances_control_life_often':v['b1_b']<=2})
    return r


def stats(items):
    # items = [(weight, metric dictionary)]; all requested fields valid or omit metric explicitly.
    if len(items)<MIN:return {'suppressed':True}
    den=sum(w for w,m in items)
    names=sorted(items[0][1])
    if any(set(m)!=set(names) for w,m in items):raise ValueError('unequal metric fields')
    sums={k:sum(w*int(m[k]) for w,m in items) for k in names}
    return {'n':len(items),'w':den,'numerators':sums,'rates':{k:x/den for k,x in sums.items()}}


def partition(items,keys,group):
    bins={str(k):[x for x in items if group(x)==k] for k in keys}
    if sum(map(len,bins.values()))!=len(items):raise ValueError('partition')
    if any(0<len(x)<MIN for x in bins.values()):return {'suppressed_partition':True}
    return {k:stats([(w,m) for w,m,g in x]) for k,x in bins.items() if x}


def plain_records(rows):
    return [(r[1],metrics(r[0]),profile(r[0])) for r in rows]


def cross(rows):
    a=list(rows.values())
    s=[r for r in a if r[0]['i20']<=2 and r[0]['ef5c']==1 and r[0]['i21_b']>=2]
    return {'all':stats([(w,m) for w,m,g in plain_records(a)]),
            'nondeficit_fullpaid_nominal_spending_not_down':{'overall':stats([(w,m) for w,m,g in plain_records(s)]),'profiles':partition(plain_records(s),range(4),lambda x:x[2])}}


def trans(a,b):
    out={**{'prior_'+k:v for k,v in metrics(a).items()},**{'later_'+k:v for k,v in metrics(b).items() if k in metrics(a)}}
    out.update({'b2_worsened':b['b2']<a['b2'],'b2_improved':b['b2']>a['b2'],
                'lost_three_month_fund':a['ef1']==1 and b['ef1']==0,
                'gained_three_month_fund':a['ef1']==0 and b['ef1']==1,
                'new_extra_work':a['inf3_f']==0 and b['inf3_f']==1,
                'persistent_extra_work':a['inf3_f']==b['inf3_f']==1,
                'new_resource_sacrifice':not bool(profile(a)&2) and bool(profile(b)&2),
                'persistent_resource_sacrifice':bool(profile(a)&2) and bool(profile(b)&2)})
    if 'b0_c' in a and 'b0_c' in b:
        out.update({'money_worry_worsened':b['b0_c']<a['b0_c'],'financial_control_worsened':b['b1_b']<a['b1_b'],
                    'new_strong_worry':a['b0_c']>2 and b['b0_c']<=2})
    return out


def panel(old,new,year):
    keys=set(old)&set(new);positive={k for k,r in new.items() if r[2] is not None and r[2]>0}
    expected={2024:4015,2025:4419}[year]
    linkage={'common_ids':len(keys),'positive_weights':len(positive),'matched_positive':len(keys&positive),'positive_missing_prior':len(positive-keys),'matches_without_positive_weight':len(keys-positive),'positive_weight_sum':sum(new[k][2] for k in positive),'expected_positive_codebook':expected}
    # Full documented positive-weight subset must be matched. Extra linked records without a panel weight are excluded, not imputed.
    if positive-keys or len(positive)!=expected or abs(linkage['positive_weight_sum']-expected)>1:
        return {'status':'not_evaluable_panel_weight_linkage','linkage':linkage}
    pairs=[(old[k][0],new[k][0],new[k][2],old[k][3],new[k][3]) for k in sorted(positive)]
    retained=[p for p in pairs if p[0]['ef5c']==p[1]['ef5c']==1 and p[0]['i20']<=2 and p[1]['i20']<=2 and p[1]['i21_b']>=2]
    def summarize(pp):
        return stats([(w,trans(a,b)) for a,b,w,fa,fb in pp])
    def groups(pp):
        return partition([(w,trans(a,b),profile(b)) for a,b,w,fa,fb in pp],range(4),lambda x:x[2])
    out={'status':'executed','linkage':linkage,'matched_n':len(pairs),'earlier_n':len(old),'later_n':len(new),'all':summarize(pairs),'maintained_nominal_position':{'overall':summarize(retained),'later_profiles':groups(retained)}}
    if year==2025:
        paid=[p for p in pairs if p[0]['ef5c']==p[1]['ef5c']==1]
        out['both_years_paid_bills']={'overall':summarize(paid),'later_difficulty':partition([(w,trans(a,b),b['ef5d']) for a,b,w,fa,fb in paid],(0,1),lambda x:x[2])}
        # Sensitivity on exactly those common fields contributing to both years paid-bill contrast.
        fs=COMMON+EXTRA
        if all(set(fs)<=set(fa) and set(fs+['ef5d'])<=set(fb) for a,b,w,fa,fb in paid):
            clean=[p for p in paid if all(p[3][k]==0 for k in fs) and all(p[4][k]==0 for k in fs+['ef5d'])]
            out['both_years_paid_bills']['nonimputed_sensitivity']=partition([(w,trans(a,b),b['ef5d']) for a,b,w,fa,fb in clean],(0,1),lambda x:x[2])
        else:out['both_years_paid_bills']['nonimputed_sensitivity']='flag coverage unavailable'
    return out


def bill2025(rows):
    a=list(rows.values())
    def group(v):return 0 if v['ef5c']==0 else 1 if v['ef5d']==1 else 2
    states=partition([(r[1],metrics(r[0]),group(r[0])) for r in a],(0,1,2),lambda x:x[2])
    action_groups={}
    for g in (0,1):
        rr=[r for r in a if group(r[0])==g]
        action_groups[str(g)]=stats([(w,{**{'ef8_'+x:v['ef8_'+x]==1 for x in 'abcdefghi'},
            'any_income_savings_credit_or_asset':any(v['ef8_'+x]==1 for x in 'defghi')}) for v,w,pw,f in rr])
    complete_flags=COMMON+EXTRA+['ef5d']
    if all(set(complete_flags)<=set(r[3]) for r in a):
        clean=[r for r in a if all(r[3][k]==0 for k in COMMON+EXTRA) and (r[0]['ef5c']==0 or r[3]['ef5d']==0)]
        sensitivity=partition([(r[1],metrics(r[0]),group(r[0])) for r in clean],(0,1,2),lambda x:x[2])
    else:sensitivity='flag coverage unavailable'
    advance_delay=partition([(r[1],metrics(r[0]),2*r[0]['inf3_e']+r[0]['inf5']) for r in a],range(4),lambda x:x[2])
    return {'states':states,'difficulty_actions':action_groups,'nonimputed_sensitivity':sensitivity,'delay_and_accelerate':advance_delay}


def self_test():
    assert parse('b2','Doing okay')==3 and parse('ef5c','Yes')==1 and parse('ef8_a','Not selected')==0
    assert parse('ef8_a','Paid a bill late')==1 and parse('ef5d','.') is None
    t=[(1,{'yes':True},0)]*30+[(2,{'yes':False},1)]*30
    s=stats([(w,m) for w,m,g in t]);assert abs(s['rates']['yes']-1/3)<1e-12
    assert partition(t[:-1],(0,1),lambda x:x[2])=={'suppressed_partition':True}
    assert profile({'inf3_c':1,'inf3_d':0,'inf3_f':1})==3
    print('synthetic encoding/aggregation/suppression controls passed')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--self-test',action='store_true');p.add_argument('--local-dir',type=Path);a=p.parse_args()
    if a.self_test:self_test()
    else:
        allrows={};receipts=[]
        for year in YEARS:
            rows,rec=read_year(year,None if a.local_dir is None else a.local_dir/f'{year}.zip')
            allrows[year]=rows;receipts.append(rec)
        result={'attribution':ATTRIBUTION,'sources':receipts,'cross_sections':{str(y):cross(allrows[y]) for y in YEARS},
                'panels':{str(y):panel(allrows[y-1],allrows[y],y) for y in YEARS[1:]},'bill_2025':bill2025(allrows[2025]),
                'method':'Weighted descriptive cross-sections and within-source panel; all records include source imputations; nonimputed sensitivity when flags qualified; no causal or astro fit.'}
        print('SHED_RESULT '+json.dumps(result,separators=(',',':'),sort_keys=True,allow_nan=False))
