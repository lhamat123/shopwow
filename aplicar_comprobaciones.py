#!/usr/bin/env python3
"""
Aplica a productos.json las comprobaciones hechas a mano (o por Claude navegando por la web).

Crea un archivo comprobaciones.json con una lista así:
[
  {"slug": "sony-wh-1000xm6", "tienda": "PcComponentes", "precio": 379.0, "stock": true},
  {"slug": "hp-victus-15l",   "tienda": "MediaMarkt",     "stock": false}
]
y ejecuta:  python3 aplicar_comprobaciones.py [comprobaciones.json]

Para cada línea actualiza precio, stock y ultima_comprobacion de esa oferta, y añade el mínimo del día al historial.
"""
import json, sys, datetime as dt
from pathlib import Path

base = Path(__file__).parent
entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else base / "comprobaciones.json"
datos = json.loads((base / "productos.json").read_text(encoding="utf-8"))
por_slug = {p["slug"]: p for p in datos["productos"]}
hoy = dt.date.today().isoformat()
ahora = dt.datetime.now().astimezone().isoformat(timespec="minutes")
tocados = set()
for c in json.loads(entrada.read_text(encoding="utf-8")):
    p = por_slug.get(c["slug"])
    if not p:
        print("No existe:", c["slug"]); continue
    o = next((x for x in p.get("ofertas", []) if x["tienda"].lower() == c["tienda"].lower()), None)
    if not o:
        print("Sin oferta", c["tienda"], "en", c["slug"]); continue
    if "precio" in c and c["precio"]:
        o["precio"] = float(c["precio"])
    o["stock"] = bool(c.get("stock", True))
    o["ultima_comprobacion"] = ahora
    tocados.add(c["slug"])
    print(f'{c["slug"]} | {o["tienda"]}: {"disponible" if o["stock"] else "AGOTADO"} {o.get("precio")}')
for slug in tocados:
    p = por_slug[slug]
    pr = [o["precio"] for o in p["ofertas"] if o.get("precio") and o.get("stock") is not False]
    if pr:
        hist = [h for h in p.get("historial", []) if h["fecha"] != hoy] + [{"fecha": hoy, "precio": min(pr)}]
        p["historial"] = sorted(hist, key=lambda h: h["fecha"])
        p["fecha_precio"] = hoy
(base / "productos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
