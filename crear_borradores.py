#!/usr/bin/env python3
"""
Convierte candidatos.json en fichas (borrador o automática) leyendo la página de la tienda.

candidatos.json:
[
  {"url": "https://tienda.es/producto", "seccion": "Ordenadores", "categoria": "Portátiles gaming",
   "datos": {"procesador": "Ryzen 7 8845HS", "ram_gb": 16}}      # "datos" es opcional: pega aquí la ficha técnica
]

Uso:
    python3 crear_borradores.py [--max 20]   # procesa candidatos nuevos por orden de 'rank' (más vendidos primero)
    python3 crear_borradores.py --reevaluar  # promueve borradores de productos.json que ya cumplen los mínimos

De la página solo se leen datos estructurados que publica la tienda (nombre, marca, precio, disponibilidad, foto).
No se copian descripciones. Respeta robots.txt y espera entre peticiones.
"""
import json, re, sys, time, random, unicodedata
from html import unescape
from pathlib import Path
from urllib.parse import urlparse

import verificar_precios as vp
from textos_auto import listo

BASE = Path(__file__).parent
CAND = BASE / "candidatos.json"


def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t)).strip("-")[:70]


def productos_ld(html):
    prods = []
    def rec(n):
        if isinstance(n, list):
            [rec(x) for x in n]
        elif isinstance(n, dict):
            t = n.get("@type")
            if t == "Product" or (isinstance(t, list) and "Product" in t):
                prods.append(n)
            [rec(v) for v in n.values() if isinstance(v, (dict, list))]
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            rec(json.loads(unescape(m.group(1)).strip()))
        except Exception:
            pass
    return prods


def _txt(x):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def _num(t, sep=None):
    m = re.search(r"\d+(?:[.,]\d+)?", t)
    return float(m.group(0).replace(",", ".")) if m else None


def pares_ficha(html):
    """Pares (etiqueta, valor) de tablas <tr><th|td>..</th><td>..</td> y listas <dt>/<dd>."""
    pares = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        c = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S | re.I)
        if len(c) >= 2:
            pares.append((_txt(c[0]).lower(), _txt(c[1])))
    for dt, dd in re.findall(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", html, re.S | re.I):
        pares.append((_txt(dt).lower(), _txt(dd)))
    return [(k, v) for k, v in pares if k and v and len(k) < 60 and len(v) < 160]


def specs_desde_html(html, seccion):
    """Rellena la comparativa con los datos de la tabla técnica, solo para Ordenadores y Móviles."""
    c = {}
    for k, v in pares_ficha(html):
        if seccion == "Ordenadores":
            if re.search(r"procesador|cpu", k) and "procesador" not in c: c["procesador"] = v
            elif re.search(r"gr[aá]fic|gpu", k) and "grafica" not in c: c["grafica"] = v
            elif re.fullmatch(r"(memoria )?ram|memoria ram.*|memoria", k) and _num(v): c.setdefault("ram_gb", _num(v))
            elif re.search(r"almacenamiento|ssd|disco", k) and _num(v):
                n = _num(v); c.setdefault("almacenamiento_gb", n * 1000 if re.search(r"tb", v, re.I) else n)
            elif re.search(r"tama[ñn]o de (la )?pantalla|pulgadas|^pantalla$", k) and _num(v) and 5 < _num(v) < 40: c.setdefault("pantalla_pulgadas", _num(v))
            elif re.search(r"^peso", k) and _num(v): c.setdefault("peso_g", _num(v) * 1000 if re.search(r"kg", v, re.I) else _num(v))
            elif re.search(r"bater", k) and re.search(r"wh", v, re.I): c.setdefault("bateria_wh", _num(v))
            elif re.search(r"sistema operativo", k): c.setdefault("sistema", v)
        elif seccion == "Móviles":
            if re.search(r"procesador|chipset|cpu", k): c.setdefault("procesador", v)
            elif re.fullmatch(r"(memoria )?ram", k) and _num(v): c.setdefault("ram_gb", _num(v))
            elif re.search(r"almacenamiento|memoria interna", k) and _num(v):
                n = _num(v); c.setdefault("almacenamiento_gb", n * 1000 if re.search(r"tb", v, re.I) else n)
            elif re.search(r"tama[ñn]o de (la )?pantalla|pulgadas", k) and _num(v): c.setdefault("pantalla_pulgadas", _num(v))
            elif re.search(r"frecuencia|refresco", k) and _num(v): c.setdefault("hz", int(_num(v)))
            elif re.search(r"bater", k) and re.search(r"mah", v, re.I): c.setdefault("bateria_mah", int(_num(v.replace(".", ""))))
            elif re.search(r"^peso", k) and _num(v): c.setdefault("peso_g", _num(v))
            elif re.search(r"sistema operativo", k): c.setdefault("sistema", v)
    if seccion == "Ordenadores" and c.get("grafica"):
        ded = re.search(r"rtx|gtx|radeon rx|arc a\d|geforce", c["grafica"], re.I) and not re.search(r"integrad", c["grafica"], re.I)
        c["gpu_dedicada"] = "Sí" if ded else "No"
    return c


def extraer(html, url):
    """Devuelve dict con nombre, marca, imagenes, precio, stock o None si no hay datos estructurados."""
    pl = productos_ld(html)
    if not pl:
        return None
    n = pl[0]
    marca = n.get("brand")
    marca = marca.get("name") if isinstance(marca, dict) else marca
    img = n.get("image")
    imgs = [img] if isinstance(img, str) else [i if isinstance(i, str) else i.get("url") for i in (img or [])]
    precio, stock = vp.leer(html)
    return {"specs_html": html, "nombre": (n.get("name") or "").strip(), "marca": (marca or "").strip(),
            "imagenes": [i for i in imgs if i and i.startswith("http")][:6], "precio": precio, "stock": stock}


def nueva_ficha(c, ex):
    host = urlparse(c["url"]).netloc.replace("www.", "")
    p = {"slug": c.get("slug") or slugify(ex["nombre"]), "nombre": ex["nombre"], "marca": ex["marca"],
         "categoria": c.get("categoria", ""), "seccion": c["seccion"],
         "comparativa": {**specs_desde_html(ex.pop("specs_html", ""), c["seccion"]), **c.get("datos", {})},
         "ofertas": [{"tienda": c.get("tienda") or host.split(".")[0].capitalize(), "precio": ex["precio"],
                      "envio": "", "enlace": c["url"], "afiliado": False,
                      "stock": ex["stock"] is not False}],
         "fecha_precio": time.strftime("%Y-%m-%d"), "imagenes": ex["imagenes"], "credito_imagen": host,
         "fuentes": [], "etiquetas": []}
    p["estado"] = "automatica" if listo(p) else "borrador"
    return p


def main():
    if "--reevaluar" in sys.argv:
        ruta = BASE / "productos.json"
        d = json.loads(ruta.read_text(encoding="utf-8"))
        n = 0
        for p in d["productos"]:
            if p.get("estado") == "borrador" and listo(p):
                p["estado"] = "automatica"; n += 1
                print("Promovido a ficha automática:", p["slug"])
        ruta.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{n} promovidos.")
        return
    if not CAND.exists():
        sys.exit("No hay candidatos.json (mira la cabecera de este archivo).")
    cands = json.loads(CAND.read_text(encoding="utf-8"))
    (BASE / "datos").mkdir(exist_ok=True)
    maximo = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 20
    pend = sorted((c for c in cands if not c.get("hecho") and not c.get("nota")), key=lambda c: c.get("rank", 10**6))
    creadas = 0
    for c in pend:
        if creadas >= maximo:
            print(f"Límite de {maximo} fichas por ejecución alcanzado; el resto queda para la siguiente.")
            break
        url = c["url"]
        if not vp.permitido(url):
            c["nota"] = "robots.txt no lo permite"; print("Saltado (robots):", url); continue
        try:
            ex = extraer(vp.descargar(url), url)
        except Exception as e:
            c["nota"] = f"error de descarga: {e}"; print("Error:", url, e); continue
        time.sleep(random.uniform(*vp.PAUSA))
        if not ex or not ex["nombre"]:
            c["nota"] = "la página no publica datos estructurados de producto"; print("Sin datos:", url); continue
        p = nueva_ficha(c, ex)
        if (BASE / "datos" / f"{p['slug']}.json").exists():
            c["nota"] = f"ya existe datos/{p['slug']}.json: ficha no creada (cambia el slug en el candidato)"
            print("Ya existe:", p["slug"]); continue
        (BASE / "datos" / f"{p['slug']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
        c["hecho"] = True; c["slug"] = p["slug"]; creadas += 1
        print(f"{p['slug']}: {p['estado']}")
    CAND.write_text(json.dumps(cands, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
