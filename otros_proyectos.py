"""Banda "Otros proyectos": banners propios (house ads) leídos de ads-stock (ads.json en GitHub Pages).
Mismo comportamiento que pdf2docx-app: pares de tarjetas, rotación cada 3 s, puntos de navegación.
Se inyecta en todas las páginas antes del pie. Configurable en sitio.banners_propios."""
import json

DEFECTO = {"activo": True,
           "catalogo": "https://lhamat123.github.io/ads-stock/ads.json",
           "base": "https://lhamat123.github.io/ads-stock/",
           "titulo": "Otros proyectos",
           "subtitulo": "Más herramientas del mismo autor.",
           "segundos": 3}


def cfg(site):
    c = dict(DEFECTO)
    c.update((site or {}).get("banners_propios") or {})
    return c


CSS = """
.apps-band{border-top:1px solid var(--line);padding:40px 0 48px;margin-top:24px}
.apps-band h2{margin:0 0 4px;font-size:20px}.apps-band .fine{margin:0 0 20px}
.apps-band .banners-stage{position:relative;overflow:hidden;border-radius:14px;max-width:900px}
.banner-pair{display:none;gap:12px;width:100%}.banner-pair.visible{display:flex}
.banner-card{flex:1;min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;display:flex;flex-direction:column}
.banner-card:hover{border-color:var(--muted)}
.banner-img{width:100%;height:60px;background:var(--bg);display:flex;align-items:center;justify-content:center;font-size:2rem}
.banner-img img{width:100%;height:100%;object-fit:contain;object-position:center}
.banner-info{padding:12px 16px;flex:1}.banner-name{font-weight:600;font-size:15px;margin-bottom:2px}
.banner-desc{font-size:13px;color:var(--muted);line-height:1.4}
.banner-cta{margin:4px 16px 14px;font-size:13px;font-weight:600;color:var(--ink)}
.banner-dots{display:flex;gap:8px;justify-content:center;margin-top:14px;max-width:900px}
.banner-dot{width:8px;height:8px;border-radius:50%;background:var(--line);border:0;padding:0;cursor:pointer}
.banner-dot.active{background:var(--accent)}
.banner-pair.flash-in{animation:bpIn .4s ease-out forwards}.banner-pair.flash-out{animation:bpOut .3s ease-in forwards}
@keyframes bpIn{0%{opacity:0;transform:scale(1.02)}100%{opacity:1;transform:none}}
@keyframes bpOut{0%{opacity:1}100%{opacity:0}}
@media (max-width:600px){.banner-pair{flex-direction:column}.banner-card{flex:none;width:100%}}
@media (prefers-reduced-motion:reduce){.banner-pair.flash-in,.banner-pair.flash-out{animation:none}}
"""

JS = r"""(function(){
var C=%s,wrap=document.getElementById('banners-wrap'),dots=document.getElementById('banner-dots');
if(!wrap)return;var band=wrap.closest('.apps-band');
function hide(){if(band)band.style.display='none'}
function safe(u){return /^https:\/\//i.test(u||'')}
fetch(C.catalogo).then(function(r){return r.json()}).then(function(d){
 var apps=(d.apps||[]).filter(function(a){return a.active&&a.ads&&a.ads.length});
 if(!apps.length){hide();return}
 var stage=document.createElement('div');stage.className='banners-stage';
 function card(app){
  var b=app.ads.find(function(a){return a.type==='banner'&&a.active})||app.ads[0];
  var href=app.website_url||app.download_url||'';
  var el=document.createElement(safe(href)?'a':'div');el.className='banner-card';
  if(safe(href)){el.href=href;el.target='_blank';el.rel='noopener sponsored'}
  var box=document.createElement('div');box.className='banner-img';
  if(b&&b.image){var im=document.createElement('img');im.src=C.base+b.image;im.alt=app.name;im.loading='lazy';im.onerror=function(){box.textContent='📱'};box.appendChild(im)}else{box.textContent='📱'}
  var info=document.createElement('div');info.className='banner-info';
  var n=document.createElement('div');n.className='banner-name';n.textContent=app.name;
  var t=document.createElement('div');t.className='banner-desc';t.textContent=app.description||'';
  info.appendChild(n);info.appendChild(t);el.appendChild(box);el.appendChild(info);
  if(safe(href)){var c=document.createElement('div');c.className='banner-cta';c.textContent=app.download_url&&!app.website_url?'⬇ Descargar':'🌐 Ver proyecto';el.appendChild(c)}
  return el}
 var pairs=[];
 for(var i=0;i<apps.length;i+=2){
  var p=document.createElement('div');p.className='banner-pair'+(i===0?' visible':'');
  var a0=i,a1=i+1;if(a1>=apps.length&&apps.length>1){a0=apps.length-2;a1=apps.length-1}
  p.appendChild(card(apps[a0]));if(a1<apps.length)p.appendChild(card(apps[a1]));
  stage.appendChild(p);pairs.push(p);
  var dt=document.createElement('button');dt.type='button';dt.setAttribute('aria-label','Ver grupo '+(pairs.length));
  dt.className='banner-dot'+(i===0?' active':'');(function(k){dt.addEventListener('click',function(){go(k)})})(pairs.length-1);dots.appendChild(dt)}
 wrap.innerHTML='';wrap.appendChild(stage);
 var cur=0;
 function go(n){if(n===cur)return;var prev=cur;cur=n;
  pairs[prev].classList.add('flash-out');
  setTimeout(function(){pairs[prev].classList.remove('visible','flash-out');pairs[cur].classList.add('visible','flash-in');
   setTimeout(function(){pairs[cur].classList.remove('flash-in')},400)},300);
  Array.prototype.forEach.call(dots.children,function(d,k){d.classList.toggle('active',k===cur)})}
 if(pairs.length>1&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches))
  setInterval(function(){go((cur+1)%%pairs.length)},C.segundos*1000);
}).catch(hide);
})();"""


def html(site):
    c = cfg(site)
    if not c.get("activo"):
        return ""
    js = JS % json.dumps({"catalogo": c["catalogo"], "base": c["base"], "segundos": c["segundos"]})
    return (f'<div class="wrap"><aside class="apps-band" aria-label="{c["titulo"]}"><h2>{c["titulo"]}</h2>'
            f'<p class="fine">{c["subtitulo"]}</p><div id="banners-wrap"></div><div class="banner-dots" id="banner-dots"></div></aside></div>'
            f'<script>{js}</script>')
