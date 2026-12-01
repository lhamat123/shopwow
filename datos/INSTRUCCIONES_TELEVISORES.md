# Instrucciones de investigación (guía de TELEVISORES con buena relación calidad-precio, España)

Para cada producto reúne datos REALES y verificables y guarda un JSON por producto en
/home/claude/afiliados/datos/<slug>.json (un único objeto JSON válido, UTF-8, sin comentarios), guardándolo en cuanto lo termines.

## Reglas
- Herramientas: WebSearch (modo standard; "extended" si los resultados son flojos) y WebFetch. WebFetch solo funciona con URLs que hayan
  salido de resultados de búsqueda o de páginas ya abiertas. No inventes ni adivines URLs. Si una tienda no abre, pasa a la siguiente sin insistir.
- NADA inventado. Si un dato no aparece en una fuente que hayas abierto, ponlo a null o no lo incluyas.
- Fecha de consulta: la de hoy (2026-11-25).
- Texto en español de España, claro y factual. Sin hipérbole ni frases de marketing, sin decir que lo hemos probado.
  Los juicios (pros, contras, "ideal para") deben salir de análisis publicados; cítalos en "fuentes" (RTINGS, Xataka, HardZone, Andro4all, FlatpanelsHD, What Hi-Fi, Tom's Guide, Profesional Review, etc.).
- No incluyas los campos "nota" ni "opiniones".
- Si un modelo no existe, no se vende en España o no encuentras datos fiables, sustitúyelo por un televisor real equivalente de la misma categoría y dilo.
- Elige UN tamaño concreto por modelo (el más vendido o el de mejor precio, normalmente 50 a 65 pulgadas) y que el precio corresponda a ese tamaño exacto.
  El nombre debe llevar el tamaño (ej. "LG OLED C5 55″") y la referencia si la conoces.

## Precios (requisito: al menos 1 oferta con precio y disponible)
- Precios en euros en tiendas españolas (PcComponentes, MediaMarkt, Amazon.es, El Corte Inglés, Fnac, Coolmod, PowerPlanet, tienda oficial) o comparadores (idealo.es, Geeknetic).
- Cada oferta: {"tienda": "...", "precio": 0.00, "envio": "texto breve o ''", "enlace": "URL de la ficha", "afiliado": false}.
- Solo cuenta como válida una oferta cuya página la muestre disponible (no agotada, no 'sin fecha de entrada'). Si el modelo no tiene ninguna oferta así, descártalo y prueba otro.
- Objetivo: 2 a 3 ofertas con precio verificado. Indica en "envio" el tamaño o versión si el precio depende de ello.

## Imágenes (requisito: al menos 3)
- 3 a 6 URLs de fotos del producto: la primera, la más limpia. Copia las URLs LITERALMENTE de og:image o de la galería de páginas abiertas, de la web oficial o de una tienda.
- NO uses imágenes de medios o blogs. "credito_imagen": nombre del sitio de donde salen.

## Campos del JSON
{
 "slug": "...", "nombre": "...", "marca": "...", "seccion": "Televisores",
 "categoria": "<OLED | QLED y Mini-LED | LED>",
 "gancho": "frase factual de hasta 120 caracteres",
 "resumen": "2 frases: para quién es y su punto débil principal",
 "descripcion": "2 párrafos separados por \n\n",
 "beneficios": [{"titulo": "...", "texto": "..."} x3],
 "pros": [3 o 4 textos cortos], "contras": [2 o 3 textos cortos],
 "ideal_para": [2 o 3], "evitar_si": [1 o 2],
 "caracteristicas": [["Clave", "Valor"] x6 a 8],
 "destacados": [["valor corto", "etiqueta"] x3],
 "comparativa": {
   "pulgadas": número del tamaño al que corresponde el precio,
   "panel": "OLED" | "QD-OLED" | "QLED" | "Mini-LED" | "LED (VA)" | "LED (IPS)" | ... o null,
   "resolucion": "4K" | "Full HD" | "8K" o null,
   "hz": número (frecuencia nativa del panel, ej. 60, 100, 120, 144) o null,
   "hdr": "texto corto con los formatos (ej. HDR10+, Dolby Vision)" o null,
   "smart_tv": "Google TV" | "webOS" | "Tizen" | "Fire TV" | "VIDAA" | "Roku" | otro o null,
   "hdmi_21": número de puertos HDMI 2.1 o null,
   "peso_kg": número (sin peana si se distingue) o null
 },
 "faq": [{"q": "...", "a": "..."} x2 o 3],
 "etiquetas": ["televisor", "..."],
 "ofertas": [...], "fecha_precio": "2026-11-25",
 "imagenes": [...], "credito_imagen": "...",
 "fuentes": [{"titulo": "...", "url": "..."} mínimo 2]
}

## Al terminar
Responde SOLO con una línea por producto: slug | nº de ofertas con precio | nº de imágenes | campos null o incompletos | problemas. No pegues el JSON.
