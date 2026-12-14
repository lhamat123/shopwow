#!/usr/bin/env python3
"""Salud de los robots. Lee productos.json y revisar.txt, escribe registro/salud.json y registro/salud.md.
Sale con código 1 SOLO si hay una alerta nueva (el robot se ha parado o ha empeorado mucho): así GitHub avisa por correo del fallo.
Los problemas crónicos (ofertas que no se pueden leer sola) salen en el informe pero no hacen fallar."""
import json, re, sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).parent
S = BASE / "registro" / "salud.json"


def main():
    d = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))
    hoy = datetime.now().date()
    prods = [p for p in d["productos"] if p.get("estado") != "borrador" and p.get("activo") is not False]
    ofertas = [(p, o) for p in prods for o in p.get("ofertas", [])]

    def dias(f):
        try:
            return (hoy - datetime.fromisoformat(str(f)[:10]).date()).days
        except Exception:
            return None
    leidas = [(p, o) for p, o in ofertas if (dias(o.get("ultima_comprobacion")) is not None and dias(o["ultima_comprobacion"]) <= 3)]
    ficha_dias = [dias(p.get("fecha_precio")) for p in prods]
    viejas = sum(1 for x in ficha_dias if x is None or x > 14)
    motivos, tiendas_rev = Counter(), Counter()
    rf = BASE / "revisar.txt"
    if rf.exists():
        for l in rf.read_text(encoding="utf-8").splitlines():
            t = [x.strip() for x in l.split("|")]
            if len(t) >= 3:
                m = re.sub(r"https?://\S+", "", t[2]).strip()
                motivos["Enlace de comparador o compartido" if "comparador" in m else "Lo prohíbe robots.txt de la tienda" if "robots" in m else m[:70]] += 1
                tiendas_rev[t[1]] += 1
    sin_stock = sum(1 for _, o in ofertas if o.get("stock") is False or o.get("sin_stock_desde"))
    rep = {"fecha": hoy.isoformat(), "productos": len(prods), "ofertas": len(ofertas), "leidas_3d": len(leidas),
           "fichas_precio_antiguo_14d": viejas, "revisar": sum(motivos.values()), "motivos": motivos.most_common(), "tiendas_revisar": tiendas_rev.most_common(8),
           "sin_stock": sin_stock, "alertas": []}
    try:
        prev = json.loads(S.read_text(encoding="utf-8"))
    except Exception:
        prev = None
    if prev and prev.get("fecha") != hoy.isoformat():
        if prev.get("leidas_3d", 0) >= 5 and len(leidas) < prev["leidas_3d"] * 0.5:
            rep["alertas"].append(f"Las ofertas leídas por el robot han bajado de {prev['leidas_3d']} a {len(leidas)}.")
        if prev.get("ofertas", 0) and len(ofertas) < prev["ofertas"] * 0.9:
            rep["alertas"].append(f"El número de ofertas ha bajado de {prev['ofertas']} a {len(ofertas)}.")
        if prev.get("productos", 0) and len(prods) < prev["productos"] * 0.9:
            rep["alertas"].append(f"El número de productos ha bajado de {prev['productos']} a {len(prods)}.")
    elif prev and prev.get("fecha") == hoy.isoformat():
        rep["alertas"] = prev.get("alertas", [])
    if ofertas and not leidas and (prev is None or prev.get("leidas_3d", 0) > 0):
        rep["alertas"].append("El robot de precios no ha comprobado ninguna oferta en los últimos 3 días.")
    # variaciones extremas en el historial propio
    hf = BASE / "registro" / "precios_historial.json"
    if hf.exists():
        h = json.loads(hf.read_text(encoding="utf-8"))
        raros = []
        for s, v in h.items():
            f = sorted(v)
            if len(f) >= 2 and v[f[-2]] and abs(v[f[-1]] - v[f[-2]]) / v[f[-2]] > 0.4:
                raros.append(f"{s}: {v[f[-2]]} → {v[f[-1]]} €")
        if raros:
            rep["alertas"].append("Cambios de precio de más del 40 % en un día (revisar a mano): " + "; ".join(raros[:5]))
        rep["historial_productos"] = len(h)
    S.parent.mkdir(exist_ok=True)
    S.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Salud de los robots ({hoy.isoformat()})\n",
          f"- Productos activos: {len(prods)}; ofertas: {len(ofertas)}.",
          f"- Ofertas que el robot ha leído en los últimos 3 días: **{len(leidas)} de {len(ofertas)}**.",
          f"- Ofertas que hay que comprobar a mano (revisar.txt): **{rep['revisar']}**.",
          f"- Fichas con precio de hace más de 14 días: {viejas} de {len(prods)}.", f"- Ofertas marcadas sin stock: {sin_stock}.", "", "## Motivos de revisión manual"]
    md += [f"- {m}: {n}" for m, n in motivos.most_common()] or ["- Ninguno."]
    md += ["", "## Tiendas con más ofertas por revisar"] + [f"- {t}: {n}" for t, n in tiendas_rev.most_common(8)]
    md += ["", "## Alertas"] + ([f"- {a}" for a in rep["alertas"]] or ["- Ninguna."])
    (BASE / "registro" / "salud.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:7]))
    if rep["alertas"]:
        print("ALERTAS:", *rep["alertas"], sep="\n - ")
        sys.exit(1)


if __name__ == "__main__":
    main()
