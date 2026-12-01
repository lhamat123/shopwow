# Instrucciones de investigación (web de reseñas de auriculares, España)

Para cada producto de tu lista reúne datos REALES y verificables y guarda un archivo JSON por producto en
/home/claude/afiliados/datos/<slug>.json (un único objeto JSON válido, UTF-8, sin comentarios).

## Reglas
- Herramientas: WebSearch (modo standard; "extended" si los resultados son flojos) y WebFetch.
  WebFetch solo funciona con URLs que hayan salido de resultados de búsqueda o de páginas ya abiertas.
  No inventes ni adivines URLs.
- NADA inventado. Si un dato no aparece en una fuente que hayas abierto, ponlo a null o no lo incluyas.
- Fecha de consulta: 2026-10-21.
- Texto en español de España, claro y factual. Sin hipérbole, sin frases de marketing, sin decir que lo hemos probado.
  Los juicios (pros, contras, "ideal para") deben salir de análisis publicados; cita esos análisis en "fuentes".
- No incluyas los campos "nota" ni "opiniones".
- Puedes reutilizar para especificaciones y análisis las guías de El Independiente ("12 mejores auriculares inalámbricos
  calidad-precio") y Xataka Móvil ("mejores auriculares Bluetooth calidad-precio"); búscalas si las necesitas.

## Precios
- Busca precios en euros en tiendas españolas (PcComponentes, MediaMarkt, Amazon.es, El Corte Inglés, Fnac, Coolmod,
  tienda oficial) y en comparadores (Geeknetic comparador de precios, idealo.es). Un comparador que lista varias tiendas es ideal.
- Cada oferta: {"tienda": "...", "precio": 0.00, "envio": "texto breve o ''", "enlace": "URL de la ficha o del comparador", "afiliado": false}.
- Objetivo: 2 a 4 ofertas con precio verificado. Si no puedes verificar ninguna, deja "ofertas" con una tienda y "precio": null.
- Si el precio depende de un color o versión, dilo en "envio" (ej. "Versión negra").

## Imágenes
- Mínimo 3 URLs de fotos del producto, a ser posible 4 a 6. La primera, la más limpia (fondo blanco, producto solo).
- Prioriza la web oficial del fabricante (cdn.shopify.com, etc.) o la ficha de una tienda. Copia las URLs LITERALMENTE de
  og:image o de la galería de páginas que hayas abierto.
- NO uses imágenes de medios o blogs (Xataka, El Independiente, Mundo Xiaomi...).
- Si no consigues ninguna verificada, deja "imagenes": [].
- "credito_imagen": nombre del sitio de donde salen.

## Campos del JSON
{
 "slug": "...", "nombre": "...", "marca": "...", "categoria": "<la que te indico>",
 "gancho": "frase factual de hasta 120 caracteres",
 "resumen": "2 frases: para quién es y su punto débil principal",
 "descripcion": "2 párrafos separados por \n\n",
 "beneficios": [{"titulo": "...", "texto": "..."} x3],
 "pros": [3 o 4 textos cortos], "contras": [2 o 3 textos cortos],
 "ideal_para": [2 o 3], "evitar_si": [1 o 2],
 "caracteristicas": [["Clave", "Valor"] x6 a 8],
 "destacados": [["valor corto", "etiqueta"] x3],   // ej. ["30 h", "Con estuche"]
 "comparativa": {
   "tipo": "Intraurales" | "Open-ear" | "Otro",
   "anc": "Sí" | "No",
   "autonomia_auricular_h": número o null,
   "autonomia_total_h": número o null,     // con estuche
   "bluetooth": "5.4" o null,
   "resistencia": "IPX4" o null,
   "codecs": ["AAC", "LDAC"] o []
 },
 "faq": [{"q": "...", "a": "..."} x2 o 3],
 "etiquetas": ["auriculares", "..."],
 "ofertas": [...], "fecha_precio": "2026-10-21",
 "imagenes": [...], "credito_imagen": "...",
 "fuentes": [{"titulo": "...", "url": "..."} mínimo 2]
}

## Al terminar
Responde SOLO con una línea por producto: slug | nº de ofertas con precio | nº de imágenes | campos null o incompletos | problemas.
No pegues el JSON en la respuesta.
