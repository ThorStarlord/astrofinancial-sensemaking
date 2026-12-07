"""Descriptive reconciliation of already inspected CVM quarters; not a forecast test."""
import json
import sys
from collections import defaultdict
from pathlib import Path
MODES=('neither','first_only','second_only','distributed_both','same_body_joint')
TICKERS=('BBAS3','ITUB4','PETR4','PRIO3')
def reconcile(geo,financial):
    rows=[];groups=defaultdict(list)
    for q,v in sorted(geo['quarters'].items()):
        p=str(int(q[:4])-1)+q[4:]
        for t in TICKERS:
            a,b=financial[p][t],financial[q][t]
            changes=[round(b[k]-a[k],6) for k in ('gross','attributable')]
            r={'quarter':q,'ticker':t,'changes_million_brl':changes,'W':None,'V':None}
            for tradition,counts in v['companies'][t].items():
                assert sum(counts)==v['days']
                mode=MODES[counts.index(v['days'])] if v['days'] in counts else 'mixed'
                r[tradition]=mode
                if mode!='mixed':groups[t,tradition,mode].append([q,*changes])
            rows.append(r)
    matched=[]
    for (t,k,mode),rs in sorted(groups.items()):
        if len(rs)<2:continue
        matched.append({'ticker':t,'tradition':k,'mode':mode,'rows':rs,'reversal':[min(r[i] for r in rs)<0<max(r[i] for r in rs) for i in (1,2)]})
    shared={q:{'days':v['days'],'W_JS_trine':v['shared'][0],'V_Guru_to_Shani':v['shared'][1]} for q,v in geo['quarters'].items()}
    return {'metric_order':['gross','attributable'],'rows':rows,'matched_constant_groups':matched,'shared':shared,'limitations':'Current-vintage CVM accounting, already inspected; mixed Q4 filing vintages, not historical information set. Constant role category is not identical complete sky geometry. Sign reversals refute a uniform sign mapping for the selected category, not every astrological claim.'}
if __name__=='__main__':
    g=json.loads(Path(sys.argv[1]).read_text());f=json.loads(Path(sys.argv[2]).read_text())['analysis']['quarterly']
    print(json.dumps(reconcile(g,f),sort_keys=True,separators=(',',':')))
