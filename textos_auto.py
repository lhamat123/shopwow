#!/usr/bin/env python3
"""
Fichas automáticas: genera texto FACTUAL a partir de los datos del propio producto y de su grupo en el catálogo.

Reglas:
  - Solo usa datos que ya están en el JSON (comparativa, ofertas) y la comparación con el resto de productos.
  - No inventa opiniones sobre cómo rinde o se siente un producto, ni valoraciones, ni descuentos.
  - Solo rellena campos que están vacíos: nunca pisa lo que ya escribió una persona.
  - Una ficha con "estado": "automatica" se muestra con el aviso "sin análisis propio todavía".
"""
from statistics import median

CAMPOS_BATERIA = {"Auriculares": ("autonomia_total_h", "h de autonomía total"), "Móviles": ("bateria_mah", "mAh de batería"),
                  "Audio": ("autonomia_h", "h de autonomía"), "Ordenadores": ("bateria_wh", "Wh de batería")}


def sec_of(p):
    return p.get("seccion") or "Auriculares"


def precio_min(p):
    pr = [o["precio"] for o in p.get("ofertas", []) if o.get("precio") and o.get("stock") is not False]
    return min(pr) if pr else None


def eur(n):
    s = f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def g(v):
    return f"{v:g}".replace(".", ",")


def specs(p):
    """Lista de (etiqueta, valor) legibles, solo con datos que existen."""
    c, s, out = p.get("comparativa") or {}, sec_of(p), []

    def add(lbl, val, suf=""):
        if val not in (None, "", []):
            out.append((lbl, (g(val) if isinstance(val, (int, float)) else str(val)) + suf))
    if s == "Ordenadores":
        add("Procesador", c.get("procesador")); add("Gráfica", c.get("grafica"))
        add("Memoria RAM", c.get("ram_gb"), " GB"); add("Almacenamiento", c.get("almacenamiento_gb"), " GB")
        if c.get("pantalla_pulgadas"):
            add("Pantalla", f'{g(c["pantalla_pulgadas"])}″' + (f' {c["panel"]}' if c.get("panel") else ""))
        add("Peso", (c["peso_g"] / 1000) if c.get("peso_g") else None, " kg"); add("Batería", c.get("bateria_wh"), " Wh")
        add("Sistema", c.get("sistema"))
    elif s == "Televisores":
        add("Tamaño", f'{g(c["pulgadas"])}″' if c.get("pulgadas") else None); add("Panel", c.get("panel")); add("Resolución", c.get("resolucion"))
        add("Frecuencia", c.get("hz"), " Hz"); add("HDR", c.get("hdr")); add("Sistema", c.get("smart_tv"))
        add("Puertos HDMI 2.1", c.get("hdmi_21")); add("Peso", c.get("peso_kg"), " kg")
    elif s == "Móviles":
        if c.get("pantalla_pulgadas"):
            add("Pantalla", f'{g(c["pantalla_pulgadas"])}″' + (f' {c["panel"]}' if c.get("panel") else "") + (f' {c["hz"]} Hz' if c.get("hz") else ""))
        add("Procesador", c.get("procesador")); add("Memoria RAM", c.get("ram_gb"), " GB")
        add("Almacenamiento", c.get("almacenamiento_gb"), " GB"); add("Batería", c.get("bateria_mah"), " mAh")
        add("Carga", c.get("carga_w"), " W"); add("Cámara principal", c.get("camara_mp"), " MP")
        add("Peso", c.get("peso_g"), " g"); add("Resistencia", c.get("resistencia")); add("Sistema", c.get("sistema"))
    elif s == "Audio":
        add("Conectividad", c.get("conectividad")); add("Autonomía", c.get("autonomia_h"), " h")
        add("Cancelación de ruido", c.get("anc")); add("Potencia", c.get("potencia_w"), " W")
        add("Canales", c.get("canales")); add("Peso", c.get("peso_g"), " g"); add("Resistencia", c.get("resistencia"))
        if c.get("formatos"):
            add("Formatos", ", ".join(c["formatos"]))
    else:
        add("Tipo", c.get("tipo")); add("Cancelación de ruido", c.get("anc"))
        add("Autonomía (auricular)", c.get("autonomia_auricular_h"), " h"); add("Autonomía total", c.get("autonomia_total_h"), " h")
        add("Bluetooth", c.get("bluetooth")); add("Resistencia", c.get("resistencia"))
        if c.get("codecs"):
            add("Códecs", ", ".join(c["codecs"]))
    return out


def grupo(p, todos):
    mismos = [q for q in todos if sec_of(q) == sec_of(p)]
    cat = [q for q in mismos if q.get("categoria") == p.get("categoria")]
    return cat if len(cat) >= 5 else mismos


def posicion(valor, lista):
    """Fracción de productos del grupo con un valor menor que el nuestro (0 = el más bajo, 1 = el más alto)."""
    otros = [v for v in lista if v is not None]
    if valor is None or len(otros) < 5:
        return None
    return sum(1 for v in otros if v < valor) / (len(otros) - 1)


def comparaciones(p, todos):
    """(pros, contras) derivados de comparar con el grupo. Cada frase es verificable con los datos."""
    pros, contras = [], []
    gr = grupo(p, todos)
    n = len(gr)
    s, c = sec_of(p), p.get("comparativa") or {}
    pm = precio_min(p)
    pos = posicion(pm, [precio_min(q) for q in gr])
    if pos is not None:
        if pos <= 0.3:
            pros.append(f"Precio entre los más bajos de su grupo ({eur(pm)}, de {n} modelos comparados)")
        elif pos >= 0.7:
            contras.append(f"Precio por encima del de la mayoría de su grupo ({eur(pm)})")
    k, unidad = CAMPOS_BATERIA.get(s, (None, ""))
    if k and c.get(k):
        pos = posicion(c[k], [(q.get("comparativa") or {}).get(k) for q in gr])
        if pos is not None and pos >= 0.7:
            pros.append(f"Batería de las más grandes de su grupo ({g(c[k])} {unidad.split(' de ')[0]})")
        elif pos is not None and pos <= 0.3:
            contras.append(f"Batería por debajo de la mayoría de su grupo ({g(c[k])} {unidad.split(' de ')[0]})")
    if c.get("peso_g"):
        pos = posicion(c["peso_g"], [(q.get("comparativa") or {}).get("peso_g") for q in gr])
        if pos is not None and pos <= 0.3:
            pros.append(f"Entre los más ligeros de su grupo ({g(c['peso_g'])} g)")
        elif pos is not None and pos >= 0.7:
            contras.append(f"Entre los más pesados de su grupo ({g(c['peso_g'])} g)")
    # hechos de ficha, sin opinión
    if s == "Ordenadores":
        if c.get("gpu_dedicada") == "Sí" and c.get("grafica"):
            pros.append(f"Gráfica dedicada ({c['grafica']})")
        elif c.get("gpu_dedicada") == "No":
            contras.append("Sin gráfica dedicada: limitado para juegos exigentes y edición pesada")
        if (c.get("ram_gb") or 0) >= 32:
            pros.append(f"{g(c['ram_gb'])} GB de RAM")
        elif c.get("ram_gb") and c["ram_gb"] <= 8:
            contras.append(f"Solo {g(c['ram_gb'])} GB de RAM")
        if c.get("sistema") == "Sin sistema":
            contras.append("Se vende sin sistema operativo")
    elif s == "Móviles":
        if (c.get("hz") or 0) >= 120:
            pros.append(f"Pantalla de {c['hz']} Hz")
        if (c.get("carga_w") or 0) >= 65:
            pros.append(f"Carga rápida de {g(c['carga_w'])} W")
        if (c.get("actualizaciones_anos") or 0) >= 6:
            pros.append(f"{g(c['actualizaciones_anos'])} años de actualizaciones declarados")
        if c.get("resistencia") and "IP6" in c["resistencia"]:
            pros.append(f"Resistencia al agua y al polvo ({c['resistencia']})")
        if c.get("cinco_g") == "No":
            contras.append("Sin 5G")
    elif s == "Audio":
        if c.get("anc") == "Sí":
            pros.append("Incluye cancelación de ruido")
        if (c.get("potencia_w") or 0) >= 300:
            pros.append(f"Potencia declarada de {g(c['potencia_w'])} W")
    else:
        if c.get("anc") == "Sí":
            pros.append("Incluye cancelación de ruido")
        elif c.get("anc") == "No":
            contras.append("Sin cancelación de ruido")
        if c.get("resistencia") and c["resistencia"] not in ("", "Ninguna"):
            pros.append(f"Resistencia {c['resistencia']}")
    return pros, contras


def ideal(p):
    c, s, si, no = p.get("comparativa") or {}, sec_of(p), [], []
    if s == "Ordenadores":
        if c.get("gpu_dedicada") == "Sí":
            si.append("Quien quiere jugar o usar programas que aprovechan la gráfica dedicada")
        else:
            si.append("Tareas de oficina, estudio, navegación y vídeo")
            no.append("Si vas a jugar a títulos exigentes o editar vídeo pesado")
        if c.get("peso_g") and c["peso_g"] <= 1400:
            si.append("Llevarlo a diario: es de los portátiles ligeros")
        if c.get("bateria_wh") is None and p.get("categoria") in ("Mini PC", "Sobremesa"):
            si.append("Uso fijo en casa u oficina")
            no.append("Si necesitas moverte con él: no tiene batería")
    elif s == "Móviles":
        if (c.get("hz") or 0) >= 120:
            si.append("Quien valora una pantalla fluida")
        if (c.get("bateria_mah") or 0) >= 5000:
            si.append("Quien prioriza la batería")
        if c.get("cinco_g") == "No":
            no.append("Si quieres 5G")
    elif s == "Audio":
        if c.get("anc") == "Sí":
            si.append("Quien necesita aislarse del ruido")
        if c.get("autonomia_h") and c["autonomia_h"] >= 30:
            si.append("Quien quiere cargarlos pocas veces")
    else:
        if c.get("anc") == "Sí":
            si.append("Quien viaja o va en transporte y quiere reducir el ruido")
        if c.get("resistencia") and c["resistencia"] not in ("", "Ninguna"):
            si.append("Usarlos haciendo deporte, por su resistencia declarada")
        if c.get("anc") == "No":
            no.append("Si necesitas cancelación de ruido")
    pm = precio_min(p)
    if pm:
        si.append(f"Comparar su precio ({eur(pm)}) con el de otros modelos de la guía")
    no.append("Si buscas una opinión sobre cómo se comporta en la práctica: esta ficha todavía no tiene análisis propio")
    return si[:3] or ["Comparar sus características con las de otros modelos"], no[:2]


def completar(p, todos):
    """Rellena los campos vacíos con texto factual. Devuelve el producto (modificado)."""
    sp = specs(p)
    pros, contras = comparaciones(p, todos)
    pm = precio_min(p)
    nombre = p.get("nombre", "Este producto")
    datos = "; ".join(f"{k}: {v}" for k, v in sp[:8])
    if not p.get("gancho"):
        p["gancho"] = (f"{p.get('categoria', '')} · " if p.get("categoria") else "") + (f"desde {eur(pm)}" if pm else "precio en tiendas")
    if not p.get("resumen"):
        corto = ", ".join(v for _, v in sp[:3])
        p["resumen"] = (f"{nombre}: {corto}. " if corto else f"{nombre}. ") + "Ficha automática con datos técnicos y comparación con el resto de la guía; todavía sin análisis propio."
    if not p.get("descripcion"):
        a = f"Ficha de {nombre}" + (f" ({p['marca']})" if p.get("marca") else "") + (f", dentro de «{p['categoria']}»" if p.get("categoria") else "") + "."
        a += f" Datos principales: {datos}." if datos else ""
        b = ""
        if pros or contras:
            b = "Comparado con el resto de la guía: " + "; ".join((pros + contras)[:4]).rstrip(".") + ". "
        b += ("El precio más bajo encontrado entre las tiendas consultadas es " + eur(pm) + ". " if pm else "") + \
             "Los precios se actualizan a diario y pueden variar según versión y color; confirma el precio final en la tienda."
        p["descripcion"] = a + "\n\n" + b
    if not p.get("pros"):
        p["pros"] = pros[:4] or [f"{k}: {v}" for k, v in sp[:2]] or ["Disponible en las tiendas consultadas"]
    if not p.get("contras"):
        p["contras"] = contras[:3] + ["Sin análisis propio todavía: conviene leer reseñas publicadas antes de comprar"]
    if not p.get("ideal_para") or not p.get("evitar_si"):
        si, no = ideal(p)
        if not p.get("ideal_para"):
            p["ideal_para"] = si
        if not p.get("evitar_si"):
            p["evitar_si"] = no
    if not p.get("caracteristicas"):
        p["caracteristicas"] = [[k, v] for k, v in sp[:8]]
    if not p.get("destacados"):
        p["destacados"] = [[v, k] for k, v in sp[:3]]
    if not p.get("faq"):
        p["faq"] = [{"q": f"¿Cuánto cuesta {nombre}?",
                     "a": (f"El precio más bajo que hemos encontrado es {eur(pm)} (consulta del {p.get('fecha_precio', 'último día comprobado')}). "
                           "Otras versiones o colores pueden costar distinto.") if pm else "Ahora mismo no tenemos un precio verificado; consulta las tiendas."},
                    {"q": f"¿Qué características principales tiene {nombre}?", "a": datos + "." if datos else "Consulta la ficha del fabricante."}]
    if not p.get("etiquetas"):
        p["etiquetas"] = [x for x in [sec_of(p).lower(), p.get("marca"), p.get("categoria")] if x]
    p.setdefault("beneficios", [])
    return p


def listo(p):
    """Mínimos para publicar una ficha automática."""
    c = p.get("comparativa") or {}
    con_precio = [o for o in p.get("ofertas", []) if o.get("precio")]
    return bool(con_precio) and bool(p.get("imagenes")) and sum(1 for v in c.values() if v not in (None, "", [])) >= 3
