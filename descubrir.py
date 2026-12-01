#!/usr/bin/env python3
"""
Descubre productos automáticamente en listados de "más vendidos" / categorías de tiendas y los añade a candidatos.json,
en el MISMO orden del listado (primero los más vendidos).

fuentes_descubrimiento.json:
[
  {"nombre": "Portátiles gaming más vendidos",
   "url": "https://tienda.es/portatiles-gaming?orden=ventas&pagina={n}",   # {n} = número de página (opcional)
   "paginas": 3,
   "seccion": "Ordenadores", "categoria": "Portátiles gaming",
   "patron": "^https://tienda\\.es/[a-z0-9-]+-\\d+$",   # regex de los enlaces de producto (solo si la página no los publica en JSON-LD)
   "max": 30}
]

Uso:  python3 descubrir.py
Prioridad: se guarda "rank" = posición en el listado (1 = el más vendido de esa fuente). crear_borradores.py procesa por rank.
Respeta robots.txt y espera entre peticiones. Antes de añadir una tienda, revisa que sus condiciones permitan leer sus listados.
"""
import json, re, sys, time, random
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urldefrag

import verificar_precios as vp

BASE = Path(__file__).parent
FUENTES, CAND = BASE / "fuentes_descubrimiento.json", BASE / "candidatos.json"


def enlaces_ld(html, base):
    out = []
    def rec(n):
        if isinstance(n, list):
            [rec(x) for x in n]
        elif isinstance(n, dict):
            if n.get("@type") == "ListItem":
                it = n.get("item")
                u = n.get("url") or (it if isinstance(it, str) else (it or {}).get("url"))
                if u:
                    out.append((n.get("position") or 10**6, urljoin(base, u)))
            elif n.get("@type") == "Product" and n.get("url"):
                out.append((10**6, urljoin(base, n["url"])))
            [rec(v) for v in n.values() if isinstance(v, (dict, list))]
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            rec(json.loads(unescape(m.group(1)).strip()))
        except Exception:
            pass
    out.sort(key=lambda x: x[0])
    return [u for _, u in out]


def enlaces_patron(html, base, patron):
    rx, vistos, res = re.compile(patron), set(), []
    for h in re.findall(r'<a[^>]+href=["\']([^"\']+)', html, re.I):
        u = urldefrag(urljoin(base, unescape(h)))[0]
        if rx.search(u) and u not in vistos:
            vistos.add(u); res.append(u)
    return res


def main():
    if not FUENTES.exists():
        sys.exit("Crea fuentes_descubrimiento.json (formato en la cabecera de este archivo).")
    fuentes = json.loads(FUENTES.read_text(encoding="utf-8"))
    cands = json.loads(CAND.read_text(encoding="utf-8")) if CAND.exists() else []
    conocidos = {c["url"] for c in cands}
    prods = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))["productos"]
    conocidos |= {o.get("enlace") for p in prods for o in p.get("ofertas", [])}
    nuevos = 0
    for f in fuentes:
        urls, rango = [], 0
        for n in range(1, int(f.get("paginas", 1)) + 1):
            url = f["url"].replace("{n}", str(n))
            if not vp.permitido(url):
                print("robots.txt no lo permite:", url); break
            try:
                html = vp.descargar(url)
            except Exception as e:
                print("Error:", url, e); break
            time.sleep(random.uniform(*vp.PAUSA))
            hallados = enlaces_ld(html, url) or (enlaces_patron(html, url, f["patron"]) if f.get("patron") else [])
            if not hallados:
                print("Sin productos reconocibles en", url, "(revisa el patrón)"); break
            urls += hallados
        for u in urls[: int(f.get("max", 30))]:
            rango += 1
            if u in conocidos:
                continue
            conocidos.add(u)
            cands.append({"url": u, "seccion": f["seccion"], "categoria": f.get("categoria", ""), "rank": rango, "fuente": f.get("nombre", "")})
            nuevos += 1
        print(f'{f.get("nombre", f["url"])}: {rango} productos en el listado')
    CAND.write_text(json.dumps(cands, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{nuevos} candidatos nuevos.")


if __name__ == "__main__":
    main()
