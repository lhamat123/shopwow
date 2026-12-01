#!/usr/bin/env python3
"""
Radar de demanda: averigua qué se busca más en Google España para cada tema, sin API ni contrato.

Cómo: usa el autocompletado de Google (lo que sugiere al escribir). Las sugerencias salen ordenadas por popularidad
de búsqueda, así que sirven como señal de "lo más buscado". Combina cada semilla de semillas.json con letras y palabras
("mejor", "barato", "vs", "opiniones") para sacar cientos de búsquedas reales.

Salida:
  tendencias.json  -> todas las búsquedas con puntuación, tipo y si ya tenemos el producto
  tendencias.md    -> informe legible: lo más buscado que NO tenemos aún (a añadir primero) y lo que ya cubrimos

Uso:  python3 buscados.py [--max 80]     (máximo de peticiones por ejecución)

Aviso: es un servicio no oficial; Google puede limitarlo o cambiarlo. Va despacio (1-2 s entre peticiones) y no hace nada si falla.
La puntuación es relativa (posición y repetición en las sugerencias), no es un volumen exacto de búsquedas.
"""
import json, re, sys, time, random, string, unicodedata
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE = Path(__file__).parent
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
URL = "https://suggestqueries.google.com/complete/search?client=firefox&hl=es&gl=es&q="
SUFIJOS = ["", " mejor", " barato", " vs", " opiniones", " 2026", " calidad precio"] + [f" {c}" for c in string.ascii_lowercase]


def sugerencias(q):
    req = Request(URL + quote(q), headers={"User-Agent": UA})
    with urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode("utf-8", "replace"))
    return [s for s in data[1] if isinstance(s, str)]


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]+", " ", t).split()


def tipo(s):
    if re.search(r"\bvs\b|\bcontra\b|\bo\b .* \bo\b", s):
        return "comparación"
    if re.search(r"mejor|mejores|top|recomend", s):
        return "mejores"
    if re.search(r"precio|barato|oferta|cuesta|descuento|chollo", s):
        return "precio"
    if re.search(r"opinion|review|an[aá]lisis|merece", s):
        return "opiniones"
    if re.search(r"\d", s):
        return "modelo"
    return "general"


def en_catalogo(s, prods):
    """Coincidencia flexible: cada palabra del nombre (sin lo que va entre paréntesis) debe aparecer, entera o como inicio."""
    ts = norm(s)
    for p in sorted(prods, key=lambda p: -len(p["nombre"].split("(")[0])):
        nt = norm(p["nombre"].split("(")[0])
        marca = norm(p.get("marca", ""))
        if len(nt) - len([w for w in nt if w in marca]) >= 2:  # la marca es opcional si el modelo ya es específico
            nt = [w for w in nt if w not in marca]
        if len(nt) >= 2 and all(any(t == w or (len(t) >= 2 and (w.startswith(t) or t.startswith(w))) for t in ts) for w in nt):
            return p["slug"]
    return None


def main():
    maximo = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 80
    semillas = json.loads((BASE / "semillas.json").read_text(encoding="utf-8"))
    prods = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))["productos"]
    consultas = [(s["semilla"] + suf, s) for s in semillas for suf in SUFIJOS]
    random.shuffle(consultas)
    puntos, hechas = {}, 0
    for q, s in consultas[:maximo]:
        try:
            sug = sugerencias(q)
        except Exception as e:
            print("Error (se para para no insistir):", e)
            break
        hechas += 1
        for pos, t in enumerate(sug):
            d = puntos.setdefault(t.strip().lower(), {"busqueda": t.strip().lower(), "puntos": 0, "apariciones": 0, "seccion": s["seccion"]})
            d["puntos"] += max(1, 10 - pos)
            d["apariciones"] += 1
        time.sleep(random.uniform(1.0, 2.0))
    res = sorted(puntos.values(), key=lambda d: -d["puntos"])
    for d in res:
        d["tipo"] = tipo(d["busqueda"])
        d["en_catalogo"] = en_catalogo(d["busqueda"], prods)
    (BASE / "tendencias.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    faltan = [d for d in res if not d["en_catalogo"]][:50]
    tienen = [d for d in res if d["en_catalogo"]][:20]
    md = [f"# Radar de búsquedas ({time.strftime('%Y-%m-%d')})", f"{hechas} consultas, {len(res)} búsquedas distintas. Puntuación relativa, no volumen exacto.", "",
          "## Más buscado que aún NO cubrimos (añadir primero)", ""]
    md += [f"- {d['busqueda']} — {d['seccion']} · {d['tipo']} · {d['puntos']} pts" for d in faltan]
    md += ["", "## Ya cubierto en el catálogo", ""] + [f"- {d['busqueda']} → {d['en_catalogo']} ({d['puntos']} pts)" for d in tienen]
    (BASE / "tendencias.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{hechas} consultas, {len(res)} búsquedas. Informe en tendencias.md")


if __name__ == "__main__":
    main()
