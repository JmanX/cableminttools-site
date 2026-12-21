/* Public navigation shares Field Tools' protected browser session storage.
   These links never grant access; Personal and Company authorization remain on the server. */
(() => {
  const locale = document.documentElement.lang || 'en';
  const fieldHref = hash => '/field-tools/?lang='+encodeURIComponent(locale)+(hash||'');
  const sdk = window.supabase;
  const preferences = window.CableMintCredentialPreferences;
  if (!sdk?.createClient || !preferences?.create) return;
  const URL = 'https://kgbrhdjbeosljpwghxte.supabase.co';
  const KEY = 'sb_publishable_N8a6FEiRxjl1kz_k798nTQ_CsPpLo0y';
  const localeLabels = {"es":{"My Account":"Mi cuenta","Company Dashboard":"Panel de Company","Company":"Company","Dashboard":"Panel","Personal Workspace":"Espacio Personal","Personal":"Personal","Field Tools":"Herramientas de campo","Open Field Tools":"Abrir herramientas de campo"},"pt-BR":{"My Account":"Minha conta","Company Dashboard":"Painel Company","Company":"Company","Dashboard":"Painel","Personal Workspace":"Espaço pessoal","Personal":"Pessoal","Field Tools":"Ferramentas de campo","Open Field Tools":"Abrir ferramentas de campo"},"fr":{"My Account":"Mon compte","Company Dashboard":"Tableau de bord Company","Company":"Company","Dashboard":"Tableau de bord","Personal Workspace":"Espace personnel","Personal":"Personnel","Field Tools":"Outils de terrain","Open Field Tools":"Ouvrir les outils de terrain"}};
  const tr = text => localeLabels[document.documentElement.dataset?.cmLocale || document.documentElement.lang]?.[text] || text;
  const loginLinks = Array.from(document.querySelectorAll('a[href^="/field-tools/?auth=login"]'));
  const signupLinks = Array.from(document.querySelectorAll('a[href^="/field-tools/?auth=signup"]'));
  const companyLinks = Array.from(document.querySelectorAll('[data-cm-company-link]'));
  const personalLinks = Array.from(document.querySelectorAll('[data-cm-personal-link]'));
  personalLinks.forEach(link=>link.setAttribute('href',fieldHref('#workspace')));
  const mainNav = document.querySelector('.cmnav');
  const original = new Map([...loginLinks, ...signupLinks].map(link => [link, { href: link.getAttribute('href'), text: link.textContent }]));
  let auth;
  try {
    auth = sdk.createClient(URL, KEY, {auth: {storage: preferences.create(URL).storage, autoRefreshToken: false, detectSessionInUrl: false}});
  } catch { return; }
  const PERSONAL_WORKSPACE = fieldHref('#workspace');
  function setWorkspaceAction(link, label, shortLabel, path) {
    const full = document.createElement('span');
    full.className = 'cmnav-company-label-full';
    full.textContent = label;
    const compact = document.createElement('span');
    compact.className = 'cmnav-company-label-short';
    compact.textContent = shortLabel;
    link.append(full, compact);
    link.setAttribute('aria-label', label);
    link.setAttribute('href', path);
  }
  function setSignedIn(signed, companyAccess = false, personalAccess = false) {
    for (const link of loginLinks) {
      link.textContent = signed ? tr('My Account') : original.get(link).text;
      link.setAttribute('href', signed ? fieldHref() : original.get(link).href);
    }
    for (const link of signupLinks) {
      const companyAction = link.dataset.cmAccount === 'company-action';
      link.replaceChildren();
      if (signed && companyAccess && companyAction) {
        setWorkspaceAction(link, tr('Company Dashboard'), personalAccess ? tr('Company') : tr('Dashboard'), '/company/workspace/');
      } else if (signed && personalAccess) {
        if (companyAction) setWorkspaceAction(link, tr('Personal Workspace'), tr('Personal'), PERSONAL_WORKSPACE);
        else {
          link.textContent = tr('Personal Workspace');
          link.removeAttribute('aria-label');
          link.setAttribute('href', PERSONAL_WORKSPACE);
        }
      } else {
        link.textContent = signed ? (companyAction ? tr('Field Tools') : tr('Open Field Tools')) : original.get(link).text;
        link.removeAttribute('aria-label');
        link.setAttribute('href',signed ? fieldHref() : original.get(link).href);
      }
    }
    companyLinks.forEach(link => { link.hidden = !(signed && companyAccess); });
    personalLinks.forEach(link => {
      const companion=link.hasAttribute('data-cm-personal-companion');
      link.hidden=!(signed && personalAccess && (!companion || companyAccess));
    });
    if(mainNav) mainNav.dataset.workspaces=signed&&companyAccess&&personalAccess?'both':signed&&companyAccess?'company':signed&&personalAccess?'personal':'none';
  }
  // Match Field Tools' authenticated, RLS-protected subscription lookup. This
  // is a display hint only, never a substitute for the workspace's own checks.
  async function hasPersonalPro(session) {
    if (!personalLinks.length || !session?.user?.email) return false;
    const abort=new AbortController();
    const deadline=setTimeout(()=>abort.abort(),6000);
    try {
      const email=session.user.email.replace(/[\\%_]/g, char=>'\\'+char);
      const {data,error}=await auth.from('dodo_subscriptions')
        .select('status')
        .ilike('customer_email',email)
        .in('status',['active','trialing'])
        .limit(1)
        .abortSignal(abort.signal);
      return !error && Array.isArray(data) && data.some(row=>['active','trialing'].includes(row.status));
    } catch { return false; }
    finally { clearTimeout(deadline); }
  }
  let request = 0;
  const update = async () => {
    const seq = ++request;
    try {
      const {data:{session}, error} = await auth.auth.getSession();
      if (seq !== request) return;
      const signed = !error && !!session?.user;
      setSignedIn(signed, false);
      if (!signed) {
        window.CableMintCompanyAccess?.reset();
        return;
      }
      const [companyResult, personalResult] = await Promise.allSettled([
        window.CableMintCompanyAccess?.hasCompany(session),
        hasPersonalPro(session)
      ]);
      if (seq === request) setSignedIn(true, companyResult.status==='fulfilled' && companyResult.value===true,
        personalResult.status==='fulfilled' && personalResult.value===true);
    } catch {
      if (seq === request) setSignedIn(false);
    }
  };
  void update();
  auth.auth.onAuthStateChange((event) => {
    if (event === 'SIGNED_OUT') { ++request; window.CableMintCompanyAccess?.reset(); setSignedIn(false); }
    else setTimeout(update,0);
  });
  window.addEventListener('pageshow',update);
  window.addEventListener('focus',update);
  document.addEventListener('visibilitychange',() => { if (!document.hidden) void update(); });
  window.addEventListener('storage',event => { if (event.key?.includes('auth-token')) void update(); });
})();
