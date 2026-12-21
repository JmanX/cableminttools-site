/* Public navigation shares Field Tools' protected browser session storage.
   These links never grant access; Company authorization remains on the server. */
(() => {
  const sdk = window.supabase;
  const preferences = window.CableMintCredentialPreferences;
  if (!sdk?.createClient || !preferences?.create) return;
  const URL = 'https://kgbrhdjbeosljpwghxte.supabase.co';
  const KEY = 'sb_publishable_N8a6FEiRxjl1kz_k798nTQ_CsPpLo0y';
  const loginLinks = Array.from(document.querySelectorAll('a[href="/field-tools/?auth=login"]'));
  const signupLinks = Array.from(document.querySelectorAll('a[href="/field-tools/?auth=signup"]'));
  const companyLinks = Array.from(document.querySelectorAll('[data-cm-company-link]'));
  const original = new Map([...loginLinks, ...signupLinks].map(link => [link, { href: link.getAttribute('href'), text: link.textContent }]));
  let auth;
  try {
    auth = sdk.createClient(URL, KEY, {auth: {storage: preferences.create(URL).storage, autoRefreshToken: false, detectSessionInUrl: false}});
  } catch { return; }
  function setSignedIn(signed, companyAccess = false) {
    for (const link of loginLinks) {
      link.textContent = signed ? 'My Account' : original.get(link).text;
      link.setAttribute('href', signed ? '/field-tools/' : original.get(link).href);
    }
    for (const link of signupLinks) {
      const companyAction = link.dataset.cmAccount === 'company-action';
      link.replaceChildren();
      if (signed && companyAccess && companyAction) {
        const full = document.createElement('span');
        full.className = 'cmnav-company-label-full';
        full.textContent = 'Company Dashboard';
        const compact = document.createElement('span');
        compact.className = 'cmnav-company-label-short';
        compact.textContent = 'Dashboard';
        link.append(full, compact);
        link.setAttribute('aria-label','Company Dashboard');
        link.setAttribute('href','/company/workspace/');
      } else {
        link.textContent = signed ? (companyAction ? 'Field Tools' : 'Open Field Tools') : original.get(link).text;
        link.removeAttribute('aria-label');
        link.setAttribute('href',signed ? '/field-tools/' : original.get(link).href);
      }
    }
    companyLinks.forEach(link => { link.hidden = !(signed && companyAccess); });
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
      const allowed = await window.CableMintCompanyAccess?.hasCompany(session);
      if (seq === request) setSignedIn(true, allowed === true);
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
