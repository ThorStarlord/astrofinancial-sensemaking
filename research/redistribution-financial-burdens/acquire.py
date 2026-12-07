"""Acquire public aggregate BCB and ANP inputs; preserve scope and provenance."""
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import time
from urllib.parse import urlencode
from urllib.request import Request,urlopen

# Fixed series and complete common reference window. BRL million except ratios/rates.
SERIES={
 'private_payroll_stock':20576,'private_payroll_originations':20668,
 'private_payroll_npl':21116,'private_payroll_rate_month':25466,
 'nonpayroll_stock':20574,'nonpayroll_rate_month':25464,'revolving_card_stock':20587,
 'pf_stock':20541,'pf_originations':20633,'pf_npl':21084,
 'debt_income':29037,'debt_service_income_sa':29034,'broad_disposable_income_12m':29029,
}
START='01/01/2023';END='30/06/2026'
MONTHS=[f'{y:04d}-{m:02d}' for y in range(2023,2027) for m in range(1,13) if y<2026 or m<=6]
ANP_ROOT='https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/anuario-estatistico-2026/'
TABLES={'gasoline_volume':('3','3-5'),'ethanol_volume':('4','4-7'),'gasoline_price':('3','3-20'),'ethanol_price':('4','4-9')}


def get(url):
    err=None
    for attempt in range(2):
        try:
            with urlopen(Request(url,headers={'User-Agent':'Public-economic-research/1.0'}),timeout=35) as r:
                raw=r.read(2_000_001)
                if len(raw)>2_000_000 or r.status!=200:raise ValueError('unexpected response')
            return raw
        except Exception as e:
            err=e
            if not attempt:time.sleep(1)
    raise RuntimeError(str(err))


def meta(raw,url):return {'url':url,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def bcb(item):
    name,code=item
    url=f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?'+urlencode({'formato':'json','dataInicial':START,'dataFinal':END})
    raw=get(url);rows=json.loads(raw)
    data={}
    for row in rows:
        day=dt.datetime.strptime(row['data'],'%d/%m/%Y').date()
        if day.day!=1:raise ValueError('nonmonthly timestamp '+name)
        month=day.strftime('%Y-%m')
        if month in data:raise ValueError('duplicate '+name)
        v=float(row['valor'])
        if not (0<=v<float('inf')):raise ValueError('invalid numeric value '+name)
        data[month]=v
    if sorted(data)!=MONTHS:raise ValueError('coverage '+name)
    return name,{'code':code,'receipt':meta(raw,url),'values':data}


def anp(item):
    name,(sec,tab)=item
    url=ANP_ROOT+f'secao-{sec}/anuario-2026-dados_abertos-tabela{tab}.csv'
    try:
        raw=get(url)
        try:s=raw.decode('utf-8-sig');encoding='utf-8-sig'
        except UnicodeDecodeError:s=raw.decode('cp1252');encoding='cp1252'
        if '<html' in s[:500].lower() or not s.strip():raise ValueError('not CSV')
        return name,{'status':'acquired','receipt':meta(raw,url),'encoding':encoding,'text':s}
    except Exception as e:return name,{'status':'unavailable','url':url,'reason':str(e)[:300]}


if __name__=='__main__':
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        series=dict(pool.map(bcb,SERIES.items()))
        tables=dict(pool.map(anp,TABLES.items()))
    print('BURDEN_INPUT '+json.dumps({'months':MONTHS,'series':series,'anp_tables':tables},ensure_ascii=True,separators=(',',':'),sort_keys=True,allow_nan=False))
