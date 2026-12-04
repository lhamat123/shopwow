#!/usr/bin/env python3
"""
Comprueba por la web (sin API) el precio y la disponibilidad de cada oferta de productos.json.

Uso:
    python3 verificar_precios.py                 # todas las ofertas
    python3 verificar_precios.py --solo sony     # solo slugs que contengan "sony"
    python3 verificar_precios.py --seco          # no escribe nada, solo muestra lo que cambiaría

Cómo funciona:
  - Descarga la página de la oferta (campo "enlace") como lo haría un navegador normal, con pausa entre peticiones
    y respetando robots.txt.
  - Lee el precio y la disponibilidad de los datos estructurados que la propia tienda publica en la página
    (JSON-LD schema.org/Product, meta product:price, itemprop=price). No usa trucos ni APIs.
  - Si cambia el precio: actualiza "precio", "ultima_comprobacion" y el historial.
  - Si la tienda indica agotado: pone "stock": false (la web oculta ese precio).
  - Lo que no puede leer con seguridad (página bloqueada, sin datos, salto de precio mayor del 40 %) NO se toca:
    va a revisar.txt para comprobarlo a mano.

Límites honestos:
  - Amazon y algunas tiendas bloquean lectores automáticos: salen en revisar.txt. Ahí hay que mirar a mano
    (o usar aplicar_comprobaciones.py con los datos que anotes).
  - Los enlaces a comparadores (Geeknetic, idealo...) no tienen el precio de una tienda concreta: se saltan.
  - Respeta las condiciones de uso de cada tienda; ejecuta como mucho una vez al día.
"""
import json, re, sys, time, random, datetime as dt
from html import unescape
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

RUTA = Path(__file__).parent / "productos.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
UMBRAL = 0.40
PAUSA = (3.0, 6.0)
SALTAR = ("geeknetic.com", "idealo.", "kelkoo.", "kelisto.", "compra-smartphone", "google.")
BLOQUEAN = ("amazon.",)
_robots = {}


def permitido(url):
    host = urlparse(url)
    base = f"{host.scheme}://{host.netloc}"
    if base not in _robots:
        rp = RobotFileParser(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None
        _robots[base] = rp
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(UA, url)


def num(txt):
    t = str(txt).strip().replace(" ", "").replace(" ", "")
    t = re.sub(r"[^\d.,]", "", t)
    if not t:
        return None
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def buscar_ofertas(nodo, out):
    if isinstance(nodo, list):
        for x in nodo:
            buscar_ofertas(x, out)
    elif isinstance(nodo, dict):
        tipo = nodo.get("@type")
        tipos = tipo if isinstance(tipo, list) else [tipo]
        if "Offer" in tipos or "AggregateOffer" in tipos:
            out.append(nodo)
        for v in nodo.values():
            if isinstance(v, (dict, list)):
                buscar_ofertas(v, out)


def leer(html):
    """Devuelve (precio|None, stock True/False/None)."""
    ofs = []
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            buscar_ofertas(json.loads(unescape(m.group(1)).strip()), ofs)
        except Exception:
            continue
    precio, stock = None, None
    for o in ofs:
        p = num(o.get("price") or o.get("lowPrice") or "") if (o.get("price") or o.get("lowPrice")) else None
        if p:
            precio = p
            av = str(o.get("availability", ""))
            if av:
                stock = not any(x in av for x in ("OutOfStock", "SoldOut", "Discontinued"))
            break
    if precio is None:
        m = re.search(r'<meta[^>]+(?:property|itemprop)=["\'](?:product:price:amount|price)["\'][^>]+content=["\']([^"\']+)', html, re.I)
        if m:
            precio = num(m.group(1))
    if stock is None:
        m = re.search(r'<link[^>]+itemprop=["\']availability["\'][^>]+href=["\']([^"\']+)', html, re.I)
        if m:
            stock = not any(x in m.group(1) for x in ("OutOfStock", "SoldOut"))
    return precio, stock


def descargar(url):
    req = Request(url, headers={"User-Agent": UA, "Accept-Language": "es-ES,es;q=0.9", "Accept": "text/html"})
    with urlopen(req, timeout=25) as r:
        return r.read(3_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")


# Páginas de comparadores: listan varias tiendas y un precio "desde". Leer ahí un precio y
# asignarlo a una tienda concreta es incorrecto, así que se dejan para comprobar a mano.
COMPARADORES = ("geeknetic.", "comprasmartphone.", "idealo.", "kelkoo.", "pricerunner.",
                "trovaprezzi.", "ledenicheur.", "m8d.io", "globerada.")


def es_comparador(url):
    host = urlparse(url).netloc.lower()
    return any(x in host for x in COMPARADORES)


def main():
    seco = "--seco" in sys.argv
    solo = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
    datos = json.loads(RUTA.read_text(encoding="utf-8"))
    hoy = dt.date.today().isoformat()
    ahora = dt.datetime.now().astimezone().isoformat(timespec="minutes")
    revisar, cambios = [], 0
    for p in datos["productos"]:
        if solo and solo not in p["slug"]:
            continue
        mejores = []
        repetidas = {u for u in [o.get("enlace") for o in p.get("ofertas", [])]
                     if u and [x.get("enlace") for x in p.get("ofertas", [])].count(u) > 1}
        for o in p.get("ofertas", []):
            url = o.get("enlace") or ""
            host = urlparse(url).netloc.lower()
            if not url or any(x in host or x in url for x in SALTAR):
                continue
            if es_comparador(url) or url in repetidas:
                revisar.append(f'{p["slug"]} | {o["tienda"]} | enlace de comparador o compartido por varias tiendas: no se lee precio, comprobar a mano | {url}')
                continue
            if any(x in host for x in BLOQUEAN):
                revisar.append(f'{p["slug"]} | {o["tienda"]} | tienda que bloquea lectura automática: comprobar a mano | {url}')
                continue
            if not permitido(url):
                revisar.append(f'{p["slug"]} | {o["tienda"]} | robots.txt no lo permite: comprobar a mano | {url}')
                continue
            try:
                precio, stock = leer(descargar(url))
            except Exception as e:
                revisar.append(f'{p["slug"]} | {o["tienda"]} | error de descarga ({e}) | {url}')
                time.sleep(random.uniform(*PAUSA))
                continue
            time.sleep(random.uniform(*PAUSA))
            if precio is None and stock is None:
                revisar.append(f'{p["slug"]} | {o["tienda"]} | la página no publica precio legible | {url}')
                continue
            ant = o.get("precio")
            if precio and ant and abs(precio - ant) / ant > UMBRAL:
                revisar.append(f'{p["slug"]} | {o["tienda"]} | salto sospechoso {ant} -> {precio} | {url}')
                continue
            if stock is False:
                # se exige agotado en 2 comprobaciones seguidas para evitar falsos avisos
                o["sin_stock_n"] = o.get("sin_stock_n", 0) + 1
                if o["sin_stock_n"] >= 2:
                    if o.get("stock") is not False:
                        cambios += 1
                        print(f'{p["slug"]} | {o["tienda"]}: AGOTADO')
                    o["stock"] = False
                    o.setdefault("sin_stock_desde", hoy)
            else:
                if o.get("stock") is False or (precio and precio != ant):
                    cambios += 1
                    print(f'{p["slug"]} | {o["tienda"]}: {ant} -> {precio}')
                o["stock"] = True
                o.pop("sin_stock_n", None)
                o.pop("sin_stock_desde", None)
                if precio:
                    o["precio"] = precio
                    mejores.append(precio)
            o["ultima_comprobacion"] = ahora
        ofs = p.get("ofertas", [])
        if ofs and all(o.get("stock") is False and o.get("sin_stock_desde") for o in ofs):
            if min((dt.date.fromisoformat(hoy) - dt.date.fromisoformat(o["sin_stock_desde"])).days for o in ofs) >= 14 and not p.get("activo") is False:
                p["activo"] = False
                print(f'{p["slug"]}: RETIRADO (agotado en todas las tiendas durante 14 días o más)')
        elif p.get("activo") is False and any(o.get("stock") is not False for o in ofs):
            p.pop("activo", None)
            print(f'{p["slug"]}: vuelve a estar disponible')
        if mejores and not seco:
            hist = [h for h in p.get("historial", []) if h["fecha"] != hoy]
            hist.append({"fecha": hoy, "precio": min(mejores)})
            p["historial"] = sorted(hist, key=lambda h: h["fecha"])
            p["fecha_precio"] = hoy
    if not seco:
        RUTA.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(__file__).with_name("revisar.txt").write_text("\n".join(revisar), encoding="utf-8")
    print(f"{cambios} cambios. {len(revisar)} ofertas para revisar a mano (revisar.txt).")


if __name__ == "__main__":
    main()
