#!/usr/bin/env python3
"""Mide la velocidad y calidad de la web publicada con Lighthouse (npm, en el robot de GitHub). Guarda el historial en registro/rendimiento.json.
  python3 rendimiento.py            (necesita Node y Chrome: ya vienen en el robot de GitHub)
Páginas medidas: portada, una ficha, una guía, el mapa y la versión en inglés. 4 notas de 0 a 100 + LCP, CLS y TBT (móvil, simulado)."""
import json, subprocess, sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
SALIDA = BASE / "registro" / "rendimiento.json"
CATS = ["performance", "accessibility", "best-practices", "seo"]


def paginas(base_url, cfg):
    p = next((x for x in cfg["productos"] if x.get("estado") != "borrador" and x.get("activo") is not False), None)
    g = next(iter(sorted((BASE / "sitio").glob("mejores-*.html"))), None)
    u = [("Portada", base_url + "/"), ("Mapa del sitio", base_url + "/mapa-del-sitio.html"), ("Inglés", base_url + "/en/index.html")]
    if p:
        u.insert(1, ("Ficha de producto", f'{base_url}/{p["slug"]}.html'))
    if g:
        u.insert(2, ("Guía", f"{base_url}/{g.name}"))
    return u


def medir(url):
    r = subprocess.run(["npx", "--yes", "lighthouse@12.2.1", url, "--quiet", "--output=json", "--output-path=stdout",
                        "--only-categories=" + ",".join(CATS), "--chrome-flags=--headless=new --no-sandbox"],
                       capture_output=True, text=True, timeout=300)
    j = json.loads(r.stdout)
    a = j["audits"]
    return {**{c: round((j["categories"][c]["score"] or 0) * 100) for c in CATS},
            "lcp_s": round(a["largest-contentful-paint"]["numericValue"] / 1000, 2), "cls": round(a["cumulative-layout-shift"]["numericValue"], 3),
            "tbt_ms": round(a["total-blocking-time"]["numericValue"])}


def main():
    cfg = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))
    base_url = (sys.argv[1] if len(sys.argv) > 1 else cfg["sitio"].get("url_base") or "").rstrip("/")
    if not base_url:
        print("Rendimiento: falta sitio.url_base")
        return
    try:
        hist = json.loads(SALIDA.read_text(encoding="utf-8"))
    except Exception:
        hist = []
    hoy = datetime.now().date().isoformat()
    hist = [h for h in hist if h["fecha"] != hoy]
    for nombre, url in paginas(base_url, cfg):
        try:
            m = medir(url)
            hist.append({"fecha": hoy, "pagina": nombre, "url": url, **m})
            print(nombre, m)
        except Exception as e:
            print("Rendimiento: no se pudo medir", url, str(e)[:120])
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(hist[-400:], ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
