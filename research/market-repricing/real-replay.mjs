import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const d=path.dirname(fileURLToPath(import.meta.url));const read=p=>JSON.parse(fs.readFileSync(path.join(d,p),'utf8'));
function realReplay(rows,summaries,prior){
 let count=0;const eq=(a,b)=>{if(typeof a==="number"&&typeof b==="number"?Math.abs(a-b)>1e-7:a!==b)throw Error("Replay mismatch "+a+" != "+b);count++};
 const sign=v=>v>1e-8?1:v< -1e-8?-1:0;
 const mean=a=>a.length?a.reduce((s,v)=>s+v,0)/a.length:null;
 const median=a=>{let b=a.slice().sort((x,y)=>x-y);return b.length?(b[Math.floor((b.length-1)/2)]+b[Math.floor(b.length/2)])/2:null};
 const stats=(z,a)=>{eq(z.n,a.length);eq(z.mean,mean(a));eq(z.mean_abs,mean(a.map(Math.abs)));eq(z.median_abs,median(a.map(Math.abs)));for(const s of [-1,0,1])eq(z.sign[String(s)]??0,a.filter(v=>sign(v)===s).length)};
 const keys=[730,1095,1460,1825].flatMap(t=>[1096,1827].map(g=>`${t}_${g}`));
 eq(rows.length,prior.length);
 for(const [i,row] of rows.entries()){
   eq(row.number,prior[i].number);eq(row.date,prior[i].date);eq(row.discrepancy_bp,prior[i].discrepancy_bp);
   for(const key of keys){const v=row[key],[t,g]=key.split("_").map(Number);eq(typeof v.eligible,"boolean");if(!v.eligible){eq(typeof v.reason,"string");continue}
     for(const w of ["before","after"])eq(v[w].nominal,v[w].real+v[w].compensation);
     for(const [bracket,gap] of [[v.nominal_bracket,1096],[v.real_bracket,g]]){const [a,b]=bracket.map(Date.parse);if((b-a)/86400000>gap)throw Error("Gap");for(const d of prior[i].dates.slice(0,3)){if((a-Date.parse(d))/86400000>t||(b-Date.parse(d))/86400000<t)throw Error("Bracket");count++}}
     if(t===730||t===1460){eq(v.nominal_bracket.join(","),prior[i]["tenor"+t].bracket.join(","));}
     if(g===1096){const wide=row[t+"_1827"];eq(wide.eligible,true);for(const w of ["before","after"])for(const k of ["nominal","real","compensation"])eq(v[w][k],wide[w][k])}
   }
 }
 for(const z of summaries){const rs=rows.filter(r=>z.group==="all"||z.group==="exact"&&r.discrepancy_bp===0||z.group==="nonzero"&&r.discrepancy_bp!==0||z.group==="excluding_2020"&&!r.date.startsWith("2020")||z.group==="2026"&&r.date.startsWith("2026"));eq(z.n,rs.length);for(const key of keys){const s=z.stats[key],a=rs.filter(x=>x[key].eligible).map(x=>x[key]);eq(s.n,a.length);for(const reason of ["nominal missing date","nominal unbracketed","nominal bracket too wide","nominal bracket changes","real missing date","real unbracketed","real bracket too wide","real bracket changes"])eq(s.ineligible[reason]??0,rs.filter(x=>!x[key].eligible&&x[key].reason===reason).length);eq(Object.values(s.ineligible).reduce((a,b)=>a+b,0),rs.length-a.length);for(const k of ["nominal","real","compensation"]){for(const w of ["before","after"])stats(s.components[k][w],a.map(v=>v[w][k]));eq(s.after_larger[k],a.filter(v=>Math.abs(v.after[k])>Math.abs(v.before[k])).length)}eq(s.real_larger_than_compensation_after,a.filter(v=>Math.abs(v.after.real)>Math.abs(v.after.compensation)).length)}}
 return count
}
const count=realReplay(read('real-event-rows.json'),read('real-summary.json'),read('event-rows.json'));if(count!==read('real-source-receipt.json').arithmetic_checks)throw Error('Replay count');console.log('Replay passed: '+count+' scalar checks');
