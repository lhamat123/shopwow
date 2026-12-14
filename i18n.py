#!/usr/bin/env python3
"""Idiomas de la web: genera sitio/<idioma>/ traduciendo las páginas en español con un catálogo.

Cómo funciona
  1. generar.py crea las páginas en español (sitio/*.html).
  2. Este módulo recorre cada página, extrae los textos (nodos de texto, title, alt, meta description,
     JSON-LD) y los busca en i18n/<idioma>.json. La clave es el texto en español con los números
     sustituidos por '#'; los números reales se conservan y se escriben con el formato del idioma.
  3. Una página solo se publica en un idioma si TODOS sus textos están traducidos. Si falta alguno,
     esa página no se genera en ese idioma (los enlaces apuntan a la versión española) y los textos que
     faltan se guardan en i18n/pendientes_<idioma>.json para traducirlos.
  4. Añade hreflang, canonical por idioma, selector de idioma, aviso de idioma del navegador y
     actualiza sitemap.xml con las alternativas.

Uso
  python3 i18n.py estado            # cobertura por idioma
  python3 i18n.py pendientes en     # escribe i18n/pendientes_en.json (clave -> "")
  python3 i18n.py construir         # genera las carpetas de idioma (lo llama generar.py)
Activar un idioma: añadirlo a "idiomas" dentro de "sitio" en productos.json (p. ej. ["en"]).
"""
import html as _html
import json
import re
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "sitio"
CAT = BASE / "i18n"

IDIOMAS = {"es": "Español", "en": "English", "pt": "Português", "fr": "Français", "it": "Italiano", "de": "Deutsch"}
NO_TRADUCIR = {"guias.html", "estadisticas.html", "mapa-del-sitio.html", "bajadas-de-precio.html", "mi-comparador.html", "aviso-legal.html", "privacidad.html", "cookies.html"}   # textos legales: solo en español
NUM = re.compile(r"\d+(?:[.,]\d+)*")
TOKENS = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)", re.S | re.I)
ATTR = re.compile(r'(\s(?:title|alt|aria-label|placeholder)=)"([^"]*)"', re.I)
# Textos que viven dentro de scripts: (literal en el script, clave del catálogo, espacio antes, espacio después)
JS_EXTRA = [("'⬇ Descargar'", "⬇ Descargar", "", ""), ("'🌐 Ver proyecto'", "🌐 Ver proyecto", "", ""),
            ("'Ver grupo '", "js:Ver grupo", "", " "), ("'Ver la guía completa'", "Ver la guía completa", "", ""),
            ("'Ver las guías'", "Ver las guías", "", ""), ("'Mínimo '", "js:Mínimo", "", " "),
            ("' de '", "js:de", " ", " "), ("' modelos'", "js:modelos", " ", "")]
LOCALE_JS = {"en": "en-GB", "pt": "pt-PT", "fr": "fr-FR", "it": "it-IT", "de": "de-DE"}   # sustituye 'es-ES' en los scripts
AVISO = {  # aviso "esta página está disponible en tu idioma"
    "es": ("Esta página está disponible en español.", "Cambiar"),
    "en": ("This page is available in English.", "Switch"),
    "pt": ("Esta página está disponível em português.", "Mudar"),
    "fr": ("Cette page est disponible en français.", "Changer"),
    "it": ("Questa pagina è disponibile in italiano.", "Cambia"),
    "de": ("Diese Seite ist auf Deutsch verfügbar.", "Wechseln"),
}
CSS = (".langs{display:inline-flex;gap:4px;flex-wrap:wrap;justify-content:center;margin-left:14px}"
       ".langs a,.langs b{font-size:12px;padding:1px 7px;border-radius:99px;text-decoration:none;color:inherit;border:1px solid transparent}"
       ".langs a{opacity:.8}.langs a:hover{opacity:1;border-color:currentColor}.langs b{border-color:currentColor;font-weight:600}"
       ".langbar{position:fixed;left:50%;transform:translateX(-50%);bottom:max(12px,env(safe-area-inset-bottom,0px));z-index:60;"
       "background:var(--ink);color:var(--bg);border-radius:12px;padding:10px 14px;font-size:14px;display:flex;gap:12px;align-items:center;"
       "box-shadow:0 6px 24px rgba(0,0,0,.28);max-width:calc(100vw - 32px)}"
       ".langbar a{color:inherit;font-weight:600}.langbar button{background:none;border:0;color:inherit;font-size:18px;cursor:pointer;padding:0 4px}")


# ---------- utilidades de texto ----------
def norm(s):
    """Texto -> (clave con '#', lista de números originales)."""
    nums = NUM.findall(s)
    return NUM.sub("#", s), nums


def tiene_letras(clave):
    return re.search(r"[^\W\d_]", clave) is not None


def num_local(n, lang):
    if lang == "en":
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", n):
            return n.replace(".", "\0").replace(",", ".").replace("\0", ",")
        if re.fullmatch(r"\d+,\d+", n):
            return n.replace(",", ".")
    elif lang == "fr":
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", n):
            return n.replace(".", " ")
    return n


def rellenar(trad, nums, lang):
    it = iter(nums)
    return re.sub("#", lambda m: num_local(next(it), lang), trad)


def cargar(lang):
    try:
        return json.loads((CAT / f"{lang}.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


def valida(clave, trad):
    return isinstance(trad, str) and trad.strip() != "" and clave.count("#") == trad.count("#")


class Traductor:
    def __init__(self, lang, catalogo):
        self.lang, self.cat, self.faltan = lang, catalogo, set()

    def t(self, texto):
        """Traduce un texto (con espacios exteriores ya separados). Devuelve el texto final o el mismo si no hay letras."""
        texto = re.sub(r"\s+", " ", texto)
        clave, nums = norm(texto)
        if not tiene_letras(clave):
            return texto
        trad = self.cat.get(clave)
        if not valida(clave, trad):
            self.faltan.add(clave)
            return texto
        return rellenar(trad, nums, self.lang)

    def js(self, clave):
        trad = self.cat.get(clave)
        if not isinstance(trad, str) or not trad.strip():
            self.faltan.add(clave)
            return None
        return trad


# ---------- recorrido del HTML ----------
def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _esc_attr(s):
    return _esc(s).replace('"', "&quot;")


def _ld(bloque, tr):
    m = re.match(r"(<script[^>]*>)(.*)(</script>)$", bloque, re.S | re.I)
    try:
        data = json.loads(m.group(2))
    except Exception:
        return bloque

    def rec(n):
        if isinstance(n, list):
            for x in n:
                rec(x)
        elif isinstance(n, dict):
            tipo = n.get("@type")
            for k, v in list(n.items()):
                if isinstance(v, str) and ((k in ("description", "reviewBody", "headline")) or (k == "name" and tipo == "Question")
                                           or (k == "text" and tipo == "Answer")):
                    n[k] = tr.t(v)
                else:
                    rec(v)
    rec(data)
    return m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3)


def _fdata(bloque, tr):
    """Datos del buscador por presupuesto: se traduce la etiqueta de categoría ('c')."""
    m = re.match(r"(<script[^>]*>)(.*)(</script>)$", bloque, re.S | re.I)
    try:
        data = json.loads(m.group(2))
    except Exception:
        return bloque

    def rec(n):
        if isinstance(n, list):
            for x in n:
                rec(x)
        elif isinstance(n, dict):
            for k, v in list(n.items()):
                if k == "c" and isinstance(v, str):
                    n[k] = tr.t(v)
                else:
                    rec(v)
    rec(data)
    return m.group(1) + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + m.group(3)


def traducir_html(h, tr):
    partes = TOKENS.split(h)
    for i, p in enumerate(partes):
        if not p:
            continue
        if i % 2 == 0:   # texto
            m = re.match(r"(\s*)(.*?)(\s*)$", p, re.S)
            if m.group(2):
                partes[i] = m.group(1) + _esc(tr.t(_html.unescape(m.group(2)))) + m.group(3)
        elif p[:7].lower() == "<script":
            if "application/ld+json" in p[:120]:
                partes[i] = _ld(p, tr)
            elif 'type="application/json"' in p[:80] and 'id="fdata"' in p[:80]:
                partes[i] = _fdata(p, tr)
            elif 'type="application/json"' not in p[:80]:
                nuevo = p
                for lit, clave, pre, post in JS_EXTRA:
                    if lit in nuevo:
                        trad = tr.js(clave)
                        if trad is not None:
                            nuevo = nuevo.replace(lit, "'" + pre + trad.replace("\\", "\\\\").replace("'", "\\'") + post + "'")
                if tr.lang in LOCALE_JS:
                    nuevo = nuevo.replace("'es-ES'", f"'{LOCALE_JS[tr.lang]}'")
                partes[i] = nuevo
        elif p[:6].lower() == "<style" or p.startswith("<!--"):
            continue
        else:            # etiqueta
            q = ATTR.sub(lambda m: f'{m.group(1)}"{_esc_attr(tr.t(_html.unescape(m.group(2))))}"' if m.group(2).strip() else m.group(0), p)
            if q[:5].lower() == "<meta" and re.search(r'(name="description"|property="og:(title|description)")', q):
                q = re.sub(r'(\scontent=)"([^"]*)"', lambda m: f'{m.group(1)}"{_esc_attr(tr.t(_html.unescape(m.group(2))))}"', q)
            partes[i] = q
    return "".join(partes)


def extraer_textos(h):
    """Todas las claves (con '#') de una página, para generar la lista de pendientes."""
    class _T:
        lang = "es"
        cat = {}
        def __init__(s): s.faltan = set()
        def js(s, clave):
            s.faltan.add(clave)
            return None
        def t(s, x):
            x = re.sub(r"\s+", " ", x)
            k, _ = norm(x)
            if tiene_letras(k):
                s.faltan.add(k)
            return x
    t = _T()
    traducir_html(h, t)
    return t.faltan


# ---------- construcción ----------
def paginas_es():
    return sorted(f for f in OUT.glob("*.html"))


def idiomas_activos(site):
    """Si 'idiomas' no está en productos.json se activan los idiomas que tengan catálogo en i18n/<idioma>.json."""
    if site.get("idiomas") is None:
        return [l for l in IDIOMAS if l != "es" and (CAT / f"{l}.json").exists()]
    return [l for l in site["idiomas"] if l in IDIOMAS and l != "es"]


def _enlaces(h, lang, existentes):
    """Dentro de /<lang>/: enlaces a páginas que no existen en este idioma -> versión española (../)."""
    def f(m):
        url = m.group(2)
        if re.match(r"(https?:|mailto:|tel:|#|\.\./|data:|javascript:)", url):
            return m.group(0)
        nombre = url.split("#")[0].split("?")[0]
        if nombre in existentes:
            return m.group(0)
        return f'{m.group(1)}"../{url}"'
    return re.sub(r'(<a\b[^>]*?\shref=)"([^"]*)"', f, h)


def _selector(nombre, disponibles, actual, base):
    """HTML del selector de idioma con las versiones que existen de esta página."""
    items = []
    for l in ["es"] + [x for x in IDIOMAS if x != "es"]:
        if l not in disponibles:
            continue
        if l == actual:
            items.append(f'<b lang="{l}">{l.upper()}</b>')
        else:
            href = (nombre if l == "es" else f"{l}/{nombre}") if actual == "es" else (f"../{nombre}" if l == "es" else f"../{l}/{nombre}")
            items.append(f'<a href="{href}" hreflang="{l}" lang="{l}" data-lang="{l}">{l.upper()}</a>')
    return '<span class="langs" role="navigation" aria-label="Language">' + "".join(items) + "</span>" if len(items) > 1 else ""


def _script_aviso(actual, rutas):
    """Aviso discreto si el navegador está en otro idioma disponible; recuerda la elección."""
    datos = {l: {"url": u, "msg": AVISO[l][0], "btn": AVISO[l][1]} for l, u in rutas.items() if l != actual}
    return ("<script>(function(){try{var K='lang_pref',d=" + json.dumps(datos, ensure_ascii=False) + ",cur='" + actual + "';"
            "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-lang]');if(a)try{localStorage.setItem(K,a.dataset.lang)}catch(x){}});"
            "var p=null;try{p=localStorage.getItem(K)}catch(x){}if(p)return;"
            "var n=(navigator.language||'').slice(0,2).toLowerCase();if(!d[n]||n===cur)return;"
            "var b=document.createElement('div');b.className='langbar';b.setAttribute('role','status');"
            "var s=document.createElement('span');s.textContent=d[n].msg;var a=document.createElement('a');a.href=d[n].url;a.textContent=d[n].btn;a.hreflang=n;"
            "a.addEventListener('click',function(){try{localStorage.setItem(K,n)}catch(x){}});"
            "var x=document.createElement('button');x.type='button';x.setAttribute('aria-label','×');x.textContent='×';"
            "x.addEventListener('click',function(){try{localStorage.setItem(K,cur)}catch(x){}b.remove()});"
            "b.appendChild(s);b.appendChild(a);b.appendChild(x);document.body.appendChild(b)}catch(e){}})();</script>")


def construir(site, verbose=True):
    """Genera las carpetas de idioma y marca hreflang/selector en todas las páginas. No lanza excepciones."""
    base = (site.get("url_base") or "").strip().rstrip("/")
    langs = idiomas_activos(site)
    # limpiar carpetas de idioma antiguas
    for l in IDIOMAS:
        if l != "es" and (OUT / l).exists():
            shutil.rmtree(OUT / l)
    es = {f.name: f.read_text(encoding="utf-8") for f in paginas_es()}
    # quitar restos de pasadas anteriores en las páginas en español
    for n, h in es.items():
        h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", h)
        h = re.sub(r'<span class="langs".*?</span>', "", h, flags=re.S)
        h = re.sub(r"<script>\(function\(\)\{try\{var K='lang_pref'.*?</script>", "", h, flags=re.S)
        h = h.replace("<style>" + CSS + "</style>", "")
        es[n] = h
    hechas = {}      # lang -> {nombre: html}
    informe = {}
    for l in langs:
        cat = {k: v for k, v in cargar(l).items() if valida(k, v)}
        hechas[l], faltan_total, saltadas = {}, set(), []
        for n, h in es.items():
            if n in NO_TRADUCIR or n.startswith("mejores-"):
                continue
            if 'name="robots" content="noindex' in h:
                continue
            tr = Traductor(l, cat)
            nuevo = traducir_html(h, tr)
            if tr.faltan:
                faltan_total |= tr.faltan
                saltadas.append((n, len(tr.faltan)))
                continue
            hechas[l][n] = nuevo
        pend = {k: "" for k in sorted(faltan_total)}
        (CAT).mkdir(exist_ok=True)
        (CAT / f"pendientes_{l}.json").write_text(json.dumps(pend, ensure_ascii=False, indent=1), encoding="utf-8")
        informe[l] = (len(hechas[l]), len(saltadas), len(pend))
    # montar páginas con hreflang y selector
    nombres = set(es)
    for n, h in es.items():
        disp = ["es"] + [l for l in langs if n in hechas[l]]
        h2 = _con_extras(h, n, "es", disp, base)
        (OUT / n).write_text(h2, encoding="utf-8")
    for l in langs:
        (OUT / l).mkdir(exist_ok=True)
        for n, h in hechas[l].items():
            disp = ["es"] + [x for x in langs if n in hechas[x]]
            h = h.replace('<html lang="es"', f'<html lang="{l}"', 1)
            h = _enlaces(h, l, set(hechas[l]))
            h = re.sub(r'<link rel="canonical" href="[^"]*"><meta property="og:url" content="[^"]*">', "", h)
            (OUT / l / n).write_text(_con_extras(h, n, l, disp, base), encoding="utf-8")
    _sitemap(base, es, hechas, langs)
    if verbose:
        for l, (ok, sk, pe) in informe.items():
            print(f"Idioma {l}: {ok} páginas publicadas, {sk} sin publicar por textos sin traducir ({pe} textos pendientes).")
    return informe


def _url(base, l, n):
    n2 = "" if n == "index.html" else n
    return f"{base}/{n2}" if l == "es" else f"{base}/{l}/{n2}"


def _con_extras(h, n, actual, disp, base):
    extra_head = "<style>" + CSS + "</style>"
    if base:
        for l in disp:
            extra_head += f'<link rel="alternate" hreflang="{l}" href="{_url(base, l, n)}">'
        extra_head += f'<link rel="alternate" hreflang="x-default" href="{_url(base, "es", n)}">'
        extra_head += f'<link rel="canonical" href="{_url(base, actual, n)}"><meta property="og:url" content="{_url(base, actual, n)}">'
        h = re.sub(r'<link rel="canonical" href="[^"]*"><meta property="og:url" content="[^"]*">', "", h)
    if len(disp) > 1:
        h = h.replace("</head>", extra_head + "</head>", 1)
        sel = _selector(n, disp, actual, base)
        if '<div class="disclose">' in h and sel:
            h = re.sub(r'(<div class="disclose">.*?)(</div>)', lambda m: m.group(1) + sel + m.group(2), h, count=1, flags=re.S)
        rutas = {l: ((n if l == "es" else f"{l}/{n}") if actual == "es" else (f"../{n}" if l == "es" else f"../{l}/{n}")) for l in disp}
        h = h.replace("</body>", _script_aviso(actual, rutas) + "</body>", 1)
    elif base:
        h = h.replace("</head>", extra_head.replace("<style>" + CSS + "</style>", "") + "</head>", 1)
    return h


def _esc_x(u):
    return u.replace('&', '&amp;').replace('<', '&lt;')


def _sitemap(base, es, hechas, langs):
    if not base:
        return
    hoy = __import__("datetime").date.today().isoformat()
    try:
        imgs = json.loads((BASE / "registro" / "imagenes_sitemap.json").read_text(encoding="utf-8"))
    except Exception:
        imgs = {}
    filas = []
    for n, h in sorted(es.items()):
        if 'name="robots" content="noindex' in h:
            continue
        disp = ["es"] + [l for l in langs if n in hechas[l]]
        for l in disp:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{_url(base, x, n)}"/>' for x in disp) if len(disp) > 1 else ""
            if len(disp) > 1:
                alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{_url(base, "es", n)}"/>'
            im = "".join(f"<image:image><image:loc>{_esc_x(u)}</image:loc></image:image>" for u in imgs.get(n, []))
            filas.append(f"<url><loc>{_url(base, l, n)}</loc><lastmod>{hoy}</lastmod>{alts}{im}</url>")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                     'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(filas) + "</urlset>", encoding="utf-8")


# ---------- herramientas de catálogo ----------
def todas_las_claves():
    claves = {}
    for f in paginas_es():
        if f.name in NO_TRADUCIR or f.name.startswith("mejores-"):
            continue
        for k in extraer_textos(f.read_text(encoding="utf-8")):
            claves[k] = claves.get(k, 0) + 1
    return claves


def estado():
    claves = todas_las_claves()
    print(f"Textos únicos en español: {len(claves)} ({sum(len(k) for k in claves)} caracteres)")
    for l in IDIOMAS:
        if l == "es":
            continue
        cat = cargar(l)
        ok = sum(1 for k in claves if valida(k, cat.get(k)))
        print(f"  {l}: {ok}/{len(claves)} traducidos")


def pendientes(l):
    claves = todas_las_claves()
    cat = cargar(l)
    pend = {k: "" for k in sorted(claves) if not valida(k, cat.get(k))}
    CAT.mkdir(exist_ok=True)
    (CAT / f"pendientes_{l}.json").write_text(json.dumps(pend, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(pend)} textos pendientes en i18n/pendientes_{l}.json")


def lotes(l, tam=22000):
    """Divide los textos pendientes en lotes (i18n/lotes_<l>/NN.json) para traducirlos por partes."""
    claves = todas_las_claves()
    cat = cargar(l)
    pend = [k for k in sorted(claves, key=lambda k: (-claves[k], k)) if not valida(k, cat.get(k)) and not k.startswith("js:")]
    d = CAT / f"lotes_{l}"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.json"):
        if not f.name.startswith("out_"):
            f.unlink()
    lote, n, total = {}, 0, 0
    for k in pend:
        lote[k] = ""
        total += len(k)
        if total >= tam:
            n += 1
            (d / f"{n:02d}.json").write_text(json.dumps(lote, ensure_ascii=False, indent=1), encoding="utf-8")
            lote, total = {}, 0
    if lote:
        n += 1
        (d / f"{n:02d}.json").write_text(json.dumps(lote, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(pend)} textos en {n} lotes -> {d}")


def verificar_lote(l, nn):
    """Comprueba i18n/lotes_<l>/out_<nn>.json contra el lote de entrada: claves, '#' y vacíos."""
    d = CAT / f"lotes_{l}"
    entrada = json.loads((d / f"{nn}.json").read_text(encoding="utf-8"))
    try:
        salida = json.loads((d / f"out_{nn}.json").read_text(encoding="utf-8"))
    except Exception as e:
        print("JSON no válido:", e)
        return False
    falta = [k for k in entrada if k not in salida]
    malos = [k for k in entrada if k in salida and not valida(k, salida[k])]
    print(f"{len(entrada)} textos; faltan {len(falta)}; con '#' distinto o vacíos {len(malos)}")
    for k in (falta + malos)[:10]:
        print("  ", repr(k[:90]))
    return not falta and not malos


def fusionar(l):
    """Une i18n/lotes_<l>/out_NN.json al catálogo i18n/<l>.json validando los marcadores '#'."""
    d = CAT / f"lotes_{l}"
    cat = cargar(l)
    ok = mal = 0
    for f in sorted(d.glob("out_*.json")):
        try:
            datos = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"{f.name}: JSON no válido ({e})")
            continue
        for k, v in datos.items():
            if valida(k, v):
                cat[k] = v.strip()
                ok += 1
            else:
                mal += 1
                print(f"  inválido en {f.name}: {k[:70]!r} -> {str(v)[:70]!r}")
    CAT.mkdir(exist_ok=True)
    (CAT / f"{l}.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"{ok} añadidos, {mal} inválidos. Catálogo {l}: {len(cat)} textos.")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "estado"
    if a == "estado":
        estado()
    elif a == "pendientes":
        pendientes(sys.argv[2])
    elif a == "lotes":
        lotes(sys.argv[2])
    elif a == "verificar":
        sys.exit(0 if verificar_lote(sys.argv[2], sys.argv[3]) else 1)
    elif a == "fusionar":
        fusionar(sys.argv[2])
    elif a == "construir":
        cfg = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))
        construir(cfg["sitio"])
