#!/usr/bin/env python3
"""Generate localized marketing pages from the English source; fail when copy changes."""
from pathlib import Path
from lxml import html, etree
import json, re, urllib.parse as u
import sys
from store_scripts import localize_store
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
OUT=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT
HERE=Path(__file__).resolve().parent
CAT=json.loads((HERE/'catalog.json').read_text())
ORIGIN='https://cableminttools.com'
LOCALES={'en':('','English','Language',''), 'es':('es','Español','Idioma','Inicio, plan Company, Device Capture, calculadoras, precios, tienda y espacio personal disponibles en español. El panel Company, pagos, otros apartados, documentos legales, capturas y videos pueden seguir en inglés.'), 'pt-BR':('pt-br','Português (Brasil)','Idioma','Página inicial, plano Company, Device Capture, calculadoras, preços, loja e espaço pessoal em português. Painel Company, pagamentos, outras páginas, documentos legais, capturas de tela e vídeos podem continuar em inglês.'), 'fr':('fr','Français','Langue','Accueil, offre Company, Device Capture, calculatrices, tarifs, boutique et espace personnel disponibles en français. Le tableau de bord Company, paiements, autres pages, documents juridiques, captures et vidéos peuvent rester en anglais.')}
PATHS=['index.html','company-plan/index.html','device-capture/index.html','poe-budget-calculator/index.html','cctv-storage-calculator/index.html','pricing/index.html','store/index.html']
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
 return html.tostring(nav,encoding='unicode')+'<script src="/site-locale.js?v=1"></script>'
def head_extra(page):
 return '\n'.join(['<link rel="stylesheet" href="/site-language.css?v=4">']+[f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{route(page,code)}">' for code in LOCALES]+[f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{route(page,"en")}">'])
def adapt_link(value,page,code):
 if not value or value.startswith(('#','mailto:','tel:','javascript:','data:')):return value
 absolute=u.urljoin(ORIGIN+route(page,'en'),value)
 parsed=u.urlsplit(absolute)
 if parsed.netloc not in ('cableminttools.com','www.cableminttools.com'): return value
 path=parsed.path or '/'
 for target in PATHS:
  if path==route(target,'en') and not parsed.query:
   return u.urlunsplit(('','',route(target,code),parsed.query,parsed.fragment))
 if path=='/field-tools/':
  q=u.parse_qsl(parsed.query,keep_blank_values=True)
  q=[(k,v) for k,v in q if k!='lang']+[('lang',code)]
  return u.urlunsplit(('','',path,u.urlencode(q),parsed.fragment or ('calculators' if not parsed.query else '')))
 return u.urlunsplit(('','',path,parsed.query,parsed.fragment))
subjects={'es':('Solicitud de demo de CableMint Company','Nombre de la empresa:','Tamaño aproximado del equipo de campo:','Dispositivos utilizados (Android o iPhone):','Horario preferido para la demo:'),'pt-BR':('Solicitação de demonstração do CableMint Company','Nome da empresa:','Tamanho aproximado da equipe de campo:','Dispositivos utilizados (Android ou iPhone):','Horário preferido para a demonstração:'),'fr':('Demande de démonstration CableMint Company','Nom de l’entreprise :','Taille approximative de l’équipe de terrain :','Appareils utilisés (Android ou iPhone) :','Créneau souhaité pour la démo :')}
for page in PATHS:
 src=(ROOT/page).read_text()
 # Strip only artifacts inserted by this generator, so it is safe to rerun.
 src=re.sub(r'<script src="/site-locale\.js\?v=\d+"></script>\s*','',src)
 src=re.sub(r'<nav class="cm-languages"[^>]*>.*?</nav>\s*','',src,count=1,flags=re.S)
 src=re.sub(r'<link rel="stylesheet" href="/site-language\.css\?v=\d+">\s*','',src)
 src=re.sub(r'<link rel="alternate" hreflang="(?:en|es|pt-BR|fr|x-default)" href="https://cableminttools\.com/[^"]*">\s*','',src)
 doc=html.fromstring(src)
 strings=list(dict.fromkeys(' '.join(t.split()) for t in doc.xpath('//text()[not(ancestor::script or ancestor::style or ancestor::svg)]') if t.strip()))
 assert set(strings)==set(CAT[page]), (page,'English copy changed; update catalog',set(strings)-set(CAT[page]))
 # Minimal English patch: preserve every existing element and script except asset version.
 en=src.replace('</head>',head_extra(page)+'\n</head>',1)
 en=en.replace('<body>','<body>\n'+switch_html(page,'en'),1)
 en=re.sub(r'/site-account-nav\.js(?:\?v=[^"\']+)?','/site-account-nav.js?v=locale-3',en)
 write(page,en)
 for code in ('es','pt-BR','fr'):
  d=html.fromstring(src);d.set('lang',code);d.set('data-cm-locale',code);d.set('translate','no')
  if page=='store/index.html':
   for card in d.xpath('//*[@data-product]'):
    card.set('data-cm-english-title',card.xpath('.//h3')[0].text_content().strip())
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
   for a in ('alt','aria-label','title','placeholder','label'):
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
      val='/site-account-nav.js?v=locale-3'
     el.set(a,val)
   if el.tag=='style' and el.text:
    for key in ('Popular starting point','Best value','New estimating tool','New change-order tool'):
     el.text=el.text.replace('content:"'+key+'"','content:"'+CAT['attributes'][key][code]+'"')
  if page in ('poe-budget-calculator/index.html','cctv-storage-calculator/index.html'):
   for script in d.xpath('//script[not(@src)]'):
    if not script.text:continue
    for key in ('PASS','CAUTION','FAIL','TB/day'):
     if key=='TB/day':
      script.text=script.text.replace("' TB/day'","' "+CAT['attributes'][key][code]+"'")
     else:
      script.text=script.text.replace("'"+key+"'","'"+CAT['attributes'][key][code]+"'")
  head=d.find('head');head.append(html.Element('meta',name='google',content='notranslate'))
  for node in html.fragments_fromstring(head_extra(page)):
   if not isinstance(node,str):head.append(node)
  # Use the matching translated panoramic artwork; keep the original layout,
  # accessible heading and English banner unchanged.
  if page=='index.html':
   for script in d.xpath('//script[not(@src)]'):
    if script.text:
     script.text=script.text.replace('a[href^="/store/"]','a[href^="'+route('store/index.html',code)+'"]')
   hero=d.xpath('//header[@id="top"]')[0]
   img=hero.find('img')
   assert img.get('src')=='/hero-v6.png'
   asset='/hero-v6-'+LOCALES[code][0]+'.webp'
   img.set('src',asset)
   img.set('width','1946')
   img.set('height','808')
   img.set('alt',{
    'es':'CableMint Tools: planifica, documenta e instala con confianza. Herramientas digitales para profesionales de baja tensión y TI.',
    'pt-BR':'CableMint Tools: planeje, documente e instale com confiança. Ferramentas digitais para profissionais de baixa tensão e TI.',
    'fr':'CableMint Tools : planifiez, documentez et déployez en confiance. Outils numériques pour les professionnels des courants faibles et de l’informatique.'
   }[code])
   for meta in d.xpath('//meta[@property="og:image" or @name="twitter:image"]'):
    meta.set('content',ORIGIN+asset)
  body=d.find('body')
  for i,node in enumerate(html.fragments_fromstring(switch_html(page,code))):
   if not isinstance(node,str):body.insert(i,node)
  # Put the temporary localization-coverage note in the footer rather than
  # inserting an extra strip between the language links and main navigation.
  if page=='pricing/index.html':
   for script in d.xpath('//script[not(@src)]'):
    if not script.text:continue
    script.text=script.text.replace('encodeURIComponent("/pricing/")', 'encodeURIComponent('+json.dumps(route(page,code))+')').replace('/field-tools/?auth=login&return=', '/field-tools/?auth=login&lang='+code+'&return=')
    for key in ('Please sign in to your CableMint account first. You will be returned here to subscribe.','Unable to start checkout.','Unable to start checkout. Please try again.'):
     script.text=script.text.replace(json.dumps(key),json.dumps(CAT['field-tools/index.html'][key][code],ensure_ascii=False))
  if page=='store/index.html':
   localize_store(d,code,CAT)
   # Translated storefront does not imply the downloadable files or payment provider are localized.
   notice=html.Element('p',{'class':'heading-text','lang':code})
   notice.text={'es':'Precios en USD. Los archivos descargables y las páginas de pago pueden estar en inglés.','pt-BR':'Preços em USD. Os arquivos para download e as páginas de pagamento podem estar em inglês.','fr':'Prix en USD. Les fichiers téléchargeables et les pages de paiement peuvent être en anglais.'}[code]
   d.xpath('//*[@id="catalog-heading"]')[0].getparent().append(notice)
  foot=(d.xpath('//footer') or d.xpath('//body'))[0]
  note=html.Element('p',{'class':'cm-language-note'})
  note.text=LOCALES[code][3]
  foot.append(note)
  localized=html.tostring(d,encoding='unicode',doctype='<!DOCTYPE html>',method='html')
  write(route(page,code).lstrip('/')+'index.html',localized)
