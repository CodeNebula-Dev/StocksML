"use strict";
const byId=id=>document.getElementById(id);
const panel=byId("panel");

// Definitions are local, searchable and available in every dashboard view.
const glossary=[
  ["Company review", [
    ["NSE symbol or ticker","The short company identifier on India's National Stock Exchange. Check the company name as well."],
    ["IST","India Standard Time, UTC +05:30. The tool displays times in this zone."],
    ["Quarter and quarter end","Three months of business activity. A December quarter ends on 31 December. The company usually releases the figures later."],
    ["YoY · year on year","Compare with the same quarter a year earlier. This helps put seasonal changes in context."],
    ["QoQ · quarter on quarter","Compare with the immediately preceding quarter, for example December versus September."],
    ["₹ crore or cr","One crore is 10 million rupees. The quarterly financial tables report amounts in crore."],
    ["Revenue or sales","Money earned from operations before costs. Revenue growth alone cannot tell us how much profit remains."],
    ["Net profit","Earnings after expenses and taxes. The review provider's total can include minority interests."],
    ["Minority interests","The part of a subsidiary’s profit that belongs to shareholders outside the parent company."],
    ["Net margin","100 × net profit ÷ revenue. A 10% margin means ₹10 of profit per ₹100 of sales. For eligible companies this measure feeds the Business vote."],
    ["Owner margin","100 × profit attributable to owners of the parent ÷ revenue from operations. We grade the change in this measure using separate financial statements."],
    ["Percentage points · pp","Subtract two percentages. A fall from 10% to 9% is −1 pp. The relative change is −10%."],
    ["Consolidated and standalone","Consolidated figures cover the group. Standalone figures cover the parent alone. Only eligible consolidated data can start a tracked forecast."],
    ["Business judgement","A description of current revenue, profits and margins with risks to check. The feedback system scores a separate prediction about the next quarter."],
    ["Improving, under pressure or mixed","The review compares annual revenue growth with ±2% and the annual net margin change with ±0.50 pp. Both rising signals improvement. Both falling signals pressure. Opposite movements are mixed."],
    ["Limited history or stale financials","A missing year-ago quarter prevents the annual comparison. The review flags a latest quarter more than 155 days old as stale."],
    ["Insufficient evidence or on hold","An input or eligibility check failed. Read the message for the missing requirement. A withheld call has no score."],
    ["Persistence and tolerance","Test whether an earlier margin change remains visible at tolerances from 0.20 to 0.50 pp. Two successive small readings or a material reversal close the original episode."],
    ["Support and sensitivity","The fraction of tested tolerances that still keep the original shift open. It measures how much the rule depends on the tolerance. It gives no probability of a future gain."],
    ["Price movement and close","The raw closing price compared with the close 20 observed intervals earlier. An interval connects consecutive available closes. A close over seven days old cannot vote."],
    ["Volume ratio","Shares traded in the latest observation divided by the average of the preceding 20. A value of 2× means twice that average. Volume provides context only."],
    ["Corporate actions","Events such as dividends, splits and bonus issues can move an unadjusted price without an equivalent change in business performance."]
  ]],
  ["News and evidence", [
    ["Headline and publisher","The original forecast reads titles from the news feed. Publication date can differ from when an event occurred. Permitted article text is reviewed separately."],
    ["Relevance score","A checklist out of 100 for deciding what to read first. A higher score means more company and timing clues. It gives no probability that the story is true."],
    ["Source assessment","The stated publisher domain may match a company or an exchange. A matching label is a lead to verify. StocksML cannot authenticate text or confirm the publisher’s accuracy."],
    ["Impact scenario","Compare one directly linked INR amount with recent quarterly revenue. A possible cost can be stress-tested against owner margin. Order value is not profit."],
    ["Time horizon","Timing words describe the disclosure. An explicit order term supports a delivery scenario. A tax deadline alone cannot establish the length of the financial impact."],
    ["Material quarter","In the event review, owner margin moved by more than 0.50 percentage points from the same quarter a year earlier, in the original direction. Two small readings close the episode. A material reversal closes it immediately."],
    ["Equivalent gap","The change in owner margin compared with the same quarter a year ago, applied to current sales. It reflects all changes in the business. It cannot isolate a single event."],
    ["Active influence","A rule’s weight divided by the total weight of rules that voted. An abstaining rule contributes nothing to this call."],
    ["Retained, excluded and duplicate","Retained headlines passed the filters. Excluded entries failed checks such as timing, identity or relevance. Duplicate reports are grouped so repetition has less influence."],
    ["Selected headlines","Up to six retained titles. The latest two come first, then directional signals and other topics. Filters change only what you see."],
    ["Potential support","A title suggests a possible benefit, such as the company winning an order. Check delivery dates and costs."],
    ["Risk to check","A possible cost or disruption, such as a tax demand. Verify the amount and its status in a filing."],
    ["Mixed","The wording or set of headlines contains conflicting signals. The original rule votes Stable. A conflict that reaches the shorter screen blocks its vote."],
    ["Unconfirmed and context","Uncertain, negated or ambiguous wording cannot establish direction. Context means a usable company-specific direction was not recognised."],
    ["Orders and guidance","Orders may lead to future sales. Guidance means management's expectations for future activity. Either can change before the results arrive."],
    ["Earnings and operations","Earnings cover reported financial performance. Operations cover delivery, outages and day-to-day activity. Check any margin effect in a later filing."],
    ["Regulation and leadership","Regulation covers potential legal or compliance costs. Leadership covers management changes. Check effective dates and company disclosures."],
    ["Investment and capital","Investment concerns expansion or acquisitions. Capital covers payouts, share count and funding. Check who pays, how much and when."],
    ["Context model","An experiment that keeps the same three votes. It blends the company’s usual weights with weights learned from earlier graded disagreements in the same news conditions. It never replaces the official forecast."],
    ["Matching news conditions","A 72-hour screen separates recent event headlines pointing one way from other usable headlines. With no usable headlines the model falls back to the original weights."],
    ["Paired forecasts","Two predictions saved at the same time for one company and quarter. We compare their errors only after the same financial result is available."],
    ["Issue window","Dates when a new forecast qualifies for the 2027 pilot. Both endpoints use Indian calendar dates. The outcome must be checked by the stated grading deadline."],
    ["News screen or trial","A parallel test of a stricter headline rule. The original model keeps its own vote. Only new paired calls can compare their losses."],
    ["Coverage and abstention","A missing feed, no retained titles and no directional evidence are different reasons to lack a vote. None rules out a real event."]
  ]],
  ["Forecast and learning", [
    ["StocksML Adaptive Margin Ensemble","Proposed name for combining several forecasting rules. Each company has separate weights that learn after verified results."],
    ["Expert and vote","An expert is a rule. Up gives +1, Stable gives 0 and Down gives −1. An abstaining expert supplies no vote."],
    ["Business","This rule checks the year-on-year net margin change against ±0.50 pp. The target measures owner margin against the preceding quarter."],
    ["Market","Price movement of at least +2% over 20 closing intervals votes Up. At most −2% votes Down. Smaller changes vote Stable."],
    ["News","Support alone votes Up, risk alone votes Down and both vote Stable. Without either signal News abstains. Repetition adds no extra votes."],
    ["Abstain or skipped","The expert is left out of the combined vote. Its stored weight is preserved until the recovery step. Stable is an active vote of zero."],
    ["Weight and active share","Stored influence belongs to the rule. Active share divides that weight by the sum of voting weights. A weight of 55% does not mean 55% accuracy."],
    ["Combined vote or strength","Sum each active share times its vote. The result ranges from −1 to +1 and measures agreement between the rules."],
    ["Cutoff and direction","At +0.25 or more the combined call is Up. At −0.25 or less it is Down. Otherwise it is Stable."],
    ["Up, Stable and Down","A realised owner margin increase of at least 0.50 pp is Up. A fall of at least 0.50 pp is Down. Smaller absolute moves are Stable."],
    ["Frozen forecast or saved call","The model stores a prediction at issue. Later news, refreshed figures and changed weights cannot rewrite it."],
    ["Issued and at issue","The time the call was first saved and the information in force then. Feedback may arrive months later."],
    ["Reference, base and target","The reference is the starting quarter. The target is the next quarter we predict. Both verified owner margins are required for a grade."],
    ["Outcome, pending and graded","The outcome comes from eligible company results. A pending call is waiting for evidence. A graded call has been checked once against the outcome."],
    ["Correct, miss and accuracy","A correct call matches the realised class. Otherwise it is a miss. Accuracy divides matches by graded calls only. With no grades it is unknown."],
    ["Loss and mean loss","An exact direction costs 0. One step away costs 0.5. Opposite directions cost 1. Mean loss averages these penalties over graded calls. Lower is better."],
    ["Learning rate · η","Controls how strongly an error reduces influence. A larger rate reacts more sharply. The main model uses 1 for direction and 2 for amounts and EPS. A separate trial learns its rate from past errors."],
    ["Variable-rate trial","A second forecast saved at the same time. It learns whether a stronger update would have helped the latest prediction. Each company and target learns separately. Earlier forecasts stay fixed."],
    ["Trend and seasonality","A separate forecast learns how much to trust the last result, a trend line and last year’s matching quarter adjusted for growth. Its errors update only this trial."],
    ["Median trend","Fit a line using the middle slope across every pair of quarters. This reduces the influence of a single jump. Extend that line by one quarter."],
    ["Adjusted seasonal","A seasonal pattern repeats at the same time each year. Start from last year’s matching quarter and add the median change across recent year-apart pairs. One pair gives a first estimate. It cannot establish a regular pattern."],
    ["Softmax and exponential weighting","Multiply each active weight by exp(−rate × loss), then divide by the sum and restore the active weight total. At rate 1 a loss of 1 gives a multiplier near 0.368."],
    ["Recovery share · ρ","After updating, keep 90% of the revised weights and divide the other 10% equally across all rules. This prevents a rule from losing all influence."],
    ["Adaptive and equal weights","Adaptive weights use previous errors. Equal weights give every active rule the same influence, providing a comparison."],
    ["Business only and always stable","Simple comparison methods. One uses only the Business vote. The other predicts Stable every quarter."],
    ["Without news","A comparison using Business and Market alone. Its adaptive weights learn separately from the three-rule model."],
    ["Different from Adaptive and loss difference","The count of graded calls that disagree with Adaptive. A negative Adaptive-minus-comparison loss means Adaptive made smaller average errors."],
    ["Reconstructed comparison","An extra comparison calculated from an older saved record. It was not recorded before the result. Keep it separate in a formal evaluation."],
    ["Historical replay and live tracking","The replay estimates numerical owner margins from historical filings. Live tracking saves directional calls for future results. They have separate records."],
    ["MAE · mean absolute error","Average size of a numerical miss regardless of sign. The historical study reports it in percentage points."],
    ["Filing, result source and API","An issuer filing reports official results. The local inbox accepts reviewed files. An API is an optional online connection for fetching results."]
  ]]
];

function term(label,query=label){
  return `<button class="term" data-definition="${query}" aria-haspopup="dialog">${label}</button>`;
}

function showGuide(query=""){
  const dialog=document.getElementById("dictionary"), input=document.getElementById("find-term");
  input.value=query;
  drawDefinitions();
  if(!dialog.open)dialog.showModal();
  input.focus();
  input.select();
}
function drawDefinitions(){
  const query=document.getElementById("find-term").value.trim().toLowerCase();
  const box=document.getElementById("definitions");
  box.replaceChildren();
  for(const [name,rows] of glossary){
    const matches=rows.filter(row=>row.join(" ").toLowerCase().includes(query));
    if(!matches.length)continue;
    const title=document.createElement("h3"), list=document.createElement("dl");
    title.textContent=name;
    for(const [label,body] of matches){
      const dt=document.createElement("dt"), dd=document.createElement("dd");
      dt.textContent=label;
      dd.textContent=body;
      list.append(dt,dd);
    }
    box.append(title,list);
  }
  if(!box.childElementCount)box.textContent="No match. Try a shorter word or clear the search.";
  box.scrollTop=0;
}
document.getElementById("terms").onclick=()=>showGuide();
document.getElementById("find-term").oninput=drawDefinitions;
document.getElementById("find-term").onkeydown=event=>{
  if(event.key==="Escape"){
    event.preventDefault();
    document.getElementById("dictionary").close();
  }
};
document.getElementById("close-terms").onclick=()=>document.getElementById("dictionary").close();
document.addEventListener("click",event=>{
  const target=event.target.closest("[data-definition]");
  if(target)showGuide(target.dataset.definition);
});


const escapeHTML=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt=(v,d=2)=>v==null?"—":Number(v).toLocaleString("en-IN",{minimumFractionDigits:d,maximumFractionDigits:d});
const signed=(v,d=1)=>v==null?"—":(v>0?"+":"")+fmt(v,d);
const pct=v=>fmt(Number(v)*100,2)+"%";
const day=(v,short=false)=>new Date(v).toLocaleDateString("en-GB",{timeZone:"Asia/Kolkata",...(!short&&{day:"numeric"}),month:"short",year:short?"2-digit":"numeric"});
const quarterLabel=v=>new Date(v).toLocaleDateString("en-GB",{timeZone:"Asia/Kolkata",month:"short",year:"numeric"});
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
function newsReason(p){
  const skipped=p.votes[2]==null;
  const why=p.explanation?.news||p.news_summary?.reason;
  if(!skipped&&!why)return "";
  return `<p class="small newsreason"><b>Saved News · ${skipped?"No vote":direction(p.votes[2])}</b> · ${escapeHTML(why||"This earlier record has no saved reason. Current headlines cannot explain a past decision.")}</p>`;
}
function newsStatus(audit){
  if(audit.original!=null)return direction(audit.original);
  if(!audit.summary)return "No vote";
  if(audit.summary.received==null)return "Feed unavailable";
  return audit.summary.reviewed?"Reviewed · no vote":"No matching headlines";
}
function currentNews(r){
  const audit=r.news_review;
  if(!audit||isBank(r))return "";
  return `<p class="small"><b>News now · ${newsStatus(audit)}</b><br>${escapeHTML(audit.summary?.reason||"")} ${button("News","See headlines")}</p>`;
}
function coverageLine(summary){
  if(summary?.received==null)return "";
  return `<p class="small">${summary.received} returned · ${summary.excluded} excluded · ${summary.duplicates} duplicates · ${summary.retained} retained · ${summary.reviewed} reviewed</p>`;
}
function weights(row){
  const w=row.weights.map((x,i)=>row.votes[i]==null?0:Number(x));
  const total=w.reduce((a,b)=>a+b,0);
  return `<div class="weights"><div class="track" aria-hidden="true">${w.map(x=>`<i style="flex:${x}"></i>`).join("")}</div>
    <div class="legend">${w.map((x,i)=>`<span>${expertNames[i]} <b>${x?pct(x/total):"No vote"}</b></span>`).join("")}</div></div>`;
}
const isBank=r=>!!r.insight?.parameters?.bank;
glossary.push(["Quarterly forecasts",[
  ["Reported","A value already published for the indicated quarter. The date on the card identifies the reporting period."],
  ["Predicted","An estimate for the target quarter. A saved prediction stays fixed until the matching outcome is available."],
  ["Sales preview","An unsaved estimate from the four latest public sales figures. Each rule gets one third. Only comparable filings can start or grade the tracked model."],
  ["Trend benchmark","Repeat the average change over the last three quarter-to-quarter steps. We score this separately alongside newly saved revenue predictions."],
  ["Revenue from operations","Reported income from normal business activities for three months, in ₹ crore. Other income is excluded."],
  ["Net profit attributable to owners","Consolidated profit after tax attributable to owners of the parent, in ₹ crore. The share of non-controlling interests is excluded."],
  ["Quarterly diluted EPS","Earnings per share for three months, allowing for eligible potential ordinary shares. ₹5 means ₹5 of earnings per diluted share. This forecast uses consolidated statements."],
  ["MAE · mean absolute error","Average size of a miss in the selected measure’s units, ignoring its sign. Lower is better on the same quarters. A ₹1 overestimate and a ₹3 underestimate average to ₹2."],
  ["EPS weights","Each rule’s share of the estimate. A smaller error relative to the other rules earns more influence. These weights are separate from the owner-margin votes."],
  ["Main forecast","The figure on the measure button. A saved unified forecast takes priority. When unavailable, the four-quarter or shared forecast keeps its original value."],
  ["Unified forecast","One estimate for this measure and quarter. Earlier errors determine how much to lean on equal weights, the adaptive blend and the recent change trial. Every underlying method has one final weight."],
  ["Model disagreement","The weighted average distance between each model’s estimate and the final figure. It helps set the scale of the range. Even if the estimates agree, they can all miss together."],
  ["Recent change trial","A regime is a group of similar recent movements in this measure. The trial gives extra influence to methods that previously made smaller errors after a similar movement. The group describes past figures and cannot tell us the cause of a change."],
  ["Fixed rate","The speed of the weight update stays constant. The weights themselves still change when comparable results arrive."],
  ["Equal weights","Each available method has the same influence. Three methods get one third each. Five methods get 20% each."],
  ["Shared forecast","A separate estimate that can start with one verified result. It applies typical changes observed at other companies to this company’s latest amount. We score it separately from the four-quarter model."],
  ["Adaptive blend","A trial that learns which models to trust separately for each measure. It multiplies each forecast by its share and adds the results. A higher weight gives that estimate more influence. It does not measure the probability of being right."],
  ["Prediction range","An estimate of where the next reported figure might fall. The trial aims to cover 80 out of 100 results using earlier forecast misses. Actual coverage can be lower, particularly after a sudden change."],
  ["Range coverage","The number of actual results inside the saved ranges divided by the number of ranges checked. Results without a range are left out."],
  ["Adaptive range","We check how often earlier adaptive ranges missed. Too many misses move us toward larger historical errors. Fewer misses can narrow the next range. Both methods aim to include 80 out of 100 results."],
  ["Interval score","The width of a range plus ten times the amount by which the actual result fell outside it. Smaller is better. A range from ₹3 to ₹5 scores 2 for ₹4, and 12 for ₹6."],
  ["Universal model","Each other company contributes one typical quarterly change. We take the middle of those changes and move halfway from the last amount toward the implied value."],
  ["Sector model","A second estimate based only on companies in the same research group. These companies also contribute to the universal model. A missing group or no usable peers disables this estimate."],
  ["Company model","Once two consecutive comparable quarters are available, the company’s own changes also inform its prediction. This share can grow with history and changes with forecast errors."],
  ["Share basis","EPS is measured per share. A split or bonus issue can change the unit. Compare the same share class, face value and basis before grading."]
]]);
const forecastTypes={
  eps:{name:"Quarterly diluted EPS",short:"Diluted EPS",unit:"per share"},
  revenue:{name:"Revenue from operations",short:"Revenue",unit:"crore"},
  owner_profit:{name:"Net profit attributable to owners",short:"Net profit",unit:"crore"}
};
function salesPreview(r){
  const s=r.sales_check, e=r.revenue;
  return s?.prediction!=null&&e?.missing?.length&&!e.failed&&!e.pending&&
    (!r.state?.checked||r.state.checked.slice(0,10)<s.target)?s:null;
}
function sharedForecast(r,key){
  return r.state?.shared?.[key]?.[r.symbol];
}
function earlyCall(r,key){
  const study=sharedForecast(r,key),trial=study?.history?.[0]||study?.preview;
  return trial&&!trial.score&&!r[key]?.failed&&!r[key]?.pending?trial:null;
}
const modelNames={last:"Repeat last",fixed:"Fixed rate",variable:"Variable rate",combined:"Trend and seasonality",shared:"Shared",drift:"Revenue trend"};
function unifiedCall(r,key){
  const call=selectionStudy(r,key)?.history?.[0], e=r[key];
  if(!call?.unified||call.score||!e||e.failed)return null;
  const main=e.history?.find(p=>!p.score)||sharedForecast(r,key)?.history?.[0];
  return main&&!main.score&&matchesUnified(main,call)?call:null;
}
function matchesUnified(base,call){
  return call?.unified&&base.target===call.target&&base.base===call.base&&base.basis===call.basis&&
    (!base.isin||!call.isin||base.isin===call.isin)&&Number(base.experts?.[0]??base.last)===Number(call.estimates.last);
}
function forecastPicker(r,key){
  return `<div class="forecast-picker-grid" role="group" aria-label="Forecast measure">
    ${Object.entries(forecastTypes).map(([id,t])=>{
      const e=r[id],p=e?.history?.[0],ready=p&&!p.score&&!e.failed;
      const early=earlyCall(r,id), final=unifiedCall(r,id);
      const preview=!early&&id==="revenue"?salesPreview(r):null;
      const revised=sharedForecast(r,id)?.preview;
      const reported=preview||e?.latest||p?.inputs?.at(-1)||(revised?{period:revised.base,value:revised.last}:null);
      return `<button data-measure="${id}" aria-pressed="${id===key}">
        <span>${t.short}</span>
        <small>${final?"Unified · "+quarterLabel(final.target):ready?"Main forecast · "+quarterLabel(p.target):early?(revised?"Preview · ":"Shared · ")+quarterLabel(early.target):preview?"Preview · "+quarterLabel(preview.target):"Prediction"}</small>
        <strong>${final?epsMoney(final.unified.prediction):ready||preview||early?epsMoney((early||preview||p).prediction):e?.failed?"Check data":"On hold"}</strong>
        <small>₹ ${t.unit}</small>
        ${reported?`<small class="reported-value">Reported · ${quarterLabel(reported.period)}<b>${epsMoney(reported.value)}</b></small>`:""}
        </button>`;
    }).join("")}</div>`;
}
const epsMoney=(x,d=2)=>x==null?"—":"₹"+fmt(x,d);
const epsNames=["Last quarter","Same quarter last year","Four-quarter mean"];
function epsLink(r){
  const e=r.eps, early=earlyCall(r,"eps");
  if(!e)return "";
  const final=unifiedCall(r,"eps");
  if(final)return `<div class="eps-link"><span><small>Unified forecast · Diluted EPS</small><b>${epsMoney(final.unified.prediction)} · ${day(final.target)}</b></span>${button("EPS","See forecasts")}</div>`;
  if(early)return `<div class="eps-link"><span><small>${sharedForecast(r,"eps").preview?"Preview only":"Shared forecast"} · Diluted EPS</small><b>${epsMoney(early.prediction)} · ${day(early.target)}</b></span>${button("EPS","See forecasts")}</div>`;
  const p=e.history?.[0];
  const headline=e.failed?"Check data":p&&!p.score?epsMoney(p.prediction)+" · "+day(p.target):"On hold";
  return `<div class="eps-link"><span><small>${p&&!p.score&&!e.failed?"Predicted · ":""}Quarterly diluted EPS</small><b>${headline}</b></span>${button("EPS","See forecasts")}</div>`;
}
function epsDetails(p,unit){
  const s=p.score;
  if(s.excluded)return `<p>${escapeHTML(s.excluded)}</p>`;
  return `<p>Predicted <b>${epsMoney(p.prediction,3)}</b> · Reported <b>${epsMoney(s.actual,3)}</b>.
    ${Number(s.error)===0?"Exact match.":`The estimate was ${epsMoney(s.absolute.adaptive,3)} ${unit} too ${s.error>0?"high":"low"}.`}</p>
    ${table(["Rule","Estimate","Miss","Before","After"],epsNames.map((name,i)=>[name,epsMoney(p.experts[i],3),
      epsMoney(Math.abs(s.errors[i]),3),pct(p.weights[i]),pct(s.after[i])]))}
    ${s.patterns?`<p class="small">Trend and seasonality trial predicted ${epsMoney(p.patterns.trial.prediction,3)} ${unit}. Its miss was ${epsMoney(s.patterns.trial.absolute,3)} ${unit}.</p>`:""}
    <small>Graded ${stamp(s.captured)} · ${link(s.source,"Outcome source")} · Weights apply to the next estimate.</small>`;
}
function salesNote(r,p){
  const s=r.sales_check;
  if(!s||!p||p.score||p.target!==s.target||!s.differences)return "";
  return `<p class="small">${link(s.source,"Online sales")} · ${s.differences.length?
    "The public table shows "+epsMoney(s.value)+" crore for "+day(s.period)+". Sales differ from filed operating revenue for "+s.differences.map(d=>day(d)).join(", ")+". The prediction keeps the filing amounts.":
    "All four quarters match the saved revenue inputs."}</p>`;
}
function ratePanel(p,pairs,unit,examples){
  if(!p)return "";
  const trial=p.speed, update=p.score?.speed, levels=!!unit;
  const value=x=>levels?epsMoney(x,5)+" "+unit:fmt(x,4);
  const fixed=Number(levels?p.config.rate:p.config.eta);
  const issued=trial?(levels?value(trial.prediction):direction(trial.call)+" ("+signed(trial.prediction,4)+")"):"";
  return `<div class="card"><div class="row"><h3>${term("Variable-rate trial")}</h3>${tag("Comparison only","wait")}</div>
    ${trial?`<p>Trial prediction for ${day(p.target)} · <b>${issued}</b></p>
      <p>At issue · Main ${term("learning rate")} <b>${fmt(fixed,0)}</b> · Trial <b>${fmt(trial.rate,5)}</b></p>
      ${update?`<p>After this result · ${fmt(update.before,5)} → <b>${fmt(update.rate,5)}</b></p>`:""}`:
      "<p>This prediction predates the trial. The next eligible forecast will save both versions.</p>"}
    <p class="small">${pairs?`${pairs.count} matched ${pairs.count===1?"result":"results"} · ${levels?"Average miss":"Mean direction loss"} · Main <b>${value(pairs.fixed)}</b> · Trial <b>${value(pairs.variable)}</b>. Lower is better.`:"No matched results yet. A rate can first change after two consecutive trial results."}</p>
    ${examples?`<div class="eps-effect"><b>What if the next EPS were different?</b>
      <p>A stronger previous update would have raised this estimate. Compare two possible outcomes for the same prediction.</p>
      ${table(["If EPS is","Next rate","Response"],examples.map(x=>[epsMoney(x.actual),fmt(x.rate,5),Number(x.rate)<Number(trial.rate)?"Slow down":"Speed up"]))}
      <p class="small">Fictional outcomes. Neither is saved.</p></div>`:""}
    <details><summary>How does it learn faster or slower?</summary>
    <p>The model saves how much a stronger previous update would have moved this prediction. When the result arrives, it increases the rate if that movement would have reduced the miss. It slows down if the movement would have made the miss worse.</p>
    <p>With no useful signal, the rate stays put. The trial keeps it between 0.25 and 4. Both versions update weights independently. Saved predictions stay fixed.</p>
    ${levels?"":"<p>The trial learns from the distance between the combined vote and the actual direction. We grade the final Up, Stable or Down call separately.</p>"}</details></div>`;
}
function patternPanel(p,pairs,unit){
  if(!p)return "";
  const f=p.patterns;
  if(!f)return `<div class="card"><h3>${term("Trend and seasonality")}</h3>
    <p>This prediction predates the trial. The next eligible forecast will include it.</p></div>`;
  const active=f.votes.reduce((total,x,i)=>total+(x==null?0:Number(f.trial.weights[i])),0);
  const count=f.changes.length, inputs=[...f.older_inputs,...p.inputs];
  const value=x=>epsMoney(x,3)+" "+unit;
  const labels=["Last quarter",term("Median trend"),term("Adjusted seasonal")];
  const previous=p.score?.patterns?.trial;
  return `<div class="card pattern-trial">
    <div class="row"><h3>${term("Trend and seasonality")}</h3>${tag("Comparison only","wait")}</div>
    <p>${p.score?"Trial predicted":"Trial prediction for"} ${day(p.target)} · <b>${value(f.trial.prediction)}</b>
      ${previous?" · Miss "+value(previous.absolute):""}</p>
    <dl class="eps-metrics">${f.votes.map((x,i)=>`<div><dt>${labels[i]}</dt>
      <dd>${x==null?"Waiting":epsMoney(x,3)}</dd>
      <small>${x==null?"Needs five quarters":pct(f.trial.weights[i]/active)+" influence"}</small></div>`).join("")}</dl>
    <p class="small">${count?`${count} year-over-year ${count===1?"change is available. This is an early estimate.":"changes are available."}`:
      "Four quarters give us a trend. The fifth gives us the first year-over-year change."}
      Each new result updates these weights separately from the main forecast.</p>
    <details><summary>How did we get these estimates?</summary>
      <p>We use ${f.quarters} consecutive reports. The middle slope across pairs is ₹${signed(f.slope,3)} ${unit} per quarter.
        We draw a line with that slope through the middle of the observations and extend it one quarter.</p>
      ${count?`<p>Last year’s matching quarter was ${value(f.year_ago)}. We add the middle change from the year-over-year comparisons
        (${f.changes.map(x=>"₹"+signed(x,3)).join(", ")}). For an even count we average the two middle values.</p>`:""}
      ${p.config.name==="revenue"?"<p>We set negative trend and seasonal revenue estimates to zero.</p>":""}
      <p>We divide each active weight by the total active weight, then take the weighted average. Trial learning rate at issue · ${fmt(f.trial.rate,5)}.</p>
      ${table(["Quarter","Reported","Eligible"],inputs.map(row=>[link(row.source,day(row.period)),epsMoney(row.value,3),day(row.eligible)]))}
    </details>
    ${pairs?`<p class="small">Average miss on ${pairs.count} matched ${pairs.count===1?"result":"results"} · Fixed rate <b>${value(pairs.fixed)}</b> · Variable rate <b>${value(pairs.variable)}</b> · Combined <b>${value(pairs.combined)}</b>. Lower is better. The seasonal estimate was active for ${pairs.seasonal_count} of ${pairs.count}.</p>`:
      '<p class="small">No matched results yet. We compare all three forecasts when the filing arrives.</p>'}
  </div>`;
}
function sharedPanel(r,key,unit){
  const study=sharedForecast(r,key),call=study?.history?.[0]||study?.preview;
  if(!call)return study?.note?strip(escapeHTML(study.note),"info"):"";
  if(study.preview)return `<div class="card shared-model">
    <div class="row"><h3>Revised filing · ${forecastTypes[key].short}</h3>${tag("Preview only","wait")}</div>
    <p>Estimate for ${day(call.target)} · <b>${epsMoney(call.prediction)} ${unit}</b></p>
    <p>The provider returned a revision for ${link(call.source,day(call.base))}. We applied changes from ${call.peers.length} other companies to the revised figure.
      This preview is never saved, graded or used for learning.</p></div>`;
  const names={universal:"Universal model",sector:"Sector model",company:"Company model"};
  const count=call.related.length;
  const who=call.sector?escapeHTML(call.sector):"No sector match";
  const early=!!earlyCall(r,key)&&!unifiedCall(r,key);
  return `<div class="card shared-model">
    <div class="row"><div class="eyebrow">${call.score?"Previously predicted":"Predicted"} · ${day(call.target)}</div>
      ${tag(call.score?"Result received":early?"Main forecast · Limited history":unifiedCall(r,key)?"Component":"Comparison only","wait")}</div>
    <h2>${term("Shared forecast")} · ${forecastTypes[key].short}</h2>
    <div class="eps-amount">${epsMoney(call.prediction)} <small>${unit}</small></div>
    <p>Latest input · ${link(call.source,day(call.base))} · <b>${epsMoney(call.last)} ${unit}</b></p>
    <p>${call.quarters===1?"One verified quarter is available. This estimate uses changes at other companies.":call.quarters+" consecutive quarters inform this estimate."}
      ${count?`${who} · ${count} of the ${call.peers.length} other companies are in this group.`:
        call.sector?`${who} · No eligible peers in this group yet.`:"No reliable sector match. The sector estimate is skipped."}</p>
    <dl class="eps-metrics">${Object.keys(names).map(k=>`<div><dt>${term(names[k])}</dt>
      <dd>${call.weights[k]!=null?epsMoney(call.estimates[k]):"Waiting"}</dd>
      <small>${call.weights[k]!=null?pct(call.weights[k])+" influence":
        {universal:"No other histories",sector:"No matching histories",company:"Needs two quarters"}[k]}</small></div>`).join("")}</dl>
    <p class="small">Influence shows how much each estimate contributes. It is not a probability of being correct.
      The next comparable filing updates the model automatically.</p>
    <details><summary>Which companies and results shaped this forecast?</summary>
      <p>Other issuers · ${escapeHTML(call.peers.join(", ")||"None")}</p>
      <p>Same group · ${escapeHTML(call.related.join(", ")||"None")}</p>
      <p>We use each company’s typical percentage change, scaled to this company’s latest result.
        Each rule adjusts for past errors relative to repeating the latest result. The sector group is a research classification.</p>
      <p>Earlier scores · ${call.local_scores} here and ${call.peer_scores} at other companies. Saved ${stamp(call.captured)}.</p>
      ${Object.entries(call.supplemental).map(([id,url])=>link(url,id+" filing")).join(" · ")}
    </details>
    ${study.graded?`<p>Average miss over ${study.graded} results · Shared <b>${epsMoney(study.mae,3)}</b> · Repeat last <b>${epsMoney(study.last_mae,3)}</b>. Lower is better.</p>`:""}
    ${study.history.filter(x=>x.score).map(x=>`<details><summary>${day(x.target)} · Shared forecast result</summary>
      <p>${x.score.excluded?escapeHTML(x.score.excluded):`Predicted ${epsMoney(x.prediction)} · Reported ${epsMoney(x.score.actual)} · Miss ${epsMoney(x.score.absolute)} ${unit}.`}
        ${link(x.score.source,"Filing")}</p></details>`).join("")}
  </div>`;
}
function selectionStudy(r,key){
  return (r.demo?r.demo_selection:r.state?.selection)?.[key]?.[r.symbol];
}
function selectionPanel(r,key,unit){
  const study=selectionStudy(r,key), call=study?.history?.[0];
  if(!call)return "";
  const labels=modelNames;
  const order=Object.keys(call.weights).sort((a,b)=>Number(call.weights[b])-Number(call.weights[a]));
  const range=call.interval, display=v=>epsMoney(v)+" "+unit;
  const calibration=call.calibration, adjusted=calibration?.interval;
  const movement=adjusted&&adjusted.rank!==range.rank?
    (adjusted.rank>range.rank?"Higher error rank":"Lower error rank"):"Same error rank";
  const leader=call.leaders.map(k=>labels[k]).join(" and ");
  const explain=call.leaders.length===order.length?"All models have equal influence.":
    call.leaders.length===1?`${leader} has the most influence.`:`${leader} share the lead.`;
  return `<div class="split selection-panel"><div class="card">
    <div class="row"><div class="eyebrow">${call.score?"Previously predicted":"Predicted"} · ${day(call.target)}</div>${tag(r.demo?"Fictional example":"Research trial","wait")}</div>
    <h2>${term("Adaptive blend")} · ${forecastTypes[key].short}</h2>
    <div class="eps-amount">${epsMoney(call.prediction)} <small>${unit}</small></div>
    <div class="benchmark">${term("Prediction range")} · 80% target
      ${range?`<div class="row"><span>Original</span><b>${epsMoney(range.lower)} to ${display(range.upper)}</b></div>`:
        `<br>Waiting for more results · ${call.support} of ${call.minimum} earlier errors.`}
      ${adjusted?`<div class="row">${term("Adaptive range")}<b>${epsMoney(adjusted.lower)} to ${display(adjusted.upper)}</b></div>`:""}
    </div>
    <p class="small">${call.prior_ranges?`Earlier original ranges contained ${call.prior_hits} of ${call.prior_ranges} results (${pct(call.prior_hits/call.prior_ranges)}). `:""}
      ${calibration?.tested?`Adaptive ranges contained ${calibration.tested-calibration.misses} of ${calibration.tested} (${pct(1-calibration.misses/calibration.tested)}). `:""}
      Actual coverage can fall below 80%.</p>
    ${!calibration?"<p class='small'>This forecast predates the adaptive trial. Its original range stays frozen.</p>":""}
    <details><summary>Where did this range come from?</summary>
      <p>We use up to 40 earlier misses for this measure and set of models. We scale each miss by the size of the previous result, then scale back to this company.</p>
      <p>Earlier outcomes · ${call.support} total, including ${call.archived} historical simulations. This company contributed ${call.local}.</p>
      ${adjusted?`<p>${movement} · Sorted from smallest to largest, the original uses error ${range.rank} of ${call.support}. The adaptive trial uses error ${adjusted.rank}.
        ${calibration.tested?`After ${calibration.misses} misses in ${calibration.tested} earlier adaptive ranges, it asks for the ${pct(calibration.quantile)} quantile. Rounding up can leave both ranges identical.`:
        "No earlier adaptive ranges have been checked. Both methods start at the same rank."}</p>
        <p>A wider range can catch more results. The ${term("Interval score")} also accounts for how wide it was.</p>`:""}
      ${order.length===2?"<p>The shorter history uses one-filing simulations. These may be less representative as more quarters arrive.</p>":""}
      <p class="small">Frozen ${stamp(call.captured)} · ${term("Range coverage")}</p>
    </details>
    ${study.graded?`<p>${r.demo?"Example":"Tracked here"} · Average miss ${display(study.mae)} over ${study.graded} ${study.graded===1?"result":"results"}. ${study.ranges?`Inside original · ${study.hits} of ${study.ranges}.`:""}
      ${study.calibrated_ranges?`Inside adaptive · ${study.calibrated_hits} of ${study.calibrated_ranges}.`:""}</p>`:""}
    ${study.history.filter(x=>x.score).map(x=>`<details><summary>${day(x.target)} · Blend result</summary>
      <p>${x.score.excluded?escapeHTML(x.score.excluded):`Predicted ${display(x.prediction)} · Reported ${display(x.score.actual)} · Miss ${display(x.score.absolute)}.
        ${x.interval?`${x.score.interval.hit?"Inside":"Outside"} the saved range of ${epsMoney(x.interval.lower)} to ${display(x.interval.upper)}.`:"No range issued."}`}
        ${x.score.calibrated?`${x.score.calibrated.hit?"Inside":"Outside"} the adaptive range of ${epsMoney(x.calibration.interval.lower)} to ${display(x.calibration.interval.upper)}.
          Interval scores · Original ${fmt(x.score.interval.score,3)} · Adaptive ${fmt(x.score.calibrated.score,3)}. Lower is better.`:""}
        ${r.demo?"":link(x.score.source,"Filing")}</p>
        ${x.score.regime?`<p>Recent change trial · ${display(x.regime.prediction)} · Miss ${display(x.score.regime.absolute)}.
          ${x.score.regime.interval?(x.score.regime.interval.hit?"Inside":"Outside")+" its saved range.":""}</p>`:""}
        ${x.score.errors?table(["Model","Weight at issue","Absolute miss"],Object.keys(x.weights).map(k=>[labels[k],pct(x.weights[k]),epsMoney(x.score.errors[k],3)])):""}
      </details>`).join("")}
  </div><div class="card">
    <h3>Which model carries the most weight?</h3>
    <p class="small">${explain} Smaller recent misses earn more weight. The percentages show influence.</p>
    ${order.map(k=>`<div class="eps-rule"><div class="row"><b>${labels[k]}</b><span>${epsMoney(call.estimates[k],3)} × ${pct(call.weights[k])}</span></div>
      <div class="eps-bar"><i style="width:${Number(call.weights[k])*100}%"></i></div></div>`).join("")}
    <p class="small">Equal influence would give ${display(call.equal)}. The next comparable filing updates future forecasts only.</p>
    ${changeTrial(call,labels,unit)}
  </div></div>`;
}
function changeTrial(call,labels,unit){
  const trial=call.regime;
  if(!trial)return "";
  const levels=trial.values.map(x=>epsMoney(x)).join(" → ");
  return `<details class="change-trial"><summary>Recent change trial · ${escapeHTML(trial.label)}</summary>
    <p>${term("Recent change trial")} · ${day(call.target)} · ${levels} ${unit}</p>
    <p>${trial.change==null?"One result cannot establish a change. We keep the blend weights.":
      `We compared the latest two figures. ${trial.matches} of ${trial.support} earlier cases had a similar change. They contribute ${pct(trial.influence)} of the weighting decision. The regular blend supplies the rest.`}</p>
    <p>Trial estimate · <b>${epsMoney(trial.prediction)} ${unit}</b>.
      ${trial.interval?`80% target range · ${epsMoney(trial.interval.lower)} to ${epsMoney(trial.interval.upper)} ${unit}.`:
      `Range pending · ${trial.support} of ${call.minimum} earlier trial errors.`}</p>
    <p class="small">We scale the change by the larger absolute figure, with a minimum of one. Up to 5% counts as little change and 25% or more as sharp. A rise can still leave earnings negative.</p>
    ${table(["Model","Blend","Trial"],Object.keys(trial.weights).map(k=>[labels[k],pct(call.weights[k]),pct(trial.weights[k])]))}
  </details>`;
}
function unifiedPanel(r,key,call,unit){
  const u=call.unified, band=u.interval, last=Number(call.estimates.last);
  const delta=Number(u.prediction)-last, title=forecastTypes[key].name;
  const change=Math.abs(delta)<.005?"About the same as":epsMoney(Math.abs(delta))+(delta>0?" above":" below");
  const weights=Object.entries(u.weights).sort((a,b)=>Number(b[1])-Number(a[1]));
  const position=band&&Number(band.upper)>Number(band.lower)?
    100*(Number(u.prediction)-Number(band.lower))/(Number(band.upper)-Number(band.lower)):50;
  return `<div class="card unified-panel">
    <div class="row"><div class="eyebrow">Predicted · ${day(call.target)}</div>${tag(r.demo?"Fictional example":"Experimental","wait")}</div>
    <div class="split unified-summary"><div>
      <h2>${term("Unified forecast")} · ${title}</h2>
      <div class="eps-amount">${epsMoney(u.prediction)} <small>${unit}</small></div>
      <p>${change} the ${quarterLabel(call.base)} result of <b>${epsMoney(last)}</b>.</p>
      <p class="small">${weights.length} methods · ${u.support} earlier unified outcomes, including ${u.archived} replays. ${u.local} from this company.</p>
      ${weights.length===2?"<p class='small'>Limited history. We combine the latest result with the shared forecast until four comparable quarters are available.</p>":""}
    </div><div class="unified-range">
      <h3>${term("Prediction range")} · 80% target</h3>
      ${band?`<div class="row"><b>${epsMoney(band.lower)}</b><b>${epsMoney(band.upper)}</b></div>
       <div class="range-line" aria-hidden="true"><i style="left:${position}%"></i></div>
       <p class="small">The dot marks the estimate. ${u.tested?`Earlier ranges included ${u.hits} of ${u.tested} results (${pct(u.hits/u.tested)}).`:"No earlier ranges have been checked yet."} The actual result can fall outside.</p>`:
       `<p>Range pending · ${u.support} of ${call.minimum} earlier unified errors. The estimate can still be scored.</p>`}
    </div></div>
    <p>${term("Model disagreement")} · The methods differ from the final figure by <b>${epsMoney(u.disagreement)} ${unit}</b> on average, weighted by influence. They can all miss together.</p>
    <details class="unified-weights"><summary>How did we get this number?</summary>
      <p>Multiply each estimate by its influence and add the contributions. We round only for display.${key==="revenue"?" The final revenue estimate has a floor of zero.":""}</p>
      ${table(["Method","Estimate","Influence","Contribution"],weights.map(([k,w])=>[modelNames[k],epsMoney(call.estimates[k],3),pct(w),epsMoney(Number(call.estimates[k])*Number(w),3)]))}
      <p>Earlier errors gave ${pct(u.adaptive_share)} of the decision to learned weights and ${pct(1-u.adaptive_share)} to equal weights. Within the learned part, ${pct(u.change_share)} goes to the recent change trial.${!call.regime.matches?" With no matching changes, both learned methods use the same weights.":""}</p>
      <p class="small">We scale past misses by recent financial amounts and model disagreement.${band?` We sorted ${u.support} scaled misses from smallest to largest and used the one at position ${band.rank}.`:""} Too many earlier misses outside the range raise the requested rank. Saved estimates stay frozen.</p>
      <p class="small">Frozen ${stamp(call.captured)} · ${r.demo?"Example figures":link(call.source,"Latest input")} · ${escapeHTML(call.basis)}</p>
    </details>
  </div>`;
}
function unifiedResults(study,unit){
  const stats=study?.unified;
  const rows=study?.history?.filter(c=>c.unified&&c.score)||[];
  if(!rows.length||!stats)return "";
  return `<div class="card unified-history"><h3>How close was the unified forecast?</h3>
    ${stats.graded?`<p>Average miss · <b>${epsMoney(stats.mae,3)} ${unit}</b> over ${stats.graded} graded. ${stats.ranges?`${stats.hits} of ${stats.ranges} ranges included the result.`:""}</p>`:""}
    ${rows.map(c=>`<p>${day(c.target)} · ${c.score.excluded?escapeHTML(c.score.excluded):
      `Predicted ${epsMoney(c.unified.prediction)} · Reported ${epsMoney(c.score.actual)} · Miss ${epsMoney(c.score.unified.absolute)} ${unit}.
      ${c.score.unified.interval?`${c.score.unified.interval.hit?"Inside":"Outside"} the saved range of ${epsMoney(c.unified.interval.lower)} to ${epsMoney(c.unified.interval.upper)}.`:"No range issued."}`}</p>`).join("")}
  </div>`;
}
function forecastComparison(r,key,main,unit){
  if(!main||main.score||r[key].failed)return "";
  const latest=main.experts?.[0]??main.last;
  const matches=call=>call&&!call.score&&call.target===main.target&&call.base===main.base&&
    call.basis===main.basis&&(!call.isin||!main.isin||call.isin===main.isin);
  const shared=sharedForecast(r,key)?.history?.[0], blend=selectionStudy(r,key)?.history?.[0];
  const rows=[], final=unifiedCall(r,key);
  if(final)rows.push(["Unified forecast",final.unified.prediction,"Combines each available method with the influence shown above."]);
  if(main.experts)rows.push(["Four-quarter model",main.prediction,"Combines the latest result, the same quarter last year and the four-quarter mean."]);
  if(matches(shared)&&Number(shared.last)===Number(latest)){
    const parts=[["company","company history"],["universal","other companies"],["sector","sector"]]
      .filter(([k])=>shared.weights[k]!=null).map(([k,label])=>pct(shared.weights[k])+" "+label);
    rows.push(["Shared forecast",shared.prediction,`Applies typical changes to ${epsMoney(latest)}. ${parts.join(" · ")}.${shared.weights.sector==null?" No sector vote.":""}`]);
  }
  if(matches(blend)&&Number(blend.estimates.last)===Number(latest)){
    const band=blend.interval;
    rows.push(["Adaptive blend",blend.prediction,`Weights ${Object.keys(blend.weights).length} methods by earlier errors.${band?" Original 80% target range · "+epsMoney(band.lower)+" to "+epsMoney(band.upper)+".":""}`]);
  }
  if(rows.length<2)return "";
  return `<div class="card forecast-comparison">
    <div class="row"><h3>Why the estimates differ</h3>${tag(forecastTypes[key].short+" · "+quarterLabel(main.target))}</div>
    <p>Each method starts from the same reported figure of <b>${epsMoney(latest)} ${unit}</b>. We’ll compare their errors when the matching result arrives.</p>
    ${rows.map(([label,prediction,why],i)=>{
      const diff=Number(prediction)-Number(latest);
      return `<div class="comparison-line"><div><b>${label}</b><small>${i?(final?"Component":"Comparison only"):"Main forecast"}</small></div>
        <div><b>${epsMoney(prediction)}</b><small>${Math.abs(diff)<.005?"About the same":epsMoney(Math.abs(diff))+(diff>0?" above":" below")}</small></div>
        <span>${why}</span></div>`;
    }).join("")}
    <p class="small">The main forecast is the figure at the top. Each trial is scored separately. The gap between forecasts measures disagreement.</p>
  </div>`;
}
function forecastPanel(r){
  const key=r.measure||"eps", {name,short,unit}=forecastTypes[key];
  const e=r[key], p=e?.history?.[0], last=e?.history?.find(x=>x.score);
  const title=term(name), isEPS=key==="eps", picker=forecastPicker(r,key);
  if(!e)return picker+`<div class="card"><h2>${title}</h2><p>${key in r?"Tracking requires a recent consolidated review of a non-financial company.":"Restart the dashboard to load the new forecasts."}</p></div>`;
  const source=isEPS?`<code>data/private/eps/${escapeHTML(r.symbol)}.csv</code> with quarterly diluted EPS. Annual and basic EPS cannot fill missing quarters.`:
    "<code>data/private/outcomes/</code> with reviewed consolidated results in ₹ crore.";
  const early=earlyCall(r,key), shared=sharedPanel(r,key,unit);
  const checked=r.state?.results_checked?.[r.symbol], preview=key==="revenue"&&!early?salesPreview(r):null;
  const connection=r.demo?"":`<details><summary>Where do these figures come from?</summary>
    <p class="small">${r.state?.api?(checked?"Last successful results request · "+stamp(checked):"Results API configured. No successful request yet."):"Results API off. Tracked forecasts use reviewed filings. To connect, restart with <code>python3 -m stocksml.dashboard --ask-key</code>."}</p>
    <p class="small">For local coverage, use ${source}</p></details>`;
  const past=e.history?.filter(x=>x.score&&x!==last)||[];
  const primary=early?(sharedForecast(r,key)?.preview?null:early):p;
  const final=unifiedCall(r,key);
  const trials=[early?"":shared,selectionPanel(r,key,unit),ratePanel(p,e.speed_comparison,unit,e.rate_examples),
    patternPanel(p,e.pattern_comparison,unit)].join("");
  const original=`${early?shared:""}
    ${p&&!p.score?`<div class="split eps-panel">
    <div class="card"><div class="row"><div class="eyebrow">Predicted · ${day(p.target)}</div>${tag("Awaiting result","wait")}</div>
      <h2>${title} · ${final?"Four-quarter model":term("Main forecast")}</h2><div class="eps-amount">${epsMoney(p.prediction)} <small>${unit}</small></div>
      <p>Reported for ${link(p.inputs.at(-1).source,day(p.base))} · <b>${epsMoney(p.inputs.at(-1).value)} ${unit}</b>.</p>
      <p>Four-quarter model · ${term("Fixed rate")}. ${p.weights.every(x=>x===p.weights[0])?"Each of the three rules has an equal vote.":`With ${term("equal weights")}, the prediction would be ${epsMoney(p.equal)}.`}</p>
      ${r.quarters.at(-1)?.end>=p.target?strip("The public table includes a newer quarter. The saved prediction still needs a matching eligible filing."):""}
      ${key==="revenue"?salesNote(r,p):key==="owner_profit"&&r.quarters.at(-1)?.end===p.base&&Number(r.quarters.at(-1).profit)!==Number(p.inputs.at(-1).value)?
        `<p class="small">The public table shows ${epsMoney(r.quarters.at(-1).profit)} crore for the group. This forecast uses the amount attributable to the parent’s owners.</p>`:""}
      <p class="small">Frozen ${stamp(p.captured)} · ${r.demo?"Fictional example":"Experimental forecast"}</p>
      <details><summary>Inspect the four inputs</summary>${table(["Quarter",short,"Eligible"],p.inputs.map(f=>[link(f.source,day(f.period)),epsMoney(f.value),day(f.eligible)]))}
      <small>${isEPS?term("Share basis"):"Reporting basis"} · ${escapeHTML(p.basis)}</small></details>${connection}
    </div><div class="card"><h3>How the estimate adds up</h3>
      <p class="small">Multiply each estimate by its weight and add the three results.</p>
      ${epsNames.map((name,i)=>`<div class="eps-rule"><div class="row"><b>${name}</b><span>${epsMoney(p.experts[i],3)} × ${pct(p.weights[i])}</span></div>
      <div class="eps-bar"><i style="width:${100*Number(p.weights[i])}%"></i></div></div>`).join("")}
      <p class="small">${e.graded?"Weights reflect this company’s previous errors for this measure.":"Each rule starts with one third of the weight until the first comparable result arrives."}</p>
      ${p.trend!=null?`<div class="benchmark">${term("Trend benchmark")} · <b>${epsMoney(p.trend)} crore</b><br>${final?"Included in the unified estimate.":"Comparison only."}</div>`:""}
    </div></div>`:`${preview?`<div class="card sales-preview">
      <div class="row"><div class="eyebrow">Predicted · ${day(preview.target)}</div>${tag("Preview only","wait")}</div>
      <h2>${term("Sales preview")}</h2><div class="eps-amount">${epsMoney(preview.prediction)} <small>crore</small></div>
      <p>${link(preview.source,"Public quarterly sales")} · Last quarter, year ago and the four-quarter mean each get one third. This preview is never saved or used for learning.</p>
      <small>${preview.experts.map((v,i)=>epsNames[i]+" "+epsMoney(v)).join(" · ")}</small></div>`:""}
      <div class="card"><h2>${early&&!sharedForecast(r,key)?.preview?"When does the four-quarter model start?":title+" · Tracking on hold"}</h2>
      ${e.feed?`<p class="small">Latest request · ${e.feed.received} filing rows returned · ${e.feed.accepted} usable for this measure · ${e.feed.rejected} rows outside filing rules.</p>`:""}
      <p>${escapeHTML(e.note)}</p>
      ${connection}</div>`}`;
  const comparison=forecastComparison(r,key,primary,unit);
  return picker+`${e.failed?strip(escapeHTML(e.note),"alert"):""}
    ${final?unifiedPanel(r,key,final,unit):original+comparison}
    ${!final&&primary&&!primary.score&&!e.failed?strip("No matching unified forecast was saved for this quarter. The original estimate stays frozen.","info"):""}
    ${unifiedResults(selectionStudy(r,key),unit)}
    ${trials?`<details class="forecast-trials" ${r.demo||!primary||primary.score?"open":""}>
      <summary>Compare models, weights and prediction ranges</summary>
      <div class="trial-list">${final?comparison+original:""}${trials}</div></details>`:""}
    ${early&&!p?"":`
    <div class="card eps-learning"><h3>${final?"Four-quarter model · ":""}${last?"What changed after "+day(last.target)+"?":"How will the model learn?"}</h3>
      ${last?epsDetails(last,unit):`<p>After the matching result arrives, each rule is measured against the reported result. Smaller misses earn more influence. The original estimate stays frozen.</p>`}
      ${e.trend_comparison?`<p>Average miss on ${e.trend_comparison.count} matched revenue ${e.trend_comparison.count===1?"result":"results"} · Adaptive <b>${epsMoney(e.trend_comparison.adaptive)} crore</b> · Trend <b>${epsMoney(e.trend_comparison.trend)} crore</b>.</p>`:""}
      ${p?.learning_effect!=null?`<div class="eps-effect">
        <b>How much did learning change the next forecast?</b>
        <p>With the old weights, the new financial results moved the estimate from ${epsMoney(p.previous,3)} to ${epsMoney(p.old_weights_estimate,3)}.
        Using those same figures, the updated weights moved it to ${epsMoney(p.prediction,3)}.
        The effect of learning was <b>₹${signed(p.learning_effect,3)} ${unit}</b>.</p>
      </div>`:""}
      ${r.demo?`<button class="flat" id="eps-reveal">${last?"Reset example":isEPS?"Reveal quarterly EPS":"Reveal quarterly results"} →</button>`:""}
      <details><summary>How are errors converted to weights?</summary>
      <p>Divide each absolute miss by the mean absolute value of the four inputs, using at least ${isEPS?"₹1 per share":"₹1 crore"}. Cap this loss at 1. Multiply each old weight by exp(−2 × loss) and normalise. Share 10% equally across the three rules to keep them in play. An incompatible reporting basis blocks scoring.</p></details>
    </div>`}
    ${e.graded?`<div class="card eps-mae"><h3>${term("MAE","MAE ·")} · ${e.graded} graded quarter${e.graded===1?"":"s"}</h3>
    <p class="small">Average miss in ₹ ${unit}. Compare lower errors across these same quarters. ${e.excluded} excluded.</p>
    <dl class="eps-metrics">${["adaptive","equal","last","seasonal","mean"].map((k,i)=>`<div><dt>${["Adaptive","Equal",...epsNames][i]}</dt><dd>${epsMoney(e.mae[k],3)}</dd></div>`).join("")}</dl>
    ${past.map(x=>`<details><summary>${day(x.target)} · Earlier result</summary>${epsDetails(x,unit)}</details>`).join("")}</div>`:""}`;
}
function forecastTrack(key){
  const t=forecastTypes[key], saved=Object.values(state?.[key]||{}).filter(e=>e.history?.length||state?.shared?.[key]?.[e.symbol]?.history?.length);
  if(!saved.length)return "";
  return `<div class="card"><h3>${t.name}</h3><p class="small">Estimates and mean absolute error in ₹ ${t.unit}.</p>
    ${table(["Company","Latest target","Predicted","Graded","MAE"],saved.map(e=>{
      const shared=state?.shared?.[key]?.[e.symbol], early=!e.pending&&shared?.history?.length;
      const p=early?shared.history[0]:e.history[0];
      const study=state?.selection?.[key]?.[e.symbol], call=study?.history?.[0];
      const final=matchesUnified(p,call)&&!e.failed;
      const stats=final?study.unified:early?shared:e;
      return [`<button data-eps-symbol="${escapeHTML(e.symbol)}" data-target-key="${key}">${escapeHTML(e.symbol)} ↗</button>`+(final?" · Unified":early?" · Shared":""),day(p.target),epsMoney(final?call.unified.prediction:p.prediction),stats.graded,epsMoney(final||early?stats.mae:e.mae.adaptive,3)];
    }))}</div>`;
}
function outlook(r){
  if(isBank(r))return `<div class="card forecast"><div class="eyebrow">Bank review</div>
    <h2>Measured only</h2><p>The bank ratios describe reported results. Banks have no next-quarter forecast, score or weight update.</p>
    ${button("Parameters","Explore bank measures")}</div>`;
  const c=r.company, latest=c?.history[0];
  const matches=latest && latest.base===r.quarters.at(-1)?.end;
  if(!matches||latest.score){
    return `<div class="card forecast"><div class="eyebrow">Next quarter · Owner margin</div><h2>On hold</h2>
    <p>${escapeHTML(c?.note||"No comparable forecast available.")}</p>${c?.history.length?button("Feedback","See earlier calls"):""}${epsLink(r)}</div>`;
  }
  const arrow=latest.call===0?"→":latest.call===1?"↗":"↘";
  const meaning=latest.call===0?"Change smaller than 0.50 pp in either direction.":`At least 0.50 pp ${latest.call>0?"above":"below"} the previous quarter.`;
  return `<div class="card forecast"><div class="row"><div class="eyebrow">Predicted owner margin direction</div>${tag("Awaiting result")}</div>
    <h2>${arrow} ${direction(latest.call)}</h2><p>Profit for owners per ₹100 of sales<br>Quarter ending ${day(latest.target)}<br>${meaning}</p>
    ${weights(latest)}
    ${newsReason(latest)}
    ${button("Feedback","Why these weights?")} ${button("Model","Try an outcome")}${epsLink(r)}</div>`;
}
function change(value,suffix){
  return value==null?"":`<span class="change ${value>0?"up":value<0?"down":""}">${signed(value)}${suffix}</span>`;
}
function kpis(r){
  const q=r.quarters.at(-1),m=r.market;
  const item=(name,val,detail)=>`<div><small>${term(name)}</small><b>${val}</b>${detail||"<small>Comparison unavailable</small>"}</div>`;
  if(isBank(r))return `<div class="card kpis">${["gnpa","nnpa","roa","deposits"].map(key=>{
    const row=r.insight.parameters.rows[key];
    return item(row.label,row.value==null?"—":measureValue(row,row.value),`<small>${row.value==null?"Unavailable":row.status+" · "+day(row.end)}</small>`);
  }).join("")}</div>`;
  return `<div class="eyebrow reported-heading">${q?"Reported results · "+day(q.end):"Quarterly results unavailable"} &amp; market context</div><div class="card kpis">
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
    <p class="small">${isBank(r)?"This chart shows net profit per ₹100 of reported revenue. See Parameters for net interest margin.":r.effect?`The original margin shift since ${day(r.effect.reference)} remains open for <b>${pct(r.effect.fraction)}</b> of the tested tolerances. This measures rule sensitivity.`:"Persistence requires four usable consecutive quarters in a comparable business."}</p></div>`;
}
function impactScenario(x){
  if(x.schedule)return `<details class="delivery"><summary>Explore ${x.duration} months of possible deliveries</summary>
    <p>Assume even delivery from the start of work. Each row covers up to three months. The columns show sales under two fulfilment assumptions.</p>
    ${table(["From start","50% filled","100% filled","Full / sales"],x.schedule.map(q=>[
      "Q"+q.quarter+" · "+q.months+" mo",epsMoney(q.half_cr),epsMoney(q.full_cr),fmt(q.sales_pct,3)+"%"]))}
    <small>₹ crore · Percentages use the latest quarter’s revenue. Start date, margins and payment terms need confirmation.</small></details>`;
  if(x.half_pp!=null)return `<details><summary>What if part of the charge hits profit?</summary>
    <p>Assume unchanged sales and a direct reduction in profit for owners. The three cases are hypothetical.</p>
    ${table(["Share recognised","Cost (₹ crore)","Margin change"],[[0,0],[50,x.half_pp],[100,x.full_pp]].map(([f,pp])=>
      [f+"%",epsMoney(Number(x.amount_cr)*f/100),signed(pp,4)+" pp"]))}</details>`;
  return "";
}
function eventHistory(c){
  const max=Math.max(...c.path.map(p=>Math.abs(Number(p.gap))),0.01);
  return `<div class="card event-history">
    <div class="row"><div class="eyebrow">Reviewed disclosure · ${day(c.period)}</div>${tag(c.status,"wait")}</div>
    <h3>${link(c.source,c.event)}</h3>
    <p>Reported item · <b>${epsMoney(c.signed_cr)} crore</b> (${signed(c.scale_pct,3)}% of that quarter’s operating revenue).</p>
    <p>How long did the margin change last? <b>${c.material} ${term("material quarter","Material quarter")}${c.material===1?"":"s"}</b> in the initial direction.${c.status==="Still open"?" The final duration is unknown.":""}</p>
    ${!c.aligned?"<p>The initial movement does not support attributing the change to this item alone.</p>":""}
    <p class="small">Owner margin vs the same quarter last year · percentage points</p>
    ${c.path.map(p=>`<div class="gaprow"><span>${day(p.period,true)}</span><span class="gapbar" aria-hidden="true"><i style="width:${50*Math.abs(Number(p.gap))/max}%;${Number(p.gap)<0?"right:50%;background:#a65436":"left:50%"}"></i></span><b>${signed(p.gap,3)}</b><small>${escapeHTML(p.status)}</small></div>`).join("")}
    <p class="small">Other changes in the business affect these results. The chart cannot tell us how much this item caused.</p>
    <details><summary>Check the dates and calculations</summary>
      <p>Two consecutive readings inside ±${fmt(c.band)} pp confirm a fade. One reading beyond the opposite boundary ends the run. A missing quarter leaves the outcome unresolved.</p>
      ${table(["Quarter","Eligible",term("Equivalent gap")+" (₹ crore)"],c.path.map(p=>[link(p.source,day(p.period)),day(p.eligible),epsMoney(p.gap_cr)]))}
    </details></div>`;
}
function evidenceCard(a){
  const source=a.source;
  const points=Object.entries(a.factors).filter(([,value])=>value>0).map(([key,value])=>`${escapeHTML(key)} +${value}`);
  return `<div class="evidence">
    <div class="facts"><b>${term("Relevance","relevance score")} ${a.relevance}/100</b>
    <span>${escapeHTML(source.label)}</span><span>${escapeHTML(a.horizon)}</span></div>
    ${a.caution?`<p class="down">${escapeHTML(a.caution)}</p>`:""}
    <p><b>${term("Impact scenario")}</b> · ${escapeHTML(a.impact.reason)}</p>
    ${impactScenario(a.impact)}
    <details><summary>Check the source and score</summary>
      <p><b>${term("Source assessment")}</b> · ${escapeHTML(source.host||"Domain unavailable")}. ${escapeHTML(source.reason)} The stated source has not been authenticated.</p>
      <p>${points.join(" · ")}. The score helps prioritise reading. It never changes a vote.</p>
      <p>${term("Time horizon")} uses explicit timing in the text. The actual business effect may last longer or fade sooner.</p>
    </details></div>`;
}
function articleResult(row,label){
  return `<div class="article-result"><div class="row"><b>${label} · ${escapeHTML(row.topics.join(", ")||"Context")}</b>${tag(row.signal,"wait")}</div>
    <small>${escapeHTML(row.source.host)} · ${stamp(row.published)} · Company named in ${row.matched} of ${row.sentences} sentences</small>
    ${evidenceCard(row)}<p class="small"><b>Check next</b> · ${escapeHTML(row.check)}</p></div>`;
}
function otherStories(r){
  const extras=r.insight?.others;
  if(!extras?.length)return "";
  return `<div class="card"><h3>Extra headlines by relevance</h3>
    <p class="small">Scored all ${r.coverage.total} retained headlines. Here are the highest ranked outside the original selection. These inform the current review and have no vote.</p>
    ${extras.map((x,i)=>`<div class="line story"><div class="number">${i+1}</div><div>
      <small>${escapeHTML(x.review.topics.join(", ")||"Context")}</small>${tag(x.review.signal,"wait")}
      <h3>${link(x.url,x.title)}</h3><small>${escapeHTML(x.publisher)} · ${stamp(x.review.published)}</small>
      ${evidenceCard(x.review)}<p class="small">${escapeHTML(x.review.check)}</p>
    </div></div>`).join("")}</div>`;
}
function articles(r){
  if(!r.insight||!r.name)return "";
  return `<div class="card articles"><h3>${r.demo?"Fictional article review":"Review a permitted article"}</h3>
    <p class="small">Article text informs the current assessment only. The forecast and its News vote stay fixed.</p>
    ${r.issues.articles?strip(escapeHTML(r.issues.articles),"alert"):""}
    ${r.insight.articles.map((a,i)=>articleResult(a,"Article "+(i+1))).join("")}
    ${r.demo?"":`<details id="article-editor"><summary>Analyse full text for ${escapeHTML(r.name)}</summary>
      <form id="article-form" autocomplete="off">
        <label>Original publisher URL<input name="source" type="url" placeholder="https://…" required maxlength="1500"></label>
        <label>Published in the last seven days · IST<input name="published" type="datetime-local" required></label>
        <label>Article text<textarea name="text" rows="6" placeholder="Paste the article, including the company name" required maxlength="180000"></textarea></label>
        <label class="permission"><input type="checkbox" name="permitted" required>I have permission to analyse this text locally.</label>
        <small>Reviewed on this device. No page download. Text is never saved by StocksML. Total request limit 256 KiB.</small>
        <button class="primary" type="submit">Analyse article</button>
        <span class="down" role="alert" id="article-error"></span>
      </form></details>`}
    <div id="article-output" aria-live="polite">${r.pasted?articleResult(r.pasted,"Pasted article"):""}</div>
  </div>`;
}
panel.addEventListener("submit",async event=>{
  if(event.target.id!=="article-form")return;
  event.preventDefault();
  const form=event.target, current=data, fields=new FormData(form), submit=form.querySelector("button");
  submit.disabled=true;
  try{
    const result=await getJSON("/api/article",{symbol:current.symbol,company:current.name,
      revenue:current.insight.revenue,source:fields.get("source").trim(),text:fields.get("text"),
      published:fields.get("published")+":00+05:30",permitted:fields.has("permitted")});
    if(data!==current||!form.isConnected)return;
    current.pasted=result;
    form.reset();
    byId("article-error").textContent="";
    byId("article-editor").open=false;
    byId("article-output").innerHTML=articleResult(result,"Pasted article");
    byId("article-note").innerHTML=articleNote(current);
    byId("article-output").scrollIntoView({block:"nearest"});
  }catch(error){
    if(form.isConnected)byId("article-error").textContent=error.message;
  }finally{submit.disabled=false}
});
function articleNote(r){
  const a=r.pasted;
  if(!a)return "";
  const vote=r.news_review.original;
  const conflicts=(vote===1&&a.signal==="Risk to check")||(vote===-1&&a.signal==="Potential support");
  return `<p class="article-note"><b>Pasted article · ${escapeHTML(a.signal)}</b> · ${conflicts?"This challenges the current headline direction. ":""}${escapeHTML(a.caution||a.check)} ${a.impact.kind?escapeHTML(a.impact.reason):""}</p>`;
}
function stories(r,limit=6){
  const feed=r.coverage;
  const audit=r.news_review, full=limit===6&&!!audit;
  const cases=full&&!isBank(r)?r.state?.event_cases?.[r.symbol]||[]:[];
  return `${cases.map(eventHistory).join("")}<div class="card"><div class="row"><h3>News · 7 days</h3>${limit<6?button("News","Review evidence"):link(feed?.source,"Search source")}</div>
  ${full&&isBank(r)?`<p>News provides context for this bank. No headline vote is used.</p>${coverageLine(audit.summary)}`:full?`<div class="signalgrid">
    <div><small>Current review · 7 days</small><b>${newsStatus(audit)}</b>${escapeHTML(audit.summary?.reason||"Risk and support in the selected headlines")}</div>
    <div><small>${term("News screen")} · ${audit.hours} hours</small><b>${direction(audit.trial)}</b>${escapeHTML(audit.reason)}</div>
    </div>
    ${coverageLine(audit.summary)}
    <p class="small">This is the current review. Saved votes stay fixed. Both forecast rules use headline text only.</p>
    <details><summary>Which stories can influence each rule?</summary>
      <p>The original rule reads up to six titles from seven days. A risk and a benefit together count as Stable. Unconfirmed stories and context carry no direction.</p>
      <p>The trial checks those same titles for recent orders, incidents, regulation or guidance. It skips uncertain wording, possible resolutions and plain earnings recaps. Conflicts block its vote. Filters below affect only this view.</p>
    </details>`:!full&&!isBank(r)&&audit?`<p class="small"><b>${newsStatus(audit)}</b> · ${escapeHTML(audit.summary?.reason||"")}</p>`:""}
  ${full&&r.stories.length?`<div class="filters" role="group" aria-label="Filter headlines">
    ${[["all","All"],["risk","Risks"],["support","Support"],["skip","Context or uncertain"],["trial","Trial votes"]].filter(([key])=>key!=="trial"||!isBank(r)).map(([key,label])=>`<button data-filter="${key}" aria-pressed="${key==="all"}">${label}</button>`).join("")}</div>`:""}
  ${!feed?`<p>${escapeHTML(r.issues.news)}</p>`:`<div class="storylist">
    ${r.stories.slice(0,limit).map((x,i)=>`<div class="line story" data-story="${i}"><div class="number">${i+1}</div><div>
    <small>${escapeHTML(x.topic)}</small>${tag(x.signal,x.signal==="Risk to check"?"down":x.signal==="Potential support"?"":"wait")}
    <h3>${link(x.url,x.title)}</h3><small>${escapeHTML(x.publisher)} · ${stamp(x.published)}</small>
    ${full&&r.insight?.stories[i]?evidenceCard(r.insight.stories[i]):""}
    ${full&&!isBank(r)?`<p><b>Trial · ${audit.rows[i].vote===0?"Conflict":direction(audit.rows[i].vote)}</b> · ${escapeHTML(audit.rows[i].reason)}</p>
      <p class="small"><b>Check next</b> · ${escapeHTML(audit.rows[i].check)}</p>`:""}</div></div>`).join("")||"<p>No matching recent headlines. Coverage may be incomplete.</p>"}
    </div><p id="filter-empty" hidden>No selected headline matches this filter.</p>
    <p class="small"><span id="story-count" aria-live="polite">${Math.min(r.stories.length,limit)}</span> shown of ${r.stories.length} selected. Headline labels need verification.</p>`}
  </div>${full?articles(r)+otherStories(r):""}`;
}
function filterStories(key){
  let count=0;
  panel.querySelectorAll("[data-filter]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.filter===key));
  for(const element of panel.querySelectorAll("[data-story]")){
    const i=Number(element.dataset.story), s=data.stories[i].signal;
    const visible={all:true,risk:["Risk to check","Mixed"].includes(s),
      support:["Potential support","Mixed"].includes(s),skip:["Context","Unconfirmed"].includes(s),
      trial:Math.abs(data.news_review.rows[i].vote)===1}[key];
    element.hidden=!visible;
    if(visible)count++;
  }
  byId("filter-empty").hidden=count!==0;
  byId("story-count").textContent=count;
}
const measureInfo={
  eps:"Earnings per share. Diluted earnings available to ordinary shareholders ÷ weighted average diluted shares. The annual figure and the last twelve months can differ.",
  pe:"Price to earnings. Latest close ÷ earnings per share over the trailing twelve months. A loss or zero earnings makes this multiple unsuitable.",
  pb:"Price to book. Latest close ÷ book value per share. Book value per share uses equity attributable to ordinary owners ÷ shares outstanding on the balance date.",
  roe:"Return on equity. Annual owner profit ÷ average opening and closing ordinary equity × 100. More borrowing or a smaller equity base can increase this return.",
  roce:"Return on capital employed. Profit before tax plus finance costs, divided by average opening and closing capital employed, times 100. Capital employed equals assets less current liabilities.",
  de:"Debt to equity. Interest-bearing borrowings ÷ total equity. The reviewed calculation shows a second reading including leases when available.",
  margin:"Profit margin. Annual owner profit ÷ operating revenue × 100. The quarterly trend uses group profit and can differ from the annual measure.",
  cagr:"Compound annual growth rate. Divide ending sales by starting sales, take the cube root, subtract one and multiply by 100. Four consecutive years give three growth intervals."
};
glossary.push(["Annual parameters",[
  ["Annual EPS",measureInfo.eps],["P/E",measureInfo.pe],["P/B",measureInfo.pb],
  ["ROE",measureInfo.roe],["ROCE",measureInfo.roce],["Debt to equity · D/E",measureInfo.de],
  ["Profit margin",measureInfo.margin],["Revenue CAGR",measureInfo.cagr],
  ["TTM · trailing twelve months","The latest twelve months available. The earnings denominator of P/E can cover a more recent period than the annual EPS card."],
  ["Proxy, provider and calculated","A proxy uses a substitute input. Provider means a value supplied directly with an unverified definition. Calculated means the tool applied the displayed formula. Review the source before using any figure in a study."],
  ["Supports, caution and excluded","Supports means a favourable annual signal. Caution flags a potential weakness. Price context describes valuation. Excluded measures have no influence. None of these labels changes the frozen forecast."]
]]);
const bankInfo={
  gnpa:"Gross non-performing advances as a percentage of gross advances. This shows the share of loans classified as troubled before deductions.",
  nnpa:"Net non-performing advances as a percentage of net advances after applicable deductions. Read this alongside gross NPA and provisions.",
  pcr:"Provision coverage ratio. Provisions set aside against bad loans divided by gross non-performing advances, multiplied by 100. Check how write-offs are treated.",
  crar:"Capital to risk-weighted assets ratio. Eligible capital per ₹100 of risk-weighted assets. A decline alone cannot establish a regulatory breach.",
  nim:"Net interest margin. Annual interest earned less interest paid per ₹100 of average interest-earning assets.",
  roa:"Return on assets. Profit generated per ₹100 of average assets. A proxy uses the average of opening and closing total assets.",
  loans:"Loan growth compares advances with the balance one year earlier. Faster growth than deposits raises a question about how loans were funded.",
  deposits:"Deposit growth compares customer deposits with the balance one year earlier. The cost and mix of these deposits also matter."
};
glossary.push(["Bank measures",[
  ["Gross NPA",bankInfo.gnpa],["Net NPA",bankInfo.nnpa],["PCR",bankInfo.pcr],["CRAR",bankInfo.crar],
  ["NIM",bankInfo.nim],["ROA",bankInfo.roa],["Loan growth",bankInfo.loans],["Deposit growth",bankInfo.deposits],
  ["Advances and provisions","Advances are amounts lent by a bank. Provisions are amounts recognised to cover potential losses."],
  ["Reported","A percentage supplied in a local disclosure file. Check the original filing and its definition."]
]]);
function parameterSummary(p){
  if(!p)return "";
  return `<div class="next annual-summary"><b>${p.available} of 8 ${p.bank?"bank measures":"parameters"} · ${p.reviewed?"Filing inputs":"Provider coverage"}</b>
    ${escapeHTML(p.summary)} ${button("Parameters","See each calculation")}</div>`;
}
function measureValue(row,value){
  if(value==null)return "Unavailable";
  return row.unit==="₹"?"₹"+fmt(value):fmt(value,row.label==="D/E"?3:2)+row.unit;
}
function measureCard(p,key){
  const row=p.rows[key], available=row.value!=null;
  const color={"Supports":"","Caution":"wait","Excluded":"muted"}[row.effect]??"muted";
  return `<article class="card measure" data-parameter="${key}">
    <div class="row"><h3>${term(row.label)}</h3>${tag(row.effect,color)}</div>
    <small>${escapeHTML(row.name)}${row.end?" · "+day(row.end):""}</small>
    <div class="measure-value">${measureValue(row,row.value)}${available?`<small>${term(row.status,row.status==="Reported"?"Reported":"proxy, provider")}</small>`:""}</div>
    ${row.prior!=null?`<p class="small">Prior year · ${measureValue(row,row.prior)}</p>`:""}
    <p>${escapeHTML(row.reason)}</p>
    ${available&&row.note?`<p class="small source-note">${escapeHTML(row.note)}</p>`:""}
    <details><summary>${available?"Calculation and checks":"What is needed?"}</summary>
      <p>${escapeHTML((p.bank?bankInfo:measureInfo)[key])}</p>
      ${row.formula?`<p class="measure-math">${escapeHTML(row.formula)} = <b>${measureValue(row,row.value)}</b></p>`:""}
      <p>${escapeHTML(row.check)}</p>
    </details></article>`;
}
function priceExercise(p,delta){
  const factor=1+delta/100;
  return ["pe","pb"].filter(k=>p.rows[k].value!=null).map(k=>{
    const row=p.rows[k];
    return `<span>${row.label} · ${measureValue(row,row.value)} → <b>${measureValue(row,Number(row.value)*factor)}</b></span>`;
  }).join("");
}
function parameters(r){
  const p=r.insight?.parameters;
  if(!p)return '<div class="card">Restart the dashboard and refresh to load annual measures.</div>';
  const bankGroups=[["Asset quality and coverage",["gnpa","nnpa","pcr"]],["Capital and profitability",["crar","nim","roa"]],["Lending and funding",["loans","deposits"]]];
  const groups=p.bank?bankGroups:[["Growth and profitability",["eps","margin","cagr"]],["Returns and borrowing",["roe","roce","de"]],["Price and value",["pe","pb"]]];
  return `<div class="card parameter-intro"><div class="row"><h2>${p.bank?"What the bank reported":"How the eight parameters affect the judgement"}</h2>${tag(p.available+" of 8 available",p.available===8?"":"wait")}</div>
    <p><b>${escapeHTML(p.headline)}.</b> ${escapeHTML(p.summary)}</p>
    <p class="small">${p.bank?escapeHTML(p.scope)+" · ":p.end?"Year ending "+day(p.end)+" · ":""}${r.demo?"Fictional statements":link(p.source,p.reviewed?"Local filing source":"Provider figures")}
    ${p.available_on?" · Available "+day(p.available_on):""}${p.quote?" · "+link(p.price_source,"Close "+day(p.quote)):""}</p>
    ${p.warning?strip(escapeHTML(p.warning),"alert"):""}
    ${p.bank?`<p><b>Measured only.</b> Each card shows its own reporting date. NIM and ROA cover full years. Loan and deposit growth use balances one year apart. Amounts are in ₹ crore.</p>
    <details><summary>How do the labels work?</summary><p>Lower bad-loan ratios and higher coverage, capital or returns support the review. A decline in those buffers or loans growing faster than deposits prompts a check. Missing figures are excluded. These comparisons cannot establish regulatory compliance or predict the next quarter.</p></details>`:
    `<p><b>Measured now.</b> All eight parameters use financial statements and prices. They inform the current judgement.</p>
    <p><b>Predicted separately.</b> For eligible companies, the model forecasts whether next quarter’s profit for owners per ₹100 of sales will change by at least ₹0.50 up or down. A smaller change counts as Stable. The profit margin card covers a full year. The Forecasts tab also estimates quarterly diluted EPS, revenue and net profit attributable to owners.</p>
    <p class="small">Amounts in ₹ crore and shares in crore unless shown per share. The saved forecast keeps its three original votes.</p>
    <details><summary>How do the labels work?</summary><p>Higher EPS, margin, ROE or ROCE and lower debt relative to equity support the annual assessment. The opposite moves, losses or zero returns flag caution. Revenue CAGR uses the sign of three-year growth. Price ratios describe what the market pays. We show disagreements without counting correlated signals as independent votes.</p>
    <p>${p.reviewed?"The filing inputs supply the owner and share definitions. Verify the underlying disclosure before publication.":"Provider coverage can include group profit, unverified EPS and a different ROCE definition. Proxies are labelled on each card."} A missing measure is excluded.</p></details>
    ${r.bank_example_available?'<button id="bank-example" class="flat">Try the bank example →</button>':""}`}
    </div>
    ${groups.map(([name,keys])=>`<section class="measure-group"><h3>${name}</h3><div class="measure-grid">${keys.map(key=>measureCard(p,key)).join("")}</div></section>`).join("")}
    ${!p.bank&&priceExercise(p,0)?`<div class="card price-exercise">
      <h3>What if only the share price changed?</h3>
      <label for="price-delta">Change from ₹${fmt(r.market.close)} <output id="price-change">0%</output></label>
      <input type="range" id="price-delta" min="-30" max="30" step="5" value="0">
      <div id="price-result" aria-live="polite">${priceExercise(p,0)}</div>
      <p class="small">Practice only. Earnings and book value per share stay fixed. The original quote, judgement and forecast remain unchanged.</p>
    </div>`:""}`;
}
panel.addEventListener("input",event=>{
  if(event.target.id!=="price-delta")return;
  const delta=Number(event.target.value);
  byId("price-change").textContent=signed(delta,0)+"% · ₹"+fmt(data.market.close*(1+delta/100));
  byId("price-result").innerHTML=priceExercise(data.insight.parameters,delta);
});

function financials(r){
  const m=r.market;
  return `<div class="card"><div class="row"><h3>Reported quarterly results · ₹ crore</h3>${link(r.source,r.demo?"Fictional data":"Screener")}</div>
  ${r.quarters.length?table(["Quarter end","Revenue","Net profit","Net margin"],r.quarters.slice().reverse().map(x=>[day(x.end),fmt(x.revenue),fmt(x.profit),fmt(x.margin)+"%"])):"<p>Quarterly figures unavailable.</p>"}
  <p class="small">${r.qoq?`Since the prior quarter, revenue changed ${signed(r.qoq.revenue)}%, net profit ${escapeHTML(r.qoq.profit)} and net margin ${signed(r.qoq.gap,2)} pp. `:""}${isBank(r)?"Net margin uses profit and reported revenue. NIM uses net interest income and average earning assets.":"Public sales can differ from filed operating revenue. Group profit may include minority interests. Forecasts use operating revenue and profit attributable to owners."}</p>
  ${r.missing?.length?`<p>Incomplete quarters excluded · ${r.missing.map(x=>day(x)).join(", ")}</p>`:""}</div>
  <div class="split">${chart(r)}<div class="card"><div class="row"><h3>Market behaviour</h3>${m?link(m.source,r.demo?"Example":"TejHQ"):""}</div>
  ${m?`<p>Closing price · ₹${fmt(m.close)} on ${day(m.end)}</p>
  <p>${m.stale?"Stale price. Movement withheld.":m.change20!=null?`Price moved ${signed(m.change20,2)}% over 20 closing intervals. ${m.volume_ratio==null?"":`Volume was ${fmt(m.volume_ratio)}× the preceding 20-observation average.`}`:"Too few observations."}</p>
  <p class="small">Raw closes can reflect splits, bonuses and dividends.</p>`:`<p>${escapeHTML(r.issues.prices)}</p>`}
  ${isBank(r)?"":`<details><summary>How is persistence measured?</summary><p>Compare the last three quarters with the fourth-most-recent margin. Check how much of the 0.20 to 0.50 pp range keeps the first shift open. Two small readings or a material reversal close that shift.</p></details>`}</div></div>`;
}
function contextStats(s){
  if(!s?.saved)return "<p class='small'>No paired forecasts yet. Earlier forecasts stay outside this test.</p>";
  return `<p class="small">Paired forecasts · ${s.saved} saved · ${s.pending} pending · ${s.graded} graded · ${s.unavailable} without usable headlines${s.expired?` · ${s.expired} missing at deadline`:""}.</p>
    ${s.graded?`<p>Average ${term("loss")} on the same results · Original <b>${fmt(s.original_loss,3)}</b> · Context <b>${fmt(s.loss,3)}</b>.
    The difference is ${signed(s.difference,3)}. A negative value favours the context model.</p>
    <p class="small">Of ${s.graded} graded pairs, ${s.informed} used earlier matching results and ${s.changed} changed direction.
    ${s.changed?"This comparison is exploratory.":"Identical predictions cannot show an improvement."}</p>`:
      "<p class='small'>Waiting for verified outcomes before comparing errors.</p>"}`;
}
function pilotCard(plan,collect){
  if(!plan)return "";
  const symbols=[...new Set(plan.rows.map(x=>x.symbol))];
  const targets=[...new Set(plan.rows.map(x=>x.target))];
  return `<div class="card pilot"><div class="row"><h3>2027 pilot · ${plan.rows.length} planned forecasts</h3>${tag(collect?"Evening reviews on":"Manual reviews",collect?"":"wait")}</div>
    <p>Does learning from similar news conditions improve the forecast? We compare ${term("paired forecasts")} on the same companies and quarters.</p>
    ${contextStats(plan.stats)}
    ${table(["Target","Issue window · IST",...symbols.map(escapeHTML),"Grade by"],targets.map(t=>{
      const group=plan.rows.filter(x=>x.target===t);
      return [day(t),day(group[0].start)+" – "+day(group[0].end),...symbols.map(symbol=>escapeHTML(group.find(x=>x.symbol===symbol).status)),day(group[0].deadline)];
    }))}
    <p class="small">${collect?"While running, the dashboard tries each open company after 18:00 IST once per day per session.":
      "For automatic evening reviews during the issue windows, start the dashboard with <code>python3 -m stocksml.dashboard --trial</code>."}
      Grading still needs a verified result source. Other forecasts stay in the regular track record.</p></div>`;
}
function contextCard(p){
  const t=p.context_trial;
  if(!t)return `<div class="card"><h3>Context comparison</h3><p>This forecast has no saved context prediction. Only new forecasts can enter the comparison.</p></div>`;
  const description={event:"The 72-hour screen found a consistent direction in recent event headlines.",
    other:"Headlines were available, but the 72-hour screen found no single direction.",
    unavailable:"No usable headlines were available. The trial kept the original weights."};
  const loss=p.score?Math.abs(t.call-p.score.actual)/2:null;
  const result=loss==null?"Waiting for a verified result.":`Original loss ${fmt(p.score.loss,1)} · Context loss ${fmt(loss,1)}.`;
  return `<div class="card context-card"><div class="row"><h3>Would similar news conditions change the prediction?</h3>${tag("Experiment","wait")}</div>
    <p><b>${p.call===t.call?"No.":"Yes."}</b> For ${day(p.target)} the original model predicted <b>${direction(p.call)}</b> and the ${term("context model")} predicted <b>${direction(t.call)}</b>. ${result}</p>
    <p>${description[t.group]} ${t.group==="unavailable"?"":t.n?
      `Earlier graded disagreements under matching conditions for this company · ${t.n}. The trial gave that history ${pct(t.mix)} of the weight.`:
      "No earlier graded disagreements matched, so both models used the same weights."}</p>
    <details><summary>Compare the saved weights</summary>
      ${table(["Expert","Original","Context model","Vote"],expertNames.map((name,i)=>[name,pct(p.weights[i]),pct(t.weights[i]),direction(p.votes[i])]))}
      <p>The trial kept the original votes. It used ${pct(1-t.mix)} of the original weights and ${pct(t.mix)} of the weights learned under matching conditions. Only active votes count. The original forecast stays fixed.</p>
    </details></div>`;
}
function contextLab(demo){
  if(!demo)return "";
  return `<div class="card context-lab"><div class="row"><h3>Can the same votes lead to a different prediction?</h3>${tag("Separate fictional exercise")}</div>
    <p>Business and Market vote Up. News votes Down. In the first quarter, a four-day-old risk headline accompanied an Up result. In the second, a recent risk headline accompanied a Down result. Keep those outcomes fixed and change only the age of the next risk headline.</p>
    <div class="filters" role="group" aria-label="Age of the next headline">
      <button data-context="event" aria-pressed="true">One day old</button>
      <button data-context="other" aria-pressed="false">Four days old</button>
    </div>
    <div id="context-result" aria-live="polite">${contextResult(demo,"event")}</div></div>`;
}
function contextResult(demo,key){
  const t=demo[key];
  return `<p>${key==="event"?"The headline passes the 72-hour screen. News was right in the matching quarter.":"The headline is outside the 72-hour screen. Business and Market were right in the matching quarter."} Both ages qualify for the original seven-day News vote.</p>
    <div class="signalgrid">${[[demo,"Original model"],[t,"Context model"]].map(([m,title])=>`<div>${title}<b>${direction(m.call)} · ${signed(m.strength,3)}</b>News influence ${pct(m.weights[2])}</div>`).join("")}</div>
    <p>One graded disagreement matches. The trial blends ${pct(t.mix)} of the weights learned in that situation with ${pct(1-t.mix)} of the original weights. Up requires +0.25 or more. This exercise never changes the ledger.</p>`;
}
panel.addEventListener("click",e=>{
  const b=e.target.closest("[data-context]");
  if(!b)return;
  panel.querySelectorAll("[data-context]").forEach(item=>item.setAttribute("aria-pressed",item===b));
  byId("context-result").innerHTML=contextResult(data.context_demo,b.dataset.context);
});
function trialSummary(screen){
  if(!screen?.saved)return "<p class='small'>Earlier forecasts have no saved news trial. They are excluded from this comparison.</p>";
  return `<p class="small"><b>News screen</b> · ${screen.saved} saved · ${screen.graded} graded.
    ${screen.graded?`On these same targets, screened loss was ${fmt(screen.loss,3)} and original loss was ${fmt(screen.original_loss,3)}. Screened minus original · ${signed(screen.difference,3)}. A negative value favours the screen. Changed calls · ${screen.changed}. Correct · ${screen.hits}. News abstentions · ${screen.abstained}.`:"Waiting for an outcome on a paired call."}
    The trial changes only the News vote and keeps the original weights.</p>`;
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
    ${trialSummary(stats.screen)}
    ${stats.context?`<p><b>Context model · all saved pairs for this company</b></p>${contextStats(stats.context)}`:""}
  </details>`;
}
function reference(p){
  if(!p.reference&&p.has_base)return `Reference margin on file for ${day(p.base)}.`;
  if(!p.reference)return `Awaiting a verified reference margin for ${day(p.base)}.`;
  return `${link(p.reference.source,"Reference margin")} · ${fmt(p.reference.value,4)}% for ${day(p.base)}.`;
}
function history(c){
  if(!c?.history.length)return "";
  return `<div class="card"><h3>${term("Frozen calls","frozen")} · ${escapeHTML(c.symbol)}</h3>
    ${table(["Target","Issued","Call","Outcome","Change","Grade"],c.history.map(p=>[day(p.target),day(p.issued),direction(p.call),p.score?direction(p.score.actual):"Pending",p.score?signed(p.score.change_pp,2)+" pp":"—",p.score?tag(p.score.correct?"Correct":"Miss",p.score.correct?"":"miss"):tag("Waiting","wait")]))}
    <p class="small">${c.hits} correct out of ${c.graded} graded · ${c.pending} pending. ${c.graded?`Average directional loss ${fmt(c.loss,3)} vs ${fmt(c.equal_loss,3)} with equal weights. Lower is better.`:"Accuracy requires observed outcomes."}</p>
    ${comparisons(c)}
    ${c.history.map(p=>`<details><summary>${day(p.target)} · Evidence and assumptions</summary>
      <p>Frozen ${stamp(p.issued)} · ${escapeHTML(p.config.version)}. ${escapeHTML(p.assessment)}. Reference quarter ending ${day(p.base)}. Equal weights would call ${direction(p.equal_call).toLowerCase()}.</p>
      ${newsReason(p)}${coverageLine(p.news_summary)}
      ${p.outcome_review?`<p>${escapeHTML(p.outcome_review)}</p>`:""}
      ${table(["Expert","Vote","At issue","Loss","After result"],expertNames.map((name,i)=>[name,direction(p.votes[i]),pct(p.weights[i]),p.score?fmt(p.score.losses[i]):"—",p.score?pct(p.score.after[i]):"—"]))}
      ${p.controls?`<p class="small">Without news · ${p.reconstructed?"Reconstructed from saved votes":"Saved at issue"} · Business weight ${pct(p.controls.pair_weights[0])}, Market weight ${pct(p.controls.pair_weights[1])}. Adaptive called ${direction(p.controls.no_news)}, equal weights called ${direction(p.controls.equal_no_news)}. Only active votes count.</p>`:""}
      ${p.screen?`<p class="small">Saved news trial · ${p.screen.hours} hours · News voted ${direction(p.screen.vote)} · Combined call ${direction(p.screen.call)}. ${escapeHTML(p.screen.reason||"")}</p>`:""}
      ${p.score?`<p>Checked ${stamp(p.score.checked)}. Owner margin moved from ${fmt(p.score.base.value)}% to ${fmt(p.score.result.value)}%. ${link(p.score.base.source,"Reference filing")} · ${link(p.score.result.source,"Outcome filing")}</p>`:`<p>${reference(p)} ${p.has_result?"Target on file.":"Awaiting a verified target margin."}</p>`}
    </details>`).join("")}</div>`;
}
function sources(){
  const conn=state?.connection, job=conn?.monitor;
  return `<div class="card"><h3>How results arrive</h3>
  ${conn?`<p><b>TejHQ · ${escapeHTML(conn.status)}</b> · ${escapeHTML(conn.source)}</p>`:""}
  ${job?`<p>Background check · ${stamp(job.checked)} · ${job.successful} successful requests · ${job.warnings} warnings</p>`:""}
  <p>${state?.api?"The dashboard checks tracked companies every six hours.":"Local filing inbox active. For online updates, restart with <code>python3 -m stocksml.dashboard --ask-key</code> and enter a <a href='https://tejhq.dev/results' target='_blank' rel='noopener'>TejHQ results key ↗</a> in your terminal."}</p>
  <details><summary>Background checks on macOS</summary><p>Run <code>python3 -m stocksml.connect --automate</code> to verify the key, save it in Keychain and schedule checks every six hours while logged in. To replace a key, run <code>python3 -m stocksml.connect</code>. Enter keys only in the hidden terminal prompt.</p>
  <p>Test the connection with <code>python3 -m stocksml.connect --status</code>. Remove the schedule with <code>python3 -m stocksml.connect --stop</code>.</p></details>
  ${Object.values(state?.filing_notes||{}).map(note=>strip(escapeHTML(note),"info")).join("")}
  <p class="small">The public company review and the results feed are separate. Quarterly forecast inputs through September 2026 cover INFY, TCS, HCLTECH, SUNPHARMA, TATACONSUM and RELIANCE. A feed with only the latest quarter cannot fill four missing quarters.</p>
  <p class="small">Every 30 seconds the dashboard checks reviewed CSV files in <code>data/private/eps/</code> for diluted EPS and <code>data/private/outcomes/</code> for revenue and owner profit. Each numerical forecast learns when its own result arrives. Margin direction needs both the reference and target owner margins.</p>
  ${state?.checked?`<p class="small">Last local check · ${stamp(state.checked)}</p>`:""}</div>`;
}
function updateTable(p,step){
  return table([term("Expert"),term("Vote"),term("Loss"),"Before","After"],
    expertNames.map((x,i)=>[x,direction(p.votes[i]),fmt(step.losses[i],1),pct(step.before[i]),pct(step.after[i])]));
}
function updateExplanation(p,step){
  const biggest=step.after.reduce((best,w,i)=>w-step.before[i]>step.after[best]-step.before[best]?i:best,0);
  const gain=step.after[biggest]-step.before[biggest];
  const winner=gain>0.000001?`${expertNames[biggest]} gained the most influence, moving from ${pct(step.before[biggest])} to ${pct(step.after[biggest])}.`:"The stored weights hardly changed.";
  const active=p.votes.filter(v=>v!=null).length;
  return `<p>${winner} These percentages measure influence. They give no probability of being right.</p>
    <p class="small">An exact vote costs 0, a one-step miss costs 0.5 and the opposite direction costs 1.
    ${active<3?"An abstaining rule skips the error penalty.":""}
    ${term("Softmax")} rewards smaller errors relative to the other active rules.
    The ${term("recovery share")} divides ${fmt(100*p.config.share,0)}% equally among all three rules.</p>`;
}
function scenarioResult(p,step){
  return `<div class="row"><h3>Same votes after learning</h3>${tag(direction(step.call))}</div>
    <p>Starting from the weights before this update, the same votes would now give
    <b>${signed(step.strength,4)}</b>. The saved call remains <b>${direction(p.call)}</b>.</p>
    ${updateTable(p,step)}${updateExplanation(p,step)}
    <details><summary>Show the calculation</summary>
      ${p.votes.map((v,i)=>`<p><b>${expertNames[i]}</b> · ${v==null?"Abstained. Its weight stays unchanged until recovery.":`${pct(step.before[i])} × exp(−${step.rate} × ${fmt(step.losses[i],1)}) = ${pct(step.before[i]*Math.exp(-step.rate*step.losses[i]))} before normalising.`}</p>`).join("")}
      <p>Scale active weights to their previous combined share. Keep 90% of each revised weight and add 10% ÷ 3 to each. Only active votes enter the next combined score.</p>
    </details>`;
}
function historicalStudy(r){
  const study=r.historical;
  if(!study)return r.issues?.historical?strip(escapeHTML(r.issues.historical),"alert"):"";
  return `<div class="card historical"><div class="row"><h3>Which forecasts had smaller errors?</h3>${tag("Historical replay","wait")}</div>
    <p>${escapeHTML(r.symbol)} · ${escapeHTML(study.sector)} · ${day(study.first,true)} to ${day(study.end,true)} · ${study.rows[0].n} quarters per measure</p>
    <p class="small">Average absolute miss. The lowest error in each row is bold. Last repeats the previous quarter.
      Fixed and variable rates control how fast the original models learn. Drift extends the average change over the last three steps.</p>
    ${table(["Measure","Last","Fixed rate","Variable rate","Drift","Trend","Combined"],study.rows.map(row=>{
      const values=[row.last,row.fixed,row.variable,row.drift,row.trend,row.combined];
      return [escapeHTML(row.label)+"<br><small>"+escapeHTML(row.unit)+"</small>",
        ...values.map(x=>Number(x)===Math.min(...values)?`<b>${fmt(x,6)}</b>`:fmt(x,6))];
    }))}
    <p class="small">Trend uses the ${term("median trend","Median trend")} alone. Combined learns weights for the last result, trend and ${term("adjusted seasonal","Adjusted seasonal")} estimate.
      The seasonal estimate was available in ${study.rows[0].seasonal_count} of ${study.rows[0].n} quarters per measure.</p>
    <small>Replayed with archived statements. Margin is a numerical estimate without historical headlines. These results stay outside your live track record.</small></div>`;
}
function modelLab(r){
  if(isBank(r))return `<div class="card"><h3>How the bank review works</h3>
    <p>StocksML compares a bank with its own earlier disclosures. The lending business has a different income and funding structure, so the owner-margin model skips banks.</p>${button("Parameters","Read the calculations")}</div>`;
  if(!r.scenarios)return `<div class="card"><h3>Update available</h3><p>Restart the dashboard to unlock the practice controls. Your current session can still review companies, show saved calls and monitor results.</p></div>`;
  const p=r.company?.history[0], steps=r.scenarios||[];
  const first=steps.find(x=>x.actual===-1&&Number(x.rate)===1&&x.target===p?.target);
  return `<div class="split"><div class="card">
      <div class="eyebrow">Proposed approach</div><h2>StocksML Adaptive Margin Ensemble</h2>
      <p>Three rules vote on next quarter’s ${term("owner margin")}. A verified result changes their influence for this company. The model estimates a change in profitability.</p>
      ${first?`<p class="small">${term("Frozen forecast")} · ${day(p.target)} · ${direction(p.call)} (${signed(p.strength,4)})</p>
        <div class="picker">
          <label>Assumed result<select id="outcome"><option value="-1">Down</option><option value="0">Stable</option><option value="1">Up</option></select></label>
          <label>Learning rate<select id="rate"><option value="0.25">Slow · 0.25</option><option selected value="1">Current · 1</option><option value="2">Fast · 2</option></select></label>
        </div>
        <p class="small">Practice only. These controls leave your saved calls, outcomes and live settings unchanged.</p>`:
        `<p>No saved forecast available for this exercise. Open the learning example to try a fictional one.</p>`}
      <a href="/softmax" target="_blank" rel="noopener">Try the numerical Softmax lab ↗</a>
    </div><div class="card" id="simulation" aria-live="polite">${first?scenarioResult(p,first):"<h3>Waiting for an eligible forecast</h3>"}</div></div>
    ${ratePanel(p,r.company?.comparison?.speed)}
    ${historicalStudy(r)}
    ${contextLab(r.context_demo)}
    <div class="card"><h3>What drives the prediction?</h3>
      <p>${term("Business")} checks year-on-year net margin against ±0.50 pp. ${term("Market")} checks a ±2% change across 20 closing intervals. ${term("News")} checks signals in seven days of headlines.</p>
      <p>The ${term("combined vote")} must reach +0.25 for Up or −0.25 for Down. The actual grade compares the change in owner margin with ±0.50 ${term("pp","percentage points")}. These are different scales.</p>
      <p>Live ${term("learning rate")} · 1. The 10% ${term("recovery share")} helps a previously weak rule regain influence. Only error feedback changes stored weights. Each company learns separately.</p></div>`;
}
panel.addEventListener("change",e=>{
  if(!["outcome","rate"].includes(e.target.id))return;
  const p=data.company.history[0];
  const step=data.scenarios.find(x=>x.target===p.target&&x.actual===Number(byId("outcome").value)&&Number(x.rate)===Number(byId("rate").value));
  if(step)byId("simulation").innerHTML=scenarioResult(p,step);
});
function forecastAnswers(p){
  const why=p.explanation, score=p.score, cut=fmt(p.config.cutoff);
  const balance=why?.balance||p.votes.map((v,i)=>v==null?"":`${expertNames[i]} voted ${direction(v)}.`).filter(Boolean).join(" ");
  const rule=p.call===0?`strictly between −${cut} and +${cut}`:p.call===1?`at or above +${cut}`:`at or below −${cut}`;
  const shareNote=p.votes.some(v=>v==null)?"Only experts that voted shared the decision. A skipped expert had zero influence.":
    "All three experts voted. The percentages show their share of this decision.";
  const band=fmt(p.config.band_pp);
  const move=p.call===0?`move less than ${band} percentage points in either direction`:
    `${p.call===1?"rise":"fall"} by at least ${band} percentage points`;
  const target=why?.test||`Owner margin must ${move} compared with the reference quarter.`;
  const news=p.votes[2]==null?"News skipped this forecast, so there was no News vote to compare.":
    !score?`We don’t know yet. News voted ${direction(p.votes[2])}. Once the result is verified, we’ll compare the error with and without News using the original weights.`:
    p.outcome_review||"Restart the dashboard to compare the graded forecast with and without News.";
  return `<div class="card answers">
    <div class="row"><h2>Forecast for ${day(p.target)}</h2>${tag(score?"Graded":"Awaiting result",score?"":"wait")}</div>
    <ol>
      <li><h3>Why did the model make this prediction?</h3>
        <p>${escapeHTML(balance)} The ${term("combined vote")} was <b>${signed(p.strength,3)}</b>. A score ${rule} means <b>${direction(p.call)}</b> for next quarter’s ${term("owner margin")}.</p></li>
      <li><h3>How much influence did each expert have?</h3>
        ${weights(p)}
        <p class="small">${shareNote}</p></li>
      <li><h3>Would removing one expert change the prediction?</h3>
        <p>${escapeHTML(why?.sensitivity||"Restart the dashboard to check each expert’s vote separately.")}</p></li>
      <li><h3>What actual financial result would confirm the prediction?</h3>
        <p>${escapeHTML(target)}</p>
        <p class="small">${reference(p)}</p>
        ${score?`<p><b>${score.correct?"Confirmed":"Missed"}.</b> Actual owner margin was ${fmt(score.result.value,4)}% (${signed(score.change_pp,2)} ${term("pp","percentage points")}, ${direction(score.actual)}).</p>`:""}</li>
      <li><h3>Did including News improve the final prediction?</h3>
        <p>${escapeHTML(news)}</p>
        ${p.votes[2]==null?`<p class="small">${escapeHTML(why?.news||p.news_summary?.reason||"This earlier record has no saved reason.")}</p>`:
          score?`<p class="small">A smaller ${term("loss")} means a smaller error. This comparison keeps the original weights for this forecast.</p>`:""}</li>
    </ol></div>`;
}
function forecastDetails(p){
  const score=p.score;
  const learning=score?`<div class="card"><div class="row"><h3>What the model learned</h3>${tag(score.correct?"Correct":"Miss",score.correct?"":"miss")}</div>
      <p>${day(p.target)} · Predicted <b>${direction(p.call)}</b>. Actual <b>${direction(score.actual)}</b> (${signed(score.change_pp,2)} pp).</p>
      ${updateTable(p,score)}${updateExplanation(p,score)}
      <a class="lab" href="/softmax" target="_blank" rel="noopener">Explore Softmax weighting ↗</a></div>`:
    `<div class="card"><h3>What happens next?</h3>
      <div class="steps"><span>Review</span>→<span>Saved</span>→<span class="pending">Wait for results</span></div>
      <p>Once the tracker has verified owner margins for ${day(p.base)} and ${day(p.target)}, it grades this prediction and updates the weights for future forecasts.</p>
      <p><a target="_blank" href="/softmax" rel="noopener">Explore the Softmax lab ↗</a></p></div>`;
  return `<div class="split">${forecastAnswers(p)}<div class="forecast-notes">
    <div class="card"><h3>Votes and weights at the time</h3>
      <p class="small">Saved ${stamp(p.issued)}</p>
      ${table(["Expert",term("Vote"),term("Weight"),term("Active influence")],expertNames.map((x,i)=>[x,direction(p.votes[i]),pct(p.weights[i]),p.explanation?pct(p.explanation.shares[i]):"—"]))}
      ${p.votes[2]==null?"":newsReason(p)}${coverageLine(p.news_summary)}
      <details><summary>What does each rule assume?</summary>
        <p>Business assumes the year-on-year net margin trend continues. Its threshold is 0.50 percentage points (pp). Market uses a 2% threshold over 20 closing intervals. News uses the balance of risk and support in the headlines selected at the time.</p>
        <p>These rules are hypotheses about next quarter’s owner margin. They can all be wrong. A forecast stays fixed even if the live evidence changes.</p></details>
    </div>${learning}</div></div>${contextCard(p)}`;
}
function feedback(r){
  const c=r.company, calls=c?.history||[];
  if(isBank(r)&&!calls.length)return `<div class="card"><h3>No bank forecasts to grade</h3><p>These measures describe results already disclosed. They create no prediction or learning update.</p>${button("Parameters","See the evidence")}</div>`;
  if(!calls.length)return `<div class="card"><h3>No saved forecast yet for owner margin</h3>
    <p>${escapeHTML(c?.note||"An eligible company review is needed to make a prediction.")}</p>
    <p>The five answers will appear here when a forecast is saved. Try the Learning example to see how they work.</p></div>${r.demo?"":sources()}`;
  const p=calls.find(x=>x.target===r.feedbackTarget)||calls[0];
  const picker=calls.length>1?`<label class="forecast-picker">Forecast quarter
    <select id="forecast-quarter">${calls.map(x=>`<option value="${escapeHTML(x.target)}" ${x===p?"selected":""}>${day(x.target)} · ${direction(x.call)} · ${x.score?"Graded":"Pending"}</option>`).join("")}</select></label>`:"";
  return `${picker}<div id="forecast-details">${forecastDetails(p)}</div>${currentNews(r)}${history(c)}${r.demo?"":sources()}`;
}
panel.addEventListener("change",event=>{
  if(event.target.id!=="forecast-quarter")return;
  const p=data.company.history.find(x=>x.target===event.target.value);
  data.feedbackTarget=p.target;
  byId("forecast-details").innerHTML=forecastDetails(p);
});
function renderReview(r){
  const outdated=r.insight&&"revenue" in r&&(r.demo||r.state?.unified_version)?"":strip("An earlier dashboard is running. Press Ctrl+C in its terminal, run python3 -m stocksml.dashboard and review the stock again to load the updated forecasts and filing history.","info");
  const demo=r.demo&&isBank(r)?strip('<span><b>Fictional bank</b> · Explore eight measures from sample statements.</span><button id="back-example">Return to forecast example</button>'):r.demo?strip(`<span><b>Fictional example</b> · ${r.company.graded?"The first forecast missed. The new weights changed the next call.":"See how a forecast changes after the next quarter."}</span><button id="reveal">${r.company.graded?"Reset example":"Reveal result →"}</button>`):warning();
  const status=!r.demo&&r.company?.note?strip(escapeHTML(r.company.note)+(r.company?.history[0]&&!state.api?" Check Feedback for filing requirements.":""),"info"):"";
  const tabs=["Overview","Financials","Parameters",...(isBank(r)?[]:["EPS"]),"News","Feedback","Model"];
  if(!tabs.includes(tab))tab="Overview";
  panel.innerHTML=`${outdated}${demo}${status}<div class="row title"><div>
  <div class="identity"><h1>${escapeHTML(r.name||r.symbol)}</h1><span class="pill">${r.demo?"DEMO":"NSE · "+escapeHTML(r.symbol)}</span></div>
  <p>${r.quarters.length?`${escapeHTML(r.scope)} · Latest reported quarter ${day(r.quarters.at(-1).end)}`:
    Object.keys(forecastTypes).some(k=>sharedForecast(r,k)?.history?.length)?"Public table unavailable · Filing forecasts available":"Quarterly lookup unavailable"}</p>
  ${r.demo?"":`<div class="refresh-row"><button id="refresh">↻ Refresh latest</button><small>Last check · ${stamp(r.observed)}${!isBank(r)&&r.state?.connection?" · TejHQ · "+escapeHTML(r.state.connection.status):""}</small></div>`}</div>
  ${r.market?`<div class="quote"><b>₹${fmt(r.market.close)}</b><small>${r.market.stale?"Stale close":"Close"} · ${day(r.market.end)}</small></div>`:`<small>Closing price unavailable</small>`}</div>
  ${r.state?.filing_notes?.[r.symbol]?strip(escapeHTML(r.state.filing_notes[r.symbol]),"info"):""}
  <div class="hero"><div class="card assessment">
    <div class="eyebrow">${term("Business judgement")}</div>
    <h2>${escapeHTML(r.label)}</h2><p>${escapeHTML(r.evidence)}</p>
    ${r.insight?`<p class="interpretation">${escapeHTML(r.insight.trend)}</p>
      ${parameterSummary(r.insight.parameters)}
      <div class="next"><b>What could change the picture?</b>${escapeHTML(r.insight.event)}<div id="article-note">${articleNote(r)}</div></div>
      <details><summary>Market context and next check</summary><p>${escapeHTML(r.context)}</p><p>${escapeHTML(r.insight.test)}</p><p>${escapeHTML(r.check)}</p></details>`:
      `<p>${escapeHTML(r.context)}</p><div class="next"><b>What to check next</b>${escapeHTML(r.check)}</div>`}
  </div>${outlook(r)}</div>
  <div class="tabs" role="group" aria-label="Company sections">${tabs.map(x=>`<button data-tab="${x}" aria-pressed="${x===tab}" class="${x===tab?"active":""}">${x==="EPS"?"Forecasts":x}</button>`).join("")}</div>
  <div class="section">${tab==="EPS"?forecastPanel(r):tab==="Model"?modelLab(r):tab==="Feedback"?feedback(r):tab==="Financials"?financials(r):tab==="Parameters"?parameters(r):tab==="News"?stories(r):kpis(r)+`<div class="split">${chart(r)}${stories(r,2)}</div>`}</div>`;
}
function renderTrack(){
  const entries=Object.values(state?.companies||{});
  const total=k=>entries.reduce((n,c)=>n+c[k],0);
  const waiting=entries.flatMap(c=>c.history.filter(p=>!p.score));
  const ready=waiting.filter(p=>p.has_base).length;
  panel.innerHTML=`${warning()}<div class="title"><h1>Track record</h1><p>Real forecasts saved on this device. Fictional examples are excluded.</p></div>
    <div class="section"><div class="card"><div class="eyebrow">Owner margin direction</div><div class="row"><h3>${total("pending")} waiting · ${total("graded")} graded</h3>
    ${total("graded")?tag(total("hits")+" correct"):""}</div>
    ${waiting.length?`<p>${ready} of ${waiting.length} pending forecasts have a verified ${term("reference","base and target")}. ${ready<waiting.length?"Check the missing reference quarters below.":"Waiting for target filings."}</p>`:""}
    ${!total("graded")?"<p>Accuracy is unavailable until a real outcome is graded.</p>":""}
    ${entries.length?table(["Company","Last target","Call","Waiting","Correct / graded"],entries.map(c=>[`<button data-symbol="${escapeHTML(c.symbol)}">${escapeHTML(c.symbol)} ↗</button>`,day(c.history[0].target),direction(c.history[0].call),c.pending,c.hits+" / "+c.graded])):`<p>Enter a ticker to save your first eligible forecast. Results will appear here.</p>`}</div>
    ${Object.keys(forecastTypes).map(forecastTrack).join("")}${pilotCard(state?.pilot,state?.collect_pilot)}${entries.map(history).join("")}${sources()}</div>`;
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
async function openReview(symbol,reveal=false,activeTab="Overview",feedbackTarget=null,bank=false,measure=null,refresh=false){
  if(busy)return;
  busy=true;
  byId("submit").disabled=true;
  if(byId("refresh")){
    byId("refresh").disabled=true;
    if(refresh)byId("refresh").textContent="Refreshing…";
  }
  byId("message").textContent=symbol?"Checking statements, market data and the latest headlines…":"Loading example…";
  try{
    const next=await getJSON(symbol?"/api/review":bank?"/api/example/bank":reveal?"/api/example/result":"/api/example",symbol?{symbol,refresh}:null);
    next.measure=measure||(activeTab==="EPS"&&data?.symbol===next.symbol?data.measure:null)||"eps";
    next.feedbackTarget=reveal?next.company.history.find(p=>p.score)?.target:feedbackTarget;
    data=next;
    if(data.state)state=data.state;
    byId("message").textContent=symbol&&next.issues?.financials?"Quarterly lookup failed. "+next.issues.financials:"";
    byId("symbol").value=symbol?next.symbol:"";
    mode="research";
    tab=activeTab;
    draw();
    if(reveal)document.querySelector(".tabs")?.scrollIntoView({block:"nearest"});
  }catch(e){
    byId("message").textContent="Review failed. "+e.message;
  }finally{
    busy=false;byId("submit").disabled=false;
    if(byId("refresh")){
      byId("refresh").disabled=false;
      byId("refresh").textContent="↻ Refresh latest";
    }
  }
}
async function sync(){
  if(busy)return;
  try{
    const snapshot=await getJSON("/api/status");
    if(busy)return;
    state=snapshot;
    const fresh=data&&!data.demo?state.companies[data.symbol]:null;
    let changed=false;
    if(data&&!data.demo){
      if(JSON.stringify(data.state?.event_cases?.[data.symbol])!==JSON.stringify(state.event_cases?.[data.symbol]))changed=true;
      if(Object.keys(forecastTypes).some(key=>JSON.stringify(sharedForecast(data,key))!==JSON.stringify(state.shared?.[key]?.[data.symbol])))changed=true;
      if(Object.keys(forecastTypes).some(k=>JSON.stringify(data.state?.selection?.[k]?.[data.symbol])!==JSON.stringify(state.selection?.[k]?.[data.symbol])))changed=true;
      data.state=state;
      for(const key of Object.keys(forecastTypes)){
        const forecast=state[key]?.[data.symbol];
        if(forecast&&JSON.stringify(forecast)!==JSON.stringify(data[key])){
          if(key==="revenue")data.sales_check=null;
          data[key]=forecast;
          changed=true;
        }
      }
    }
    if(mode==="record"){
      if(!panel.querySelector("details[open]"))draw();
    }else if(byId("article-editor")?.open){
      return;
    }else if(fresh&&fresh.graded>(data.company?.graded||0)){
      const previous=new Set(data.company?.history.filter(p=>p.score).map(p=>p.target));
      data.feedbackTarget=fresh.history.find(p=>p.score&&!previous.has(p.target))?.target;
      data.company=fresh;
      draw();
      if(!document.hidden)await openReview(data.symbol,false,tab==="EPS"?"EPS":"Feedback",data.feedbackTarget);
    }else if(fresh&&data.company&&fresh.history.some((p,i)=>p.has_base!==data.company.history[i]?.has_base)){
      data.company=fresh;
      draw();
    }else if(changed)draw();
  }catch{byId("message").textContent="Local connection lost. Restart the dashboard to resume checks."}
}
byId("search").onsubmit=e=>{e.preventDefault();const s=byId("symbol").value.trim();if(s)openReview(s)};
byId("walk").onclick=()=>openReview(null);
byId("record").onclick=()=>{mode="record";draw();sync()};
byId("research").onclick=()=>{mode="research";draw();sync()};
document.addEventListener("click",e=>{
  const b=e.target.closest("button");if(!b||busy)return;
  if(b.dataset.symbol)openReview(b.dataset.symbol);
  if(b.id==="refresh")openReview(data.symbol,false,tab,data.feedbackTarget,false,data.measure,true);
  if(b.dataset.epsSymbol)openReview(b.dataset.epsSymbol,false,"EPS",null,false,b.dataset.targetKey);
  if(b.dataset.measure){
    data.measure=b.dataset.measure;
    draw();
    panel.querySelector('[data-measure][aria-pressed="true"]')?.focus({preventScroll:true});
  }
  if(b.id==="eps-reveal")openReview(null,!data.company.graded,"EPS");
  if(b.dataset.filter)filterStories(b.dataset.filter);
  if(b.dataset.tab){
    if(b.dataset.tab==="EPS"&&b.closest(".forecast"))data.measure="eps";
    if(b.dataset.tab==="Feedback"&&b.closest(".forecast"))data.feedbackTarget=null;
    tab=b.dataset.tab;draw();
    const tabs=document.querySelector(".tabs");
    if(tabs.getBoundingClientRect().top>window.innerHeight*.6)tabs.scrollIntoView({block:"start"});
    tabs.querySelector(".active")?.focus({preventScroll:true});
  }
  if(b.id==="bank-example")openReview(null,false,"Parameters",null,true);
  if(b.id==="back-example")openReview(null,false,"Parameters");
  if(b.id==="reveal")openReview(null,!data.company.graded,tab==="EPS"?"EPS":data.company.graded?"Overview":"Feedback");
});
sync().then(()=>openReview(null));
setInterval(sync,30000);
