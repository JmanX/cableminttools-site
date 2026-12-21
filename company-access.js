/* Use the same verified workspace discovery as the Company dashboard.
   The result is only a navigation hint; the dashboard still enforces access. */
(() => {
  const ENDPOINT = 'https://teams-api.cableminttools.com/v1/workspaces';
  const roles = new Set(['owner', 'admin', 'technician']);
  const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;
  let recent = null;
  function reset() {
    recent?.controller.abort();
    recent = null;
  }
  async function hasCompany(session) {
    const token = session?.access_token;
    const userId = session?.user?.id;
    if (typeof token !== 'string' || !token || typeof userId !== 'string' || !userId) {
      reset();
      return false;
    }
    // Deduplicate simultaneous page, focus and auth-state events. Do not persist
    // either the token or membership result beyond this page's short-lived state.
    if (recent?.token === token && recent.userId === userId &&
        (!recent.done || Date.now() - recent.checkedAt < 2000)) return recent.promise;
    reset();
    const entry = {token, userId, controller: new AbortController(), done: false, checkedAt: 0, promise: null};
    recent = entry;
    entry.promise = (async () => {
      const timeout = setTimeout(() => entry.controller.abort(), 6000);
      try {
        const response = await fetch(ENDPOINT, {
          method: 'GET',
          headers: {Authorization: 'Bearer ' + token, Accept: 'application/json'},
          credentials: 'omit', cache: 'no-store', redirect: 'error',
          referrerPolicy: 'no-referrer', signal: entry.controller.signal
        });
        if (!response.ok || response.redirected) return false;
        const body = await response.json();
        // teams_private.workspaces() returns {personal, companies}. Accept the
        // same payload if transported inside the API's data envelope.
        const list = body?.companies ?? body?.data?.companies;
        return recent === entry && Array.isArray(list) && list.some(company =>
          typeof company?.id === 'string' && uuid.test(company.id) &&
          roles.has(company.role) && (company.status === undefined || company.status === 'active'));
      } catch { return false; }
      finally { clearTimeout(timeout); entry.done = true; entry.checkedAt = Date.now(); }
    })();
    return entry.promise;
  }
  window.CableMintCompanyAccess = {hasCompany, reset};
})();
