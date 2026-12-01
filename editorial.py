"""
Texto propio mezclado con datos reales.

bloques_editoriales.json contiene frases escritas por una persona con huecos {dato} que se rellenan con los datos del
producto. Una frase solo aparece si tiene todos sus datos y se cumple su condición "si". Así cada ficha lleva criterio
propio y cifras exactas, y dos productos distintos no salen con el mismo texto.

Formato:
{ "Sección": { "Categoría": {"titulo": "...", "frases": [ {"t": "texto con {nombre} y {ram_gb} GB", "si": "ram_gb>=32"} ] } } }
La clave "_" de una sección sirve para todas sus categorías que no tengan bloque propio.

Datos disponibles en {…}: nombre, marca, categoria, precio, grafica, procesador, ram_gb, peso_kg, pantalla_pulgadas, panel,
bateria_mah, bateria_wh, hz, carga_w, anc, resistencia, sistema… (cualquier campo de "comparativa"), y nivel_precio
(bajo / medio / alto dentro de su grupo), si hay al menos 5 productos para compararlo.
El campo "criterio" de un producto es texto escrito a mano (admite los mismos huecos) y se muestra como "Nuestro criterio".
"""
import json, re
from html import escape as esc
from pathlib import Path

import textos_auto as ta

RUTA = Path(__file__).parent / "bloques_editoriales.json"
_cache = None
OPS = re.compile(r"^\s*(\w+)\s*(>=|<=|!=|=|>|<)\s*(.+?)\s*$")


def bloques():
    global _cache
    if _cache is None:
        _cache = json.loads(RUTA.read_text(encoding="utf-8")) if RUTA.exists() else {}
    return _cache


def contexto(p, todos):
    c = dict(p.get("comparativa") or {})
    d = {k: v for k, v in c.items() if v not in (None, "", [])}
    d.update({"nombre": p.get("nombre", "").split(" (")[0], "marca": p.get("marca", ""), "categoria": p.get("categoria", "")})
    pm = ta.precio_min(p)
    if pm:
        d["precio"] = ta.eur(pm)
        d["precio_num"] = pm
        pos = ta.posicion(pm, [ta.precio_min(q) for q in ta.grupo(p, todos)])
        if pos is not None:
            d["nivel_precio"] = "bajo" if pos <= 0.3 else ("alto" if pos >= 0.7 else "medio")
    if d.get("peso_g"):
        d["peso_kg"] = f"{d['peso_g'] / 1000:.2f}".replace(".", ",")
    return d


def cumple(cond, d):
    if not cond:
        return True
    m = OPS.match(cond)
    if not m:
        return False
    k, op, v = m.groups()
    if k not in d:
        return False
    a = d[k]
    try:
        a, v = float(a), float(v)
    except (TypeError, ValueError):
        a, v = str(a), v
    return {">=": a >= v, "<=": a <= v, ">": a > v, "<": a < v, "=": a == v, "!=": a != v}[op] if not isinstance(a, str) or op in ("=", "!=") else False


def rellenar(t, d):
    """Devuelve el texto con sus datos, o None si falta alguno."""
    faltan = False

    def sub(m):
        nonlocal faltan
        k = m.group(1)
        if k not in d:
            faltan = True
            return ""
        v = d[k]
        if isinstance(v, (int, float)):
            v = f"{int(v):,}".replace(",", ".") if float(v).is_integer() and abs(v) >= 1000 else ta.g(v)
        return f"<b>{esc(str(v))}</b>"
    out = re.sub(r"\{(\w+)\}", sub, esc(t).replace("&#x27;", "'"))
    return None if faltan else out


def bloque_de(p):
    sec = p.get("seccion") or "Auriculares"
    b = bloques().get(sec, {})
    return b.get(p.get("categoria", "")) or b.get("_")


def html(p, todos):
    """Sección HTML 'Nuestro criterio' + bloque de la categoría. Cadena vacía si no hay nada que mostrar."""
    d = contexto(p, todos)
    partes = []
    crit = p.get("criterio")
    if crit:
        for par in [x for x in str(crit).split("\n") if x.strip()]:
            r = rellenar(par, d)
            if r:
                partes.append(f"<p>{r}</p>")
    b = bloque_de(p)
    frases = []
    if b:
        for f in b.get("frases", []):
            if cumple(f.get("si"), d):
                r = rellenar(f["t"], d)
                if r:
                    frases.append(r)
    if not partes and not frases:
        return ""
    titulo = (b or {}).get("titulo", "Qué mirar")
    out = '<section class="sec"><div class="wrap"><div class="crit">'
    if partes:
        out += "<h2>Nuestro criterio</h2>" + "".join(partes)
    if frases:
        out += f'<h3>{esc(titulo)}</h3><p>' + " ".join(frases) + "</p>"
    return out + "</div></div></section>"
