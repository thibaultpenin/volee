#!/usr/bin/env python3
"""Construit les versions publiables de Volée à partir de index.html (format artifact, sans <head>).

  python3 outils/construire.py

- standalone.html : la page seule, à ouvrir dans un navigateur ;
- appli/index.html et appli/sw.js : l'appli installable (écran d'accueil iPhone ou Android),
  à mettre en ligne avec le reste du dossier appli/ (manifeste et icônes).
"""
import hashlib, pathlib, sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
src = (RACINE / 'index.html').read_text(encoding='utf-8')

# 1. Page autonome (même enveloppe que celle de l'aperçu)
(RACINE / 'standalone.html').write_text('''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<style>:root{color-scheme:light;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style>
</head><body>
''' + src + '\n</body></html>\n', encoding='utf-8')

# 2. Appli installable : titre, métas, polices, styles et thème vont dans <head>, l'interface dans <body>
coupe = src.find('\n<main>\n')
if coupe < 0:
    sys.exit('index.html : balise <main> introuvable')
tete, corps = src[:coupe], src[coupe + 1:]
tete = tete.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
# Barre d'état opaque, colorée par theme-color (que l'appli change avec le thème) : lisible en clair comme en sombre
tete = tete.replace('content="black-translucent"', 'content="default"')
page = ('<!doctype html><html lang="fr"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="icon" type="image/png" href="icone-192.png">\n'
        '<link rel="apple-touch-icon" href="icone-180.png">\n'
        '<meta name="mobile-web-app-capable" content="yes">\n'
        + tete + '\n</head><body>\n' + corps +
        "\n<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))</script>\n"
        '</body></html>\n')
appli = RACINE / 'appli'
(appli / 'index.html').write_text(page, encoding='utf-8')

# 3. Service worker : l'appli s'ouvre tout de suite depuis le cache, même sans réseau,
#    et se met à jour en arrière-plan (nouvelle version au lancement suivant).
empreinte = hashlib.sha256(page.encode() + b''.join((appli / f).read_bytes() for f in ('manifest.webmanifest', 'icone-180.png', 'icone-192.png', 'icone-512.png'))).hexdigest()[:10]
(appli / 'sw.js').write_text('''// Généré par outils/construire.py : ne pas modifier à la main.
const V='volee-%s',POLICES='volee-polices';
const COEUR=['./','index.html','manifest.webmanifest','icone-180.png','icone-192.png','icone-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(COEUR)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V&&k!==POLICES).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.host==='fonts.googleapis.com'||u.host==='fonts.gstatic.com'){
    e.respondWith(caches.open(POLICES).then(async c=>{const m=await c.match(r);if(m)return m;const n=await fetch(r);if(n.ok||n.type==='opaque')c.put(r,n.clone());return n}));return}
  if(u.origin!==location.origin)return;
  if(r.mode==='navigate'){
    const frais=fetch(r).then(n=>{if(n.ok){const cp=n.clone();caches.open(V).then(c=>c.put('index.html',cp))}return n});
    e.respondWith(caches.match('index.html').then(m=>m||frais).catch(()=>frais));
    e.waitUntil(frais.catch(()=>{}));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r)));
});
''' % empreinte, encoding='utf-8')
print('standalone.html, appli/index.html et appli/sw.js à jour (version %s)' % empreinte)
