#!/usr/bin/env python3
"""Descarga de Google Search Console (gratis) las búsquedas y páginas que dan visitas desde Google -> registro/search_console.json.
Necesita: secreto GSC_CREDENCIALES (JSON de una cuenta de servicio) y esa cuenta añadida como usuario en Search Console.
Paquetes: pip install google-auth requests. Sin credenciales no hace nada."""
import json, os, sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

BASE = Path(__file__).parent
SALIDA = BASE / "registro" / "search_console.json"
ALCANCE = ["https://www.googleapis.com/auth/webmasters.readonly"]


def propiedad():
    cfg = json.loads((BASE / "productos.json").read_text(encoding="utf-8"))["sitio"]
    f = BASE / "gsc_propiedad.txt"
    if f.exists() and f.read_text(encoding="utf-8").strip():
        return f.read_text(encoding="utf-8").strip()
    return (cfg.get("url_base") or "").rstrip("/") + "/"


def consulta(sesion, prop, cuerpo):
    r = sesion.post(f"https://searchconsole.googleapis.com/webmasters/v3/sites/{quote(prop, safe='')}/searchAnalytics/query", json=cuerpo, timeout=40)
    r.raise_for_status()
    return r.json().get("rows", [])


def resumir(filas, clave):
    return [{"k": f["keys"][0] if clave else None, "clics": f.get("clicks", 0), "impr": f.get("impressions", 0),
             "ctr": round(f.get("ctr", 0) * 100, 1), "pos": round(f.get("position", 0), 1)} for f in filas]


def main():
    cred = os.environ.get("GSC_CREDENCIALES", "").strip()
    if not cred:
        print("Search Console: falta el secreto GSC_CREDENCIALES; no se descarga nada.")
        return
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import AuthorizedSession
        s = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(cred), scopes=ALCANCE))
    except Exception as e:
        print("Search Console: no se pudo iniciar sesión:", e)
        return
    prop = propiedad()
    fin = datetime.now().date() - timedelta(days=2)       # los datos de Google llegan con 2-3 días de retraso
    ini = fin - timedelta(days=27)
    base = {"startDate": ini.isoformat(), "endDate": fin.isoformat()}
    try:
        dias = consulta(s, prop, {**base, "dimensions": ["date"], "rowLimit": 40})
        consultas = consulta(s, prop, {**base, "dimensions": ["query"], "rowLimit": 25})
        paginas = consulta(s, prop, {**base, "dimensions": ["page"], "rowLimit": 25})
        paises = consulta(s, prop, {**base, "dimensions": ["country"], "rowLimit": 8})
    except Exception as e:
        print("Search Console: error de la API (¿la cuenta de servicio es usuario de la propiedad", prop, "?):", e)
        return
    tot_c = sum(f.get("clicks", 0) for f in dias)
    tot_i = sum(f.get("impressions", 0) for f in dias)
    out = {"actualizado": datetime.now().isoformat(timespec="minutes"), "propiedad": prop, "desde": base["startDate"], "hasta": base["endDate"],
           "clics": tot_c, "impresiones": tot_i, "ctr": round(tot_c / tot_i * 100, 2) if tot_i else 0,
           "posicion": round(sum(f.get("position", 0) * f.get("impressions", 0) for f in dias) / tot_i, 1) if tot_i else 0,
           "dias": [{"d": f["keys"][0], "clics": f.get("clicks", 0), "impr": f.get("impressions", 0)} for f in dias],
           "consultas": resumir(consultas, True), "paginas": resumir(paginas, True), "paises": resumir(paises, True)}
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"Search Console: {tot_c} clics y {tot_i} impresiones del {base['startDate']} al {base['endDate']}.")


if __name__ == "__main__":
    main()
