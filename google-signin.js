// Google sign-in with Google's own button (Google Identity Services).
//
// Why: with Supabase's redirect flow (sb.auth.signInWithOAuth) Google's page says
// "Sign in to <project>.supabase.co", because the sign-in returns through Supabase.
// Here Google hands the sign-in token straight to this page and Supabase checks it
// (sb.auth.signInWithIdToken), so nothing goes through the supabase.co address.
// Docs: https://supabase.com/docs/guides/auth/social-login/auth-google
//
// Each page keeps its own "Sign In" button. Once Google's script loads, that button is
// hidden and Google's button is shown in its place, following the same show/hide state.
// If Google's script can't load (blocked, offline), the old button and redirect flow stay.
//
// The client ID is public by design; it is the Web client in Google Cloud project
// "secret-wars-reading-guide", which also has to list this site under
// "Authorized JavaScript origins" (https://ilikevega.github.io).
const GOOGLE_CLIENT_ID = '121487408290-sdlhnt6ab7rfjee0scerl6ca9qk9og0a.apps.googleusercontent.com';

(function () {
  // Buttons the pages already have: [element id, Google button size]
  const BUTTONS = [['sign-in-btn', 'small'], ['hero-sign-in-btn', 'small']];
  let rawNonce = null;

  function supabaseClient() {
    return (typeof sb !== 'undefined' && sb) ? sb : null;
  }

  async function sha256Hex(text) {
    const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return [...new Uint8Array(bytes)].map(b => b.toString(16).padStart(2, '0')).join('');
  }

  async function onCredential(response) {
    const client = supabaseClient();
    if (!client) return;
    const { error } = await client.auth.signInWithIdToken({
      provider: 'google',
      token: response.credential,
      nonce: rawNonce,
    });
    if (error) {
      console.error('Google sign-in failed', error);
      alert('Sign-in failed: ' + error.message);
    }
    // Success: the page's onAuthStateChange handler updates the UI and loads progress.
  }

  function mirrorDisplay(original, holder) {
    const sync = () => { holder.style.display = original.style.display === 'none' ? 'none' : 'inline-flex'; };
    sync();
    new MutationObserver(sync).observe(original, { attributes: true, attributeFilter: ['style'] });
  }

  async function setup() {
    if (!supabaseClient() || !window.google?.accounts?.id) return;
    // Opened from the Home Screen, the page runs as its own app, where Google's popup may not
    // be able to hand the sign-in back. Keep the plain button and its redirect flow there.
    if (matchMedia('(display-mode: standalone)').matches || navigator.standalone) return;
    const light = matchMedia('(prefers-color-scheme: light)').matches;
    rawNonce = crypto.randomUUID() + crypto.randomUUID();
    google.accounts.id.initialize({
      client_id: GOOGLE_CLIENT_ID,
      callback: onCredential,
      nonce: await sha256Hex(rawNonce),
      ux_mode: 'popup',
      auto_select: false,
      itp_support: true,
      // Plain popup rather than the browser's FedCM dialog: FedCM failed silently in a
      // browser not signed in to Google, and Safari doesn't support it.
      use_fedcm_for_button: false,
    });
    for (const [id, size] of BUTTONS) {
      const original = document.getElementById(id);
      if (!original) continue;
      const holder = document.createElement('div');
      holder.className = 'gsi-button';
      holder.style.alignItems = 'center';
      original.insertAdjacentElement('afterend', holder);
      google.accounts.id.renderButton(holder, {
        type: 'standard', theme: light ? 'outline' : 'filled_black', size, shape: 'pill',
        text: 'signin', logo_alignment: 'left',
      });
      original.classList.add('gsi-replaced');
      mirrorDisplay(original, holder);
    }
  }

  // Hide the original buttons once Google's button has replaced them.
  const style = document.createElement('style');
  // Google's button is a frame. On a page that declares a dark colour scheme, a frame that
  // doesn't gets a white box behind it unless the frame element is marked light.
  style.textContent = '.gsi-replaced { display: none !important; } .gsi-button, .gsi-button iframe { color-scheme: light; }';
  document.head.appendChild(style);

  const script = document.createElement('script');
  script.src = 'https://accounts.google.com/gsi/client';
  script.async = true;
  script.onload = () => { setup().catch(err => console.error('Google sign-in setup failed', err)); };
  document.head.appendChild(script);
})();
