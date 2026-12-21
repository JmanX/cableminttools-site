#!/usr/bin/env python3
"""Generate localized marketing pages from the English source; fail when copy changes."""
from pathlib import Path
from lxml import html, etree
import json, re, urllib.parse as u
import sys
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
OUT=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT
HERE=Path(__file__).resolve().parent
CAT=json.loads((HERE/'catalog.json').read_text())
ORIGIN='https://cableminttools.com'
LOCALES={'en':('','English','Language',''), 'es':('es','Español','Idioma','Inicio y plan Company disponibles en español. Otros apartados, espacios de trabajo, documentos legales y videos siguen en inglés.'), 'pt-BR':('pt-br','Português (Brasil)','Idioma','Página inicial e plano Company em português. Outras páginas, espaços de trabalho, documentos legais e vídeos ainda estão em inglês.'), 'fr':('fr','Français','Langue','Accueil et offre Company disponibles en français. Les autres pages, espaces de travail, documents juridiques et vidéos restent en anglais.')}
PATHS=['index.html','company-plan/index.html']
def route(page, code):
 suffix=page.removesuffix('index.html')
 prefix=LOCALES[code][0]
 return '/'+(prefix+'/' if prefix else '')+suffix
def write(page, text):
 dest=OUT/page; dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text)
def attribute(value, code, page):
 return CAT.get(page,{}).get(value,CAT['attributes'].get(value,{})).get(code)
def switch_html(page, code):
 _,_,label,note=LOCALES[code]
 nav=html.Element('nav',{'class':'cm-languages','aria-label':label})
 for other,(_,name,_,_) in LOCALES.items():
  a=html.Element('a',href=route(page,other),hreflang=other,lang=other)
  if other==code:a.set('aria-current','page')
  a.text=name;nav.append(a)
 bar=html.tostring(nav,encoding='unicode')
 if note:
  p=html.Element('p',{'class':'cm-language-note'});p.text=note;bar+=html.tostring(p,encoding='unicode')
 return bar
def head_extra(page):
 return '\n'.join(['<link rel="stylesheet" href="/site-language.css?v=3">']+[f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{route(page,code)}">' for code in LOCALES]+[f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{route(page,"en")}">'])
def adapt_link(value,page,code):
 if not value or value.startswith(('#','mailto:','tel:','javascript:','data:')):return value
 absolute=u.urljoin(ORIGIN+route(page,'en'),value)
 parsed=u.urlsplit(absolute)
 if parsed.netloc not in ('cableminttools.com','www.cableminttools.com'): return value
 path=parsed.path or '/'
 for target in PATHS:
  if path==route(target,'en') and not parsed.query:
   return u.urlunsplit(('','',route(target,code),parsed.query,parsed.fragment))
 return u.urlunsplit(('','',path,parsed.query,parsed.fragment))
subjects={'es':('Solicitud de demo de CableMint Company','Nombre de la empresa:','Tamaño aproximado del equipo de campo:','Dispositivos utilizados (Android o iPhone):','Horario preferido para la demo:'),'pt-BR':('Solicitação de demonstração do CableMint Company','Nome da empresa:','Tamanho aproximado da equipe de campo:','Dispositivos utilizados (Android ou iPhone):','Horário preferido para a demonstração:'),'fr':('Demande de démonstration CableMint Company','Nom de l’entreprise :','Taille approximative de l’équipe de terrain :','Appareils utilisés (Android ou iPhone) :','Créneau souhaité pour la démo :')}
for page in PATHS:
 src=(ROOT/page).read_text()
 # Strip only artifacts inserted by this generator, so it is safe to rerun.
 src=re.sub(r'<nav class="cm-languages"[^>]*>.*?</nav>\s*','',src,count=1,flags=re.S)
 src=re.sub(r'<link rel="stylesheet" href="/site-language\.css\?v=[123]">\s*','',src)
 src=re.sub(r'<link rel="alternate" hreflang="(?:en|es|pt-BR|fr|x-default)" href="https://cableminttools\.com/[^"]*">\s*','',src)
 doc=html.fromstring(src)
 strings=list(dict.fromkeys(' '.join(t.split()) for t in doc.xpath('//text()[not(ancestor::script or ancestor::style or ancestor::svg)]') if t.strip()))
 assert set(strings)==set(CAT[page]), (page,'English copy changed; update catalog',set(strings)-set(CAT[page]))
 # Minimal English patch: preserve every existing element and script except asset version.
 en=src.replace('</head>',head_extra(page)+'\n</head>',1)
 en=en.replace('<body>','<body>\n'+switch_html(page,'en'),1)
 en=re.sub(r'/site-account-nav\.js(?:\?v=[^"\']+)?','/site-account-nav.js?v=locale-2',en)
 write(page,en)
 for code in ('es','pt-BR','fr'):
  d=html.fromstring(src);d.set('lang',code);d.set('data-cm-locale',code);d.set('translate','no')
  for t in d.xpath('//text()[not(ancestor::script or ancestor::style or ancestor::svg)]'):
   key=' '.join(t.split())
   if not key:continue
   translated=CAT[page][key][code]
   leading=re.match(r'^\s*',str(t)).group()
   trailing=re.search(r'\s*$',str(t)).group()
   target=t.getparent()
   if t.is_text:target.text=leading+translated+trailing
   elif t.is_tail:target.tail=leading+translated+trailing
  for el in d.iter():
   if not isinstance(el.tag,str):continue
   for a in ('alt','aria-label','title','placeholder'):
    val=el.get(a)
    if val:
     tr=attribute(val,code,page)
     assert tr is not None,(page,code,a,val)
     el.set(a,tr)
   if el.tag=='meta':
    prop=el.get('property') or el.get('name')
    if prop in ('description','og:description','og:title'):
     val=el.get('content');tr=attribute(val,code,page);assert tr,(prop,val);el.set('content',tr)
    elif prop=='og:url':el.set('content',ORIGIN+route(page,code))
   if el.tag=='link' and el.get('rel')=='canonical':
    el.set('href',ORIGIN+route(page,code));continue
   for a in ('href','src','poster'):
    val=el.get(a)
    if val:
     if a=='href' and val.startswith('mailto:') and 'Company%20Demo%20Request' in val:
      sub,*lines=subjects[code];val='mailto:support@cableminttools.com?'+u.urlencode({'subject':sub,'body':'\r\n'.join(lines)+'\r\n'},quote_via=u.quote)
     else:val=adapt_link(val,page,code)
     if a=='src' and val.startswith('/site-account-nav.js'):
      val='/site-account-nav.js?v=locale-2'
     el.set(a,val)
   if el.tag=='style' and el.text:
    for key in ('Popular starting point','Best value','New estimating tool','New change-order tool'):
     el.text=el.text.replace('content:"'+key+'"','content:"'+CAT['attributes'][key][code]+'"')
  head=d.find('head');head.append(html.Element('meta',name='google',content='notranslate'))
  for node in html.fragments_fromstring(head_extra(page)):
   if not isinstance(node,str):head.append(node)
  # English banner is baked into the artwork. For localized home pages use a
  # real translated heading, logo and description instead of an English image.
  if page=='index.html':
   hero=d.xpath('//header[@id="top"]')[0];h1=hero.find('h1')
   h1.attrib.pop('class',None)
   image=hero.find('img');hero.remove(h1);hero.remove(image)
   hero.set('class','hero cm-localized-hero-wrap')
   grid=html.Element('div',{'class':'cm-localized-hero'})
   copy=html.Element('div');copy.append(h1)
   p=html.Element('p');p.text=d.xpath('//meta[@property="og:description"]')[0].get('content');copy.append(p)
   grid.append(copy);grid.append(html.Element('img',src='/logo.png',alt='CableMint Tools',width='180',height='140'));hero.append(grid)
  body=d.find('body')
  for i,node in enumerate(html.fragments_fromstring(switch_html(page,code))):
   if not isinstance(node,str):body.insert(i,node)
  localized=html.tostring(d,encoding='unicode',doctype='<!DOCTYPE html>',method='html')
  write(route(page,code).lstrip('/')+'index.html',localized)
