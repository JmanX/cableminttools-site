#!/usr/bin/env python3
"""Localize only Field Tools calculator UI. Auth, workspace and persisted results stay shared."""
from pathlib import Path
from lxml import html
import sys,json,re
root=Path(sys.argv[1]);out=Path(sys.argv[2]);here=Path(__file__).parent
C=json.loads((here/'catalog.json').read_text())
p='field-tools/index.html'; src=(root/p).read_text()
assert 'id="calculatorsMode"' in src
# Preserve the existing main script and all its auth/service-worker behavior.
# Only presentation calls below are wrapped. Helpers fall back to English if unavailable.
def once(old,new):
 global src
 assert src.count(old)==1,(old,src.count(old))
 src=src.replace(old,new,1)
if '/field-tools/calculator-language.js?v=' not in src:
 once('</head>','<link rel="stylesheet" href="/site-language.css?v=4">\n</head>')
 once('<script>\nconst ', '<script>\nconst ') if False else None
 # Place script after the body is constructed, before application code starts.
 once('<script>\n', '<script>\n') if False else None
 m=re.search(r'<script>\s*\n', src[src.index('</footer>'):]); assert m
 at=src.index('</footer>')+m.start()
 src=src[:at]+'<script src="/field-tools/calculator-language.js?v=3"></script>\n'+src[at:]
 # If a localization script cannot load, the original functionality remains.
 once("function setMetrics(id,vals){const metrics=$(id).querySelectorAll('.metric strong');vals.forEach((v,i)=>{if(metrics[i])metrics[i].innerHTML=v})}",
 """function calcT(s){return window.CableMintCalculatorLanguage?.translate(s)||s}
 function setMetrics(id,vals){const metrics=$(id).querySelectorAll('.metric strong');vals.forEach((v,i)=>{if(metrics[i]){metrics[i].innerHTML=v;window.CableMintCalculatorLanguage?.localizeMetric(metrics[i]);}})}""")
 # Restrict source-level modifications to calculator-related functions.
 a=src.index('function calcCCTV()');b=src.index('const cmToolOffers=',a)
 frag=src[a:b]
 frag=re.sub(r"alert\('([^']+)'\)",lambda m:"alert(calcT("+json.dumps(m[1]) +"))",frag)
 src=src[:a]+frag+src[b:]
 once('title.textContent=offer.title;description.textContent=offer.description;link.href=offer.url;link.textContent=offer.label+', 'title.textContent=calcT(offer.title);description.textContent=calcT(offer.description);link.href=offer.url;link.textContent=calcT(offer.label)+')
 once("const vals=metrics.map(m=>m.innerText.trim().replace(/\\n/g,': ')).join(' · ');",
 """const vals=metrics.map(m=>window.CableMintCalculatorLanguage?.canonicalMetric(m)??m.innerText.trim().replace(/\\n/g,': ')).join(' · ');""")
 a=src.index('async function saveCurrent(');b=src.index('function normalizeMac',a)
 frag=src[a:b]
 frag=re.sub(r"alert\('([^']+)'\)",lambda m:"alert(calcT("+json.dumps(m[1]) +"))",frag)
 src=src[:a]+frag+src[b:]
 once("'+toolNames[id]+(pins.includes(id)?' ★':'')", "'+calcT(toolNames[id])+(pins.includes(id)?' ★':'')")
 once("'<span class=\"note\">Use or pin a calculator and it will appear here.</span>'","'<span class=\"note\">'+calcT('Use or pin a calculator and it will appear here.')+'</span>'")
 # Explicit language links use this app's existing same-origin path, not new auth routes.
 # Localizing the calculator view should not affect page loads requested for workspace/auth.
 # Keep all source formulas and app routes untouched.
 dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(src)
else:
 dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(src)
# Localized navigation only; preserve the strict auth return target, formulas, data and IDs.
src=re.sub(r'/field-tools/calculator-language\.js\?v=\d+', '/field-tools/calculator-language.js?v=3',src)
old='link.href=offer.url;link.textContent=calcT(offer.label)'
new='link.href=window.CableMintCalculatorLanguage?.storeUrl?.(offer.url)||offer.url;link.textContent=calcT(offer.label)'
if old in src: src=src.replace(old,new,1)
assert new in src
dest.write_text(src)
# Catalog is emitted as a standalone script; no network translation requests,
# no user-entered text is passed to the dictionary and no stored values are changed.
maps={k:{**{key:v[k] for key,v in C['attributes'].items() if k in v}, **{key:v[k] for key,v in C[p].items()}} for k in ('es','pt-BR','fr')}
# Cross-page translation keys for offer and shared labels.
for k in maps:
 for page in ('index.html','company-plan/index.html','poe-budget-calculator/index.html','cctv-storage-calculator/index.html'):
  for key,v in C[page].items():
   if key in src:maps[k].setdefault(key,v[k])
js="""(() => {
'use strict';
const dictionaries = DICTIONARIES;
const params = new URLSearchParams(location.search);
const requested = params.get('lang');
let stored=null;try{stored=localStorage.getItem('cm_site_locale')}catch{}
const selected=requested!==null ? requested : stored;
const code = Object.hasOwn(dictionaries,selected || '') ? selected : 'en';
try{localStorage.setItem('cm_site_locale',code)}catch{}
document.documentElement.lang=code;
const dict = dictionaries[code] || {};
const translate = s => Object.hasOwn(dict,s) ? dict[s] : s;
const introductions = {
 es: 'Las calculadoras, la cuenta y el espacio personal están disponibles en español. Algunos mensajes e informes PDF siguen en inglés.',
 'pt-BR': 'Calculadoras, conta e espaço pessoal estão disponíveis em português. Algumas mensagens e relatórios PDF continuam em inglês.',
 fr: 'Calculatrices, compte et espace personnel sont disponibles en français. Certains messages et rapports PDF restent en anglais.'
};
const names = {'en':'English','es':'Español','pt-BR':'Português (Brasil)','fr':'Français'};
const prefixes = {'en':'','es':'es/','pt-BR':'pt-br/','fr':'fr/'};
const originals = new WeakMap();
function textNode(n) {
 const raw=n.nodeValue || '', key=raw.trim().replace(/\\s+/g,' ');
 const val=translate(key);
 if(key && key!==val){
  originals.set(n,raw);
  n.nodeValue=raw.match(/^\\s*/)[0]+val+raw.match(/\\s*$/)[0];
 }
}
function staticText(el){
 if(!el || code==='en') return;
 for(const o of el.querySelectorAll('option:not([value])'))o.value=o.value;
 const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
 let n;while(n=walker.nextNode())textNode(n);
 for(const x of [el,...el.querySelectorAll('*')])for(const a of ['aria-label','placeholder','title','label']){
  if(x.hasAttribute(a))x.setAttribute(a,translate(x.getAttribute(a)));
 }
}
function localizeMetric(el){
 if(code==='en')return;
 const original=el.textContent.trim();
 originals.set(el,original);
 // Preserve the numeric value, unit and severity styling.
 const status=el.querySelector('.status');
 if(status)status.textContent=translate(status.textContent.trim());
 else el.textContent=original.replace(/(?:TB\\/day|days|hours)$/,unit=>translate(unit));
}
function canonicalMetric(m){
 if(code==='en')return m.innerText.trim().replace(/\\n/g,': ');
 const label=m.querySelector('span'), value=m.querySelector('strong');
 if(!label||!value)return m.innerText.trim().replace(/\\n/g,': ');
 const labelText=Array.from(label.childNodes).map(n=>originals.get(n)||n.textContent).join('').trim();
 return labelText+': '+(originals.get(value)||value.textContent.trim());
}
function storeUrl(value){
 try{
  const u=new URL(value,location.origin);
  if(u.origin===location.origin && u.pathname==='/store/' && !u.search) return '/'+prefixes[code]+'store/'+u.hash;
 }catch{}
 return value;
}
window.CableMintCalculatorLanguage={translate,localizeMetric,canonicalMetric,storeUrl};
const mode=document.getElementById('calculatorsMode');
if(!mode)return;
const nav=document.createElement('nav');nav.className='cm-languages';
nav.setAttribute('aria-label',({en:'Language',es:'Idioma','pt-BR':'Idioma',fr:'Langue'})[code]);
for(const [k,v] of Object.entries(names)){
 const a=document.createElement('a');
 a.lang=k;a.textContent=v;
 const target=()=>{
  const u=new URL('/field-tools/',location.origin);u.searchParams.set('lang',k);
  const p=new URLSearchParams(location.search);
  for(const key of ['auth','return','tool'])if(p.has(key))u.searchParams.set(key,p.get(key));
  const hash=location.hash;
  if(/^#(?:workspace(?:-(?:devices|capture|gaps|projects))?|calculators|[a-zA-Z][a-zA-Z0-9-]{0,35})$/.test(hash))u.hash=hash;
  else u.hash=document.body.dataset.fieldView==='workspace'?'workspace':'calculators';
  return u.pathname+u.search+u.hash;
 };
 a.href=target();a.addEventListener('click',()=>{a.href=target()});
 if(k===code)a.setAttribute('aria-current','page');
 nav.append(a);
}
document.body.prepend(nav);
if(code==='en')return;
mode.lang=code;
staticText(mode);
for(const el of ['accountBar','workspaceMode'].map(id=>document.getElementById(id)))staticText(el);
staticText(document.querySelector('.viewtoggle'));
staticText(document.querySelector('header'));
staticText(document.querySelector('footer'));
const brand=document.querySelector('header a.brand');if(brand)brand.href='/'+prefixes[code];
const upgrade=document.getElementById('upgradeBtn');if(upgrade)upgrade.href='/'+prefixes[code]+'pricing/';
const calcTab=document.getElementById('calculatorsViewBtn');
calcTab.lang=code;
const home=document.querySelector('header a.home');
if(home){home.href='/'+prefixes[code];home.lang=code;}
for(const a of mode.querySelectorAll('a[href]')){
 const u=new URL(a.href,location.origin);
 if(u.origin===location.origin && ['/device-capture/','/company-plan/'].includes(u.pathname))a.href='/'+prefixes[code]+u.pathname.slice(1)+u.hash;
 if(u.origin===location.origin && u.pathname==='/store/' && !u.search)a.href=storeUrl(a.href);
}
const note=document.createElement('p');note.className='cm-language-note';note.lang=code;note.textContent=introductions[code];
mode.append(note);
})();
""".replace('DICTIONARIES',json.dumps(maps,ensure_ascii=False,separators=(',',':')))
(out/'field-tools/calculator-language.js').write_text(js)
