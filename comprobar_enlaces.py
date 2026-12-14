#!/usr/bin/env python3
"""Comprueba (sin API, con pausas y respetando robots.txt) que los enlaces de tienda y las imágenes de productos siguen funcionando.
Resultado: registro/enlaces.json. No modifica productos.json. Cada ejecución revisa los más antiguos primero (tope --max, 60 por defecto),
así que en unas pocas semanas pasa por todos.
  python3 comprobar_enlaces.py [--max 60] [--imagenes-max 40]
Estados de enlace: ok · roto (404/410/error) · redirige (acaba en la portada o en una categoría) · agotado (la página lo dice) · bloqueado (robots/403)."""
import json, re, sys, time, random
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import verificar_precios as V

BASE = Path(__file__).parent
SALIDA = BASE / "registro" / "enlaces.json"
AGOTADO = re.compile(r"agotado|sin stock|no disponible|out of stock|temporalmente no disponible", re.I)


def revisar_enlace(url):
    if V.es_comparador(url):
        return {"estado": "comparador"}
    if not V.permitido(url):
        return {"estado": "bloqueado", "nota": "robots.txt"}
    req = Request(url, headers={"User-Agent": V.UA, "Accept-Language": "es-ES,es;q=0.9", "Accept": "text/html"})
    try:
        with urlopen(req, timeout=25) as r:
            final = r.geturl()
            cuerpo = r.read(400_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
            cod = r.status
    except HTTPError as e:
        return {"estado": "bloqueado" if e.code in (401, 403, 429) else "roto", "codigo": e.code}
    except (URLError, TimeoutError, OSError) as e:
        return {"estado": "roto", "nota": str(e)[:80]}
    ruta_ini, ruta_fin = urlparse(url).path.strip("/"), urlparse(final).path.strip("/")
    if ruta_ini and (not ruta_fin or ruta_fin.count("/") < ruta_ini.count("/") - 1 and len(ruta_fin) < len(ruta_ini) / 2):
        return {"estado": "redirige", "codigo": cod, "nota": final[:120]}
    if AGOTADO.search(re.sub(r"<script.*?</script>|<style.*?</style>", "", cuerpo, flags=re.S)[:200_000]) and "InStock" not in cuerpo:
        return {"estado": "agotado", "codigo": cod}
    return {"estado": "ok", "codigo": cod}


def revisar_imagen(url):
    for metodo in ("HEAD", "GET"):
        req = Request(url, method=metodo, headers={"User-Agent": V.UA, "Accept": "image/*"})
        try:
            with urlopen(req, timeout=20) as r:
                tipo = (r.headers.get("Content-Type") or "").lower()
                return {"estado": "ok" if tipo.startswith("image/") else "no-imagen", "codigo": r.status}
        except HTTPError as e:
            if metodo == "HEAD" and e.code in (403, 405, 501):
                continue
            return {"estado": "roto", "codigo": e.code}
        except Exception as e:
            return {"estado": "roto", "nota": str(e)[:80]}
    return {"estado": "roto"}


def main():
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 60
    mi = int(sys.argv[sys.argv.index("--imagenes-max") + 1]) if "--imagenes-max" in sys.argv else 40
    d = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))
    prods = [p for p in d["productos"] if p.get("estado") != "borrador" and p.get("activo") is not False]
    try:
        reg = json.loads(SALIDA.read_text(encoding="utf-8"))
    except Exception:
        reg = {}
    enl, img = reg.get("enlaces", {}), reg.get("imagenes", {})
    cola = [(f'{p["slug"]}|{o["tienda"]}', o["enlace"]) for p in prods for o in p.get("ofertas", []) if o.get("enlace", "").startswith("http")]
    cola.sort(key=lambda kv: enl.get(kv[0], {}).get("fecha", ""))
    hoy = datetime.now().date().isoformat()
    for k, url in cola[:mx]:
        r = revisar_enlace(url)
        enl[k] = {**r, "fecha": hoy, "url": url}
        if r["estado"] not in ("comparador", "bloqueado"):
            time.sleep(random.uniform(*V.PAUSA))
    colai = [(p["slug"], (p.get("imagenes") or [None])[0]) for p in prods]
    colai = [(s, u) for s, u in colai if u and u.startswith("http")]
    colai.sort(key=lambda kv: img.get(kv[0], {}).get("fecha", ""))
    for s, u in colai[:mi]:
        img[s] = {**revisar_imagen(u), "fecha": hoy, "url": u}
        time.sleep(0.5)
    vivos = {f'{p["slug"]}|{o["tienda"]}' for p in prods for o in p.get("ofertas", [])}
    enl = {k: v for k, v in enl.items() if k in vivos}
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps({"actualizado": hoy, "enlaces": enl, "imagenes": img}, ensure_ascii=False), encoding="utf-8")
    c = {}
    for v in enl.values():
        c[v["estado"]] = c.get(v["estado"], 0) + 1
    print("Enlaces revisados hoy:", min(mx, len(cola)), "| estado acumulado:", c, "| imágenes rotas:", sum(1 for v in img.values() if v["estado"] != "ok"))


if __name__ == "__main__":
    main()
