import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const d=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(path.join(d,p),'utf8'));
function replay(rows,summaries,prior){
 let n=0;const eq=(a,b)=>{if(typeof a==="number"&&typeof b==="number"?Math.abs(a-b)>1e-7:a!==b)throw Error("Mismatch "+a+" != "+b);n++};
 const sign=x=>x>1e-8?1:x< -1e-8?-1:0;
 const mean=x=>x.length?x.reduce((s,v)=>s+v,0)/x.length:null;
 const median=x=>x.length?(x.slice().sort((a,b)=>a-b)[Math.floor((x.length-1)/2)]+x.slice().sort((a,b)=>a-b)[Math.floor(x.length/2)])/2:null;
 const stats=(z,a)=>{eq(z.n,a.length);eq(z.mean,mean(a));eq(z.mean_abs,mean(a.map(Math.abs)));eq(z.median_abs,median(a.map(Math.abs)));for(const s of [-1,0,1])eq(z.sign[String(s)]??0,a.filter(x=>sign(x)===s).length)};
 const corr=(a,b)=>{if(a.length<3)return null;const x=a.map(v=>v-mean(a)),y=b.map(v=>v-mean(b));const d=Math.sqrt(x.reduce((s,v)=>s+v*v,0)*y.reduce((s,v)=>s+v*v,0));return d===0?null:x.reduce((s,v,i)=>s+v*y[i],0)/d};
 eq(rows.length,prior.length);
 for(const [i,r] of rows.entries()){const p=prior[i];eq(r.number,p.number);eq(r.date,p.decision_date);eq(r.direction,p.direction);eq(r.discrepancy_bp,p.bases["0"].discrepancy_bp);eq(r.base1_discrepancy_bp,p.bases["1"].discrepancy_bp);eq(r.next_revision_a5_pp,p.bases["0"].revisions.a5.median_pp);eq(r.index_a1_pct,p.market.index_a1);eq(r.fx_a1_pct,p.market.fx_a1);for(const k of ["short","long"]){const q=r[k];eq(q.days_at_decision,(Date.parse(q.maturity)-Date.parse(r.date))/86400000);eq(q.before_bp,(q.buy_before_bp+q.sell_before_bp)/2);eq(q.after_bp,(q.buy_after_bp+q.sell_after_bp)/2);eq(q.sell_before_bp-q.buy_before_bp,q.spread_bp[1]-q.spread_bp[0]);eq(q.sell_after_bp-q.buy_after_bp,q.spread_bp[2]-q.spread_bp[1])}for(const k of ["before_bp","after_bp"])eq(r.slope[k],r.long[k]-r.short[k])}
 for(const {group,n:count,stats:z} of summaries){const rs=rows.filter(r=>group==="all"||group==="exact"&&!r.discrepancy_bp||group==="nonzero"&&!!r.discrepancy_bp||group==="excluding_2020"&&!r.date.startsWith("2020")||group==="2026"&&r.date.startsWith("2026")||r.direction===group);eq(rs.length,count);for(const [k,v] of Object.entries(z)){const s=rs.filter(r=>r[k]!==null);eq(v.n,s.length);const x=s.map(r=>r[k].before_bp),y=s.map(r=>r[k].after_bp);stats(v.before,x);stats(v.after,y);eq(v.after_abs_larger,y.filter((a,i)=>Math.abs(a)>Math.abs(x[i])).length);stats(v.after5,s.map(r=>r[k].after5_bp).filter(x=>x!==undefined&&x!==null));for(const a of [-1,0,1])for(const b of [-1,0,1])eq(v.quadrant[`yield_${a}:index_${b}`]??0,s.filter(r=>r.index_a1_pct!==null&&sign(r[k].after_bp)===a&&sign(r.index_a1_pct)===b).length);for(const f of ["discrepancy_bp","next_revision_a5_pp","index_a1_pct","fx_a1_pct","base1_discrepancy_bp"]){const q=s.filter(r=>r[f]!==null);eq(v[f].n,q.length);eq(v[f].r,corr(q.map(r=>r[k].after_bp),q.map(r=>r[f])))}if(k==="short"||k==="long"){stats(v.buy_after,s.map(r=>r[k].buy_after_bp));stats(v.sell_after,s.map(r=>r[k].sell_after_bp));stats(v.spread,s.flatMap(r=>r[k].spread_bp));eq(v.mid_buy_sell_sign_agree,s.filter(r=>sign(r[k].after_bp)===sign(r[k].buy_after_bp)&&sign(r[k].after_bp)===sign(r[k].sell_after_bp)).length)}}}
 return n
}
const count=replay(read('event-rows.json'),read('summary.json'),read('../expectation-revision/event-rows.json'));if(count!==read('source-receipt.json').arithmetic_checks)throw Error('Replay count');console.log('Replay passed: '+count+' scalar checks');
