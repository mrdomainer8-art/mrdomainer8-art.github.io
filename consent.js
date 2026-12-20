/* asipic.com consent gate: Analytics + AdSense load only after consent */
(function () {
  var K = 'asipic_cookie_consent';
  var GA = 'G-NHF2B64XN6';
  var ADS = 'ca-pub-1492967377825417';
  var T = {
    ar: {
      t: 'نستعمل ملفات تعريف الارتباط لقياس الزيارات (Google Analytics) ولعرض الإعلانات (Google AdSense). لا نحمّل أي منهما قبل موافقتك، ويمكنك الرفض أو تغيير اختيارك في أي وقت من رابط إعدادات ملفات الارتباط أسفل الصفحة.',
      y: 'قبول الكل', n: 'رفض', s: 'إعدادات ملفات الارتباط', more: 'التفاصيل في سياسة الخصوصية'
    },
    fr: {
      t: "Nous utilisons des cookies pour mesurer l'audience (Google Analytics) et afficher des annonces (Google AdSense). Rien n'est chargé avant votre accord ; vous pouvez refuser ou changer d'avis à tout moment via le lien Paramètres des cookies en bas de page.",
      y: 'Tout accepter', n: 'Refuser', s: 'Paramètres des cookies', more: 'Détails dans la politique de confidentialité'
    }
  };
  function lang() { return document.documentElement.lang === 'fr' ? 'fr' : 'ar'; }
  function stored() { try { return localStorage.getItem(K); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(K, v); } catch (e) {} }

  function loadGA() {
    if (window.__gaLoaded) return; window.__gaLoaded = 1;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA; document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date()); window.gtag('config', GA, { anonymize_ip: true });
  }
  function gtagc() { window.dataLayer = window.dataLayer || []; window.gtag = window.gtag || function () { window.dataLayer.push(arguments); }; return window.gtag; }
  function consentUpdate(state) {
    var g = gtagc();
    g('consent', 'update', { ad_storage: state, ad_user_data: state, ad_personalization: state, analytics_storage: state });
  }
  function loadAds() {
    if (window.__adsLoaded) return; window.__adsLoaded = 1;
    if (document.querySelector('script[src*="adsbygoogle.js"]')) return;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADS;
    s.crossOrigin = 'anonymous'; document.head.appendChild(s);
  }
  function apply(v) { if (v === 'yes') { consentUpdate('granted'); loadGA(); loadAds(); } else { consentUpdate('denied'); } }

  function css() {
    var st = document.createElement('style');
    st.textContent = '#ck{position:fixed;inset-inline:0;bottom:0;z-index:9999;background:#14201c;color:#fff;padding:14px 18px;display:flex;gap:14px;flex-wrap:wrap;align-items:center;justify-content:center;font-size:14px;line-height:1.7;box-shadow:0 -2px 14px rgba(0,0,0,.25)}' +
      '#ck p{margin:0;max-width:760px}#ck a{color:#9ee6c8}#ck .b{display:flex;gap:8px;flex-wrap:wrap}' +
      '#ck button{cursor:pointer;border:0;border-radius:10px;padding:8px 16px;font-weight:700;font-family:inherit}' +
      '#ck #cky{background:#0f7a5c;color:#fff}#ck #ckn{background:#3a4a44;color:#fff}' +
      '#ckset{position:fixed;inset-inline-start:10px;bottom:6px;font-size:12px;color:#5a6b64;background:none;border:0;cursor:pointer;text-decoration:underline;z-index:9998}';
    document.head.appendChild(st);
  }
  function render() {
    if (document.getElementById('ck')) return;
    var d = T[lang()];
    var box = document.createElement('div');
    box.id = 'ck'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-live', 'polite');
    box.innerHTML = '<p id="ckt"></p><p style="margin:0"><a id="ckmore" href="/privacy/"></a></p>' +
      '<div class="b"><button id="cky" type="button"></button><button id="ckn" type="button"></button></div>';
    document.body.appendChild(box);
    document.getElementById('ckt').textContent = d.t;
    var m = document.getElementById('ckmore'); m.textContent = d.more;
    document.getElementById('cky').textContent = d.y;
    document.getElementById('ckn').textContent = d.n;
    document.getElementById('cky').onclick = function () { save('yes'); apply('yes'); box.remove(); };
    document.getElementById('ckn').onclick = function () { save('no'); box.remove(); };
  }
  function settingsLink() {
    if (document.getElementById('ckset')) return;
    var b = document.createElement('button');
    b.id = 'ckset'; b.type = 'button'; b.textContent = T[lang()].s;
    b.onclick = function () { render(); };
    document.body.appendChild(b);
  }
  function init() {
    css();
    var v = stored();
    if (v) { apply(v); } else { render(); }
    settingsLink();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
