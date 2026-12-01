"""Lista de enlaces de afiliado pendientes y, después, aplicación de los que rellenes.
  python3 enlaces_afiliado.py lista     -> crea ENLACES_AFILIADO.csv y ENLACES_AFILIADO.md
  python3 enlaces_afiliado.py aplicar   -> lee ENLACES_AFILIADO.csv; los que tengan 'tu_enlace_afiliado' rellenado
                                           sustituyen el enlace de la oferta y marcan afiliado:true"""
import csv, json, sys, collections
from pathlib import Path
D = Path(__file__).parent / "productos.json"
CSV = Path(__file__).parent / "ENLACES_AFILIADO.csv"
MD = Path(__file__).parent / "ENLACES_AFILIADO.md"


def activos(d):
    return [p for p in d["productos"] if p.get("estado") != "borrador" and p.get("activo") is not False]


def norm(t):
    """Agrupa variantes del mismo programa (solo para el resumen)."""
    k = t.lower().replace(" (tienda oficial)", "").replace("(maxmovil)", "").replace("(eroski)", "").strip()
    k = {"amazon": "Amazon", "amazon.es": "Amazon", "powerplanet": "PowerPlanet", "informaticabarata.com": "Informaticabarata",
         "informaticabarata": "Informaticabarata", "sonos": "Sonos", "pccomponentes": "PcComponentes", "electronix store": "Eroski"}.get(k, t)
    return k


def lista():
    d = json.loads(D.read_text(encoding="utf-8"))
    filas, por = [], collections.defaultdict(lambda: [0, 0, 0])
    for p in activos(d):
        for o in p.get("ofertas", []):
            pend = not o.get("afiliado")
            filas.append([p.get("seccion", "Auriculares"), p["slug"], p["nombre"], o["tienda"], o.get("precio", ""),
                          "pendiente" if pend else "hecho", o.get("enlace", ""), ""])
            t = por[norm(o["tienda"])]; t[0] += 1; t[1] += pend; t[2] += (not pend)
    filas.sort(key=lambda r: (r[3], r[0], r[2]))
    with CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["seccion", "slug", "producto", "tienda", "precio", "estado", "enlace_actual_provisional", "tu_enlace_afiliado"])
        w.writerows(filas)
    ords = sorted(por.items(), key=lambda kv: -kv[1][1])
    tot = sum(v[1] for _, v in ords)
    md = ["# Enlaces de afiliado pendientes\n", f"Ofertas sin enlace de afiliado: **{tot}** de {sum(v[0] for _, v in ords)} "
          f"en {len(ords)} tiendas.\n", "Prioriza las tiendas de arriba: cada alta de programa cubre más ofertas.\n",
          "| Tienda | Ofertas | Pendientes | Hechas |", "|---|---:|---:|---:|"]
    md += [f"| {t} | {v[0]} | {v[1]} | {v[2]} |" for t, v in ords]
    md += ["", "## Cómo rellenarlo", "1. Date de alta en el programa de la tienda (directo o vía una red como Awin).",
           "2. Abre `ENLACES_AFILIADO.csv` (separador `;`) y pega tu enlace en `tu_enlace_afiliado`.",
           "3. `python3 enlaces_afiliado.py aplicar` y luego `python3 generar.py`.",
           "", "Los enlaces actuales son provisionales (comparadores o fichas de tienda): no generan comisión."]
    MD.write_text("\n".join(md), encoding="utf-8")
    print(f"{tot} pendientes -> {CSV.name}, {MD.name}")
    return ords


def aplicar():
    d = json.loads(D.read_text(encoding="utf-8"))
    nuevos = {}
    with CSV.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            u = (r["tu_enlace_afiliado"] or "").strip()
            if u:
                if not u.startswith("https://"):
                    print("Ignorado (no empieza por https://):", r["slug"], r["tienda"]); continue
                nuevos[(r["slug"], r["tienda"])] = u
    n = 0
    for p in d["productos"]:
        for o in p.get("ofertas", []):
            u = nuevos.get((p["slug"], o["tienda"]))
            if u:
                o["enlace"], o["afiliado"] = u, True; n += 1
    D.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print(n, "ofertas actualizadas")


if __name__ == "__main__":
    {"lista": lista, "aplicar": aplicar}.get(sys.argv[1] if len(sys.argv) > 1 else "lista", lista)()
