#!/usr/bin/env python3
"""
Registra el precio de hoy en el historial de un producto.

Uso:
    python3 registrar_precio.py <slug> <precio> [AAAA-MM-DD]

Ejemplo:
    python3 registrar_precio.py soundcore-liberty-5 94.99

Añade un punto (fecha, precio) a "historial" en productos.json. Si ya hay uno para esa fecha, lo sustituye.
Ejecútalo cada vez que compruebes el precio y luego vuelve a lanzar generar.py.
"""
import json
import sys
from datetime import date
from pathlib import Path

if len(sys.argv) < 3:
    sys.exit(__doc__)
slug, precio = sys.argv[1], float(sys.argv[2].replace(",", "."))
fecha = sys.argv[3] if len(sys.argv) > 3 else date.today().isoformat()
ruta = Path(__file__).parent / "productos.json"
datos = json.loads(ruta.read_text(encoding="utf-8"))
prod = next((p for p in datos["productos"] if p["slug"] == slug), None)
if prod is None:
    sys.exit(f"No existe el producto '{slug}'. Disponibles: " + ", ".join(p["slug"] for p in datos["productos"]))
hist = [h for h in prod.get("historial", []) if h["fecha"] != fecha]
hist.append({"fecha": fecha, "precio": precio})
prod["historial"] = sorted(hist, key=lambda h: h["fecha"])
ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{slug}: {precio} € registrado el {fecha} ({len(prod['historial'])} puntos en el historial)")
