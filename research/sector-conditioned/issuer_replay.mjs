import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const here=path.dirname(fileURLToPath(import.meta.url));
const read=n=>JSON.parse(fs.readFileSync(path.join(here,n),'utf8'));
function reconcile(raw){
const T=["BBAS3","ITUB4","PETR4","PRIO3"],Y=[2022,2023,2024,2025],S=["01-01","04-01","07-01","10-01"],E=["03-31","06-30","09-30","12-31"];
const norm=s=>s.normalize("NFKD").replace(/[\u0300-\u036f]/g,"").toUpperCase().replace(/\s+/g," ").trim();
const diff=(a,b)=>a-b, growth=(a,b)=>a>0&&b>0?100*(a/b-1):null;
const rows={},annual={},clock=[],vintage=[],checks=[];
const days=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/86400000);
for(const y of Y){annual[y]={};for(let q=1;q<=4;q++)rows[`${y}Q${q}`]={};for(const t of T){
const bank=t==="BBAS3"||t==="ITUB4";
const specs={revenue:["3.01",bank?/^RECEITAS D[AE] INTERMEDIACAO FINANCEIRA$/:/^RECEITA DE VENDA DE BENS E\/OU SERVICOS$/],gross:["3.03",bank?/^RESULTADO BRUTO (DE )?INTERMEDIACAO FINANCEIRA$/:/^RESULTADO BRUTO$/],attributable:[t==="ITUB4"?"3.09.01":"3.11.01",/^ATRIBUIDO A(OS)? SOCIOS DA EMPRESA CONTROLADORA$/]};
if(t==="BBAS3")specs.provision=["3.04.01",/^DESPESA DE PROVISAO PARA PERDA ESPERADA PARA RISCO DE CREDITO$/];
let vals=[],direct=[],cum=[];for(let q=1;q<=4;q++){
const kind=q===4?"dfp":"itr",ref=`${y}-${E[q-1]}`,src=raw[`${kind}_${y}`];if(!src?.selected)throw Error("Missing "+kind+y);
const all=src.selected.filter(a=>a.type==="filing"&&a.ticker===t&&a.DT_REFER===ref).sort((a,b)=>Number(a.VERSAO)-Number(b.VERSAO));if(!all.length)throw Error("Missing filing");
const f=all.at(-1),v=Number(f.VERSAO);const ar=src.selected.filter(a=>a.type==="account"&&a.ticker===t&&a.ref===ref);const max=Math.max(...ar.map(a=>a.version));if(v!==max)throw Error("Version mismatch "+t+ref+" "+v+" "+max);
if(all.some(a=>days(ref,a.DT_RECEB)<0))throw Error("Invalid clock");
clock.push({ticker:t,ref,kind,earliest_received:all.map(x=>x.DT_RECEB).sort()[0],selected_received:f.DT_RECEB,selected_version:v,selected_id:f.ID_DOC,selected_document:f.LINK_DOC,versions:all.map(({VERSAO,DT_RECEB,ID_DOC})=>({version:Number(VERSAO),received:DT_RECEB,doc_id:ID_DOC})),days_to_selected_receipt:days(ref,f.DT_RECEB)});
const period=(key,start)=>{const [code,pat]=specs[key];const sel=ar.filter(a=>a.version===v&&a.code===code&&a.start===start&&a.end===ref&&pat.test(norm(a.label)));if(sel.length!==1)throw Error("Account "+t+" "+ref+" "+code+" "+start+" count "+sel.length+" candidate "+JSON.stringify(ar.filter(a=>a.code===code)));return sel[0];};
let c={},d={};for(const k of Object.keys(specs)){c[k]=period(k,`${y}-01-01`);if(q!==4)d[k]=period(k,`${y}-${S[q-1]}`);}cum.push(c);direct.push(d);
if(q!==4){rows[`${y}Q${q}`][t]=Object.fromEntries(Object.entries(d).map(([k,a])=>[k,a.value_brl_million]));}
else{annual[y][t]=Object.fromEntries(Object.entries(c).map(([k,a])=>[k,a.value_brl_million]));rows[`${y}Q4`][t]={};for(const k of Object.keys(specs)){const sum=direct.slice(0,3).reduce((z,v)=>z+v[k].value_brl_million,0),sept=cum[2][k].value_brl_million,ann=c[k].value_brl_million;rows[`${y}Q4`][t][k]=ann-sept;vintage.push({ticker:t,year:y,metric:k,annual:ann,september_ytd:sept,sum_direct:sum,direct_minus_ytd:sum-sept,q4_residual:ann-sept,alternative_q4:ann-sum});}}
}
}}
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;const stats=(x,y)=>{const a=mean(x),b=mean(y),xx=x.reduce((s,v)=>s+(v-a)**2,0),yy=y.reduce((s,v)=>s+(v-b)**2,0),xy=x.reduce((s,v,i)=>s+(v-a)*(y[i]-b),0);return {n:x.length,pearson:xy/Math.sqrt(xx*yy),same_sign:x.filter((v,i)=>v*y[i]>0).length,opposite_sign:x.filter((v,i)=>v*y[i]<0).length}};
for(const [key,v] of Object.entries(rows)){const yr=+key.slice(0,4);if(yr===2022)continue;const prev=rows[`${yr-1}${key.slice(4)}`];for(const t of T){const a=v[t],b=prev[t];a.revenue_yoy=growth(a.revenue,b.revenue);a.gross_yoy=growth(a.gross,b.gross);a.attributable_yoy_difference=diff(a.attributable,b.attributable);a.attributable_yoy_pct_if_positive=growth(a.attributable,b.attributable);}}
for(const y of Y.slice(1)){for(const t of T){const a=annual[y][t],b=annual[y-1][t];a.revenue_yoy=growth(a.revenue,b.revenue);a.gross_yoy=growth(a.gross,b.gross);a.attributable_yoy_difference=diff(a.attributable,b.attributable);a.attributable_yoy_pct_if_positive=growth(a.attributable,b.attributable);}}
const keys=Object.keys(rows).filter(k=>!k.startsWith("2022")),metrics=["revenue_yoy","gross_yoy","attributable_yoy_difference"];const comparisons={};for(const [a,b] of [["BBAS3","ITUB4"],["PETR4","PRIO3"]]){comparisons[a+"-"+b]={};for(const m of metrics){const k=keys.filter(k=>rows[k][a][m]!=null&&rows[k][b][m]!=null);comparisons[a+"-"+b][m]={...stats(k.map(k=>rows[k][a][m]),k.map(k=>rows[k][b][m])),periods:k};}}
const receipt={};for(const t of T){let c=clock.filter(x=>x.ticker===t),d=c.map(x=>x.days_to_selected_receipt).sort((a,b)=>a-b);receipt[t]={n:c.length,min_days:d[0],max_days:d.at(-1),median_days:(d[7]+d[8])/2,revised:c.filter(x=>x.selected_version>1).length};}
return {coverage:{archives:Object.keys(raw).length,issuer_quarters:T.length*Object.keys(rows).length,matched_quarters_per_sector:keys.length,filing_references:clock.length,filing_versions:clock.reduce((s,x)=>s+x.versions.length,0)},annual,quarterly:rows,comparisons,filing_clock:clock,filing_clock_summary:receipt,vintage_reconciliation:vintage,limits:["latest available filings; not original information set","net attributed code ITUB4 3.09.01, others 3.11.01; exact captions verified","Q4 annual minus September YTD; mixed filing vintages","no causal ownership or price inference"]};
}
const raw=Object.assign({},...['2022','2023','2024','2025'].map(y=>read('issuer-input-'+y+'.json')));
if(JSON.stringify(reconcile(raw))!==JSON.stringify(read('issuer-result.json').analysis)) throw Error('Replay mismatch');
console.log('Exact issuer replay passed: 64 issuer-quarters; 64 filing references');
