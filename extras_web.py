"""Historial de precios propio, bajadas, buscador global, favoritos y comparador del visitante.
Lo usa generar.py. Datos: registro/precios_historial.json (lo escriben los robots al regenerar)."""
import json
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).parent
HF = BASE / "registro" / "precios_historial.json"


def registrar(prods, pmin):
    """Guarda el precio mínimo de hoy de cada producto. Devuelve {slug: {fecha: precio}}."""
    try:
        h = json.loads(HF.read_text(encoding="utf-8"))
    except Exception:
        h = {}
    hoy = datetime.now().date().isoformat()
    corte = (datetime.now().date() - timedelta(days=730)).isoformat()
    for p in prods:
        m = pmin(p)
        if m:
            h.setdefault(p["slug"], {})[hoy] = round(m, 2)
    for s in h:
        h[s] = {d: v for d, v in h[s].items() if d >= corte}
    HF.parent.mkdir(exist_ok=True)
    HF.write_text(json.dumps(h, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return h


def aplicar_a_fichas(prods, h):
    """Fichas sin historial manual: usan el propio (si hay 2+ fechas). Con historial manual: se le añaden los puntos propios posteriores."""
    for p in prods:
        own = h.get(p["slug"], {})
        man = p.get("historial") or []
        if man:
            ult = max(x["fecha"] for x in man)
            extra = [{"fecha": d, "precio": v} for d, v in sorted(own.items()) if d > ult]
            if extra:
                p["historial"] = man + extra
        elif len(own) >= 2:
            p["historial"] = [{"fecha": d, "precio": v} for d, v in sorted(own.items())]


def bajadas(prods, h, pmin, offers):
    """Lista de (producto, antes, ahora, %, motivo)."""
    hoy = datetime.now().date().isoformat()
    out = []
    for p in prods:
        ahora = pmin(p)
        if not ahora:
            continue
        own = h.get(p["slug"], {})
        previas = sorted(d for d in own if d < hoy)
        if previas:
            antes = own[previas[-1]]
            if ahora < antes * 0.99:
                out.append((p, antes, ahora, (antes - ahora) / antes * 100, f"desde la comprobación del {datetime.fromisoformat(previas[-1]).strftime('%d/%m/%Y')}"))
                continue
        for o in offers(p):
            a = o.get("precio_anterior")
            if a and o.get("precio") and a > o["precio"] * 1.01 and o["precio"] == ahora:
                out.append((p, a, ahora, (a - ahora) / a * 100, f"precio anterior que indica {o.get('tienda', 'la tienda')}"))
                break
    return sorted(out, key=lambda x: -x[3])


def indice(prods, pmin, offers, sec_of):
    res = []
    for p in prods:
        of = [o for o in offers(p) if isinstance(o.get("precio"), (int, float))]
        mn = min(of, key=lambda o: o["precio"]) if of else None
        imgs = [i for i in (p.get("imagenes") or []) if isinstance(i, str) and i.startswith("http")]
        res.append({"s": p["slug"], "n": p["nombre"], "m": p.get("marca") or "", "c": sec_of(p), "t": p.get("categoria") or "",
                    "p": round(mn["precio"], 2) if mn else None, "k": len(of), "e": mn["tienda"] if mn else "", "i": imgs[0] if imgs else ""})
    return res


LABELS = [("from", "desde"), ("none", "No hay resultados"), ("save", "♡ Guardar"), ("saved", "♥ Guardado"), ("rm", "Quitar"),
          ("empty", "Todavía no has guardado ningún producto. Pulsa «Guardar» en la ficha de un producto."),
          ("c_prod", "Producto"), ("c_sec", "Sección"), ("c_type", "Tipo"), ("c_min", "Precio mínimo"), ("c_k", "Tiendas comparadas"),
          ("c_best", "Más barato en"), ("c_see", "Ver ficha"), ("mine", "Mi comparador")]


def labels_html():
    return '<div hidden id="ui">' + "".join(f'<span data-k="{k}">{v}</span>' for k, v in LABELS) + "</div>"


def barra_html():
    return ('<div class="gs"><div class="wrap"><form class="gsf" role="search" onsubmit="return false">'
            '<input id="gs-q" type="search" placeholder="Buscar productos" aria-label="Buscar productos" autocomplete="off">'
            '<a class="gs-mine" href="mi-comparador.html"><span data-k="mine">Mi comparador</span> <b id="gs-n"></b></a>'
            '<div class="gs-res" id="gs-res" hidden></div></form></div></div>')


CSS = """<style>.gs{border-bottom:1px solid rgba(128,138,150,.25)}.gs .wrap{padding-block:8px}.gsf{position:relative;display:flex;gap:12px;align-items:center}
.gsf input{flex:1;min-width:0;padding:9px 12px;border:1px solid rgba(128,138,150,.45);border-radius:8px;font:inherit;background:transparent;color:inherit}
.gs-mine{white-space:nowrap;font-size:.88rem;color:inherit}.gs-mine b{background:currentColor;border-radius:99px;padding:0 7px;font-weight:600}.gs-mine b:empty{display:none}.gs-mine b{color:Canvas;font-size:.8rem}
.gs-res{position:absolute;left:0;right:0;top:100%;z-index:50;background:Canvas;color:CanvasText;border:1px solid rgba(128,138,150,.45);border-radius:10px;max-height:60vh;overflow:auto;box-shadow:0 8px 24px rgba(0,0,0,.18)}
.gs-res a{display:grid;grid-template-columns:44px 1fr auto;gap:10px;align-items:center;padding:8px 10px;text-decoration:none;color:inherit}.gs-res a:hover,.gs-res a:focus{background:rgba(128,138,150,.16)}
.gs-res img{width:44px;height:44px;object-fit:contain;background:#fff;border-radius:6px}.gs-res small{opacity:.7;display:block}.gs-res p{margin:0;padding:12px}
.favb{margin:10px 0;padding:8px 14px;border:1px solid currentColor;border-radius:8px;background:transparent;color:inherit;font:inherit;cursor:pointer}
.cmp-t{width:100%;border-collapse:collapse;font-size:.9rem}.cmp-t td,.cmp-t th{padding:8px;border-bottom:1px solid rgba(128,138,150,.3);vertical-align:top;text-align:left;min-width:130px}.cmp-t img{width:90px;height:90px;object-fit:contain;background:#fff;border-radius:8px}
.cmp-w{overflow-x:auto}.cmp-t button{font:inherit;cursor:pointer}</style>"""

JS = r"""<script>(function(){
var H='href',L={};document.querySelectorAll('#ui [data-k]').forEach(function(e){L[e.dataset.k]=e.textContent});
var pre=/\/(en|pt|fr|it|de)\//.test(location.pathname)?'../':'';
function fav(){try{return JSON.parse(localStorage.getItem('favs')||'[]')}catch(e){return[]}}
function setFav(a){try{localStorage.setItem('favs',JSON.stringify(a))}catch(e){}count()}
function count(){var n=fav().length,b=document.getElementById('gs-n');if(b)b.textContent=n||''}
count();
var idx=null,loading=null;
function load(){if(idx)return Promise.resolve(idx);if(!loading)loading=fetch(pre+'buscar.json').then(function(r){return r.json()}).then(function(j){idx=j;return j}).catch(function(){idx=[];return idx});return loading}
function eur(n){return n==null?'':n.toLocaleString(document.documentElement.lang||'es',{style:'currency',currency:'EUR',maximumFractionDigits:0})}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var q=document.getElementById('gs-q'),res=document.getElementById('gs-res');
if(q){q.addEventListener('focus',load);q.addEventListener('input',function(){var t=q.value.trim().toLowerCase();if(!t){res.hidden=true;return}
 load().then(function(d){var w=t.split(/\s+/),r=d.filter(function(p){var s=(p.n+' '+p.m+' '+p.c+' '+p.t).toLowerCase();return w.every(function(x){return s.indexOf(x)>-1})}).slice(0,8);
 res.innerHTML=r.length?r.map(function(p){return '<a '+H+'="'+esc(p.s)+'.html"><img alt="" loading="lazy" referrerpolicy="no-referrer" src="'+esc(p.i)+'"><span>'+esc(p.n)+'<small>'+esc(p.c)+' · '+esc(p.t)+'</small></span><span>'+(p.p?L.from+' '+eur(p.p):'')+'</span></a>'}).join(''):'<p>'+L.none+'</p>';res.hidden=false})});
 document.addEventListener('click',function(e){if(!e.target.closest('.gsf'))res.hidden=true});q.addEventListener('keydown',function(e){if(e.key==='Escape')res.hidden=true})}
document.querySelectorAll('.favb').forEach(function(b){function paint(){var on=fav().indexOf(b.dataset.slug)>-1;b.textContent=on?L.saved:L.save;b.setAttribute('aria-pressed',on)}
 paint();b.addEventListener('click',function(){var a=fav(),i=a.indexOf(b.dataset.slug);if(i>-1)a.splice(i,1);else a.push(b.dataset.slug);setFav(a);paint()})});
var T=document.getElementById('cmp');if(T){function draw(){var a=fav();load().then(function(d){var m={};d.forEach(function(p){m[p.s]=p});var r=a.map(function(s){return m[s]}).filter(Boolean);
 if(!r.length){T.innerHTML='<p>'+L.empty+'</p>';return}
 var rows=[[L.c_sec,function(p){return esc(p.c)}],[L.c_type,function(p){return esc(p.t)}],[L.c_min,function(p){return p.p?'<b>'+eur(p.p)+'</b>':''}],[L.c_k,function(p){return p.k}],[L.c_best,function(p){return esc(p.e)}]];
 var best=Math.min.apply(null,r.map(function(p){return p.p||1e9}));
 T.innerHTML='<div class="cmp-w"><table class="cmp-t"><tr><th>'+L.c_prod+'</th>'+r.map(function(p){return '<td><img alt="" referrerpolicy="no-referrer" src="'+esc(p.i)+'"><br><a '+H+'="'+esc(p.s)+'.html">'+esc(p.n)+'</a><br><button type="button" data-rm="'+esc(p.s)+'">'+L.rm+'</button></td>'}).join('')+'</tr>'+
 rows.map(function(x){return '<tr><th>'+x[0]+'</th>'+r.map(function(p){var v=x[1](p);return '<td'+(x[0]===L.c_min&&p.p===best&&r.length>1?' style="outline:2px solid #12906b"':'')+'>'+v+'</td>'}).join('')+'</tr>'}).join('')+
 '<tr><th></th>'+r.map(function(p){return '<td><a '+H+'="'+esc(p.s)+'.html">'+L.c_see+'</a></td>'}).join('')+'</tr></table></div>';
 T.querySelectorAll('[data-rm]').forEach(function(b){b.addEventListener('click',function(){setFav(fav().filter(function(s){return s!==b.dataset.rm}));draw()})})})}draw()}
})()</script>"""
