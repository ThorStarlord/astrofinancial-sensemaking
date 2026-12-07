"""Retrospective stock/flow and fuel-mix arithmetic using public source aggregates."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import mean, correlation
import sys

ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
STOCKS=('private_payroll_stock','nonpayroll_stock','revolving_card_stock','pf_stock')
RATES=('private_payroll_npl','pf_npl','private_payroll_rate_month','nonpayroll_rate_month','debt_income','debt_service_income_sa')
PERIODS=[('2023-12','2024-12'),('2024-12','2025-12'),('2025-02','2025-12'),('2025-02','2026-06'),('2025-12','2026-06')]
STATES=27
EXPECTED_HEADERS={
 'gasoline_volume':'VENDAS DE GASOLINA C PELAS DISTRIBUIDORAS',
 'ethanol_volume':'VENDAS DE ETANOL HIDRATADO',
 'gasoline_price':'PREÇO MÉDIO1 DA GASOLINA C AO CONSUMIDOR',
 'ethanol_price':'PREÇO MÉDIO1 DO ETANOL HIDRATADO COMBUSTÍVEL AO CONSUMIDOR',
}


def check(cond,message):
    if not cond:raise AssertionError(message)


def close(a,b,tol=1e-7):return math.isclose(a,b,abs_tol=tol,rel_tol=1e-12)
def growth(a,b):return 100*(b/a-1)
def sign(x):return (x>0)-(x<0)


def credit(data,prior,inc):
    months=data['months'];series=data['series'];check(len(months)==42 and len(series)==13,'coverage')
    check(all(sorted(v['values'])==months for v in series.values()),'calendar')
    s={k:v['values'] for k,v in series.items()};rows={}
    for m in months:
        row={k:v[m] for k,v in s.items()}
        p,n,c,t=[row[k] for k in STOCKS]
        check(min(p,n,c,t)>0 and p+n+c<t,'selected component scope')
        check(0<=row['private_payroll_npl']<=100 and 0<=row['pf_npl']<=100,'npl range')
        row.update({'selected_three_stock':p+n+c,'other_pf_stock':t-p-n-c,
          'payroll_share_pf_pct':100*p/t,'payroll_overdue_approx_million':p*row['private_payroll_npl']/100,
          'pf_overdue_approx_million':t*row['pf_npl']/100,
          'new_rate_gap_pp_month':row['nonpayroll_rate_month']-row['private_payroll_rate_month'],
          'payroll_share_pf_originations_pct':100*row['private_payroll_originations']/row['pf_originations']})
        rows[m]=row
    periods=[]
    for a,b in PERIODS:
        p=rows[a];q=rows[b];interval=[m for m in months if a<m<=b]
        changes={k:q[k]-p[k] for k in STOCKS+RATES+('selected_three_stock','other_pf_stock','payroll_overdue_approx_million','pf_overdue_approx_million','broad_disposable_income_12m','payroll_share_pf_pct')}
        gross=sum(rows[m]['private_payroll_originations'] for m in interval);pf_gross=sum(rows[m]['pf_originations'] for m in interval)
        residual=gross-changes['private_payroll_stock']
        check(close(sum(changes[k] for k in STOCKS[:3]),changes['selected_three_stock']),'selected stock bridge')
        check(close(changes['selected_three_stock']+changes['other_pf_stock'],changes['pf_stock']),'total stock bridge')
        check(close(gross-residual,changes['private_payroll_stock']),'flow-stock bridge')
        # Symmetric product decomposition: balance scale versus overdue-rate change.
        a0,b0=p['private_payroll_stock'],q['private_payroll_stock']
        ar,br=p['private_payroll_npl']/100,q['private_payroll_npl']/100
        scale=(b0-a0)*(ar+br)/2;rate=(br-ar)*(a0+b0)/2
        check(close(scale+rate,changes['payroll_overdue_approx_million']),'overdue bridge')
        periods.append({'from':a,'to':b,'months':len(interval),'changes':changes,
           'payroll_gross_originations_million':gross,'pf_gross_originations_million':pf_gross,
           'gross_flow_minus_stock_change_million':residual,
           'payroll_overdue_scale_component_million':scale,'payroll_overdue_rate_component_million':rate})
    # Preserve quarter-end revisions against the earlier retained source; do not require equality.
    comparable={'pf_stock':'pf_balance','pf_npl':'pf_delinquency','debt_income':'debt_income','debt_service_income_sa':'debt_service_income'}
    revisions=[]
    for y in (2023,2024,2025):
        for q in (1,2,3,4):
            m=f'{y}-{q*3:02d}';key=f'{y}Q{q}';a=rows[m]
            for new,old in comparable.items():
                v=prior[old]['quarterly'][key];revisions.append({'period':key,'series':new,'old':v,'new':a[new],'difference':a[new]-v})
            v=inc['series']['29029']['quarterly'][key];new=a['broad_disposable_income_12m'];revisions.append({'period':key,'series':'broad_disposable_income_12m','old':v,'new':new,'difference':new-v})
            v=prior['pf_originations']['quarterly'][key]
            new=sum(rows[f'{y}-{i:02d}']['pf_originations'] for i in range(q*3-2,q*3+1));revisions.append({'period':key,'series':'pf_originations_quarter','old':v,'new':new,'difference':new-v})
    return {'monthly':rows,'periods':periods,'previous_vintage_comparisons':revisions}


def parse_table(k,t):
    check(t['status']=='acquired','unavailable '+k)
    # The decoded UTF-8 BOM representation must reproduce the acquired source bytes.
    raw=t['text'].encode(t['encoding'])
    check(len(raw)==t['receipt']['bytes'] and hashlib.sha256(raw).hexdigest()==t['receipt']['sha256'],'ANP bytes '+k)
    r=csv.reader(io.StringIO(t['text']),delimiter=';')
    check(next(r)==['GRANDES REGIÕES','UNIDADES DA FEDERAÇÃO',EXPECTED_HEADERS[k],'ANO'],'ANP header '+k)
    out={}
    for reg,uf,value,year in r:
        v=float(value.replace(',','.'));year=int(year);key=(uf,year)
        check(key not in out and math.isfinite(v) and v>=0 and reg.startswith('Região '),'ANP row '+k)
        if k.endswith('price'):check(v>0,'price')
        out[key]=(reg,v)
    check(len(out)==270,'ANP coverage '+k)
    ufs={uf for uf,y in out}
    check(len(ufs)==STATES and set(out)=={(uf,y) for uf in ufs for y in range(2016,2026)},'state/year keys')
    return out


def fuel_record(g,e):
    t=g+e;check(t>0,'total')
    return {'gasoline_million_l':g,'ethanol_million_l':e,'total_million_l':t,'ethanol_share':e/t}


def mix(a,b):
    t0,t1=a['total_million_l'],b['total_million_l'];s0,s1=a['ethanol_share'],b['ethanol_share']
    # Symmetric product decomposition. These are accounting components, not causal effects.
    scale=(t1-t0)*(s0+s1)/2;share=(s1-s0)*(t0+t1)/2
    dg=b['gasoline_million_l']-a['gasoline_million_l'];de=b['ethanol_million_l']-a['ethanol_million_l']
    gscale=(t1-t0)-scale;gmix=-share
    check(close(scale+share,de),'ethanol decomposition')
    check(close(gscale+gmix,dg),'gasoline decomposition')
    check(close(dg+de,t1-t0),'volume total')
    return {'gasoline_change_million_l':dg,'ethanol_change_million_l':de,'total_change_million_l':t1-t0,
       'ethanol_share_change_pp':100*(s1-s0),'ethanol_scale_million_l':scale,'ethanol_mix_million_l':share,
       'gasoline_scale_million_l':gscale,'gasoline_mix_million_l':gmix}


def fuel(data,prior):
    tables={k:parse_table(k,v) for k,v in data['anp_tables'].items()}
    keys=set(tables['gasoline_volume']);check(all(set(t)==keys for t in tables.values()),'ANP join')
    states=sorted({u for u,y in keys});allrows={};years={}
    for y in range(2019,2026):
        by={}
        for uf in states:
            vals={k:v[uf,y] for k,v in tables.items()}
            check(len({r for r,v in vals.values()})==1,'region')
            g=vals['gasoline_volume'][1];e=vals['ethanol_volume'][1]
            p=vals['gasoline_price'][1];q=vals['ethanol_price'][1]
            by[uf]={**fuel_record(g,e),'region':vals['gasoline_volume'][0],'gasoline_price_brl_l':p,'ethanol_price_brl_l':q,'relative_price':q/p}
        allrows[str(y)]=by
        years[str(y)]=fuel_record(sum(r['gasoline_million_l'] for r in by.values()),sum(r['ethanol_million_l'] for r in by.values()))
    # Current ANP totals agree with independently published Jan 30, 2026 rounded totals
    # for 2025; earlier/source-vintage differences are retained, not silently harmonized.
    check(abs(years['2025']['gasoline_million_l']/1000-46.65)<.02,'2025 gas independent magnitude')
    check(abs(years['2025']['ethanol_million_l']/1000-21.24)<.02,'2025 ethanol independent magnitude')
    comparisons=[]
    transitions=[]
    for y in range(2020,2026):
        a=allrows[str(y-1)];b=allrows[str(y)];rr={}
        for u in states:
            dd=mix(a[u],b[u]);dd['relative_price_change_pp']=100*(b[u]['relative_price']-a[u]['relative_price'])
            rr[u]=dd;transitions.append(dd)
        total=mix(years[str(y-1)],years[str(y)])
        for k in ('gasoline_change_million_l','ethanol_change_million_l','total_change_million_l'):
            check(close(sum(v[k] for v in rr.values()),total[k]),'state sum '+k)
        x=[v['relative_price_change_pp'] for v in rr.values()];z=[v['ethanol_share_change_pp'] for v in rr.values()]
        comparisons.append({'year':y,'national':total,'state_mix_sum_million_l':sum(v['ethanol_mix_million_l'] for v in rr.values()),
            'state_scale_sum_million_l':sum(v['ethanol_scale_million_l'] for v in rr.values()),
            'state_price_share_r':correlation(x,z),'opposite_sign_n':sum(sign(a)*sign(b)==-1 for a,b in zip(x,z)),
            'same_sign_n':sum(sign(a)*sign(b)==1 for a,b in zip(x,z)),
            'states':rr})
    x=[v['relative_price_change_pp'] for v in transitions];z=[v['ethanol_share_change_pp'] for v in transitions]
    vintage=[]
    for y in range(2019,2026):
        for k in ('gasoline','ethanol'):
            old=sum(prior['fuel']['quarterly'][k][f'{y}Q{q}'] for q in range(1,5))/1000
            new=years[str(y)][k+'_million_l']
            vintage.append({'year':y,'product':k,'quarterly_sum_old_million_l':old,'yearbook_new_million_l':new,'difference_million_l':new-old})
    # Earlier same-vintage quarter values, common-grade-only nominal blend scenario.
    # Q3 has an unknown July share; no premium volumes or stock transition assumed.
    g24=[prior['fuel']['quarterly']['gasoline'][f'2024Q{q}']/1000 for q in range(1,5)]
    g25=[prior['fuel']['quarterly']['gasoline'][f'2025Q{q}']/1000 for q in range(1,5)]
    a24=.73*sum(g24);a25_min=.73*sum(g25[:2])+.70*sum(g25[2:])
    a25_max=.73*sum(g25[:3])+.70*g25[3]
    no_e30=.73*sum(g25)
    check(a25_min<=a25_max<=no_e30,'blend bounds')
    return {'annual':years,'state_year':allrows,'year_changes':comparisons,
       'pooled_state_changes':{'n':len(transitions),'r':correlation(x,z),'opposite_sign_n':sum(sign(a)*sign(b)==-1 for a,b in zip(x,z)),
        'same_sign_n':sum(sign(a)*sign(b)==1 for a,b in zip(x,z))},
       'previous_vintage_comparisons':vintage,
       'common_grade_blend_scenario':{'prior_2024_c_million_l':sum(g24),'prior_2025_c_million_l':sum(g25),'gasoline_A_2024_million_l':a24,
          'gasoline_A_2025_min_million_l':a25_min,'gasoline_A_2025_max_million_l':a25_max,
          'gasoline_A_growth_min_pct':growth(a24,a25_min),'gasoline_A_growth_max_pct':growth(a24,a25_max),
          'no_E30_2025_gasoline_A_million_l':no_e30,'difference_vs_no_E30_min_million_l':no_e30-a25_max,
          'difference_vs_no_E30_max_million_l':no_e30-a25_min}}


def self_test():
    a=fuel_record(70,30);b=fuel_record(60,60);r=mix(a,b)
    check(close(r['ethanol_scale_million_l'],8) and close(r['ethanol_mix_million_l'],22),'synthetic')
    check(close(r['gasoline_change_million_l'],-10),'synthetic gas')
    print('Synthetic mix identity passed; not empirical evidence.')


if __name__=='__main__':
    if '--self-test' in sys.argv:self_test()
    else:
        data=json.loads((HERE/'source-input.json').read_text(encoding='utf-8'))
        prior=json.loads((ROOT/'material-transmission'/'macro-input.json').read_text(encoding='utf-8'))
        inc=json.loads((ROOT/'material-transmission'/'income-context.json').read_text(encoding='utf-8'))
        result={'credit':credit(data,prior,inc),'fuel':fuel(data,prior),
            'method':'Revised public aggregates; descriptive stock-flow residuals, symmetric scale/mix identities, state price-share associations, blend scenario. No observed individual transfers or causal fit.'}
        print('BURDEN_RESULT '+json.dumps(result,ensure_ascii=True,separators=(',',':'),sort_keys=True,allow_nan=False))
