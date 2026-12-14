"""Panel de estadísticas: catálogo (real, de productos.json) + tráfico (GoatCounter).
  python3 estadisticas.py traer     -> descarga el tráfico a registro/trafico.json (necesita GOATCOUNTER_TOKEN y goatcounter.txt)
  python3 estadisticas.py pagina    -> crea sitio/estadisticas.html (privada: noindex, fuera del sitemap)
generar.py llama a pagina() solo. Sin datos de tráfico el panel muestra el catálogo y avisa de qué falta."""
import csv, json, os, re, sys, urllib.request, urllib.parse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).parent
TRAF = BASE / "registro" / "trafico.json"


def _codigo(site=None):
    c = ((site or {}).get("goatcounter") or "").strip()
    f = BASE / "goatcounter.txt"
    return c or (f.read_text(encoding="utf-8").strip() if f.exists() else "")


def traer(dias=30):
    cod, tok = _codigo(), os.environ.get("GOATCOUNTER_TOKEN", "").strip()
    if not cod or not tok:
        print("Estadísticas: falta goatcounter.txt o el secreto GOATCOUNTER_TOKEN; no se descarga nada.")
        return
    fin = datetime.now(timezone.utc)
    ini = fin - timedelta(days=dias)
    q = {"start": ini.strftime("%Y-%m-%dT00:00:00Z"), "end": fin.strftime("%Y-%m-%dT23:59:59Z")}

    def get(ruta, extra=None):
        url = f"https://{cod}.goatcounter.com/api/v0/{ruta}?" + urllib.parse.urlencode({**q, **(extra or {})})
        rq = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(rq, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print("Aviso API", ruta, e)
            return {}

    out = {"actualizado": fin.isoformat(timespec="minutes"), "dias": dias}
    out["total"] = get("stats/total")
    hits, after = [], None
    for _ in range(5):
        r = get("stats/hits", {"limit": 100, **({"exclude_paths": after} if False else {})})
        hits += r.get("hits", [])
        if not r.get("more"):
            break
        break  # una página de 100 basta; paginar exige exclude_paths y no compensa
    out["hits"] = [{"path": h.get("path"), "title": h.get("title"), "event": h.get("event"), "count": h.get("count")} for h in hits]
    for k in ("toprefs", "browsers", "systems", "locations", "languages", "sizes"):
        out[k] = [{"name": s.get("name"), "count": s.get("count")} for s in get(f"stats/{k}", {"limit": 20}).get("stats", [])]
    TRAF.parent.mkdir(exist_ok=True)
    TRAF.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print("Estadísticas: tráfico guardado en", TRAF)


def catalogo(cfg):
    prods = [p for p in cfg["productos"] if p.get("estado") != "borrador" and p.get("activo") is not False]
    sec = Counter(); precios = defaultdict(list); tiendas = Counter(); gana = Counter(); bajadas = []; afil = 0; tot = 0
    antig = Counter(); hoy = datetime.now().date(); hist = Counter(); lista = []
    canon = {}
    for p in prods:
        for o in p.get("ofertas") or []:
            o["tienda"] = canon.setdefault(o["tienda"].strip().lower().replace(".es", ""), o["tienda"].strip())
    for p in prods:
        of = [o for o in (p.get("ofertas") or []) if isinstance(o.get("precio"), (int, float))]
        s = p.get("seccion") or "Otros"; sec[s] += 1
        if not of:
            continue
        mn = min(of, key=lambda o: o["precio"]); gana[mn["tienda"]] += 1
        precios[s].append(mn["precio"]); hist[min(int(mn["precio"] // 100), 15) * 100] += 1
        for o in of:
            tot += 1; tiendas[o["tienda"]] += 1; afil += bool(o.get("afiliado") and o.get("enlace") and "TU-" not in o.get("enlace", ""))
            try:
                d = (hoy - datetime.fromisoformat(p["fecha_precio"]).date()).days if p.get("fecha_precio") else 99
            except Exception:
                d = 99
            antig["≤1 día" if d <= 1 else "2–7 días" if d <= 7 else "8–30 días" if d <= 30 else "más de 30"] += 1
            if o.get("precio_anterior") and o["precio_anterior"] > o["precio"]:
                bajadas.append({"p": p["nombre"], "t": o["tienda"], "a": o["precio_anterior"], "n": o["precio"]})
        lista.append({"slug": p["slug"], "n": p["nombre"], "s": s, "m": mn["precio"], "t": mn["tienda"], "k": len(of)})
    bajadas.sort(key=lambda b: (b["a"] - b["n"]) / b["a"], reverse=True)
    return {"productos": len(prods), "ofertas": tot, "tiendas": len(tiendas), "afiliadas": afil,
            "secciones": [{"n": k, "c": v, "pm": round(sum(precios[k]) / len(precios[k]), 2) if precios[k] else 0} for k, v in sec.most_common()],
            "tiendas_top": tiendas.most_common(12), "gana": gana.most_common(10), "antig": [[k, antig[k]] for k in ("≤1 día", "2–7 días", "8–30 días", "más de 30") if antig[k]],
            "hist": sorted(hist.items()), "bajadas": bajadas[:8], "lista": lista}


def _slug_de(t):
    m = re.search(r"([^/]+)\.html", str(t or ""))
    return m.group(1) if m else None


def _json(ruta):
    try:
        return json.loads((BASE / ruta).read_text(encoding="utf-8"))
    except Exception:
        return None


def negocio(cfg, cat, tr):
    """Cobertura de afiliación, ingresos (INGRESOS.csv), páginas sin clics y precios a revisar por prioridad."""
    prods = {p["slug"]: p for p in cfg["productos"] if p.get("estado") != "borrador" and p.get("activo") is not False}
    nombre = lambda s: prods[s]["nombre"] if s in prods else s
    vistas, clics, clics_t = Counter(), Counter(), Counter()
    if tr:
        for x in tr.get("hits", []):
            if x.get("event"):
                s = _slug_de((re.search(r"desde (.*)$", x.get("title") or "") or [None, ""])[1])
                if s:
                    clics[s] += x.get("count", 0)
                clics_t[str(x.get("path", ""))[3:]] += x.get("count", 0)
            else:
                s = _slug_de(x.get("path"))
                if s in prods:
                    vistas[s] += x.get("count", 0)
    # cobertura
    por_t, por_s = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for p in prods.values():
        for o in p.get("ofertas", []):
            real = bool(o.get("afiliado") and o.get("enlace") and "TU-" not in o["enlace"])
            for d, k in ((por_t, o["tienda"].strip()), (por_s, p.get("seccion") or "Otros")):
                d[k][0] += 1
                d[k][1] += real
    cob = {"tiendas": sorted([[k, v[0], v[1]] for k, v in por_t.items()], key=lambda r: -r[1])[:12],
           "secciones": sorted([[k, v[0], v[1]] for k, v in por_s.items()], key=lambda r: -r[1])}
    # ingresos
    ing = {"filas": 0, "pedidos": 0, "comision": 0.0, "paginas": [], "tiendas": []}
    f = BASE / "INGRESOS.csv"
    if f.exists():
        pp, tt = defaultdict(lambda: [0, 0.0]), defaultdict(lambda: [0, 0.0])
        for r in csv.DictReader(f.read_text(encoding="utf-8-sig").splitlines()):
            try:
                ped, com = int(float(r.get("pedidos") or 0)), float((r.get("comision_eur") or "0").replace(",", "."))
            except ValueError:
                continue
            ing["filas"] += 1; ing["pedidos"] += ped; ing["comision"] += com
            if r.get("subid"):
                pp[r["subid"].strip()][0] += ped; pp[r["subid"].strip()][1] += com
            if r.get("tienda"):
                tt[r["tienda"].strip()][0] += ped; tt[r["tienda"].strip()][1] += com
        ing["comision"] = round(ing["comision"], 2)
        ing["paginas"] = sorted([{"n": nombre(k), "pedidos": v[0], "com": round(v[1], 2), "clics": clics.get(k, 0),
                                  "epc": round(v[1] / clics[k], 2) if clics.get(k) else None,
                                  "conv": round(v[0] / clics[k] * 100, 1) if clics.get(k) else None} for k, v in pp.items()], key=lambda r: -r["com"])[:12]
        ing["tiendas"] = sorted([[k, v[0], round(v[1], 2)] for k, v in tt.items()], key=lambda r: -r[2])[:10]
    # sin clics
    sin = sorted([{"n": nombre(s), "v": v, "c": clics.get(s, 0), "r": round(clics.get(s, 0) / v * 100, 1)} for s, v in vistas.items()
                  if v >= 20 and clics.get(s, 0) / v < 0.02], key=lambda r: -r["v"])[:12]
    # precios a revisar por prioridad
    rev = defaultdict(list)
    rf = BASE / "revisar.txt"
    if rf.exists():
        for l in rf.read_text(encoding="utf-8").splitlines():
            t = [x.strip() for x in l.split("|")]
            if len(t) >= 4:
                rev[t[0]].append({"t": t[1], "u": t[3]})
    hoy = datetime.now().date()
    pri = []
    for s, p in prods.items():
        try:
            edad = (hoy - datetime.fromisoformat(p.get("fecha_precio", "")[:10]).date()).days
        except Exception:
            edad = 90
        if edad < 14 and s not in rev:
            continue
        pri.append({"n": p["nombre"], "edad": edad, "v": vistas.get(s, 0), "of": rev.get(s, [])[:4],
                    "pt": (vistas.get(s, 0) + 1) * min(edad, 90)})
    pri.sort(key=lambda r: -r["pt"])
    return {"cob": cob, "ing": ing, "sin": sin, "pri": pri[:15], "hay_trafico": bool(tr)}


def pagina(cfg):
    cat = catalogo(cfg)
    tr = json.loads(TRAF.read_text(encoding="utf-8")) if TRAF.exists() else None
    cod = _codigo(cfg.get("sitio"))
    sf = BASE / "registro" / "salud.json"
    salud = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else None
    datos = {"neg": negocio(cfg, cat, tr), "gsc": _json("registro/search_console.json"), "enl": _json("registro/enlaces.json"),
             "rend": _json("registro/rendimiento.json"), "salud": salud, "cat": cat, "tr": tr, "gc": f"https://{cod}.goatcounter.com" if cod else "", "nombre": cfg["sitio"].get("nombre", "")}
    out = BASE / "sitio" / "estadisticas.html"
    out.write_text(HTML.replace("__DATA__", json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")


HTML = r"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Panel de estadísticas</title>
<style>
:root{--bg:#f4f6f8;--card:#fff;--fg:#14202b;--mut:#5d6b78;--line:#dde3e9;--a:#0b6bcb;--b:#12906b;--c:#d9822b;--d:#7a5bd1;--bad:#c23b3b}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0e1419;--card:#161e26;--fg:#e8eef3;--mut:#93a2b0;--line:#26323d;--a:#4da3ff;--b:#3ccf9f;--c:#f0a050;--d:#a58cf0;--bad:#ef7676;color-scheme:dark}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,Segoe UI,Roboto,sans-serif;padding:20px 16px 60px}
.w{max-width:1180px;margin:0 auto}h1{margin:0 0 4px;font-size:1.6rem}h2{font-size:1.05rem;margin:0 0 12px}
.sub{color:var(--mut);margin:0 0 20px}.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));margin-bottom:14px}
.k{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin-bottom:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;min-width:0}
.kv b{display:block;font-size:1.7rem;font-variant-numeric:tabular-nums}.kv span{color:var(--mut);font-size:.85rem}
.sec{margin:26px 0 10px;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
.row{display:grid;grid-template-columns:minmax(80px,32%) 1fr auto;gap:8px;align-items:center;margin:5px 0;font-size:.88rem}
.row i{display:block;height:9px;border-radius:5px;background:var(--a)}.row em{font-style:normal;font-variant-numeric:tabular-nums;color:var(--mut)}
.row span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.note{background:var(--card);border:1px dashed var(--line);border-radius:10px;padding:14px;color:var(--mut)}
table{width:100%;border-collapse:collapse;font-size:.88rem}td,th{padding:6px 4px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mut);font-weight:600}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.sc{overflow-x:auto}a{color:var(--a)}svg{max-width:100%;height:auto}
</style></head><body><div class="w">
<h1>Panel de estadísticas</h1><p class="sub" id="sub"></p><div id="root"></div></div>
<script>
const D=__DATA__,$=s=>document.querySelector(s),E=t=>String(t??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const N=n=>Number(n||0).toLocaleString("es-ES"),eur=n=>Number(n).toLocaleString("es-ES",{style:"currency",currency:"EUR",maximumFractionDigits:0});
function bars(rows,col){const m=Math.max(1,...rows.map(r=>r[1]));return rows.length?rows.map(r=>`<div class="row"><span title="${E(r[0])}">${E(r[0])}</span><i style="width:${Math.max(2,r[1]/m*100)}%;background:${col||"var(--a)"}"></i><em>${N(r[1])}${r[2]||""}</em></div>`).join(""):'<p class="note">Sin datos todavía.</p>'}
const card=(t,b)=>`<div class="card"><h2>${t}</h2>${b}</div>`,kv=(n,l)=>`<div class="card kv"><b>${n}</b><span>${l}</span></div>`;
function hist(h){if(!h.length)return"";const W=520,H=170,p=26,m=Math.max(...h.map(x=>x[1])),w=(W-p*2)/h.length;
return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Productos por precio mínimo">${h.map((x,i)=>{const bh=(H-p*2)*x[1]/m;return `<rect x="${p+i*w+2}" y="${H-p-bh}" width="${w-4}" height="${bh}" rx="3" fill="var(--b)"/><text x="${p+i*w+w/2}" y="${H-p-bh-4}" text-anchor="middle" font-size="10" fill="var(--mut)">${x[1]}</text><text x="${p+i*w+w/2}" y="${H-8}" text-anchor="middle" font-size="10" fill="var(--mut)">${x[0]>=1500?"1.500+":x[0]}</text>`}).join("")}</svg>`}
const c=D.cat,t=D.tr;let h="";
$("#sub").innerHTML=E(D.nombre)+" · catálogo calculado al generar la web"+(t?` · tráfico de los últimos ${t.dias} días, actualizado ${E(t.actualizado.replace("T"," "))} UTC`:"");
h+='<div class="sec">Tráfico y comportamiento</div>';
if(!t){h+=`<div class="note"><b>Aún no hay datos de visitas.</b> Para verlas aquí: 1) crea tu cuenta en goatcounter.com y guarda el código en <code>goatcounter.txt</code>; 2) en GoatCounter: Settings → API → crea un token; 3) en GitHub: Settings → Secrets and variables → Actions → New secret <code>GOATCOUNTER_TOKEN</code>; 4) lanza «Actualización diaria». ${D.gc?`Mientras tanto, tu panel directo: <a href="${D.gc}" target="_blank" rel="noopener">${D.gc}</a>.`:""}</div>`}
else{const pv=(t.hits||[]).filter(x=>!x.event),ev=(t.hits||[]).filter(x=>x.event&&String(x.path).startsWith("ir/")),V=t.total.total||0,Ck=ev.reduce((s,x)=>s+x.count,0),U=t.total.total_utm;
const porSlug={};c.lista.forEach(p=>porSlug[p.slug]=p);const nm=x=>{const m=String(x.path).match(/([^\/]+)\.html$/);return m&&porSlug[m[1]]?porSlug[m[1]].n:(x.title||x.path)};
const clicsPag={};ev.forEach(x=>{const m=String(x.title||"").match(/desde (.*)$/);if(m){clicsPag[m[1]]=(clicsPag[m[1]]||0)+x.count}});
h+=`<div class="k">${kv(N(V),"visitas")}${kv(N(Ck),"clics a tiendas")}${kv(V?(Ck/V*100).toFixed(1)+" %":"–","clics por cada 100 visitas")}${kv(N(ev.length),"tiendas distintas con clics")}</div><div class="grid">`;
h+=card("Páginas más vistas",bars(pv.slice(0,10).map(x=>[nm(x),x.count])));
h+=card("Clics por tienda",bars(Object.entries(ev.reduce((a,x)=>(a[x.path.slice(3)]=(a[x.path.slice(3)]||0)+x.count,a),{})).sort((a,b)=>b[1]-a[1]).slice(0,10),"var(--c)"));
h+=card("Páginas que más envían a tiendas",bars(Object.entries(clicsPag).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([k,v])=>[(porSlug[(k.match(/([^\/]+)\.html$/)||[])[1]]||{n:k}).n,v]),"var(--d)"));
h+=card("De dónde llegan",bars((t.toprefs||[]).slice(0,10).map(x=>[x.name||"Directo",x.count])));
h+=card("Países",bars((t.locations||[]).slice(0,10).map(x=>[x.name,x.count])));
h+=card("Idioma del navegador",bars((t.languages||[]).slice(0,8).map(x=>[x.name,x.count])));
h+=card("Dispositivo (sistema)",bars((t.systems||[]).slice(0,8).map(x=>[x.name,x.count])));
h+=card("Navegador",bars((t.browsers||[]).slice(0,8).map(x=>[x.name,x.count])));
h+="</div>"}

{const n=D.neg;h+='<div class="sec">Negocio</div><div class="grid">';
const pc=(a,b)=>b?Math.round(a/b*100)+" %":"–";
h+=card("Cobertura de afiliación por tienda",bars(n.cob.tiendas.map(r=>[r[0],r[2],` de ${r[1]} (${pc(r[2],r[1])})`]),"var(--b)"));
h+=card("Cobertura de afiliación por sección",bars(n.cob.secciones.map(r=>[r[0],r[2],` de ${r[1]} (${pc(r[2],r[1])})`]),"var(--b)"));
h+="</div>";
const g=n.ing;
if(!g.filas)h+='<div class="note"><b>Ingresos:</b> aún no hay datos. Cuando tengas ventas, descarga el informe de tu red de afiliados y copia las filas en <code>INGRESOS.csv</code> (columnas: fecha, red, subid, tienda, pedidos, comision_eur). El <i>subid</i> es la página de origen que ya añaden tus enlaces. Aquí verás comisión por página, por tienda y por clic.</div>';
else{h+=`<div class="k">${kv(N(g.pedidos),"pedidos")}${kv(g.comision.toLocaleString("es-ES",{style:"currency",currency:"EUR"}),"comisión")}${kv(t&&t.total.total?(g.comision/Math.max(1,(t.hits||[]).filter(x=>x.event).reduce((s,x)=>s+x.count,0))).toLocaleString("es-ES",{style:"currency",currency:"EUR"}):"–","por cada clic a tienda")}</div><div class="grid">`;
h+=card("Comisión por página",g.paginas.length?`<div class="sc"><table><tr><th>Página</th><th class="n">Pedidos</th><th class="n">Comisión</th><th class="n">Clics</th><th class="n">€/clic</th><th class="n">Conv.</th></tr>${g.paginas.map(r=>`<tr><td>${E(r.n)}</td><td class="n">${r.pedidos}</td><td class="n">${r.com.toFixed(2)} €</td><td class="n">${r.clics}</td><td class="n">${r.epc==null?"–":r.epc.toFixed(2)}</td><td class="n">${r.conv==null?"–":r.conv+" %"}</td></tr>`).join("")}</table></div>`:'<p class="note">Sin subid en las filas.</p>');
h+=card("Comisión por tienda",bars(g.tiendas.map(r=>[r[0],r[2]," €"]),"var(--c)"))+"</div>"}
h+='<div class="grid">';
h+=card("Fichas con visitas pero casi sin clics a tiendas",n.hay_trafico?(n.sin.length?`<div class="sc"><table><tr><th>Ficha</th><th class="n">Visitas</th><th class="n">Clics</th><th class="n">%</th></tr>${n.sin.map(r=>`<tr><td>${E(r.n)}</td><td class="n">${r.v}</td><td class="n">${r.c}</td><td class="n">${r.r}</td></tr>`).join("")}</table></div>`:'<p class="note">Ninguna ficha con 20+ visitas tiene menos de un 2 % de clics.</p>'):'<p class="note">Aparecerá cuando haya datos de visitas.</p>');
h+=card("Precios a revisar a mano primero",n.pri.length?`<div class="sc"><table><tr><th>Producto</th><th class="n">Días</th><th class="n">Visitas</th><th>Comprobar en</th></tr>${n.pri.map(r=>`<tr><td>${E(r.n)}</td><td class="n">${r.edad}</td><td class="n">${r.v}</td><td>${r.of.map(o=>`<a href="${E(o.u)}" target="_blank" rel="noopener nofollow">${E(o.t)}</a>`).join(" · ")||"–"}</td></tr>`).join("")}</table></div><p class="sub" style="margin:8px 0 0">Orden: más visitas y más días sin actualizar primero (sin datos de visitas, solo por antigüedad).</p>`:'<p class="note">Todos los precios están al día.</p>');
h+="</div>"}
if(D.gsc){const s=D.gsc;h+=`<div class="sec">Google (Search Console) · ${E(s.desde)} a ${E(s.hasta)}</div><div class="k">${kv(N(s.clics),"clics desde Google")}${kv(N(s.impresiones),"impresiones")}${kv(s.ctr+" %","CTR")}${kv(s.posicion,"posición media")}</div><div class="grid">`;
const f=a=>a.slice(0,10).map(r=>[r.k.replace(/^https?:\/\/[^\/]+/,"")||"/",r.clics,` · ${N(r.impr)} impr. · pos. ${r.pos}`]);
h+=card("Búsquedas que traen visitas",bars(f(s.consultas),"var(--a)"))+card("Páginas con más clics",bars(f(s.paginas),"var(--d)"))+card("Países",bars(f(s.paises),"var(--b)"))+"</div>"}
else h+='<div class="note"><b>Google (Search Console):</b> sin datos. Guía en LEEME.md → «Search Console».</div>';
if(D.enl){const e=D.enl,c={};Object.values(e.enlaces).forEach(v=>c[v.estado]=(c[v.estado]||0)+1);const im=Object.entries(e.imagenes),mal=im.filter(([k,v])=>v.estado!="ok");
const prob=Object.entries(e.enlaces).filter(([k,v])=>["roto","redirige","agotado"].includes(v.estado));
h+=`<div class="sec">Enlaces e imágenes · revisado hasta ${E(e.actualizado)}</div><div class="grid">`;
h+=card("Estado de los enlaces de tienda revisados",bars(Object.entries(c).sort((a,b)=>b[1]-a[1]),"var(--c)"));
h+=card("Enlaces con problema",prob.length?`<div class="sc"><table><tr><th>Producto | tienda</th><th>Estado</th></tr>${prob.slice(0,15).map(([k,v])=>`<tr><td><a href="${E(v.url)}" target="_blank" rel="noopener nofollow">${E(k.replace("|"," · "))}</a></td><td>${E(v.estado)}${v.codigo?" ("+v.codigo+")":""}</td></tr>`).join("")}</table></div>`:'<p class="note">Ninguno hasta ahora.</p>');
h+=card(`Imágenes revisadas: ${im.length}`,mal.length?`<div class="sc"><table>${mal.slice(0,15).map(([k,v])=>`<tr><td>${E(k)}</td><td>${E(v.estado)}</td></tr>`).join("")}</table></div>`:'<p class="note">Todas cargan bien.</p>')+"</div>"}
if(D.rend&&D.rend.length){const u=D.rend[D.rend.length-1].fecha,ult=D.rend.filter(x=>x.fecha==u);
h+=`<div class="sec">Velocidad y calidad (Lighthouse, móvil) · ${E(u)}</div><div class="card sc"><table><tr><th>Página</th><th class="n">Rendimiento</th><th class="n">Accesib.</th><th class="n">Buenas prácticas</th><th class="n">SEO</th><th class="n">LCP</th><th class="n">CLS</th><th class="n">TBT</th></tr>${ult.map(x=>`<tr><td>${E(x.pagina)}</td><td class="n">${x.performance}</td><td class="n">${x.accessibility}</td><td class="n">${x["best-practices"]}</td><td class="n">${x.seo}</td><td class="n">${x.lcp_s} s</td><td class="n">${x.cls}</td><td class="n">${x.tbt_ms} ms</td></tr>`).join("")}</table></div>`}
if(D.salud){const s=D.salud;h+='<div class="sec">Salud de los robots</div>';
h+=`<div class="k">${kv(N(s.leidas_3d)+" / "+N(s.ofertas),"ofertas leídas por el robot (3 días)")}${kv(N(s.revisar),"ofertas por comprobar a mano")}${kv(N(s.fichas_precio_antiguo_14d)+" / "+N(s.productos),"fichas con precio de más de 14 días")}${kv(N(s.sin_stock),"ofertas sin stock")}</div><div class="grid">`;
h+=card("Por qué hay que comprobar a mano",bars(s.motivos,"var(--bad)"))+card("Tiendas con más ofertas por revisar",bars(s.tiendas_revisar,"var(--c)"));h+="</div>";
h+=s.alertas.length?`<div class="note" style="border-color:var(--bad)"><b>Alertas:</b><br>${s.alertas.map(E).join("<br>")}</div>`:'<p class="note">Sin alertas nuevas.</p>'}
h+='<div class="sec">Catálogo (datos reales de la web)</div>';
h+=`<div class="k">${kv(N(c.productos),"productos publicados")}${kv(N(c.ofertas),"ofertas con precio")}${kv(N(c.tiendas),"tiendas distintas")}${kv(N(c.afiliadas)+" / "+N(c.ofertas),"ofertas con enlace de afiliado")}</div><div class="grid">`;
h+=card("Productos por sección",bars(c.secciones.map(s=>[s.n,s.c])));
h+=card("Precio medio del más barato, por sección",bars(c.secciones.map(s=>[s.n,Math.round(s.pm),"&nbsp;€"]),"var(--b)"));
h+=card("Tiendas con más ofertas",bars(c.tiendas_top,"var(--d)"));
h+=card("Tiendas con el precio más bajo",bars(c.gana,"var(--b)"));
h+=card("Productos por precio mínimo (€)",'<div class="sc">'+hist(c.hist)+'</div>');
h+=card("Antigüedad de los precios",bars(c.antig,"var(--c)"));
h+="</div>";
h+=card("Mayores bajadas detectadas",c.bajadas.length?`<div class="sc"><table><tr><th>Producto</th><th>Tienda</th><th class="n">Antes</th><th class="n">Ahora</th></tr>${c.bajadas.map(b=>`<tr><td>${E(b.p)}</td><td>${E(b.t)}</td><td class="n">${eur(b.a)}</td><td class="n">${eur(b.n)}</td></tr>`).join("")}</table></div>`:'<p class="note">No hay ofertas con precio anterior registrado.</p>');
if(c.afiliadas==0)h+='<p class="note" style="margin-top:14px">Ninguna oferta tiene aún enlace de afiliado: hasta que los pongas en ENLACES_AFILIADO.csv no habrá comisiones. Las ventas y comisiones solo se ven en el panel de cada tienda o red de afiliados.</p>';
$("#root").innerHTML=h;
</script></body></html>"""

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "pagina"
    if a == "traer":
        traer()
    else:
        pagina(json.loads((BASE / "productos.json").read_text(encoding="utf-8")))
