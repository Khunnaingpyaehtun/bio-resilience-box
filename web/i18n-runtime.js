"use strict";
/* Screen-text translation. Dictionaries (web/i18n-dict.js) are keyed by the exact English text.
   Anything without an entry stays in English. Emergency and consent wording is deliberately
   left out of the Thai and Karen dictionaries until a human translator reviews it. */
(function(){
  const dict=()=>window.I18N_DICT||{};
  const curLang=()=>{try{return document.querySelector(".portal")?portal.lang:state.lang}catch{return "en"}};
  const ATTRS=["placeholder","aria-label","data-tip","title"];
  function lookup(d,k){
    if(Object.prototype.hasOwnProperty.call(d,k))return d[k];
    let r=k.match(/^(.*\S) \*$/);
    if(r){const t=lookup(d,r[1]);return t==null?null:t+" *"}
    r=k.match(/^(\d+(?:\.\d+)?) (days|records)$/);
    if(r&&d[r[2]])return r[1]+" "+d[r[2]];
    r=k.match(/^Version (.+)$/);
    if(r&&d.Version)return d.Version+" "+r[1];
    let m=k.match(/^(Minimum|Delivery in) (\d+(?:\.\d+)?)( d)?$/);
    if(m&&d[m[1]])return d[m[1]]+" "+m[2]+(m[3]?" "+(d.d||"d"):"");
    for(const sep of [" · ",": "]){
      if(!k.includes(sep))continue;
      let hit=false;const parts=k.split(sep).map(p=>{if(Object.prototype.hasOwnProperty.call(d,p)){hit=true;return d[p]}return p});
      if(hit)return parts.join(sep);
    }
    return null;
  }
  function tr(s,d){const k=s.trim();if(!k||!/[A-Za-z]/.test(k))return null;const t=lookup(d,k);return t==null?null:s.replace(k,t)}
  function skip(el){return !el||el.closest("script,style,textarea,.lang-list,[data-no-i18n]")}
  function run(root){
    const lang=curLang();if(lang==="en")return;const d=dict()[lang];if(!d)return;
    if(root.nodeType===3){if(!skip(root.parentElement)){const t=tr(root.nodeValue,d);if(t!=null&&t!==root.nodeValue)root.nodeValue=t}return}
    if(root.nodeType!==1)return;
    const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
    while((n=w.nextNode())){if(skip(n.parentElement))continue;const t=tr(n.nodeValue,d);if(t!=null&&t!==n.nodeValue)n.nodeValue=t}
    const els=[root,...root.querySelectorAll("*")];
    for(const el of els){if(skip(el))continue;for(const a of ATTRS){const v=el.getAttribute(a);if(v){const t=tr(v,d);if(t!=null&&t!==v)el.setAttribute(a,t)}}}
  }
  window.i18nText=s=>{const lang=curLang();if(lang==="en")return s;const d=dict()[lang];if(!d)return s;const t=tr(String(s),d);return t==null?s:t};
  window.uiLocale=()=>({th:"th-TH",mm:"my-MM"})[curLang()]||undefined;
  window.i18nApply=()=>run(document.body);
  const obs=new MutationObserver(list=>{for(const m of list){if(m.type==="characterData")run(m.target);else if(m.type==="attributes")run(m.target);else m.addedNodes.forEach(run)}});
  const start=()=>{obs.observe(document.body,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTRS});run(document.body)};
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})();
