"""Reanalyse retained matched-pair aggregates; no respondent records or celestial fit."""
import argparse
import hashlib
import json
from pathlib import Path

BINS = ('zero','gt0_le25','gt25_le50','gt50_le75','gt75_le100')
METRICS = ('mean_probability','reported_purchase_rate','brier')
SCALE=10**9


def project(source):
    cats=sorted(source['category']); waves=sorted(source['by_origin_wave'][cats[0]])
    def encode(r):
        return [r['n']] if r.get('suppressed') else [r['n']]+[round(r[k]*SCALE) for k in METRICS]
    return {'waves':waves,'rows':[{'c':c,'all':encode(source['category'][c]),
        'w':[encode(source['by_origin_wave'][c][w]) for w in waves],
        'b':[encode(source['calibration'][c][b]) for b in BINS],
        'budget':[encode(source['strata'][c]['budget'][k]) for k in ('1','2','missing')],
        'income':[encode(source['strata'][c]['income_variability'][k]) for k in ('1','2','3','missing')]} for c in cats]}


def weighted(rows,k):
    return sum(r[0]*r[k]/SCALE for r in rows)/sum(r[0] for r in rows)


def constant_loss(q, rate):
    return q*q+rate*(1-2*q)


def evaluate(waves, rows, lag, seasonal=False):
    result=[]
    for i,(w,r) in enumerate(zip(waves,rows)):
        if w<'2020-04':continue
        eligible=[j for j in range(i-lag+1) if not seasonal or waves[j][-2:]==w[-2:]]
        assert eligible and max(eligible)<=i-lag
        q=weighted([rows[j] for j in eligible],2)
        n,p,y,b=r[0],*(v/SCALE for v in r[1:])
        result.append({'wave':w,'n':n,'history_through':waves[max(eligible)],'history_waves':len(eligible),
            'historical_rate':q,'reported_rate':y,'mean_probability':p,'raw_brier':b,
            'constant_brier':constant_loss(q,y),'current_mean_brier':constant_loss(p,y)})
    return result


def evaluate_summary(rows):
    n=sum(r['n'] for r in rows)
    raw=sum(r['n']*r['raw_brier'] for r in rows)/n
    const=sum(r['n']*r['constant_brier'] for r in rows)/n
    cm=sum(r['n']*r['current_mean_brier'] for r in rows)/n
    return {'n':n,'waves':len(rows),'raw_brier':raw,'historical_brier':const,'raw_skill':1-raw/const,
            'raw_wins':sum(r['raw_brier']<r['constant_brier'] for r in rows),
            'current_mean_brier':cm,'raw_wins_vs_current_mean':sum(r['raw_brier']<r['current_mean_brier'] for r in rows)}


def run(data):
    waves=data['waves']; assert len(waves)==23 and len(data['rows'])==6
    assert sum(c['all'][0] for c in data['rows'])==78745
    checks=0;out={}
    for c in data['rows']:
        allr=c['all'];n,p,y,raw=allr[0],*(v/SCALE for v in allr[1:]);
        for group in ('w','b','budget','income'):
            r=c[group];assert sum(x[0] for x in r)==n;checks+=1
            if all(len(x)==4 for x in r):
                for k in (1,2,3):
                    assert abs(weighted(r,k)-allr[k]/SCALE)<2e-9;checks+=1
        assert all(len(r)==4 and abs(r[0]*r[2]/SCALE-round(r[0]*r[2]/SCALE))<1e-4 for r in c['w']+c['b'])
        b=c['b'];u=y*(1-y)
        resolution=sum(r[0]*(r[2]/SCALE-y)**2 for r in b)/n
        reliability=sum(r[0]*((r[1]-r[2])/SCALE)**2 for r in b)/n
        coarsened=sum(r[0]*constant_loss(r[1]/SCALE,r[2]/SCALE) for r in b)/n
        oracle=sum(r[0]*constant_loss(r[2]/SCALE,r[2]/SCALE) for r in b)/n
        assert abs(coarsened-(u-resolution+reliability))<2e-9
        assert abs(oracle-(u-resolution))<2e-9;checks+=2
        # Bin-mean prediction replacement is a descriptive projection, not a trained calibrator.
        abs_gap=sum(r[0]*abs(r[1]-r[2])/SCALE for r in b)/n
        main=evaluate(waves,c['w'],7);sensitivity=evaluate(waves,c['w'],6);season=evaluate(waves,c['w'],7,True)
        assert len(main)==len(sensitivity)==len(season)==14;checks+=1
        strata={k:[{'n':r[0],'mean_p':r[1]/SCALE,'rate':r[2]/SCALE,'raw_brier':r[3]/SCALE,
                    'excess_over_group_constant':r[3]/SCALE-(r[2]/SCALE)*(1-r[2]/SCALE)} if len(r)==4 else {'n':r[0],'suppressed':True} for r in c[k]] for k in ('budget','income')}
        out[c['c']]={'n':n,'raw_brier':raw,'category_constant':u,'resolution':resolution,'reliability':reliability,
            'coarsened_brier':coarsened,'raw_minus_coarsened':raw-coarsened,'in_sample_bin_oracle':oracle,
            'absolute_aggregate_gap':abs(p-y),'weighted_absolute_bin_gap':abs_gap,
            'zero_bin_occurrence':b[0][2]/SCALE,'high_bin_occurrence':b[-1][2]/SCALE,
            'main':evaluate_summary(main),'lag6':evaluate_summary(sensitivity),'seasonal_lag7':evaluate_summary(season),
            'main_wave_rows':main,'strata':strata}
    return {'projection_sha256':hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest(),
        'checks':checks,'source_pairs':78745,'evaluation_pairs':sum(v['main']['n'] for v in out.values()),'categories':out}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',nargs='?',type=Path,default=Path(__file__).resolve().parents[1]/'judgment-action'/'aggregate-result.json')
    p.add_argument('--projection',action='store_true',help='input is the connector-verified rounded projection')
    a=p.parse_args();data=json.loads(a.input.read_text());print(json.dumps(run(data if a.projection else project(data)),indent=2,sort_keys=True))
