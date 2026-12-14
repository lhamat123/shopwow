#!/usr/bin/env python3
"""Fusiona los JSON de datos/ en productos.json, asignando la sección según los campos de comparativa."""
import json, glob
d = json.load(open('productos.json'))
slugs = {p['slug'] for p in d['productos']}
CLAVES = [("bateria_mah", "Móviles"), ("conectividad", "Audio"), ("gpu_dedicada", "Ordenadores"), ("smart_tv", "Televisores")]
nuevos = []
for f in sorted(glob.glob('datos/*.json')):
    if f.endswith('_3_originales.json'):
        continue
    j = json.load(open(f))
    if not isinstance(j, dict) or 'slug' not in j or 'nombre' not in j:
        continue   # no es una ficha de producto
    if j['slug'] in slugs:
        continue
    c = j.get('comparativa', {})
    sec = j.get('seccion') or next((s for k, s in CLAVES if k in c), 'Auriculares')
    if sec:
        j['seccion'] = sec
        nuevos.append(j)
for p in d['productos']:
    p.setdefault('seccion', 'Auriculares')
d['productos'] += nuevos
json.dump(d, open('productos.json', 'w'), ensure_ascii=False, indent=2)
print(len(nuevos), 'productos nuevos; total', len(d['productos']))
