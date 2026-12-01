// Research-only Node.js replay of the actual aggregate calculation. No network.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const here=path.dirname(fileURLToPath(import.meta.url));
const read=name=>JSON.parse(fs.readFileSync(path.join(here,name),'utf8'));
function reconcile(raw,eia){
  const years=Array.from({length:7},(_,i)=>2019+i),periods=years.flatMap(y=>[1,2,3,4].map(q=>`${y}Q${q}`));
  const sum=x=>x.reduce((s,v)=>s+v,0),mean=x=>sum(x)/x.length;
  const finite=x=>typeof x==="number"&&Number.isFinite(x),norm=s=>s.normalize("NFKD").replace(/[\u0300-\u036f]/g,"").toUpperCase().replace(/\s+/g," ").trim();
  const rows=Object.fromEntries(periods.map(k=>[k,{}])),annual=Object.fromEntries(years.map(y=>[y,{}]));
  const macro=["pf_balance","pf_originations","pf_delinquency","debt_income","debt_service_income","fx_usd_brl","consumption"];
  for(const k of macro){const x=raw[k];if(!x?.quarterly||Object.keys(x.quarterly).length!==28)throw Error("Missing macro: "+k);for(const p of periods){const v=x.quarterly[p];if(!finite(v))throw Error("Invalid macro "+k+" "+p);rows[p][k]=v;}}
  for(const k of ["gasoline","ethanol","diesel","gasoline_ethanol"]){for(const p of periods){const v=raw.fuel.quarterly[k][p];if(!finite(v)||v<=0)throw Error("Missing fuel "+p);rows[p][k]=v;}}
  for(const p of periods)if(Math.abs(rows[p].gasoline+rows[p].ethanol-rows[p].gasoline_ethanol)>1e-7)throw Error("Fuel sum mismatch");
  for(const y of years){const m=eia.monthly[y];if(!m||m.length!==12||!m.every(v=>finite(v)&&v>0))throw Error("Brent monthly coverage");for(let q=1;q<=4;q++)rows[`${y}Q${q}`].brent_month_mean=mean(m.slice((q-1)*3,q*3));}
  const metrics=[
    ["BB","3.01","bb_financial_revenue","DRE",/RECEITAS D[AE] INTERMEDIACAO FINANCEIRA/],
    ["BB","3.03","bb_gross_intermediation","DRE",/RESULTADO BRUTO (DE )?INTERMEDIACAO FINANCEIRA/],
    ["BB","3.04.01","bb_provision_expense","DRE",/DESPESA DE PROVISAO PARA PERDA ESPERADA PARA RISCO DE CREDITO/],
    ["BB","3.11","bb_consolidated_net","DRE",/LUCRO OU PREJUIZO LIQUIDO CONSOLIDADO DO PERIODO/],
    ["BB","3.11.01","bb_controlling_net","DRE",/ATRIBUIDO AOS SOCIOS DA EMPRESA CONTROLADORA/],
    ["BB","1.02.04.04","bb_credit_account","BPA",/^OPERACOES DE CREDITO$/],
    ["PETR","3.01","petr_revenue","DRE",/RECEITA DE VENDA DE BENS E\/OU SERVICOS/],
    ["PETR","3.03","petr_gross","DRE",/^RESULTADO BRUTO$/],
    ["PETR","3.11","petr_consolidated_net","DRE",/LUCRO\/PREJUIZO CONSOLIDADO DO PERIODO/],
    ["PETR","3.11.01","petr_controlling_net","DRE",/ATRIBUIDO A SOCIOS DA EMPRESA CONTROLADORA/]
  ];
  const starts=["01-01","04-01","07-01","10-01"],ends=["03-31","06-30","09-30","12-31"];
  const methods={},gaps=[],recon=[];
  for(const y of years){for(const [issuer,code,key,typ,pattern] of metrics){
    function find(kind,q,start){
      const src=raw[`${kind}_${y}`];if(!src?.accounts)return null;
      const end=`${y}-${ends[q-1]}`;const list=src.accounts[typ].filter(a=>a.issuer===issuer&&a.code===code&&a.ref===end&&a.end===end&&a.start===start);
      if(list.length>1)throw Error("Ambiguous record "+issuer+" "+code+" "+end);
      if(!list.length)return null;
      const v=list[0];if(!pattern.test(norm(v.label))||!finite(v.value_brl_million))throw Error("Account label/number: "+JSON.stringify(v));return v;
    }
    const value=a=>a?.value_brl_million??null;
    const a=find("dfp",4,typ==="DRE"?`${y}-01-01`:null);annual[y][key]=value(a);
    const direct=[],cum=[];
    for(let q=1;q<=3;q++){
      let p=`${y}Q${q}`,v=find("itr",q,typ==="DRE"?`${y}-${starts[q-1]}`:null);direct.push(v);
      let cv=typ==="DRE"?find("itr",q,`${y}-01-01`):null;cum.push(cv);
      if(v){rows[p][key]=value(v);methods[`${p}:${key}`]="ITR exact quarter"+(typ==="BPA"?" end stock":" flow");}
      else if(typ==="DRE"&&q>1&&cv&&cum[q-2]){rows[p][key]=value(cv)-value(cum[q-2]);methods[`${p}:${key}`]="ITR cumulative difference";}
      else {rows[p][key]=null;gaps.push(`${p}:${key}`);}
    }
    const p=`${y}Q4`;
    if(typ==="BPA"){rows[p][key]=value(a);if(a)methods[`${p}:${key}`]="DFP year-end stock";else gaps.push(`${p}:${key}`);}
    else if(a&&cum[2]){
      // A Q3 cumulative filing is preferable to a sum across independently revised ITR vintages.
      const q3sum=direct.every(Boolean)?sum(direct.map(value)):null;
      rows[p][key]=value(a)-value(cum[2]);methods[`${p}:${key}`]="DFP full year less ITR September year-to-date";
      if(q3sum!==null)recon.push({year:y,metric:key,annual:value(a),september_ytd:value(cum[2]),sum_direct_q1_q3:q3sum,direct_minus_ytd:q3sum-value(cum[2]),q4_ytd_residual:rows[p][key],q4_direct_sum_residual:value(a)-q3sum});
    }else if(a&&direct.every(Boolean)){rows[p][key]=value(a)-sum(direct.map(value));methods[`${p}:${key}`]="DFP full year less sum of direct ITR Q1-Q3";}
    else{rows[p][key]=null;gaps.push(`${p}:${key}`);}
  }}
  const growthKeys=["pf_balance","pf_originations","gasoline","ethanol","diesel","gasoline_ethanol","fx_usd_brl","brent_month_mean","bb_financial_revenue","bb_credit_account","petr_revenue"];
  const diffKeys=["pf_delinquency","debt_income","debt_service_income","bb_gross_intermediation","bb_provision_expense","bb_controlling_net","petr_gross","petr_controlling_net"];
  const growth=(a,b)=>finite(a)&&finite(b)&&a>0&&b>0?100*(a/b-1):null;
  for(const y of years){let r=annual[y];let qs=[1,2,3,4].map(q=>rows[`${y}Q${q}`]);for(const k of ["pf_originations","gasoline","ethanol","diesel","gasoline_ethanol"])r[k]=sum(qs.map(x=>x[k]));for(const k of ["pf_balance","pf_delinquency","debt_income","debt_service_income"])r[k]=qs[3][k];r.brent_month_mean=mean(eia.monthly[y]);}
  for(const p of periods){let y=Number(p.slice(0,4)),prev=rows[`${y-1}${p.slice(4)}`]||{},v=rows[p];for(const k of growthKeys)v[k+"_yoy_pct"]=growth(v[k],prev[k]);for(const k of diffKeys)v[k+"_yoy_difference"]=finite(v[k])&&finite(prev[k])?v[k]-prev[k]:null;}
  for(const y of years){let r=annual[y],prev=annual[y-1]||{};for(const k of growthKeys.filter(k=>k!=="fx_usd_brl"))r[k+"_yoy_pct"]=growth(r[k],prev[k]);for(const k of diffKeys)r[k+"_yoy_difference"]=finite(r[k])&&finite(prev[k])?r[k]-prev[k]:null;}
  function stats(data,ks,x,y){const pairs=ks.filter(k=>finite(data[k]?.[x])&&finite(data[k]?.[y])).map(k=>[k,data[k][x],data[k][y]]);const n=pairs.length;if(n<3)return {n,periods:pairs.map(p=>p[0]),status:"not_evaluable"};let xs=pairs.map(p=>p[1]),ys=pairs.map(p=>p[2]),xm=mean(xs),ym=mean(ys),xx=sum(xs.map(v=>(v-xm)**2)),yy=sum(ys.map(v=>(v-ym)**2)),xy=sum(xs.map((v,i)=>(v-xm)*(ys[i]-ym)));const s=v=>Math.abs(v)<1e-10?0:Math.sign(v);return {n,periods:pairs.map(p=>p[0]),pearson:xx&&yy?xy/Math.sqrt(xx*yy):null,same_sign:pairs.filter(p=>s(p[1])===s(p[2])&&s(p[1])!==0).length,opposite_sign:pairs.filter(p=>s(p[1])*s(p[2])===-1).length,zero_either:pairs.filter(p=>s(p[1])===0||s(p[2])===0).length};}
  const links=[
    ["consumption_vs_pf_originations","consumption","pf_originations_yoy_pct"],
    ["consumption_vs_road_fuel","consumption","gasoline_ethanol_yoy_pct"],
    ["consumption_vs_diesel","consumption","diesel_yoy_pct"],
    ["pf_originations_vs_bb_revenue","pf_originations_yoy_pct","bb_financial_revenue_yoy_pct"],
    ["pf_delinquency_vs_bb_gross","pf_delinquency_yoy_difference","bb_gross_intermediation_yoy_difference"],
    ["road_fuel_vs_petr_revenue","gasoline_ethanol_yoy_pct","petr_revenue_yoy_pct"],
    ["brent_vs_petr_revenue_context","brent_month_mean_yoy_pct","petr_revenue_yoy_pct"],
    ["fx_vs_petr_revenue_context","fx_usd_brl_yoy_pct","petr_revenue_yoy_pct"]
  ];
  const k=periods.filter(p=>!p.startsWith("2019")),comparisons=Object.fromEntries(links.map(([name,x,y])=>[name,{x,y,all:stats(rows,k,x,y),exclude_2025:stats(rows,k.filter(p=>!p.startsWith("2025")),x,y),exclude_2020Q2_2021Q2:stats(rows,k.filter(p=>!["2020Q2","2021Q2"].includes(p)),x,y)}]));
  const supplemental={annual_pf_originations_vs_bb_revenue:stats(annual,years.slice(1),"pf_originations_yoy_pct","bb_financial_revenue_yoy_pct"),annual_pf_delinquency_vs_bb_gross:stats(annual,years.slice(1),"pf_delinquency_yoy_difference","bb_gross_intermediation_yoy_difference"),annual_road_fuel_vs_petr_revenue:stats(annual,years.slice(1),"gasoline_ethanol_yoy_pct","petr_revenue_yoy_pct")};
  return {method:"current-vintage descriptive panel, units as protocol; no causal/forecast/astrology test",coverage:{periods:periods.length,quarter_values:Object.fromEntries(metrics.map(m=>[m[2],periods.filter(p=>finite(rows[p][m[2]])).length])),gaps,source_count:Object.keys(raw).length,failed_sources:Object.fromEntries(Object.entries(raw).filter(([k,v])=>v.status).map(([k,v])=>[k,v]))},quarterly:rows,annual,quarter_methods:methods,filing_vintage_reconciliation:recon,comparisons,supplemental_annual:supplemental};
}
const raw=Object.assign({},read('macro-input.json'),read('issuer-input-2019-2021.json'),read('issuer-input-2022-2025.json'));
const result=reconcile(raw,read('brent-monthly-eia.json'));
const expected=read('aggregate-result.json').analysis;
if(JSON.stringify(result)!==JSON.stringify(expected))throw Error('Retained calculation mismatch');
console.log('Exact replay passed: '+Object.keys(result.comparisons).length+' comparisons; '+result.coverage.periods+' periods');
