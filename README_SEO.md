# SEO de la web de comparativas

Guía práctica para que Google (y los buscadores con IA) encuentren, entiendan y recomienden la web.
Está pensada para este proyecto: HTML estático generado con `generar.py`.

> Principio: Google premia las páginas **útiles, originales y fiables**. En afiliación pesa mucho la confianza: datos reales, fechas, fuentes y cero exageraciones. Eso ya es la base del proyecto.

---

## 1. Estado actual y qué falta

| Elemento | Estado |
|---|---|
| HTML estático, rápido, adaptable a móvil | Hecho |
| `<title>` y `meta description` por página | Hecho |
| Open Graph básico (título, descripción) | Hecho |
| Datos estructurados (JSON-LD) | Hay una base; revisar y ampliar (sección 6) |
| Texto alternativo (`alt`) en imágenes | Parcial; revisar todas |
| `canonical`, `sitemap.xml`, `robots.txt` | **Pendiente** (sección 5) |
| URL base del sitio (dominio) en `productos.json` | **Pendiente**: hace falta para canonical y sitemap |
| Páginas legales, "Sobre nosotros", metodología | **Pendiente** (sección 7) |
| Search Console y analítica | **Pendiente** (sección 9) |

Orden recomendado: dominio → canonical/sitemap/robots → páginas de confianza → Search Console → contenido nuevo.

---

## 2. Lo básico antes de nada

1. **Dominio propio** corto y fácil de recordar. Evita nombres con marcas registradas.
2. **HTTPS** y una sola versión (con o sin `www`; redirige la otra).
3. **Idioma**: `<html lang="es">` y, si es solo para España, contenido y precios en euros.
4. Añade en `productos.json`, dentro de `sitio`, un campo `"url_base": "https://tudominio.com"` y úsalo para las URL absolutas.

---

## 3. Investigación de palabras clave

Los afiliados ganan con **intención de compra**. Tipos de búsqueda, de más a menos rentable:

| Tipo | Ejemplo | Página ideal |
|---|---|---|
| Comparar dos productos | "Sony WH-1000XM6 vs Bose QC Ultra" | Comparativa A contra B |
| Mejor X por precio | "mejores móviles por menos de 300 €" | Guía por intención |
| Reseña de modelo | "Lenovo LOQ 15 opiniones" | Ficha de producto |
| Alternativas | "alternativas a AirPods Pro 3" | Sección "Alternativas" de la ficha |
| Informativa | "qué portátil comprar para estudiar" | Artículo de ayuda |

Cómo trabajarlas con herramientas gratuitas:
- **Google Search Console**: qué búsquedas ya te traen impresiones (la mejor fuente, pero requiere tráfico).
- **Google Autocompletar y "Otras preguntas de los usuarios"**: escribe el producto y apunta las sugerencias; alimentan las FAQ.
- **Google Trends**: estacionalidad (Black Friday, vuelta al cole, Navidad).
- **Herramientas gratuitas de palabras clave** (Ubersuggest, AnswerThePublic y las versiones gratuitas de Ahrefs/Semrush) para volúmenes aproximados.

Regla práctica: empieza por palabras de **cola larga** y poca competencia ("auriculares con cancelación de ruido para teletrabajar") antes de las genéricas ("mejores auriculares").

---

## 4. SEO on-page (dentro de cada página)

**Title** (hasta unos 60 caracteres): palabra clave + beneficio + año si procede.
- Ficha: `Lenovo LOQ 15: opiniones, precio y dónde comprarlo`
- Guía: `Mejores portátiles gaming baratos (2026): comparativa`

**Meta description** (hasta unos 155 caracteres): qué encuentra el usuario y un dato concreto. Sin promesas falsas.

**Encabezados**: un único `h1` por página; `h2` por secciones; `h3` para detalles.

**URL**: cortas, minúsculas y sin acentos (`/lenovo-loq-15.html`). Una vez publicadas, no las cambies; si hay que hacerlo, redirección 301.

**Imágenes**: `alt` descriptivo ("Lenovo LOQ 15 visto de frente"), no "imagen1". Tamaño razonable, `loading="lazy"` salvo la primera. Fíjate en que las imágenes vienen de terceros: si una URL cae, aparece el marcador; conviene guardar copias propias de las que tengas permiso para usar.

**Enlaces internos**: cada ficha enlaza a su guía, a su comparativa y a 2 o 3 alternativas. Cada guía enlaza a todas sus fichas. Usa textos descriptivos ("ver el Lenovo LOQ 15"), no "pulsa aquí".

**Enlaces de afiliación**: siempre `rel="sponsored nofollow noopener"` (el generador ya lo hace). Los enlaces a fuentes pueden ser `nofollow` o normales, según el caso.

**Contenido útil y único** en cada ficha: para quién es, para quién no, pros y contras, tabla de datos, precio con fecha, FAQ. Evita copiar textos de fabricantes o medios.

---

## 5. SEO técnico: tareas concretas para el proyecto

### 5.1 `canonical`
En `generar.py`, en la función `head`, añadir:
```html
<link rel="canonical" href="{url_base}/{nombre_pagina}">
```

### 5.2 `sitemap.xml`
Generar al final de `main()` recorriendo `sitio/*.html`:
```python
def sitemap(url_base, carpeta):
    hoy = date.today().isoformat()
    urls = "".join(f"<url><loc>{url_base}/{f.name}</loc><lastmod>{hoy}</lastmod></url>"
                   for f in sorted(carpeta.glob("*.html")))
    (carpeta / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        encoding="utf-8")
```
Mejor aún: usar la `fecha_precio` de cada producto como `lastmod` real. No pongas la fecha de hoy en páginas que no cambiaron.

### 5.3 `robots.txt`
```
User-agent: *
Allow: /
Sitemap: https://tudominio.com/sitemap.xml
```

### 5.4 Rendimiento (Core Web Vitals)
- Ya es estático y sin frameworks: buena base.
- Fuentes: carga solo los pesos que uses y usa `font-display: swap`.
- Reserva espacio para las imágenes (`width`/`height` o `aspect-ratio`) para evitar saltos de diseño.
- Comprueba con **PageSpeed Insights** (pagespeed.web.dev) la portada, una guía y una ficha.
- Las animaciones deben desactivarse con `prefers-reduced-motion` (ya está hecho).

### 5.5 Móvil
Más de la mitad del tráfico será móvil. Revisa que las tablas comparativas se desplazan sin romper la página y que los botones se pueden pulsar con comodidad.

### 5.6 Errores frecuentes
- Páginas sin enlaces desde otras páginas (huérfanas).
- Fichas con contenido casi idéntico entre sí: cada una necesita datos y texto propios.
- Productos descatalogados que siguen indexados: retíralos con aviso o con redirección a la alternativa.

---

## 6. Datos estructurados (JSON-LD)

Ayudan a Google a entender la página y pueden dar resultados enriquecidos.

**Ficha de producto** (`Product` con `offers`), con valores reales:
```json
{"@context":"https://schema.org","@type":"Product",
 "name":"Lenovo LOQ 15","brand":{"@type":"Brand","name":"Lenovo"},
 "image":["https://…/foto1.jpg"],
 "description":"…",
 "offers":{"@type":"AggregateOffer","priceCurrency":"EUR",
           "lowPrice":1199.00,"offerCount":2,
           "availability":"https://schema.org/InStock"}}
```
- `availability` debe salir de `stock` (`InStock` o `OutOfStock`).
- **No añadas `aggregateRating` ni `review` si no hay reseñas propias reales.** Inventarlas es motivo de penalización.

**Otros tipos útiles**
- `BreadcrumbList` (migas de pan) en fichas y guías.
- `FAQPage` si la página tiene preguntas y respuestas visibles.
- `ItemList` en las guías (lista de productos).
- `Organization` y `WebSite` en la portada.

Valida con la **Prueba de resultados enriquecidos** de Google (search.google.com/test/rich-results).

---

## 7. Confianza (E-E-A-T) — clave en afiliación

Google evalúa si la web es fiable, sobre todo en compras. Añade:
- **Sobre nosotros**: quién está detrás y por qué hace comparativas.
- **Metodología**: cómo se eligen los productos, de dónde salen los datos, cómo se actualiza el precio y qué significa "Mejor precio".
- **Aviso de afiliación** visible en cada página con enlaces y en el pie.
- **Política editorial**: qué ocurre si una tienda paga más comisión (no cambia la recomendación).
- **Aviso legal, privacidad y cookies**.
- **Contacto** real.
- **Fecha de última actualización** visible en cada ficha (el proyecto ya muestra fecha de precio).
- **Fuentes citadas** en cada producto (ya se hace) y transparencia sobre lo que no hemos probado.

Esto es lo que diferencia una web de afiliados útil de una de relleno.

---

## 8. Estrategia de contenido

Mantén la estructura "tema → guía → fichas":

1. **Guías por intención** (se generan filtrando `productos.json`): "móviles por menos de 300 €", "portátil para estudiar", "auriculares para running", "mini PC para oficina".
2. **Comparativas A contra B** entre productos de la misma sección con precios cercanos.
3. **Páginas de marca** y **de rango de precio**.
4. **Artículos de ayuda**: "cómo elegir un portátil", "ANC activo vs pasivo", "qué RAM necesito". Atraen búsquedas informativas y llevan a las fichas.
5. **Calendario de temporada**: prepara con semanas de antelación Black Friday, Ciber Monday, Navidad, rebajas, Prime Day y vuelta al cole.
6. **Actualizaciones**: cuando salga un modelo nuevo (por ejemplo un Mac mini nuevo), actualiza la ficha o enlaza al sustituto; no dejes información obsoleta.

Ritmo realista: 3 a 5 páginas nuevas de calidad a la semana mejor que 50 flojas de golpe.

---

## 9. Medición

1. **Google Search Console**: verifica el dominio, envía `sitemap.xml` y revisa cada semana consultas, páginas, clics, posición media y errores de cobertura.
2. **Bing Webmaster Tools**: importa los datos de Search Console; da tráfico adicional y alimenta a otros buscadores y asistentes.
3. **Analítica sin cookies** (Plausible, Umami, GoatCounter): visitas, páginas y **clics en los botones de compra**.
4. **Sub-IDs de afiliación** por página para ver qué contenido vende.
5. Revisión mensual:
   - Páginas con impresiones y pocos clics → mejora el `title` y la descripción.
   - Páginas con clics y sin ventas → revisa precio, stock y la claridad del botón.
   - Búsquedas en posiciones 8 a 20 → refuerza esa página, es el mejor retorno de esfuerzo.

---

## 10. Autoridad (enlaces externos)

- No compres enlaces ni uses redes de blogs: Google lo penaliza.
- Vías legítimas: ser fuente citable (datos propios como el **historial de precios**), colaborar con medios o foros del sector, perfiles en redes con enlace, recursos útiles que otros quieran enlazar.
- Comparte las guías en comunidades relevantes cuando aporten algo, sin spam.
- Las menciones de marca y las búsquedas directas también suman con el tiempo.

---

## 11. SEO para buscadores con IA

- Responde pronto y con claridad a la pregunta principal de la página (resumen al inicio, que el proyecto ya incluye).
- Datos en tablas y listas con etiquetas claras, y fechas de actualización visibles.
- Cita fuentes y deja claro quién eres.
- No bloquees rastreadores legítimos en `robots.txt` salvo que tengas un motivo.

---

## 12. Plan por fases

| Fase | Tareas |
|---|---|
| Semana 1 | Dominio, HTTPS, `url_base`, canonical, sitemap, robots, Search Console y Bing |
| Semana 2 | Páginas de confianza (sobre, metodología, legales), revisión de `alt` y de títulos |
| Semana 3 | JSON-LD completo con `stock` real, migas de pan y FAQ |
| Semana 4 | Primeras 5 guías por intención y 5 comparativas A contra B |
| Meses 2 y 3 | 3 a 5 páginas nuevas a la semana, revisión mensual de Search Console, mejora de las páginas en posiciones 8 a 20 |
| Continuo | Rutina diaria de precios (sin precios caducados: Google y los usuarios lo notan) |

---

## 13. Qué evitar

- Reseñas, valoraciones, escasez o descuentos inventados.
- Texto copiado de fabricantes, tiendas o medios.
- Miles de páginas casi iguales generadas sin datos propios.
- Palabras clave repetidas sin sentido en el texto.
- Esconder el aviso de afiliación.
- Enlaces de afiliación sin `sponsored`.
- Precios sin fecha o de productos agotados mostrados como disponibles.

---

## 14. Resultados: expectativas realistas

El SEO tarda. Una web nueva suele necesitar varios meses para empezar a posicionar, y depende de la competencia, la calidad y la constancia. No hay garantía de posiciones ni de ingresos. Lo que sí controlas es publicar contenido útil, mantener los datos al día y medir para mejorar.
