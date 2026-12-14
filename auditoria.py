#!/usr/bin/env python3
"""Auditoría técnica y SEO de sitio/ (sin red). Escribe registro/auditoria.md y sale con código 0.
Revisa: títulos y descripciones (presentes, únicos, longitud), un solo h1, canonical, imágenes sin alt, enlaces internos rotos,
anclas inexistentes, JSON-LD válido, reciprocidad hreflang, URLs del sitemap que no existen y páginas huérfanas."""
import json, re, sys
from collections import Counter, defaultdict
from html import unescape
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

BASE = Path(__file__).parent
SITIO = BASE / "sitio"
PRIV = {"estadisticas.html", "mi-comparador.html"}


def main():
    pags = {p.relative_to(SITIO).as_posix(): p.read_text(encoding="utf-8") for p in SITIO.rglob("*.html")}
    prob = defaultdict(list)
    titulos, descs, entrantes = defaultdict(list), defaultdict(list), Counter()
    ids = {n: set(re.findall(r'\sid="([^"]+)"', h)) for n, h in pags.items()}
    for n, h in pags.items():
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        d = re.search(r'<meta name="description" content="([^"]*)"', h)
        if not t:
            prob["Sin <title>"].append(n)
        else:
            tt = unescape(t.group(1)).strip(); titulos[tt].append(n)
            if len(tt) > 70:
                prob["Título de más de 70 caracteres"].append(f"{n} ({len(tt)})")
        if not d:
            prob["Sin meta description"].append(n)
        else:
            dd = unescape(d.group(1)).strip(); descs[dd].append(n)
            if not 50 <= len(dd) <= 175:
                prob["Descripción fuera de 50–175 caracteres"].append(f"{n} ({len(dd)})")
        if len(re.findall(r"<h1[\s>]", h)) != 1 and n not in PRIV:
            prob["No tiene exactamente un <h1>"].append(n)
        if 'rel="canonical"' not in h and 'name="robots" content="noindex' not in h:
            prob["Sin canonical (ni noindex)"].append(n)
        for m in re.finditer(r"<img\b[^>]*>", h):
            if " alt=" not in m.group(0):
                prob["Imagen sin atributo alt"].append(n); break
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                json.loads(unescape(m.group(1)))
            except Exception:
                prob["JSON-LD no válido"].append(n)
        for href in re.findall(r'<a\b[^>]*?\shref="([^"]*)"', h):
            if re.match(r"(https?:|mailto:|tel:|javascript:|//)", href) or href in ("", "#"):
                continue
            ruta, frag = urldefrag(href)
            destino = (Path(n).parent / ruta).as_posix() if ruta else n
            destino = re.sub(r"[^/]+/\.\./", "", destino) if "../" in destino else destino
            destino = destino.lstrip("./") if destino.startswith("./") else destino
            if ruta and (destino.endswith("/") or destino == ""):
                destino += "index.html"
            if ruta and destino not in pags and not (SITIO / destino).exists():
                prob["Enlace interno roto"].append(f"{n} → {href}")
            elif frag and destino in ids and frag not in ids[destino]:
                prob["Ancla inexistente"].append(f"{n} → {href}")
            if ruta and destino != n:
                entrantes[destino] += 1
    for k, v in titulos.items():
        if len(v) > 1:
            prob["Título repetido"].append(f"{k[:60]} → {', '.join(v[:4])}")
    for k, v in descs.items():
        if len(v) > 1:
            prob["Descripción repetida"].append(f"{k[:60]}… → {', '.join(v[:4])}")
    for n, h in pags.items():
        if n.startswith("en/"):
            es = n[3:]
            if es in pags and f'hreflang="en"' in h and f'hreflang="es"' not in h:
                prob["hreflang sin recíproco"].append(n)
    for n in pags:
        if n not in PRIV and n != "index.html" and entrantes[n] == 0 and not n.startswith("en/"):
            prob["Página huérfana (nadie enlaza a ella)"].append(n)
    sm = SITIO / "sitemap.xml"
    if sm.exists():
        for u in re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8")):
            ruta = urlparse(u).path.split("/", 2)[-1] if "/" in urlparse(u).path.strip("/") or urlparse(u).path.strip("/") else ""
            ruta = re.sub(r"^[^/]+/", "", urlparse(u).path.lstrip("/"), count=1) if urlparse(u).path.count("/") > 1 and not urlparse(u).path.startswith("/en/") else urlparse(u).path.lstrip("/")
            ruta = ruta or "index.html"
            if ruta.startswith("shopwow/"):
                ruta = ruta[8:] or "index.html"
            if ruta.endswith("/"):
                ruta += "index.html"
            if ruta not in pags and not (SITIO / ruta).exists():
                prob["URL del sitemap sin página"].append(u)
    out = [f"# Auditoría técnica\n\nPáginas revisadas: {len(pags)}. Problemas por tipo:\n"]
    if not prob:
        out.append("Sin problemas detectados.")
    for k, v in sorted(prob.items(), key=lambda kv: -len(kv[1])):
        out.append(f"\n## {k} ({len(v)})\n" + "\n".join(f"- {x}" for x in v[:25]) + (f"\n- … y {len(v) - 25} más" if len(v) > 25 else ""))
    (BASE / "registro").mkdir(exist_ok=True)
    (BASE / "registro" / "auditoria.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:1]), {k: len(v) for k, v in prob.items()} or "sin problemas")


if __name__ == "__main__":
    main()
