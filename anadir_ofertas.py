#!/usr/bin/env python3
"""Añade a productos.json las ofertas de datos/ofertas_extra/<slug>.json (formato: {"slug": ..., "ofertas": [...]}).
Salta tiendas que el producto ya tiene y ofertas sin precio o sin stock. Uso: python3 anadir_ofertas.py && python3 generar.py"""
import json, glob
d = json.load(open('productos.json'))
por = {p['slug']: p for p in d['productos']}
n = 0
for f in sorted(glob.glob('datos/ofertas_extra/*.json')):
    j = json.load(open(f))
    p = por.get(j.get('slug'))
    if not p:
        continue
    tiendas = {o['tienda'].lower().replace(' ', '') for o in p['ofertas']}
    for o in j.get('ofertas', []):
        clave = o['tienda'].lower().replace(' ', '')
        if not o.get('precio') or o.get('stock') is False or clave in tiendas or not o.get('enlace'):
            continue
        p['ofertas'].append({"tienda": o['tienda'], "precio": o['precio'], "envio": o.get('envio', ''), "enlace": o['enlace'],
                             "afiliado": bool(o.get('afiliado', False))})
        tiendas.add(clave)
        n += 1
        print('+', p['slug'], o['tienda'], o['precio'])
json.dump(d, open('productos.json', 'w'), ensure_ascii=False, indent=2)
print(n, 'ofertas añadidas')
