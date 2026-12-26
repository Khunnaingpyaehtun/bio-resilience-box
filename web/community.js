"use strict";
/* Community Health Awareness & Self-Reporting module.
   Public portal (no sign-in) + staff "Community reports" inbox.
   Health data in a draft is kept in memory only: no localStorage, cookies or IndexedDB. */
icons.inbox='<path d="M4 13h4l2 3h4l2-3h4"/><path d="M5 5h14l2 8v5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-5z"/>';
icons.help='<circle cx="12" cy="12" r="9"/><path d="M9.6 9.3a2.5 2.5 0 1 1 3.4 2.3c-.6.3-1 .8-1 1.5v.4M12 17h.01"/>';
icons.home='<path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/>';

const portal={tab:"home",lang:"mm",content:null,options:null,help:null,draft:null,pending:null,sending:false,receipt:null,status:""};
const T={
  mm:{hub:"ကျန်းမာရေးစင်တာ",home:"ပင်မစာမျက်နှာ",awareness:"ကျန်းမာရေးအသိပညာ",report:"ကျန်းမာရေးအခြေအနေ တင်ပြရန်",help:"အကူအညီ",
      contact:"ကျန်းမာရေးဝန်ထမ်းထံ ဆက်သွယ်ရန်",connected:"ဆာဗာချိတ်ဆက်ထားသည်",staff:"ဝန်ထမ်း ဝင်ရန်",readMore:"ဆက်ဖတ်ရန်",
      draft:"မူကြမ်း — ဒေသတွင်း ကျန်းမာရေးဝန်ထမ်း မစစ်ဆေးရသေးပါ",sources:"ကိုးကား",version:"ဗားရှင်း",
      reportingFor:"မည်သူ့အတွက် တင်ပြမည်နည်း",ageGroup:"အသက်အုပ်စု (ရွေးချယ်နိုင်)",concerns:"ခံစားနေရသော အခြေအနေများ (တစ်ခုထက်ပို ရွေးနိုင်)",
      onset:"စတင်ခံစားရသည့်အချိန်",severity:"ခံစားရသည့် ပြင်းအား (ကိုယ်တိုင်ခံစားချက်)",urgent:"အရေးပေါ်ဟု စိုးရိမ်ပါသလား",
      addReading:"တိုင်းတာထားသောအချက်အလက် ထည့်ရန်",hideReading:"တိုင်းတာချက် ဖယ်ရန်",message:"ထပ်ပြောချင်သည့် အချက် (ရွေးချယ်နိုင်)",
      placeholder:"ဒီမနက်ကတည်းက ခေါင်းမူးနေပါတယ်။ ထပ်ပြီးရှင်းပြချင်တာရှိရင် ဒီနေရာမှာ ရေးနိုင်ပါတယ်။",clinicRef:"ဆေးခန်းမှပေးသော ကုဒ် (သိလျှင်)",
      permission:"ခွင့်ပြုချက်",ready:"အချက်အလက်များကို စစ်ဆေးပြီး တင်ပြရန်",sending:"တင်ပြချက်ပို့နေပါသည်…",
      saved:"တင်ပြချက်ကို စနစ်တွင် သိမ်းဆည်းပြီးပါပြီ။ ကျန်းမာရေးဝန်ထမ်း စစ်ဆေးရန် ကျန်ရှိပါသည်။",dup:"ယခင်တင်ပြချက်ကို သိမ်းဆည်းထားပြီးဖြစ်ပါသည်။",
      offline:"တင်ပြချက်ကို သိမ်းဆည်းပြီးကြောင်း အတည်မပြုနိုင်သေးပါ။ Wi-Fi ပြန်ချိတ်ပြီး ထပ်ကြိုးစားပါ။",invalid:"လိုအပ်သော အချက်အလက်များကို ပြန်လည်စစ်ဆေးပါ။",
      declined:"တင်ပြချက်မပို့ပါ။ ကျန်းမာရေးဝန်ထမ်းထံ တိုက်ရိုက်အကူအညီရယူနိုင်ပါသည်။",reference:"တင်ပြချက် ရည်ညွှန်းကုဒ်",
      receiptNote:"ဤကုဒ်သည် သိမ်းဆည်းပြီးကြောင်း ပြသခြင်းသာဖြစ်ပြီး ဝန်ထမ်း လက်ခံပြီး သို့မဟုတ် အရေးပေါ်အကူအညီ စေလွှတ်ပြီးဟု မဆိုလိုပါ။ လိုအပ်ပါက ကျန်းမာရေးဝန်ထမ်းထံ တိုက်ရိုက်သွားပါ။",
      newReport:"နောက်ထပ် တင်ပြချက်",retry:"ထပ်ကြိုးစားရန်",unsure:"မသိပါက ကျော်နိုင်ပါသည်။",
      systolic:"အပေါ်သွေးပေါင် (mmHg)",diastolic:"အောက်သွေးပေါင် (mmHg)",temperature:"ကိုယ်အပူချိန် (°C)",pulse:"နှလုံးခုန်နှုန်း (မိနစ်)",measuredAt:"တိုင်းသည့်အချိန်",source:"တိုင်းသူ",
      noContact:"ဆက်သွယ်ရန်",privacy:"ကိုယ်ရေးလုံခြုံမှု",otherHint:"\"အခြား\" ကိုရွေးပါက အောက်တွင် ရှင်းပြပေးပါ။",bpHint:"သွေးပေါင်ချိန် တိုင်းထားပါက နှစ်ခုလုံး ထည့်ပါ။ မတိုင်ရသေးပါက ကွက်လပ်ထားခဲ့နိုင်ပါသည်။",
      dupWarn:"ယခင်တင်ပြချက် သိမ်းပြီး ဖြစ်နိုင်ပါသည်။ ထပ်ပို့ပါက တင်ပြချက် နှစ်ခု ဖြစ်နိုင်ပါသည်။ ဆက်ပို့မလား?",leave:"မပို့ရသေးသော တင်ပြချက် ရှိပါသည်။"},
  en:{hub:"Health Hub",home:"Home",awareness:"Health awareness",report:"Report a health concern",help:"Help",
      contact:"How to contact a health worker",connected:"Local server connected",staff:"Staff sign in",readMore:"Read more",
      draft:"Draft — not yet reviewed by local health workers",sources:"Sources",version:"Version",
      reportingFor:"Who is this report for?",ageGroup:"Age group (optional)",concerns:"Health concerns (choose any)",
      onset:"When did it start?",severity:"How severe does it feel? (your own view)",urgent:"Are you worried this is urgent?",
      addReading:"Add a measured reading",hideReading:"Remove measured reading",message:"Anything else to add (optional)",
      placeholder:"I have felt dizzy since this morning. You can explain more here.",clinicRef:"Clinic reference code (if you have one)",
      permission:"Permission",ready:"Check your answers, then send",sending:"Sending report…",
      saved:"Your report is saved in the system. A health worker still needs to review it.",dup:"Your earlier report was already saved.",
      offline:"We could not confirm the report was saved. Reconnect to the Wi-Fi and try again.",invalid:"Please check the required information.",
      declined:"The report was not sent. You can get help from a health worker in person.",reference:"Report reference",
      receiptNote:"This code only shows the report was stored. It does not mean staff have seen it or that emergency help is on the way. Seek a health worker in person if you need to.",
      newReport:"Start a new report",retry:"Try again",unsure:"Skip it if you are not sure.",
      systolic:"Upper BP (mmHg)",diastolic:"Lower BP (mmHg)",temperature:"Temperature (°C)",pulse:"Pulse (beats/min)",measuredAt:"Measured at",source:"Measured by",
      noContact:"Contacts",privacy:"Privacy",otherHint:"If you choose \"Other\", please describe it below.",bpHint:"If you have a BP reading, enter both numbers. Leave blank if you have none.",
      dupWarn:"Your earlier report may already be saved. Sending again could create a duplicate. Send anyway?",leave:"You have an unsent report."}
};
const L=k=>(T[portal.lang]||{})[k]||T.en[k]||k;
const pick=o=>o?(o[portal.lang]??o.en):"";

function clearPortalSession(){portal.draft=null;portal.receipt=null;portal.pending=null;portal.status="";portal.sending=false}
function uuid4(){ // crypto.randomUUID is unavailable over plain HTTP on a LAN address
  const b=crypto.getRandomValues(new Uint8Array(16));b[6]=(b[6]&15)|64;b[8]=(b[8]&63)|128;
  const h=[...b].map(x=>x.toString(16).padStart(2,"0")).join("");
  return `${h.slice(0,8)}-${h.slice(8,12)}-${h.slice(12,16)}-${h.slice(16,20)}-${h.slice(20)}`;
}
async function publicGet(url){const r=await fetch("/api"+url,{cache:"no-store"});if(!r.ok)throw new Error("Local server not reachable");return r.json()}
async function loadPortal(){
  if(!portal.content||!portal.options||!portal.help){
    [portal.content,portal.options,portal.help]=await Promise.all([publicGet("/community/awareness"),publicGet("/community/report-options"),publicGet("/community/help")]);
  }
}
const draftDirty=()=>!!portal.draft&&!portal.receipt&&JSON.stringify(portal.draft.values||{})!=="{}";
window.addEventListener("beforeunload",e=>{if(draftDirty()){e.preventDefault();e.returnValue=""}});

async function communityPortal(tab=portal.tab){
  state.page="community";portal.tab=tab;
  const tabs=[["home","home"],["awareness","book"],["report","inbox"],["help","help"]];
  app.innerHTML=`<div class="public-view portal" lang="${(LANGS.find(l=>l[0]===portal.lang)||LANGS[0])[3]}"><header class="topbar">${brand()}<div class="right">
    ${state.online?`<span class="badge ok">${E(L("connected"))}</span>`:""}
    ${langMenu(portal.lang)}
    ${btn(L("staff"),"cp-staff-login","log","ghost")}</div></header>
    <nav class="portal-nav" aria-label="${E(L("hub"))}">${tabs.map(([id,ic])=>`<button class="nav-button ${portal.tab===id?"active":""}" type="button" data-action="cp-tab" data-id="${id}" ${portal.tab===id?'aria-current="page"':""}>${icon(ic)}<span>${E(L(id))}</span></button>`).join("")}</nav>
    <main class="main" id="main"><div class="loading">…</div></main></div>`;
  const m=$("#main");
  try{await loadPortal()}catch(e){m.innerHTML=notice(L("offline"),"danger");return}
  if(tab==="home")portalHome(m);
  if(tab==="awareness")portalAwareness(m);
  if(tab==="report")portalReport(m);
  if(tab==="help")portalHelp(m);
}
function urgentBanner(){return `<div class="notice danger" role="note">${icon("alert")}<span>${E(pick(portal.help.urgent_banner))}</span></div>`}
function portalHome(m){
  m.innerHTML=`<div class="heading-copy"><h1>${E(L("hub"))}</h1><p>${E(pick(portal.help.privacy))}</p></div>${urgentBanner()}
  <div class="portal-actions">
    <button class="tile portal-primary" type="button" data-action="cp-tab" data-id="report"><span class="tile-icon rose">${icon("inbox")}</span><span><h3>${E(L("report"))}</h3></span></button>
    <button class="tile" type="button" data-action="cp-tab" data-id="awareness"><span class="tile-icon blue">${icon("book")}</span><span><h3>${E(L("awareness"))}</h3></span></button>
    <button class="tile" type="button" data-action="cp-tab" data-id="help"><span class="tile-icon">${icon("help")}</span><span><h3>${E(L("contact"))}</h3></span></button>
  </div>${demoNotice()}`;
}
function portalAwareness(m){
  const c=portal.content;
  m.innerHTML=`<div class="heading-copy"><h1>${E(L("awareness"))}</h1></div>
  <div class="row">${badge(c.status==="draft"?L("draft"):"Reviewed",c.status==="draft"?"warn":"ok")}<small>${E(L("version"))} ${E(c.version)}${c.review_date?" · "+E(c.review_date):""}</small></div>
  <div class="tiles">${c.articles.map(a=>`<article class="card media-card"><span class="tile-icon ${E(a.color)}">${icon(a.icon)}</span><h3>${E(pick(a.title))}</h3><p>${E(pick(a.summary))}</p>${btn(L("readMore"),"cp-article","book","",`data-id="${E(a.id)}"`)}</article>`).join("")}</div>`;
}
function portalArticle(id){
  const a=portal.content.articles.find(x=>x.id===id);if(!a)return;
  openModal(pick(a.title),`<div class="row"><span class="tile-icon ${E(a.color)}">${icon(a.icon)}</span>${badge(L("draft"),"warn")}</div>
   <ul class="portal-points">${pick(a.points).map(p=>`<li>${E(p)}</li>`).join("")}</ul>${a.note?notice(pick(a.note),"info"):""}
   ${btn(pick(a.cta),"cp-report-from-article","inbox","primary")}
   <div class="divider"></div><small>${E(L("sources"))}: ${a.sources.map(s=>`[${E(s.id)}] ${E(s.title)}`).join("; ")}</small>`);
}
function portalHelp(m){
  const h=portal.help;
  m.innerHTML=`<div class="heading-copy"><h1>${E(L("help"))}</h1></div>${urgentBanner()}
  <section class="card vstack"><h2>${E(L("contact"))}</h2>${h.configured?h.contacts.map(c=>`<div class="list-row"><div class="list-item-main"><strong>${E(pick(c.name)||c.name)}</strong><small>${E(pick(c.details)||c.details||"")}</small><small>${E(pick(c.hours)||c.hours||"")}</small></div></div>`).join(""):notice(pick(h.fallback),"")}</section>
  <section class="card vstack"><h2>${E(L("privacy"))}</h2><p class="small">${E(pick(h.privacy))}</p></section>`;
}

/* ---------- Report form ---------- */
const opt=k=>portal.options.fields[k];
function radios(name,label,list,val,hint=""){
  return `<fieldset class="field full portal-fieldset"><legend>${E(label)}</legend>${hint?`<small>${E(hint)}</small>`:""}<div class="chip-row">${list.map(o=>`<label class="chip"><input type="radio" name="${name}" value="${E(o.value)}" ${val===o.value?"checked":""}><span>${E(pick(o))}</span></label>`).join("")}</div></fieldset>`;
}
function portalReport(m){
  if(portal.receipt){return portalReceipt(m)}
  if(!portal.draft)portal.draft={request_id:uuid4(),values:{},showReading:false};
  const v=portal.draft.values,o=portal.options,concerns=new Set(v.concerns||[]);
  m.innerHTML=`<div class="heading-copy"><h1>${E(L("report"))}</h1></div>${urgentBanner()}${notice(pick(portal.help.privacy),"info")}
  <form id="cp-form" class="card vstack" novalidate>
    ${radios("reporting_for",L("reportingFor")+" *",opt("reporting_for"),v.reporting_for)}
    <div class="field full"><label for="cp-age">${E(L("ageGroup"))}</label><select id="cp-age" name="age_group"><option value="">—</option>${opt("age_group").map(x=>`<option value="${E(x.value)}" ${v.age_group===x.value?"selected":""}>${E(pick(x))}</option>`).join("")}</select></div>
    <fieldset class="field full portal-fieldset"><legend>${E(L("concerns"))} *</legend><small>${E(L("otherHint"))}</small>
      ${o.groups.map(g=>`<div class="concern-group"><h3>${E(pick(g))}</h3><div class="chip-row">${g.options.map(x=>`<label class="chip"><input type="checkbox" name="concerns" value="${E(x.value)}" ${concerns.has(x.value)?"checked":""}><span>${E(pick(x))}</span></label>`).join("")}</div></div>`).join("")}
    </fieldset>
    ${radios("onset",L("onset"),opt("onset"),v.onset,L("unsure"))}
    ${radios("perceived_severity",L("severity"),opt("perceived_severity"),v.perceived_severity,L("unsure"))}
    ${radios("urgent_concern",L("urgent"),opt("urgent_concern"),v.urgent_concern,L("unsure"))}
    <div id="cp-urgent" role="alert"></div>
    <div class="field full">${btn(portal.draft.showReading?L("hideReading"):L("addReading"),"cp-toggle-reading","thermometer","",'aria-expanded="'+(portal.draft.showReading?"true":"false")+'"')}</div>
    ${portal.draft.showReading?`<div class="form-grid" id="cp-reading"><p class="small muted field full">${E(L("bpHint"))}</p>
      ${[["systolic",1,400,1],["diastolic",1,300,1],["temperature",25,45,0.1],["pulse",1,300,1]].map(([k,min,max,step])=>`<div class="field"><label for="cp-${k}">${E(L(k))}</label><input id="cp-${k}" name="${k}" type="number" inputmode="decimal" min="${min}" max="${max}" step="${step}" value="${E(v[k]??"")}"></div>`).join("")}
      <div class="field"><label for="cp-measured">${E(L("measuredAt"))}</label><input id="cp-measured" name="measured_at" type="datetime-local" value="${E(v.measured_at??"")}"></div>
      <div class="field"><label for="cp-source">${E(L("source"))}</label><select id="cp-source" name="source"><option value="">—</option>${opt("measurement_source").map(x=>`<option value="${E(x.value)}" ${v.source===x.value?"selected":""}>${E(pick(x))}</option>`).join("")}</select></div></div>`:""}
    <div class="field full"><label for="cp-message">${E(L("message"))}</label><textarea id="cp-message" name="extra_message" rows="3" maxlength="${o.message_max}" placeholder="${E(L("placeholder"))}">${E(v.extra_message??"")}</textarea><small id="cp-count" aria-live="polite"></small></div>
    <div class="field full"><label for="cp-ref">${E(L("clinicRef"))}</label><input id="cp-ref" name="clinic_reference" maxlength="40" autocomplete="off" value="${E(v.clinic_reference??"")}"></div>
    <fieldset class="field full portal-fieldset"><legend>${E(L("permission"))} *</legend><label class="checkbox-line"><input type="checkbox" name="permission_to_share" value="yes" ${v.permission_to_share?"checked":""}><span>${E(pick(o.permission))}</span></label></fieldset>
    <div class="portal-submit"><div class="form-message" id="cp-status" role="status" aria-live="polite">${E(portal.status||L("ready"))}</div><button type="submit" class="btn primary" ${portal.sending?"disabled":""}>${icon("upload")}${E(L("report"))}</button></div>
  </form>`;
  const f=$("#cp-form");
  const sync=()=>{const fd=new FormData(f),vals={};for(const [k,val] of fd.entries()){if(k==="concerns")(vals.concerns=vals.concerns||[]).push(val);else if(val!=="")vals[k]=k==="permission_to_share"?true:val}portal.draft.values=vals;refresh()};
  const refresh=()=>{
    const vals=portal.draft.values;
    $("#cp-count").textContent=`${[...(vals.extra_message||"")].length} / ${o.message_max}`;
    $("#cp-urgent").innerHTML=vals.urgent_concern==="yes"?`<div class="notice danger">${icon("alert")}<div><strong>${E(pick(o.urgent_notice))}</strong><ul>${pick(o.urgent_examples).map(x=>`<li>${E(x)}</li>`).join("")}</ul></div></div>`:"";
    const bp=(vals.concerns||[]).some(c=>c.startsWith("BP_"));
    if(bp&&!portal.draft.showReading&&!portal.draft.autoOpened){portal.draft.autoOpened=true;portal.draft.showReading=true;portalReport(m)}
  };
  f.addEventListener("input",sync);f.addEventListener("change",sync);refresh();
  f.addEventListener("submit",e=>{e.preventDefault();sync();submitReport()});
}
function buildPayload(){
  const v=portal.draft.values;
  const num=k=>v[k]===undefined||v[k]===""?null:Number(v[k]);
  let measurements=null;
  if(portal.draft.showReading&&["systolic","diastolic","temperature","pulse","measured_at","source"].some(k=>v[k]!==undefined)){
    let at=null;if(v.measured_at){const d=new Date(v.measured_at);if(!isNaN(d))at=d.toISOString()}
    measurements={systolic:num("systolic"),diastolic:num("diastolic"),temperature:num("temperature"),pulse:num("pulse"),measured_at:at,source:v.source||null};
  }
  return {reporting_for:v.reporting_for||null,age_group:v.age_group||null,concerns:v.concerns||[],onset:v.onset||null,perceived_severity:v.perceived_severity||null,
    urgent_concern:v.urgent_concern||null,measurements,extra_message:(v.extra_message||"").trim(),clinic_reference:(v.clinic_reference||"").trim()||null,
    permission_to_share:v.permission_to_share===true,permission_notice_version:portal.options.permission.version};
}
function setStatus(text,bad=false){portal.status=text;const s=$("#cp-status");if(s){s.textContent=text;s.classList.toggle("error",bad)}}
function localCheck(p){
  if(!p.reporting_for)return L("invalid");
  if(!p.extra_message&&(!p.concerns.length||(p.concerns.length===1&&p.concerns[0]==="OTHER")))return L("invalid");
  const m=p.measurements;
  if(m){if((m.systolic===null)!==(m.diastolic===null))return L("bpHint");for(const k of ["systolic","diastolic","temperature","pulse"])if(m[k]!==null&&!Number.isFinite(m[k]))return L("invalid")}
  return "";
}
async function submitReport(){
  if(portal.sending)return;
  const payload=buildPayload();
  if(!payload.permission_to_share){setStatus(L("declined"),true);return}
  const problem=localCheck(payload);if(problem){setStatus(problem,true);return}
  const key=JSON.stringify(payload);
  if(portal.pending&&portal.pending.key!==key){ // earlier attempt had an unknown outcome and the user edited the form
    if(!window.confirm(L("dupWarn")))return;
    portal.draft.request_id=uuid4();
  }
  const body={request_id:portal.draft.request_id,...payload};
  portal.pending={key};portal.sending=true;setStatus(L("sending"));
  const b=$("#cp-form button[type=submit]");if(b)b.disabled=true;
  let r;
  try{
    const ctl=new AbortController();const timer=setTimeout(()=>ctl.abort(),15000);
    r=await fetch("/api/community/health-reports",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body),cache:"no-store",signal:ctl.signal});
    clearTimeout(timer);
  }catch{portal.sending=false;if(b)b.disabled=false;setStatus(L("offline"),true);return}
  portal.sending=false;if(b)b.disabled=false;
  const d=await r.json().catch(()=>({}));
  if(r.status===201||r.status===200){portal.receipt={ref:d.report_reference,duplicate:r.status===200};portal.draft=null;portal.pending=null;portal.status="";portalReceipt($("#main"));return}
  if(r.status===409){portal.pending=null;portal.draft.request_id=uuid4();setStatus(typeof d.detail==="string"?d.detail:L("invalid"),true);return}
  if(r.status>=400&&r.status<500){portal.pending=null;setStatus(r.status===422?L("invalid"):(typeof d.detail==="string"?d.detail:L("invalid")),true);return}
  setStatus(L("offline"),true); // 5xx: outcome unknown, keep the same request_id for retry
}
function portalReceipt(m){
  const rc=portal.receipt;
  m.innerHTML=`<section class="card vstack portal-receipt">${icon("check")}<h1>${E(rc.duplicate?L("dup"):L("saved"))}</h1>
   <div><small>${E(L("reference"))}</small><div class="receipt-code">${E(rc.ref)}</div></div>
   <p class="small">${E(L("receiptNote"))}</p>${urgentBanner()}<div class="row">${btn(L("newReport"),"cp-new-report","plus","primary")}${btn(L("awareness"),"cp-tab","book","",'data-id="awareness"')}</div></section>`;
}

/* ---------- Staff inbox ---------- */
const STATUS_LABEL={NEW:"New",IN_REVIEW:"In review",FOLLOW_UP_PLANNED:"Follow-up planned",CLOSED:"Closed"};
const STATUS_NEXT={NEW:["NEW","IN_REVIEW"],IN_REVIEW:["IN_REVIEW","FOLLOW_UP_PLANNED","CLOSED"],FOLLOW_UP_PLANNED:["FOLLOW_UP_PLANNED","IN_REVIEW","CLOSED"],CLOSED:["CLOSED","IN_REVIEW"]};
const statusClass=s=>s==="NEW"?"warn":s==="CLOSED"?"":"info";
const reportFilter={status:"",group:""};
function codeLabel(code){for(const g of portal.options.groups)for(const o of g.options)if(o.value===code)return o.en;return code}
function fieldLabel(k,v){const o=(portal.options.fields[k]||[]).find(x=>x.value===v);return o?o.en:(v??"—")}
async function reportsPage(t){
  if(!portal.options)portal.options=await publicGet("/community/report-options");
  const q=new URLSearchParams();if(reportFilter.status)q.set("status",reportFilter.status);if(reportFilter.group)q.set("group",reportFilter.group);
  const d=await api("/staff/health-reports?"+q);state.cache.reports=d.items;
  t.innerHTML=pageHeader("Community reports","Self-reported concerns from the public Health Hub. Unverified until a clinician reviews them.")+
  notice("Reports are unverified observations, not diagnoses. No automatic triage. Follow the local clinical response workflow for anything urgent.","info")+
  `<div class="metrics">${metric("New reports",d.new_count,"inbox","Unreviewed")}${metric("Shown",d.total,"book","Matching the filters")}</div>
  <section class="card">${section("Report inbox","Newest first")}<div class="row">
   <div class="field"><label for="cr-status">Status</label><select id="cr-status"><option value="">All</option>${Object.entries(STATUS_LABEL).map(([k,v])=>`<option value="${k}" ${reportFilter.status===k?"selected":""}>${v}</option>`).join("")}</select></div>
   <div class="field"><label for="cr-group">Concern group</label><select id="cr-group"><option value="">All</option>${portal.options.groups.map(g=>`<option value="${E(g.id)}" ${reportFilter.group===g.id?"selected":""}>${E(g.en)}</option>`).join("")}</select></div></div>
  ${d.items.length?table(["Reference","Submitted","Concerns","Severity","Status",""],d.items.map(r=>`<tr><td><strong>${E(r.report_reference)}</strong>${r.urgent_concern==="yes"?" "+badge("Urgent concern (self-reported)","danger"):""}</td><td>${E(new Date(r.submitted_at).toLocaleString(uiLocale()))}</td><td>${E(r.concerns.map(codeLabel).join(", ")||"—")}</td><td>${E(fieldLabel("perceived_severity",r.perceived_severity))}</td><td>${badge(STATUS_LABEL[r.status],statusClass(r.status))}</td><td>${btn("Open","cr-open","arrow","ghost",`data-id="${E(r.id)}"`)}</td></tr>`).join("")):empty("No reports match these filters")}</section>`;
  $("#cr-status").addEventListener("change",e=>{reportFilter.status=e.target.value;show("reports")});
  $("#cr-group").addEventListener("change",e=>{reportFilter.group=e.target.value;show("reports")});
}
async function reportDetail(id){
  const [r,patients]=await Promise.all([api("/staff/health-reports/"+id),load("patients")]);
  const o=r.data.original,rv=r.data.review,m=o.measurements;
  const linked=patients.find(p=>p.id===rv.linked_patient_id);
  const kv=(k,v)=>`<div class="pill-stat"><small>${E(k)}</small><div>${E(v??"—")}</div></div>`;
  openModal("Report "+r.data.report_reference,`${badge(STATUS_LABEL[rv.status],statusClass(rv.status))} ${badge("Self-reported · unverified","warn")}
   <div class="subgrid">${kv("Submitted",new Date(o.submitted_at).toLocaleString(uiLocale()))}${kv("Reporting for",fieldLabel("reporting_for",o.reporting_for))}${kv("Age group",o.age_group)}${kv("Onset",fieldLabel("onset",o.onset))}${kv("Perceived severity",fieldLabel("perceived_severity",o.perceived_severity))}${kv("Urgent concern",fieldLabel("urgent_concern",o.urgent_concern))}</div>
   <h3>Concerns</h3><p>${E(o.concerns.map(codeLabel).join(", ")||"—")}</p>
   ${m?`<h3>Reported measurements (not validated)</h3><p class="small">BP ${E(m.systolic??"—")}/${E(m.diastolic??"—")} mmHg · Temp ${E(m.temperature??"—")} °C · Pulse ${E(m.pulse??"—")} · Source ${E(fieldLabel("measurement_source",m.source))} · Time ${E(m.measured_at?new Date(m.measured_at).toLocaleString(uiLocale()):"unknown")}</p>`:""}
   <h3>Message</h3><p class="text-wrap">${E(o.extra_message||"—")}</p>
   ${o.clinic_reference?`<p class="small">Clinic reference (unverified clue, not an identity match): <strong>${E(o.clinic_reference)}</strong></p>`:""}
   <div class="divider"></div>
   <form id="cr-review" class="form-grid">${select("status","Review status",STATUS_NEXT[rv.status].map(s=>[s,STATUS_LABEL[s]]),rv.status)}${field("follow_up_date","Follow-up date","date",rv.follow_up_date||"")}${textarea("staff_notes","Staff notes (required to close)",rv.staff_notes)}<div class="field full"><button class="btn primary" type="submit">Save review</button><div class="form-message" role="alert"></div></div></form>
   <div class="divider"></div><h3>Patient link</h3><p class="small muted">Link manually after verifying identity. Reports are never matched automatically.</p>
   ${linked?`<p>Linked to <strong>${E(linked.data.alias)}</strong>${rv.linked_visit_id?" · visit created":""}</p>`:"<p class='small'>Not linked.</p>"}
   <form id="cr-link" class="row"><div class="field"><label for="cr-patient">Patient</label><select id="cr-patient"><option value="">— Unlinked —</option>${patients.map(p=>`<option value="${E(p.id)}" ${p.id===rv.linked_patient_id?"selected":""}>${E(p.data.alias)}</option>`).join("")}</select></div><button class="btn" type="submit" ${rv.linked_visit_id?"disabled":""}>Save link</button></form>
   ${linked&&!rv.linked_visit_id?`<form id="cr-visit" class="row"><div class="field"><label for="cr-vdate">Visit date</label><input id="cr-vdate" type="date" required value="${today()}"></div><div class="field"><label for="cr-vnotes">Reviewed notes</label><input id="cr-vnotes" maxlength="2500"></div><button class="btn" type="submit">Create visit from report</button></form>`:""}`);
  const after=async(msg)=>{toast(msg);modal.close();await show("reports");};
  const run=async(f,fn)=>{const b=f.querySelector("button[type=submit]");b.disabled=true;try{await fn()}catch(e){toast(e.message,true);b.disabled=false}};
  $("#cr-review").addEventListener("submit",e=>{e.preventDefault();const fd=Object.fromEntries(new FormData(e.target));
    run(e.target,async()=>{await api(`/staff/health-reports/${id}/review`,{method:"PATCH",body:JSON.stringify({revision:r.revision,status:fd.status,staff_notes:fd.staff_notes||"",follow_up_date:fd.follow_up_date||null})});await after("Review saved")})});
  $("#cr-link").addEventListener("submit",e=>{e.preventDefault();
    run(e.target,async()=>{await api(`/staff/health-reports/${id}/link`,{method:"POST",body:JSON.stringify({revision:r.revision,patient_id:$("#cr-patient").value||null})});await after("Link saved")})});
  $("#cr-visit")?.addEventListener("submit",e=>{e.preventDefault();
    run(e.target,async()=>{await api(`/staff/health-reports/${id}/create-visit`,{method:"POST",body:JSON.stringify({revision:r.revision,date:$("#cr-vdate").value,notes:$("#cr-vnotes").value})});await after("Visit created (self-reported, unverified)")})});
}

document.addEventListener("click",async e=>{
  const el=e.target.closest("[data-action]");if(!el)return;const a=el.dataset.action,id=el.dataset.id;
  if(!a.startsWith("cp-")&&!a.startsWith("cr-"))return;
  try{
    if(a==="cp-tab"){if(modal.open)modal.close();if(id!=="report"){portal.receipt=null}await communityPortal(id)}
    else if(a==="cp-staff-login"){if(draftDirty()&&!window.confirm(L("leave")))return;clearPortalSession();showLogin()}
    else if(a==="cp-lang-mm"||a==="cp-lang-en"){portal.lang=a==="cp-lang-mm"?"mm":"en";await communityPortal(portal.tab)}
    else if(a==="cp-article")portalArticle(id);
    else if(a==="cp-report-from-article"){modal.close();await communityPortal("report")}
    else if(a==="cp-toggle-reading"){portal.draft.showReading=!portal.draft.showReading;portal.draft.autoOpened=true;portalReport($("#main"))}
    else if(a==="cp-new-report"){portal.receipt=null;portal.draft=null;portal.status="";portalReport($("#main"))}
    else if(a==="cr-open")await reportDetail(id);
  }catch(err){toast(err.message,true)}
});

/* ---------- Patient role: own record only ---------- */
async function myHealthPage(t){
  const d=await api("/me/history");
  t.innerHTML=pageHeader("My health record","Your own visits as recorded by health staff. Read-only.")+
  notice("If anything looks wrong, or you feel unwell, speak to a health worker in person. This page is not an emergency service.","info")+
  `<section class="card vstack"><div class="subgrid"><div class="pill-stat"><small>Name / code</small><strong>${E(d.alias)}</strong></div><div class="pill-stat"><small>Next follow-up</small><strong>${E(dateStr(d.follow_up))}</strong></div></div><small class="muted">Age group: ${E(d.age_group)}</small></section>
  <section class="card">${section("Visit history",d.visits.length+" visit(s)")}${d.visits.length?d.visits.map(v=>`<div class="card vstack"><div class="row between"><strong>${E(v.date)}</strong><small>Follow-up: ${E(dateStr(v.follow_up))}</small></div><div><small>Symptoms recorded</small><p class="text-wrap">${E(v.symptoms||"—")}</p></div><div><small>Measurements recorded</small><p class="text-wrap">${E(v.vitals||"—")}</p></div></div>`).join(""):empty("No visits recorded yet")}</section>
  <section class="card row between"><div><h2>Wellness library</h2><p class="small muted">Health information you can read any time.</p></div>${btn("Open library","go-wellness","book","")}</section>`;
}
async function patientLoginSection(id){
  const box=$("#pt-login");if(!box)return;
  const render=async()=>{
    const a=await api(`/patients/${id}/account`);if(!box.isConnected)return;
    box.innerHTML=`<h3>Patient login</h3>${a.username?`<div class="row between"><span>Login: <strong>${E(a.username)}</strong> · can see own visits and the wellness library</span>${btn("Remove login","cr-remove-login","close","ghost",`data-id="${id}"`)}</div>`:
      `<p class="small muted">Optional. Give the patient their own read-only login. Share the password in person.</p><form id="pt-login-form" class="row"><div class="field"><label for="pt-user">Username</label><input id="pt-user" required maxlength="40" pattern="[A-Za-z0-9_.\\-]{2,40}" autocomplete="off"></div><div class="field"><label for="pt-pass">Temporary password (12+)</label><input id="pt-pass" type="password" required minlength="12" maxlength="256" autocomplete="new-password"></div><button class="btn" type="submit">Create login</button></form>`}`;
    $("#pt-login-form")?.addEventListener("submit",async e=>{e.preventDefault();const b=e.target.querySelector("button");b.disabled=true;
      try{await api(`/patients/${id}/account`,{method:"POST",body:JSON.stringify({username:$("#pt-user").value,password:$("#pt-pass").value})});toast("Patient login created");await render()}catch(err){toast(err.message,true);b.disabled=false}});
  };
  box.__render=render;
  try{await render()}catch(e){box.innerHTML=""}
}
document.addEventListener("click",async e=>{
  const el=e.target.closest('[data-action="cr-remove-login"]');if(!el)return;
  if(!window.confirm("Remove this patient's login? They will be signed out."))return;
  try{await api(`/patients/${el.dataset.id}/account`,{method:"DELETE"});toast("Patient login removed");await $("#pt-login")?.__render?.()}catch(err){toast(err.message,true)}
});
