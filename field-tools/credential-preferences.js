/* CableMint browser sign-in preferences. Auth tokens are still usable by same-origin application code. */
(() => {
  const vaultName = 'cablemint-auth-preferences';
  const text = new TextEncoder();
  const decode = new TextDecoder();
  let openVault;
  let encryptionKey;

  function vault() {
    if (!openVault) openVault = new Promise((resolve, reject) => {
      const request = indexedDB.open(vaultName, 1);
      request.onupgradeneeded = () => request.result.createObjectStore('entries');
      request.onsuccess = () => resolve(request.result);
      request.onerror = request.onblocked = () => reject(new Error('Browser storage unavailable'));
    });
    return openVault;
  }

  async function transaction(mode, operation) {
    const db = await vault();
    return new Promise((resolve, reject) => {
      const tx = db.transaction('entries', mode);
      let result;
      tx.oncomplete = () => resolve(result);
      tx.onerror = tx.onabort = () => reject(new Error('Browser storage unavailable'));
      operation(tx.objectStore('entries'), (value) => { result = value; });
    });
  }

  function key() {
    if (!encryptionKey) encryptionKey = (async () => {
      const candidate = await crypto.subtle.generateKey({ name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
      return transaction('readwrite', (store, done) => {
        const request = store.get('vault-key');
        request.onsuccess = () => {
          if (!request.result) store.add(candidate, 'vault-key');
          done(request.result ?? candidate);
        };
      });
    })();
    return encryptionKey;
  }

  async function seal(name, value) {
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const data = await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: text.encode(name) }, await key(), text.encode(value));
    return { iv: [...iv], data: [...new Uint8Array(data)] };
  }

  async function unseal(name, value) {
    return decode.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: Uint8Array.from(value.iv), additionalData: text.encode(name) },
      await key(), Uint8Array.from(value.data)));
  }

  const read = (name) => transaction('readonly', (store, done) => {
    const request = store.get(name);
    request.onsuccess = () => done(request.result);
  });

  function create(apiUrl) {
    const { hostname, protocol, port, username, password } = new URL(apiUrl);
    if (protocol !== 'https:' || port || username || password || !/^[a-z0-9]{20}\.supabase\.co$/.test(hostname)) {
      throw new Error('Invalid CableMint authentication origin');
    }
    const primary = `sb-${hostname.split('.')[0]}-auth-token`;
    const epochKey = `epoch:${primary}`;
    const emailKey = `email:${primary}`;
    const tabKey = (name) => `cablemint.tab:${name}`;
    const browserKey = (name) => `remember:${name}`;
    const memory = new Map();
    let epoch;
    let remember = false;
    let newSignIn;
    const authKey = (name) => name === primary || name.startsWith(`${primary}-`);

    async function generation() {
      return (await read(epochKey)) ?? 0;
    }

    async function getItem(name) {
      if (!authKey(name)) return null;
      if (memory.has(name)) {
        try { if (epoch !== await generation()) return null; } catch { /* This tab still has its in-memory session. */ }
        return memory.get(name);
      }
      try {
        const current = await generation();
        if (epoch !== undefined && current !== epoch) return null;
        epoch = current;
        let tab;
        try { tab = JSON.parse(sessionStorage.getItem(tabKey(name))); } catch { /* Session storage is optional. */ }
        if (tab?.epoch === current) return await unseal(tabKey(name), tab.value);
        const stored = await read(browserKey(name));
        if (stored?.epoch === current) {
          remember = true;
          return await unseal(browserKey(name), stored.value);
        }
      } catch { /* Storage and Web Crypto may be unavailable in restricted browsers. */ }

      // Load an existing first-party Supabase session once. Future sign-ins never write this key.
      try {
        const legacy = localStorage.getItem(name);
        if (legacy !== null && epoch === 0) {
          await setItem(name, legacy);
          localStorage.removeItem(name);
          return legacy;
        }
      } catch { /* Keep the signed-out fallback. */ }
      return null;
    }

    async function setItem(name, value) {
      if (!authKey(name)) return;
      try { localStorage.removeItem(name); } catch { /* Legacy cleanup is best effort. */ }
      try {
        const current = await generation();
        if (epoch === undefined) epoch = current;
        if (epoch !== current) return;
        if (name === primary && newSignIn !== undefined) {
          remember = newSignIn;
          newSignIn = undefined;
        }
        const persist = remember;
        const destination = persist ? browserKey(name) : tabKey(name);
        const sealed = await seal(destination, value);
        const saved = await transaction('readwrite', (store, done) => {
          const guard = store.get(epochKey);
          guard.onsuccess = () => {
            if ((guard.result ?? 0) !== current) return done(false);
            if (persist) store.put({ epoch: current, value: sealed }, browserKey(name));
            else store.delete(browserKey(name));
            done(true);
          };
        });
        if (!saved) return;
        memory.delete(name);
        try {
          if (persist) sessionStorage.removeItem(tabKey(name));
          else sessionStorage.setItem(tabKey(name), JSON.stringify({ epoch: current, value: sealed }));
        } catch { if (!persist) memory.set(name, value); }
      } catch { memory.set(name, value); }
    }

    async function removeItem(name) {
      if (!authKey(name)) return;
      memory.delete(name);
      try { sessionStorage.removeItem(tabKey(name)); } catch { /* Storage is optional. */ }
      try { localStorage.removeItem(name); } catch { /* Legacy cleanup is best effort. */ }
      try {
        await transaction('readwrite', (store, done) => {
          store.delete(browserKey(name));
          if (name !== primary) return;
          const previous = store.get(epochKey);
          previous.onsuccess = () => {
            const next = (previous.result ?? 0) + 1;
            store.put(next, epochKey);
            done(next);
          };
        });
      } catch { /* Memory and available tab storage were already cleared. */ }
    }

    async function prepareSignIn(keepSession) {
      try { epoch = await generation(); } catch { /* Memory-only fallback. */ }
      newSignIn = keepSession === true;
    }

    async function rememberEmail(email, keepEmail) {
      if (keepEmail && (typeof email !== 'string' || email.length > 254 || !email.includes('@'))) return false;
      try {
        const value = keepEmail ? await seal(emailKey, email) : null;
        await transaction('readwrite', (store) => value ? store.put(value, emailKey) : store.delete(emailKey));
        return true;
      } catch { return false; }
    }

    async function savedEmail() {
      try {
        const saved = await read(emailKey);
        return saved ? await unseal(emailKey, saved) : '';
      } catch { return ''; }
    }

    return { storage: { getItem, setItem, removeItem }, prepareSignIn, cancelSignIn() { newSignIn = undefined; }, rememberEmail, savedEmail };
  }

  function canSaveWithManager() {
    return typeof window.PasswordCredential === 'function' && typeof navigator.credentials?.store === 'function';
  }

  async function saveWithManager(email, password) {
    if (!canSaveWithManager()) return false;
    try {
      await navigator.credentials.store(new window.PasswordCredential({ id: email, password }));
      return true;
    } catch { return false; }
  }

  window.CableMintCredentialPreferences = { create, canSaveWithManager, saveWithManager };
})();
