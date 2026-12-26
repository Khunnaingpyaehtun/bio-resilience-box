"use strict";
/* Medical inventory charts. Plain HTML/SVG, no libraries, no CDN.
   Palette: validated categorical slots (fixed order, never cycled); see README. */
const VIZ_SERIES=["#1E6CF2","#0D2B6B","#0EA5A4","#E07A1F","#9333EA","#7FA8F5","#C2410C","#64748B"];
const SVGNS="http://www.w3.org/2000/svg";
const svgEl=(tag,attrs={},parent)=>{const n=document.createElementNS(SVGNS,tag);for(const k in attrs)n.setAttribute(k,attrs[k]);if(parent)parent.appendChild(n);return n};
const fmt=n=>Number(n).toLocaleString(undefined,{maximumFractionDigits:1});
const shortDate=iso=>new Date(iso+"T00:00:00").toLocaleDateString(uiLocale(),{month:"short",day:"numeric"});
function niceTicks(max,count=5){const step=niceMax(Math.max(max,1e-9)/count);const top=Math.max(step,Math.ceil(max/step)*step);const ticks=[];for(let v=0;v<=top+1e-9;v+=step)ticks.push(+v.toFixed(6));return {top,ticks}}
function niceMax(v){if(v<=0)return 10;const p=10**Math.floor(Math.log10(v)),m=v/p;return (m<=1?1:m<=2?2:m<=2.5?2.5:m<=5?5:10)*p}

let vizTip;
function tip(){if(!vizTip){vizTip=document.createElement("div");vizTip.className="viz-tip";vizTip.setAttribute("role","status");document.body.appendChild(vizTip)}return vizTip}
function showTip(rows,title,x,y){ // rows: [{value,label,color}] - built with textContent only
  const t=tip();t.replaceChildren();
  if(title){const h=document.createElement("div");h.className="viz-tip-title";h.textContent=title;t.appendChild(h)}
  for(const r of rows){const row=document.createElement("div");row.className="viz-tip-row";
    if(r.color){const k=document.createElement("span");k.className="viz-key-line";k.style.background=r.color;row.appendChild(k)}
    const v=document.createElement("strong");v.textContent=r.value;row.appendChild(v);
    const l=document.createElement("span");l.textContent=r.label;row.appendChild(l);t.appendChild(row)}
  t.style.display="block";const w=t.offsetWidth,h=t.offsetHeight;
  t.style.left=Math.min(innerWidth-w-8,Math.max(8,x+14))+"px";t.style.top=Math.max(8,y-h-12)+"px";
}
const hideTip=()=>{if(vizTip)vizTip.style.display="none"};

/* Horizontal bar chart (one series) with optional per-row tick and a shared reference line. */
function barChart(host,{rows,max,unitOf,refValue,refLabel,tickLabel}){
  const {top,ticks}=niceTicks(Math.max(max,refValue||0)*1.05,4);
  host.replaceChildren();
  const wrap=document.createElement("div");wrap.className="viz-bars";host.appendChild(wrap);
  const refX=refValue!=null?refValue/top*100:null;
  if(refX!=null){const hr=document.createElement("div");hr.className="viz-row";const cell=document.createElement("div");cell.className="viz-ref-head";
    const lab=document.createElement("span");lab.textContent=refLabel;lab.style.left=refX+"%";if(refX>70)lab.style.transform="translateX(-100%)";cell.appendChild(lab);hr.append(document.createElement("div"),cell);wrap.appendChild(hr)}
  rows.forEach(r=>{
    const row=document.createElement("div");row.className="viz-row";
    const name=document.createElement("div");name.className="viz-name";name.textContent=r.name;
    if(r.flag){const f=document.createElement("small");f.className="viz-flag";f.textContent="⚠ "+r.flag;name.appendChild(document.createElement("br"));name.appendChild(f)}
    const track=document.createElement("div");track.className="viz-track";
    const bar=document.createElement("div");bar.className="viz-bar";bar.style.width=Math.max(0,r.value/top*100)+"%";bar.style.background=VIZ_SERIES[0];
    bar.tabIndex=0;bar.setAttribute("aria-label",`${r.name}: ${fmt(r.value)} ${unitOf(r)}`);
    const val=document.createElement("span");val.className="viz-val";val.textContent=`${fmt(r.value)} ${unitOf(r)}`;val.style.left=`calc(${Math.max(r.value,r.tick??0,refValue!=null&&r.value<refValue?refValue:0)/top*100}% + 6px)`;
    track.append(bar,val);
    if(refX!=null){const rl=document.createElement("div");rl.className="viz-refline";rl.style.left=refX+"%";track.appendChild(rl)}
    if(r.tick!=null){const tk=document.createElement("div");tk.className="viz-tick";tk.style.left=(r.tick/top*100)+"%";tk.title=`${tickLabel} ${fmt(r.tick)}`;track.appendChild(tk)}
    const tipRows=()=>[{value:`${fmt(r.value)} ${unitOf(r)}`,label:"",color:VIZ_SERIES[0]},...(r.tick!=null?[{value:fmt(r.tick),label:tickLabel}]:[]),...(r.flag?[{value:"⚠",label:r.flag}]:[])];
    const on=e=>{const b=bar.getBoundingClientRect();showTip(tipRows(),r.name,e.clientX??b.right,e.clientY??b.top)};
    track.addEventListener("pointermove",on);track.addEventListener("pointerleave",hideTip);bar.addEventListener("focus",on);bar.addEventListener("blur",hideTip);
    row.append(name,track);wrap.appendChild(row);
  });
  const axis=document.createElement("div");axis.className="viz-axis";
  ticks.forEach(v=>{const s=document.createElement("span");s.style.left=(v/top*100)+"%";s.textContent=fmt(v);axis.appendChild(s)});
  const ax=document.createElement("div");ax.className="viz-row viz-axis-row";ax.append(document.createElement("div"),axis);wrap.appendChild(ax);
}

/* Multi-series line chart with crosshair tooltip listing every series. */
function lineChart(host,{dates,series}){
  host.replaceChildren();
  const legend=document.createElement("div");legend.className="viz-legend";
  series.forEach((s,i)=>{const it=document.createElement("span");const k=document.createElement("span");k.className="viz-key-line";k.style.background=VIZ_SERIES[i];it.append(k,document.createTextNode(s.name));legend.appendChild(it)});
  host.appendChild(legend);
  const H=210,mt=10,mb=26,ph=H-mt-mb;
  const {top,ticks}=niceTicks(Math.max(1,...series.flatMap(s=>s.values))*1.05,4);
  const endY=series.map(s=>mt+ph-(s.values.at(-1)/top)*ph).sort((a,b)=>a-b);
  const apart=series.length<=4&&endY.every((y,k)=>k===0||y-endY[k-1]>=14);
  const W=Math.max(320,host.clientWidth),m={l:44,r:apart?120:16,t:mt,b:mb};
  const pw=W-m.l-m.r;
  const X=i=>m.l+(dates.length<2?0:i/(dates.length-1)*pw),Y=v=>m.t+ph-(v/top)*ph;
  const svg=svgEl("svg",{viewBox:`0 0 ${W} ${H}`,width:W,height:H,class:"viz-svg",role:"img","aria-label":"Stock level per item over the last "+dates.length+" days"});
  host.appendChild(svg);
  for(const v of ticks){const y=Y(v);svgEl("line",{x1:m.l,x2:W-m.r,y1:y,y2:y,class:"viz-grid"},svg);const t=svgEl("text",{x:m.l-8,y:y+4,"text-anchor":"end",class:"viz-axis-text"},svg);t.textContent=fmt(v)}
  const step=Math.ceil(dates.length/Math.max(2,Math.min(6,Math.floor(pw/70))));
  dates.forEach((d,i)=>{if((i%step===0&&dates.length-1-i>=step*0.6)||i===dates.length-1){const t=svgEl("text",{x:X(i),y:H-8,"text-anchor":i===0?"start":i===dates.length-1?"end":"middle",class:"viz-axis-text"},svg);t.textContent=i===dates.length-1?"Today":shortDate(d)}});
  series.forEach((s,i)=>{svgEl("path",{d:s.values.map((v,j)=>`${j?"L":"M"}${X(j).toFixed(1)},${Y(v).toFixed(1)}`).join(""),fill:"none",stroke:VIZ_SERIES[i],"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"},svg)});
  // end dots (8px, 2px surface ring) + direct labels when <=4 series and they don't collide
  const ends=series.map((s,i)=>({i,y:Y(s.values.at(-1)),s})).sort((a,b)=>a.y-b.y);
  ends.forEach(e=>{svgEl("circle",{cx:X(dates.length-1),cy:e.y,r:4,fill:VIZ_SERIES[e.i],stroke:"#fff","stroke-width":2},svg);
    if(apart){const t=svgEl("text",{x:X(dates.length-1)+10,y:e.y+4,class:"viz-end-label"},svg);t.textContent=`${e.s.name} ${fmt(e.s.values.at(-1))}`}});
  const cross=svgEl("line",{y1:m.t,y2:m.t+ph,class:"viz-cross",visibility:"hidden"},svg);
  const hit=svgEl("rect",{x:m.l,y:m.t,width:pw,height:ph,fill:"transparent",tabindex:0},svg);
  let idx=dates.length-1;
  const showAt=(i,cx,cy)=>{idx=i;cross.setAttribute("x1",X(i));cross.setAttribute("x2",X(i));cross.setAttribute("visibility","visible");
    showTip(series.map((s,k)=>({value:`${fmt(s.values[i])} ${s.unit}`,label:s.name,color:VIZ_SERIES[k]})),i===dates.length-1?"Today":shortDate(dates[i]),cx,cy)};
  hit.addEventListener("pointermove",e=>{const r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*(W/r.width);showAt(Math.round(Math.min(1,Math.max(0,(x-m.l)/pw))*(dates.length-1)),e.clientX,e.clientY)});
  const leave=()=>{cross.setAttribute("visibility","hidden");hideTip()};
  hit.addEventListener("pointerleave",leave);hit.addEventListener("blur",leave);
  hit.addEventListener("focus",()=>{const r=svg.getBoundingClientRect();showAt(idx,r.left+X(idx)*(r.width/W),r.top+20)});
  hit.addEventListener("keydown",e=>{if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();const r=svg.getBoundingClientRect();showAt(Math.min(dates.length-1,Math.max(0,idx+(e.key==="ArrowLeft"?-1:1))),r.left+X(idx)*(r.width/W),r.top+20)}});
}

function dataTable(dates,series){
  const d=document.createElement("details");d.className="viz-table";
  const s=document.createElement("summary");s.textContent="Show data table";d.appendChild(s);
  const wrap=document.createElement("div");wrap.className="table-wrap";const t=document.createElement("table");t.className="table";
  const hr=document.createElement("tr");["Date",...series.map(x=>`${x.name} (${x.unit})`)].forEach(h=>{const th=document.createElement("th");th.textContent=h;hr.appendChild(th)});
  const thead=document.createElement("thead");thead.appendChild(hr);const tb=document.createElement("tbody");
  dates.slice().reverse().forEach((dt,ri)=>{const i=dates.length-1-ri;const tr=document.createElement("tr");[dt,...series.map(x=>fmt(x.values[i]))].forEach(v=>{const td=document.createElement("td");td.textContent=v;tr.appendChild(td)});tb.appendChild(tr)});
  t.append(thead,tb);wrap.appendChild(t);d.appendChild(wrap);return d;
}

async function renderStockCharts(host){
  if(!host)return;
  let h;try{h=await api("/stock/history?days=30")}catch(e){host.innerHTML=notice("Charts unavailable: "+e.message);return}
  if(!host.isConnected)return;
  const deliveryDays=()=>Math.min(365,Math.max(1,Number($("#f-delivery")?.value)||14));
  host.innerHTML=`${section("Stock at a glance","Charts update from the supply register and stock movements.")}
    ${h.synthetic?notice("Synthetic demo data: the 30-day history is generated for demonstration, not real stock records.",""):""}
    <div class="viz-grid2"><div class="card viz-card"><div class="viz-head"><h3>Days of supply left</h3><p>On hand ÷ average daily use. Dashed line: days until next delivery.</p></div><div id="viz-days" class="viz-host"></div></div>
    <div class="card viz-card"><div class="viz-head"><h3>On hand vs minimum</h3><p>Bar: quantity on hand. Tick: minimum stock level.</p></div><div id="viz-onhand" class="viz-host"></div></div></div>
    <div class="card viz-card"><div class="viz-head"><h3>Stock level, last 30 days</h3><p>Closing quantity per day, from the movement log. Hover or use arrow keys for values.</p></div><div id="viz-line" class="viz-host"></div><div id="viz-table"></div></div>`;
  if(!h.series.length){host.querySelector(".viz-grid2").innerHTML=empty("Add supply items to see charts");$("#viz-line").innerHTML="";return}
  const drawDays=()=>{const rows=h.series.map(s=>({name:s.name,value:s.daily_usage>0?s.quantity/s.daily_usage:0,unit:"days",flag:s.daily_usage>0&&s.quantity/s.daily_usage<deliveryDays()?"Runs out before delivery":s.daily_usage>0?"":"No daily use entered"}));
    barChart($("#viz-days"),{rows,max:Math.max(...rows.map(r=>r.value)),unitOf:()=>"days",refValue:deliveryDays(),refLabel:`Delivery in ${deliveryDays()} d`})};
  const shown=h.series.slice(0,8);
  const draw=()=>{if(!host.isConnected){removeEventListener("resize",onResize);return}
    drawDays();
    barChart($("#viz-onhand"),{rows:h.series.map(s=>({name:s.name,value:s.quantity,unit:s.unit,tick:s.minimum,flag:s.quantity<=s.minimum?"At or below minimum":""})),max:Math.max(...h.series.map(s=>Math.max(s.quantity,s.minimum))),unitOf:r=>r.unit,tickLabel:"Minimum"});
    lineChart($("#viz-line"),{dates:h.dates,series:shown});};
  let raf;const onResize=()=>{cancelAnimationFrame(raf);raf=requestAnimationFrame(draw)};
  addEventListener("resize",onResize);
  draw();
  $("#viz-table").appendChild(dataTable(h.dates,h.series));
  if(h.series.length>8){const n=document.createElement("p");n.className="small muted";n.textContent=`Showing the first 8 items; ${h.series.length-8} more are in the data table.`;$("#viz-line").appendChild(n)}
  $("#f-delivery")?.addEventListener("input",drawDays);
}
