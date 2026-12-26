"use strict";
/* Health awareness flashcards for the Wellness Library: one card at a time, as a carousel.
   Content lives in /assets/wellness-tips.json; this file only renders it.
   All tips from every category go into one shuffled deck. Every tip is shown once before any
   repeats, cards from the same category are not placed back to back where avoidable, and a new
   round never starts with the tip just shown. The carousel advances by itself; it holds while hovered or focused, and also responds to arrow keys and swipes.
   Works fully offline. */
const FC={data:null,loading:null,KEY:"brb-wellness-carousel-v1",INTERVAL:9000,timer:null,
  playing:true,hover:false};

function fcLoad(){
  if(FC.data)return Promise.resolve(FC.data);
  if(!FC.loading)FC.loading=fetch("/assets/wellness-tips.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("Wellness tips not found");return r.json()}).then(d=>FC.data=d).finally(()=>{FC.loading=null});
  return FC.loading;
}
const fcLang=()=>state.lang==="mm"?"mm":"en";
const fcT=o=>o?(o[fcLang()]||o.en||""):"";
const fcAll=D=>D.categories.flatMap(c=>c.cards.map(card=>({cat:c,card})));
function fcShuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}

/* Build one round: draw from the category with the most tips left (ties broken at random),
   never the same category twice in a row where avoidable. Every tip appears once per round. */
function fcOrder(D,avoid){
  const q=Object.fromEntries(D.categories.map(c=>[c.id,fcShuffle(c.cards.map(x=>x.id))]));
  const o=[];let prev=avoid?avoid.cat:null;
  while(Object.values(q).some(a=>a.length)){
    let cands=Object.keys(q).filter(k=>q[k].length&&k!==prev);
    if(!cands.length)cands=Object.keys(q).filter(k=>q[k].length);
    const most=Math.max(...cands.map(k=>q[k].length));
    const top=cands.filter(k=>q[k].length===most);
    const k=top[Math.floor(Math.random()*top.length)];
    o.push(q[k].pop());prev=k;
  }
  return o;
}
/* Deck = the current round; hist = cards already shown (for Previous), capped. */
function fcGet(D){
  let d;try{d=JSON.parse(localStorage.getItem(FC.KEY))}catch{}
  const ids=fcAll(D).map(x=>x.card.id);
  const ok=d&&Array.isArray(d.order)&&d.order.length===ids.length&&ids.every(id=>d.order.includes(id))&&Number.isInteger(d.pos)&&d.pos>=-1&&d.pos<ids.length
    &&Array.isArray(d.hist)&&Number.isInteger(d.at)&&d.hist.every(h=>h&&ids.includes(h.id));
  return ok?d:{order:fcOrder(D),pos:-1,hist:[],at:-1};
}
function fcPut(d){try{localStorage.setItem(FC.KEY,JSON.stringify(d))}catch{}}
function fcFind(D,id){return fcAll(D).find(x=>x.card.id===id)}
function fcStep(D,d,dir){
  if(dir<0){if(d.at>0)d.at--;return d}
  if(d.at<d.hist.length-1){d.at++;return d}
  if(d.pos+1>=d.order.length){
    const last=d.hist.length?fcFind(D,d.hist[d.hist.length-1].id):null;
    d.order=fcOrder(D,last&&{id:last.card.id,cat:last.cat.id});d.pos=-1;
  }
  d.pos++;d.hist.push({id:d.order[d.pos],n:d.pos+1});
  if(d.hist.length>40)d.hist=d.hist.slice(-40);
  d.at=d.hist.length-1;return d;
}

function fcSlide(D,d){
  const h=d.hist[d.at];const {cat,card}=fcFind(D,h.id);const src=D.sources[card.source]||{};
  return `<article class="fc fc-${E(cat.tone)}" data-cat="${E(cat.id)}" data-card="${E(card.id)}" aria-roledescription="slide">
    <header class="fc-head"><span class="fc-icon">${icon(cat.icon)}</span><h3>${E(fcT(cat.title))}</h3></header>
    <div class="fc-body">
      <h4 class="fc-headline">${E(fcT(card.headline))}</h4>
      <p class="fc-msg">${E(fcT(card.message))}</p>
      <div class="fc-action"><span class="fc-action-label">${E(fcT(D.ui.try))}</span><p>${E(fcT(card.action))}</p></div>
    </div>
    <p class="fc-src" title="${E(src.url||"")}">${E(fcT(D.ui.draft))} · ${E(fcT(D.ui.source))}: ${E(src.name||card.source)}</p>
  </article>`;
}

function fcStop(){clearInterval(FC.timer);FC.timer=null}

/* keep=true re-renders the card already on screen (language switch); otherwise move to the next tip. */
async function flashcards(t,{keep=false}={}){
  fcStop();FC.hover=false;
  let D;
  try{D=await fcLoad()}catch(e){t.innerHTML=pageHeader("Community wellness","Offline educational information. No clinical records are available here.")+notice("Could not load the wellness tips from the local server. "+e.message,"danger");return}
  if(!t.isConnected)return;
  let d=fcGet(D);if(!keep||d.at<0)d=fcStep(D,d,1);fcPut(d);
  const lang=fcLang();
  t.innerHTML=`<div class="fc-page">`+pageHeader("Community wellness","Offline educational information. No clinical records are available here.",
      btn("English","lang-en","",lang==="en"?"primary":"")+btn("မြန်မာ","lang-mm","",lang==="mm"?"primary":""))
    +notice(fcT(D.review_note),"info")
    +`<section class="fc-carousel" aria-roledescription="carousel" aria-label="${E(fcT(D.ui.title))}" lang="${lang==="mm"?"my":"en"}">
        <div class="fc-intro"><h2>${E(fcT(D.ui.title))}</h2><p class="small muted">${E(fcT(D.ui.subtitle))}</p></div>
        <div class="fc-stage" tabindex="0">${fcSlide(D,d)}</div>
      </section></div>`;
  const page=t.querySelector(".fc-page"),stage=page.querySelector(".fc-stage");
  stage.setAttribute("aria-live","off");

  const go=dir=>{
    const s=fcGet(D);fcStep(D,s,dir);fcPut(s);
    stage.innerHTML=fcSlide(D,s);
    stage.classList.remove("fc-enter");void stage.offsetWidth;stage.classList.add("fc-enter");
  };
  const tick=()=>{if(!stage.isConnected){fcStop();return}if(FC.playing&&!FC.hover&&!document.hidden)go(1)};
  const restart=()=>{fcStop();if(FC.playing)FC.timer=setInterval(tick,FC.INTERVAL)};
  restart();

  /* Hold still while the reader is pointing at or focused inside the card. */
  const car=page.querySelector(".fc-carousel");
  car.addEventListener("mouseenter",()=>{FC.hover=true});car.addEventListener("mouseleave",()=>{FC.hover=false});
  car.addEventListener("focusin",()=>{FC.hover=true});car.addEventListener("focusout",e=>{if(!car.contains(e.relatedTarget))FC.hover=false});
  stage.addEventListener("keydown",e=>{if(e.key==="ArrowRight"){go(1);restart()}else if(e.key==="ArrowLeft"){go(-1);restart()}});
  /* Swipe on touch screens. */
  let x0=null;
  stage.addEventListener("touchstart",e=>{x0=e.touches[0].clientX},{passive:true});
  stage.addEventListener("touchend",e=>{if(x0==null)return;const dx=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(dx)>50){go(dx<0?1:-1);restart()}});
}
