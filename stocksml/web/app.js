"use strict";
const byId=id=>document.getElementById(id);
const panel=byId("panel");
const escapeHTML=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt=(v,d=2)=>v==null?"—":Number(v).toLocaleString("en-IN",{minimumFractionDigits:d,maximumFractionDigits:d});
const signed=(v,d=1)=>v==null?"—":(v>0?"+":"")+fmt(v,d);
const pct=v=>fmt(Number(v)*100,1)+"%";
const day=(v,short=false)=>new Date(v).toLocaleDateString("en-GB",{timeZone:"Asia/Kolkata",...(!short&&{day:"numeric"}),month:"short",year:short?"2-digit":"numeric"});
const stamp=v=>day(v)+" · "+new Date(v).toLocaleTimeString("en-GB",{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit"})+" IST";
const direction=v=>v==null?"Abstain":({"-1":"Down",0:"Stable",1:"Up"})[v];
const expertNames=["Business","Market","News"];
const tag=(txt,style="")=>`<span class="tag ${style}">${escapeHTML(txt)}</span>`;
const link=(url,text)=>/^https:\/\/[^\s]+$/.test(url)?`<a href="${escapeHTML(url)}" rel="noopener noreferrer" target="_blank">${escapeHTML(text)} ↗</a>`:escapeHTML(text);
const button=(tab,label)=>`<button class="flat" data-tab="${tab}">${label} →</button>`;
const strip=(msg,cls="")=>`<div class="strip ${cls}">${msg}</div>`;
const table=(head,rows)=>`<div class="tablewrap" role="region" aria-label="${escapeHTML(head[0])} table" tabindex="0"><table><thead><tr>${head.map(h=>`<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map(cells=>`<tr>${cells.map(c=>`<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
let data=null,state=null,tab="Overview",mode="research",busy=false;
const warning=()=>state?.warnings.map(x=>strip(escapeHTML(x),"alert")).join("")||"";
function weights(row){
  const w=row.weights.map((x,i)=>row.votes[i]==null?0:Number(x));
  const total=w.reduce((a,b)=>a+b,0);
  return `<div class="weights"><div class="track" aria-hidden="true">${w.map(x=>`<i style="flex:${x}"></i>`).join("")}</div>
    <div class="legend">${w.map((x,i)=>`<span>${expertNames[i]} <b>${x?pct(x/total):"Skipped"}</b></span>`).join("")}</div></div>`;
}
function outlook(r){
  const c=r.company, latest=c?.history[0];
  const matches=latest && latest.base===r.quarters.at(-1)?.end;
  if(!matches||latest.score){
    return `<div class="card forecast"><div class="eyebrow">Next quarter · Owner margin</div><h2>On hold</h2>
    <p>${escapeHTML(c?.note||"No comparable forecast available.")}</p>${c?.history.length?button("Feedback","See earlier calls"):""}</div>`;
  }
  const arrow=latest.call===0?"→":latest.call===1?"↗":"↘";
  const meaning=latest.call===0?"Change smaller than 0.50 pp in either direction.":`At least 0.50 pp ${latest.call>0?"above":"below"} the previous quarter.`;
  return `<div class="card forecast"><div class="row"><div class="eyebrow">Owner margin forecast</div>${tag("Awaiting result")}</div>
    <h2>${arrow} ${direction(latest.call)}</h2><p>Profit for owners per ₹100 of sales<br>Quarter ending ${day(latest.target)}<br>${meaning}</p>
    ${weights(latest)}
    ${button("Feedback","Why these weights?")}</div>`;
}
function change(value,suffix){
  return value==null?"":`<span class="change ${value>0?"up":value<0?"down":""}">${signed(value)}${suffix}</span>`;
}
function kpis(r){
  const q=r.quarters.at(-1),m=r.market;
  const item=(name,val,detail)=>`<div><small>${name}</small><b>${val}</b>${detail||"<small>Comparison unavailable</small>"}</div>`;
  return `<div class="card kpis">
    ${item("Revenue",q?`₹${fmt(q.revenue,0)} cr`:"—",change(r.yoy?.revenue,"% YoY"))}
    ${item("Net profit",q?`₹${fmt(q.profit,0)} cr`:"—",r.yoy?`<span class="change">${escapeHTML(r.yoy.profit)} YoY</span>`:"")}
    ${item("Net margin",q?fmt(q.margin)+"%":"—",change(r.yoy?.gap," pp YoY"))}
    ${item("Price movement",m?.change20!=null?signed(m.change20)+"%":"—",`<small>${m?.stale?"Stale close":m?.change20==null?"Insufficient prices":"20 closing intervals"}</small>`)}
  </div>`;
}
function chart(r){
  const q=r.quarters.slice(-5);
  if(q.length<2)return `<div class="card"><h3>Margin history</h3><p>Too few comparable results for a chart.</p></div>`;
  const vals=q.map(v=>+v.margin),lo=Math.min(...vals),hi=Math.max(...vals);
  const month=v=>new Date(v.end).getUTCFullYear()*12+new Date(v.end).getUTCMonth();
  const pts=q.map((v,i)=>[30+484*(month(v)-month(q[0]))/(month(q.at(-1))-month(q[0])),135-92*(vals[i]-lo)/(hi-lo||1)]);
  const path=pts.map(p=>p.join(",")).join(" ");
  return `<div class="card"><div class="row"><h3>Net margin over time</h3>${button("Financials","View figures")}</div>
  <svg class="chart" viewBox="0 0 544 183" role="img" aria-label="Quarterly net margin. The data table is under Financials.">
    <defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#a8dacf" stop-opacity=".55"/><stop offset="1" stop-color="#a8dacf" stop-opacity="0"/></linearGradient></defs>
    ${[43,93,145].map(y=>`<path stroke="#dfe8e3" stroke-dasharray="4,4" d="M20 ${y}H525"/>`).join("")}
    <polygon points="30,148 ${path} 514,148" fill="url(#fade)"/>
    <polyline points="${path}" fill="none" stroke="#138469" stroke-width="3" stroke-linejoin="round"/>
    ${pts.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="4.5" fill="white" stroke="#138469" stroke-width="3"/>
      <text class="value" x="${x}" y="${y-15}" text-anchor="middle">${fmt(vals[i],1)}%</text>
      <text x="${x}" y="175" text-anchor="middle">${day(q[i].end,true)}</text>`).join("")}</svg>
    <p class="small">${r.effect?`The original margin shift since ${day(r.effect.reference)} remains open for <b>${pct(r.effect.fraction)}</b> of the tested tolerances. This measures rule sensitivity.`:"Persistence requires four usable consecutive quarters in a comparable business."}</p></div>`;
}
function stories(r,limit=6){
  const feed=r.coverage;
  return `<div class="card"><div class="row"><h3>News · 7 days</h3>${limit<6?button("News","See all"):link(feed?.source,"Search source")}</div>
  ${!feed?`<p>${escapeHTML(r.issues.news)}</p>`:`<div class="storylist">
    ${r.stories.slice(0,limit).map((x,i)=>`<div class="line story"><div class="number">${i+1}</div><div>
    <small>${escapeHTML(x.topic)}</small>${tag(x.signal,x.signal==="Risk to check"?"down":x.signal==="Potential support"?"":"wait")}
    <h3>${link(x.url,x.title)}</h3><small>${escapeHTML(x.publisher)} · ${stamp(x.published)}</small></div></div>`).join("")||"<p>No matching recent headlines. Coverage may be incomplete.</p>"}
    </div><p class="small">${Math.min(r.stories.length,limit)} shown of ${feed.total} retained · ${feed.removed} duplicates grouped · ${feed.excluded} excluded. Headline labels need verification.</p>`}
  </div>`;
}
function financials(r){
  const m=r.market;
  return `<div class="card"><div class="row"><h3>Quarterly results · ₹ crore</h3>${link(r.source,r.demo?"Fictional data":"Screener")}</div>
  ${r.quarters.length?table(["Quarter end","Revenue","Net profit","Net margin"],r.quarters.slice().reverse().map(x=>[day(x.end),fmt(x.revenue),fmt(x.profit),fmt(x.margin)+"%"])):"<p>Quarterly figures unavailable.</p>"}
  <p class="small">${r.qoq?`Since the prior quarter, revenue changed ${signed(r.qoq.revenue)}%, net profit ${escapeHTML(r.qoq.profit)} and net margin ${signed(r.qoq.gap,2)} pp. `:""}Net profit may include minority interests. The forecast is for profit attributable to owners per ₹100 of revenue.</p>
  ${r.missing?.length?`<p>Incomplete quarters excluded · ${r.missing.map(x=>day(x)).join(", ")}</p>`:""}</div>
  <div class="split">${chart(r)}<div class="card"><div class="row"><h3>Market behaviour</h3>${m?link(m.source,r.demo?"Example":"TejHQ"):""}</div>
  ${m?`<p>Closing price · ₹${fmt(m.close)} on ${day(m.end)}</p>
  <p>${m.stale?"Stale price. Movement withheld.":m.change20!=null?`Price moved ${signed(m.change20,2)}% over 20 closing intervals. ${m.volume_ratio==null?"":`Volume was ${fmt(m.volume_ratio)}× the preceding 20-observation average.`}`:"Too few observations."}</p>
  <p class="small">Raw closes can reflect splits, bonuses and dividends.</p>`:`<p>${escapeHTML(r.issues.prices)}</p>`}
  <details><summary>How is persistence measured?</summary><p>Compare the last three quarters with the fourth-most-recent margin. Check how much of the 0.20 to 0.50 pp range keeps the first shift open. Two small readings or a material reversal close that shift.</p></details></div></div>`;
}
function comparisons(c){
  const stats=c.comparison, p=c.history[0];
  if(!stats||!p?.controls)return "";
  const calls={...p.controls,adaptive:p.call,equal:p.equal_call};
  const labels={adaptive:"Adaptive",equal:"Equal weights",no_news:"Adaptive without news",
    equal_no_news:"Equal without news",business:"Business only",stable:"Always stable"};
  const delta=key=>signed(Number(stats.methods.adaptive.loss)-Number(stats.methods[key].loss),3);
  const rows=Object.entries(labels).map(([key,label])=>{
    const m=stats.methods[key];
    return [label,direction(calls[key]),stats.graded?m.hits+" / "+stats.graded:"—",
      fmt(m.loss,3),stats.graded&&key!=="adaptive"?m.disagreements:"—"];
  });
  return `<details><summary>Did changing the weights help?</summary>
    <p>Compare Adaptive with Equal weights to test learning. Compare each with its version without news to test what headlines add. The two adaptive models learn separately.</p>
    ${table(["Method","Call for "+day(p.target),"Correct / graded","Mean loss","Different from Adaptive"],rows)}
    ${stats.graded?`<p>Adaptive minus equal weights <b>${delta("equal")}</b> · Adaptive minus adaptive without news <b>${delta("no_news")}</b>. Negative values mean lower average loss for Adaptive.</p>`:""}
    <p class="small">${stats.graded?`Graded targets shared by all methods · ${stats.graded}. News voted on ${stats.news_active} of them.`:"No graded targets yet. Pending calls do not count towards performance."}
    Lower loss is better. An exact match costs 0, one step away costs 0.5 and opposite directions cost 1.</p>
    ${stats.reconstructed?`<p class="small">Extra comparisons reconstructed from saved votes · ${stats.reconstructed}. The original calls are unchanged.</p>`:""}
  </details>`;
}
function history(c){
  if(!c?.history.length)return "";
  return `<div class="card"><h3>Frozen calls · ${escapeHTML(c.symbol)}</h3>
    ${table(["Target","Issued","Call","Outcome","Change","Grade"],c.history.map(p=>[day(p.target),day(p.issued),direction(p.call),p.score?direction(p.score.actual):"Pending",p.score?signed(p.score.change_pp,2)+" pp":"—",p.score?tag(p.score.correct?"Correct":"Miss",p.score.correct?"":"miss"):tag("Waiting","wait")]))}
    <p class="small">${c.hits} correct out of ${c.graded} graded · ${c.pending} pending. ${c.graded?`Average directional loss ${fmt(c.loss,3)} vs ${fmt(c.equal_loss,3)} with equal weights. Lower is better.`:"Accuracy requires observed outcomes."}</p>
    ${comparisons(c)}
    ${c.history.map(p=>`<details><summary>${day(p.target)} · Evidence and assumptions</summary>
      <p>Frozen ${stamp(p.issued)} · ${escapeHTML(p.config.version)}. ${escapeHTML(p.assessment)}. Reference quarter ending ${day(p.base)}. Equal weights would call ${direction(p.equal_call).toLowerCase()}.</p>
      ${table(["Expert","Vote","At issue","Loss","After result"],expertNames.map((name,i)=>[name,direction(p.votes[i]),pct(p.weights[i]),p.score?fmt(p.score.losses[i]):"—",p.score?pct(p.score.after[i]):"—"]))}
      ${p.controls?`<p class="small">Without news · ${p.reconstructed?"Reconstructed from saved votes":"Saved at issue"} · Business weight ${pct(p.controls.pair_weights[0])}, Market weight ${pct(p.controls.pair_weights[1])}. Adaptive called ${direction(p.controls.no_news)}, equal weights called ${direction(p.controls.equal_no_news)}. Only active votes count.</p>`:""}
      ${p.score?`<p>Checked ${stamp(p.score.checked)}. Owner margin moved from ${fmt(p.score.base.value)}% to ${fmt(p.score.result.value)}%. ${link(p.score.base.source,"Reference filing")} · ${link(p.score.result.source,"Outcome filing")}</p>`:`<p>${p.has_base?"Reference margin on file.":"Awaiting a verified reference margin."} ${p.has_result?"Target on file.":"Awaiting a verified target margin."}</p>`}
    </details>`).join("")}</div>`;
}
function sources(){
  return `<div class="card"><h3>How results arrive</h3><p>${state?.api?"TejHQ result checks are enabled every six hours.":"Local filing inbox active. For online updates, restart with <code>python3 -m stocksml.dashboard --ask-key</code> and enter a <a href='https://tejhq.dev/results' target='_blank' rel='noopener'>TejHQ results key ↗</a> in your terminal."}</p>
  <p class="small">While this app runs, it checks reviewed CSV files in <code>data/private/outcomes/</code> every 30 seconds. Both the reference and target owner margins must be available. Without a results source, calls stay pending. Next calls use a fresh company review.</p>
  ${state?.checked?`<p class="small">Last local check · ${stamp(state.checked)}</p>`:""}</div>`;
}
function feedback(r){
  const c=r.company, p=c?.history[0], scored=c?.history.find(x=>x.score);
  const current=p?`<div class="card">
    <div class="row"><h3>Forecast for ${day(p.target)}</h3>${tag(direction(p.call))}</div>
    <p>We expect owner margin to move ${direction(p.call).toLowerCase()==="stable"?"less than 0.50 pp in either direction":direction(p.call).toLowerCase()+" by at least 0.50 pp"} compared with ${day(p.base)}.</p>
    ${table(["Evidence","Vote","Weight"],expertNames.map((x,i)=>[x,direction(p.votes[i]),pct(p.weights[i])]))}
    <p class="small">Combined vote ${signed(p.strength,3)}. At +0.25 or higher we call up, at −0.25 or lower we call down. Otherwise we call stable. The bar shows each active vote’s share after skipping abstentions.</p>
    <details><summary>What does each rule assume?</summary>
      <p>Business assumes the year-on-year net margin trend continues. Its threshold is 0.50 percentage points (pp). Market uses a 2% threshold over 20 closing intervals. News uses the balance of risk and support in the displayed headlines. Missing evidence abstains.</p>
      <p>These rules are hypotheses about next quarter’s owner margin. They can all be wrong. A forecast stays fixed even if the live evidence changes.</p></details>
    </div>`:"";
  const learnCard=scored?`<div class="card"><div class="row"><h3>What the model learned</h3>${tag(scored.score.correct?"Correct":"Miss",scored.score.correct?"":"miss")}</div>
      <p>${day(scored.target)} · Predicted <b>${direction(scored.call)}</b>. Actual <b>${direction(scored.score.actual)}</b> (${signed(scored.score.change_pp,2)} pp).</p>
      ${table(["Expert","Before","After"],expertNames.map((x,i)=>[x,pct(scored.score.before[i]),pct(scored.score.after[i])]))}
      <p class="small">A correct vote gets zero loss. Being one class away costs 0.5, and the opposite direction costs 1. Each new outcome is used once.</p>
      <a class="lab" href="/softmax" target="_blank" rel="noopener">Explore Softmax weighting ↗</a></div>`:
    `<div class="card"><h3>What happens next?</h3>
    <div class="steps"><span>Review</span>→<span>${p?"Saved":"On hold"}</span>→<span class="pending">Wait for results</span></div>
    <p>When matching financial statements arrive, the tracker checks the direction and adjusts each rule’s influence for this company. Earlier calls stay frozen.</p>
    <p><a target="_blank" href="/softmax" rel="noopener">Explore the Softmax lab ↗</a></p></div>`;
  return `<div class="split">${current}${learnCard}</div>${history(c)}${r.demo?"":sources()}`;
}
function renderReview(r){
  const demo=r.demo?strip(`<span><b>Fictional example</b> · ${r.company.graded?"The first forecast missed. The new weights changed the next call.":"See how a forecast changes after the next quarter."}</span><button id="reveal">${r.company.graded?"Reset example":"Reveal result →"}</button>`):warning();
  const status=!r.demo&&r.company?.note?strip(escapeHTML(r.company.note)+(r.company?.history[0]&&!state.api?" Check Feedback for filing requirements.":""),"info"):"";
  const tabs=["Overview","Financials","News","Feedback"];
  panel.innerHTML=`${demo}${status}<div class="row title"><div>
  <div class="identity"><h1>${escapeHTML(r.name||r.symbol)}</h1><span class="pill">${r.demo?"DEMO":"NSE · "+escapeHTML(r.symbol)}</span></div>
  <p>${r.quarters.length?`${escapeHTML(r.scope)} · Quarter ending ${day(r.quarters.at(-1).end)} · `:""}Reviewed ${stamp(r.observed)}</p></div>
  ${r.market?`<div class="quote"><b>₹${fmt(r.market.close)}</b><small>${r.market.stale?"Stale close":"Close"} · ${day(r.market.end)}</small></div>`:`<small>Closing price unavailable</small>`}</div>
  <div class="hero"><div class="card assessment">
    <div class="eyebrow">Business judgement</div>
    <h2>${escapeHTML(r.label)}</h2><p>${escapeHTML(r.evidence)} ${escapeHTML(r.context)}</p>
    <div class="next"><b>What to check next</b>${escapeHTML(r.check)}</div>
  </div>${outlook(r)}</div>
  <div class="tabs" role="group" aria-label="Company sections">${tabs.map(x=>`<button data-tab="${x}" aria-pressed="${x===tab}" class="${x===tab?"active":""}">${x}</button>`).join("")}</div>
  <div class="section">${tab==="Feedback"?feedback(r):tab==="Financials"?financials(r):tab==="News"?stories(r):kpis(r)+`<div class="split">${chart(r)}${stories(r,2)}</div>`}</div>`;
}
function renderTrack(){
  const entries=Object.values(state?.companies||{});
  const total=k=>entries.reduce((n,c)=>n+c[k],0);
  panel.innerHTML=`${warning()}<div class="title"><h1>Track record</h1><p>Real calls saved on this device. Fictional examples are excluded.</p></div>
    <div class="section"><div class="card"><div class="row"><h3>${total("pending")} waiting · ${total("graded")} graded</h3>
    ${total("graded")?tag(total("hits")+" correct"):""}</div>
    ${entries.length?table(["Company","Last target","Call","Waiting","Correct / graded"],entries.map(c=>[`<button data-symbol="${escapeHTML(c.symbol)}">${escapeHTML(c.symbol)} ↗</button>`,day(c.history[0].target),direction(c.history[0].call),c.pending,c.hits+" / "+c.graded])):`<p>Enter a ticker to save your first eligible forecast. Results will appear here.</p>`}</div>
    ${entries.map(history).join("")}${sources()}</div>`;
}
function draw(){
  byId("research").classList.toggle("active",mode==="research");
  byId("record").classList.toggle("active",mode==="record");
  if(mode==="record")renderTrack();
  else if(data)renderReview(data);
}
async function getJSON(path,payload){
  const r=await fetch(path,payload?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)}:{});
  const parsed=await r.json();
  if(!r.ok)throw Error(parsed.error||"Request failed.");
  return parsed;
}
async function openReview(symbol,reveal=false,activeTab="Overview"){
  if(busy)return;
  busy=true;
  byId("submit").disabled=true;
  byId("message").textContent=symbol?"Checking statements, market data and the latest headlines…":"Loading example…";
  try{
    const next=await getJSON(symbol?"/api/review":reveal?"/api/example/result":"/api/example",symbol?{symbol}:null);
    data=next;
    if(data.state)state=data.state;
    byId("message").textContent="";
    byId("symbol").value=symbol?next.symbol:"";
    mode="research";
    tab=activeTab;
    draw();
    if(reveal)document.querySelector(".tabs")?.scrollIntoView({block:"nearest"});
  }catch(e){
    byId("message").textContent="Review failed. "+e.message;
  }finally{busy=false;byId("submit").disabled=false}
}
async function sync(){
  if(busy)return;
  try{
    const snapshot=await getJSON("/api/status");
    if(busy)return;
    state=snapshot;
    const fresh=data&&!data.demo?state.companies[data.symbol]:null;
    if(mode==="record"){
      if(!panel.querySelector("details[open]"))draw();
    }else if(fresh&&fresh.graded>(data.company?.graded||0)){
      data.company=fresh;
      draw();
      if(!document.hidden)await openReview(data.symbol,false,"Feedback");
    }else if(fresh&&data.company&&data.company.history[0]?.has_base!==fresh.history[0]?.has_base){
      data.company=fresh;
      draw();
    }
  }catch{byId("message").textContent="Local connection lost. Restart the dashboard to resume checks."}
}
byId("search").onsubmit=e=>{e.preventDefault();const s=byId("symbol").value.trim();if(s)openReview(s)};
byId("walk").onclick=()=>openReview(null);
byId("record").onclick=()=>{mode="record";draw();sync()};
byId("research").onclick=()=>{mode="research";draw();sync()};
document.addEventListener("click",e=>{
  const b=e.target.closest("button");if(!b||busy)return;
  if(b.dataset.symbol)openReview(b.dataset.symbol);
  if(b.dataset.tab){
    tab=b.dataset.tab;draw();
    const tabs=document.querySelector(".tabs");
    if(tabs.getBoundingClientRect().top>window.innerHeight*.6)tabs.scrollIntoView({block:"start"});
    tabs.querySelector(".active")?.focus({preventScroll:true});
  }
  if(b.id==="reveal")openReview(null,!data.company.graded,data.company.graded?"Overview":"Feedback");
});
sync().then(()=>openReview(null));
setInterval(sync,30000);
