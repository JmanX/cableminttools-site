"""Localized presentation for shop scripts. Payment, review API and auth routes stay canonical."""
import json
import re
from lxml import html

def localize_store(doc, code, catalog):
    D = catalog['store-dynamic']
    def tr(key): return D[key][code]
    def js(key): return json.dumps(tr(key), ensure_ascii=False)
    def fmt(key, **variables):
        value = js(key)
        for k, v in variables.items():
            value += '.replace(' + json.dumps('{'+k+'}') + ', ' + v + ')'
        return value
    def patch(src, old, new):
        assert src.count(old) == 1, (code,old,src.count(old))
        return src.replace(old,new,1)
    def translate_markup(raw):
        fragment = html.fragment_fromstring(raw, create_parent='div')
        for t in fragment.xpath('.//text()'):
            key = ' '.join(t.split())
            if not key: continue
            value = re.match(r'^\s*',str(t)).group()+tr(key)+re.search(r'\s*$',str(t)).group()
            if t.is_text: t.getparent().text=value
            else: t.getparent().tail=value
        for el in fragment.iter():
            for attr in ('aria-label','placeholder','title'):
                if el.get(attr): el.set(attr,tr(el.get(attr)))
        # Preserve the exact IDs, hrefs, input values and form controls.
        return (fragment.text or '')+''.join(html.tostring(e,encoding='unicode',method='html') for e in fragment)
    for node in doc.xpath('//script[not(@src)]'):
        src = node.text or ''
        if 'const dodoLinks =' in src:
            src = patch(src,"buy.textContent='Buy direct ↗';","buy.textContent="+js('Buy direct ↗')+";")
            src = patch(src,"'Buy '+card.querySelector('h3').textContent+' directly via Dodo Payments'",fmt('Buy {title} directly via Dodo Payments',title="card.querySelector('h3').textContent"))
            src = patch(src,"'Showing all '+visible+' tools':'Showing '+visible+' of '+productCards.length+' tools'",fmt('Showing all {visible} tools',visible='visible')+':'+fmt('Showing {visible} of {total} tools',visible='visible',total='productCards.length'))
            # Search localized labels without requiring users to type accent marks.
            src = patch(src,"const query=search.value.trim().toLowerCase();","const foldText=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');\n const query=foldText(search.value.trim());")
            src = patch(src,"card.textContent.toLowerCase().includes(query)","foldText(card.textContent).includes(query)")
            # Stable English item names in analytics across locales.
            titles={el.get('data-product'):el.get('data-cm-english-title') for el in doc.xpath('//*[@data-product]')}
            assert all(titles.values())
            src=patch(src,"let enabledCount=0;","const canonicalStoreTitles="+json.dumps(titles,ensure_ascii=False)+";\nlet enabledCount=0;")
            src=patch(src,"item_name:card.querySelector('h3')?.textContent.trim()||key","item_name:canonicalStoreTitles[key]||key")
            node.text=src
        if 'listPanel.innerHTML=' in src:
            for target in ('listPanel','legacy','row'):
                m=re.search(target+r"\.innerHTML='([^']*)';",src)
                assert m,target
                src=patch(src,m[0],target+'.innerHTML='+json.dumps(translate_markup(m[1]),ensure_ascii=False)+';')
            src=patch(src,'"Signed in: "+s.user.email',js('Signed in:')+'+" "+s.user.email')
            src=patch(src,'(data.average+" / 5 · "+data.count+" review"+(data.count===1?"":"s")):"No reviews yet"', '(data.count===1?'+fmt('{average} / 5 · {count} review',average='data.average',count='data.count')+':'+fmt('{average} / 5 · {count} reviews',average='data.average',count='data.count')+'):'+js('No reviews yet'))
            src=patch(src,"'✓ Verified purchase · '+new Date(r.created_at).toLocaleDateString()",js('✓ Verified purchase ·')+'+" "+new Date(r.created_at).toLocaleDateString('+json.dumps(code)+')')
            src=patch(src,"'Reviews — '+titles[key]",js('Reviews —')+'+" "+titles[key]')
            src=patch(src,"'Could not send sign-in link: '+e.message",js('Could not send sign-in link:')+'+" "+e.message')
            for key in ('No reviews yet. Be the first verified buyer to leave one.','Unable to load reviews right now.','Read / write reviews','Hide password','Show password','Enter your CableMint email and password.','Signing in to CableMint…','Signed in. Your purchase will be checked when you submit a review.','Could not sign in. Check your email and password or try again.','Enter your purchase email.','Sending sign-in email…','Check your inbox for a secure sign-in link, then return here.','Signed out.','Sign in with your checkout email first.','Verifying your payment with Dodo…','Verification failed','Purchase verified! You can now submit your review.','Please sign in again.','Checking purchase and saving your review…','Unable to save review','Thanks! Your verified review has been saved.'):
                # Replace only JavaScript quoted UI literals. The JSON-encoded
                # translated review form is already localized independently.
                forms = ["'"+key+"'",'"'+key+'"']
                count=sum(src.count(f) for f in forms)
                assert count==1,(key,count)
                for f in forms:
                    src=src.replace(f,js(key),1)
            node.text=src
