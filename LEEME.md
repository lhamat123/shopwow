# Generador de páginas de afiliado

## Cómo se usa
1. Abre `productos.json` y sustituye los 3 productos de ejemplo por los tuyos
   (copia un bloque entero y cambia los datos).
2. Ejecuta `python3 generar.py`.
3. Sube la carpeta `sitio/` a un hosting estático gratuito (Netlify, Cloudflare Pages o GitHub Pages).
4. Usa los textos de la carpeta `promo/` para TikTok e Instagram y enlaza a la página del producto.

## Varias tiendas por producto
Cada producto tiene una lista `ofertas`. Añade una entrada por tienda:
`{"tienda": "Amazon", "precio": 39.90, "envio": "Envío gratis con Prime", "enlace": "tu enlace de afiliado"}`
La página las ordena sola de menor a mayor precio, marca "Mejor precio" y muestra "Desde X €".
Ordenamos por precio y no por comisión: es lo que te mantiene creíble y lo que mejor convierte.
Con una sola tienda funciona igual: pon una única entrada.

## Qué rellenar en cada producto
- `ofertas`: tienda, precio, envío y tu enlace de afiliado real de cada una
  (Amazon Afiliados, Awin, CJ, Impact, Rakuten, Tradedoubler, AliExpress Portals...). Cada tienda se aprueba por separado.
- `imagenes`: URLs de fotos. Usa las herramientas de imágenes del programa de afiliados o tus propias fotos.
  Si lo dejas vacío se muestran marcadores.
- `precio` y `fecha_precio`: pon el precio real y la fecha en que lo comprobaste.
- `opiniones`: solo comentarios reales, con su fuente. Si no hay, deja `[]` y la sección no aparece.
- Quita `"ejemplo": true` para que desaparezcan los avisos de datos de ejemplo.

## Reglas para no perder tu cuenta de afiliado
- Mantén visible el aviso de enlaces de afiliado (ya está arriba y en el pie).
- No inventes reseñas, valoraciones ni urgencia falsa ("quedan 3").
- Amazon limita cómo mostrar precios e imágenes: sigue sus condiciones del programa.
- Su cookie dura solo 24 horas. Programas de software, cursos, finanzas y viajes suelen pagar más.

## Productos reales e imágenes
- `productos.json` trae 3 productos reales con datos de fuentes consultadas el 18-10-2026. `productos-ejemplo.json` es la plantilla inventada.
- `imagenes`: pega las URLs de las fotos. La galería admite tantas como pongas, con flechas y ampliación. Indica el origen en `credito_imagen`.
- Las URLs de tiendas pueden dejar de funcionar o estar protegidas contra enlace directo. Lo más seguro es usar las imágenes
  que te da tu programa de afiliados (Amazon SiteStripe, catálogos de Awin/CJ) o fotos propias o de prensa del fabricante.
- `fuentes`: lista de enlaces que se muestran al final de la página como "Fuentes consultadas".
- En cada oferta, cambia `"afiliado": false` a `true` cuando pongas tu enlace de afiliado real. Mientras sea `false`, el generador te avisa.
- `precio: null` muestra "Ver precio". Revisa y actualiza precios y `fecha_precio` antes de publicar.
- No pongas `nota` si no has probado el producto tú mismo.
- `destacados`: hasta 3 datos clave bajo el título, por ejemplo `[["55 dB", "Cancelación"], ["35 h", "Con estuche"]]`.
- Si una URL de imagen falla, la página muestra una imagen de reserva en lugar de un icono roto.

## Historial de precios
- `historial`: lista de puntos `{"fecha": "2026-10-18", "precio": 95.07}`. Con 2 o más puntos aparece la sección "Evolución del precio"
  con gráfico, rangos de 1, 3 y 6 meses, mínimo, máximo y tabla de datos.
- `historial_fuente`: de dónde salen los datos. Pon `"aproximado": true` si los has leído de un gráfico.
- El Liberty 5 trae valores aproximados leídos del gráfico de Geeknetic (margen de unos 3 €). Reemplázalos por datos exactos si los consigues.
- Para construir tu propio historial real: `python3 registrar_precio.py soundcore-liberty-5 94.99` cada vez que compruebes el precio,
  y luego `python3 generar.py`.

## Compendio de 20 modelos (novedades)
- `productos.json` ahora tiene 20 auriculares reales. Cada ficha puede llevar `comparativa`:
  `{"tipo","anc","autonomia_auricular_h","autonomia_total_h","bluetooth","resistencia","codecs"}`; alimenta la tabla de `comparativa.html` y los atajos de la portada.
- `datos/` guarda los JSON por producto (`datos/INSTRUCCIONES.md` explica el formato) por si quieres añadir más modelos y fusionarlos.
- `sitio/index.html` (guía con buscador, filtros y orden), `sitio/comparativa.html` (tabla ordenable) y una ficha por producto.
- Pendiente antes de publicar: poner tus enlaces de afiliado reales (`afiliado: true`), refrescar precios y revisar los derechos de las imágenes (mejor las de tu programa de afiliados).
- EarFun Air Pro 4+ no tiene precio verificado (se muestra "Ver precio").

## Compendio de 20 modelos (novedades)
- `productos.json` ahora tiene 20 auriculares reales. Cada ficha puede llevar `comparativa`:
  `{"tipo","anc","autonomia_auricular_h","autonomia_total_h","bluetooth","resistencia","codecs"}`; alimenta la tabla de `comparativa.html` y los atajos de la portada.
- `datos/` guarda los JSON por producto (`datos/INSTRUCCIONES.md` explica el formato) por si quieres añadir más modelos y fusionarlos.
- `sitio/index.html` (guía con buscador, filtros y orden), `sitio/comparativa.html` (tabla ordenable) y una ficha por producto.
- Pendiente antes de publicar: poner tus enlaces de afiliado reales (`afiliado: true`), refrescar precios y revisar los derechos de las imágenes (mejor las de tu programa de afiliados).
- EarFun Air Pro 4+ no tiene precio verificado (se muestra "Ver precio").

## Secciones: auriculares y móviles
- Cada producto tiene `"seccion": "Auriculares"` (por defecto) o `"seccion": "Móviles"`. El generador crea `index.html` (portada con las dos secciones),
  `auriculares.html`, `moviles.html`, `comparativa-auriculares.html`, `comparativa-moviles.html` y una ficha por producto.
- Para añadir una sección nueva (tablets, portátiles...) añade una entrada a `SECCIONES` en `generar.py` y, si quieres una tabla propia, una rama en `comparativa_page`.
- Campos `comparativa` de móviles: `pantalla_pulgadas, panel, hz, procesador, ram_gb, almacenamiento_gb, bateria_mah, carga_w, camara_mp, sistema, actualizaciones_anos, peso_g, resistencia, cinco_g`.
  Instrucciones de investigación en `datos/INSTRUCCIONES_MOVILES.md`.
- Los precios de móviles son los de la versión de memoria indicada en cada oferta (campo `envio`) y proceden de tiendas y comparadores consultados el 25-10-2026: contrástalos antes de publicar.

## Sección Audio y diseño v3
- Tercera sección `"seccion": "Audio"` (auriculares over-ear, altavoces y barras de sonido). Campos `comparativa`: `conectividad, autonomia_h, anc, potencia_w, canales, formatos, resistencia, peso_g`. Instrucciones de investigación: `datos/INSTRUCCIONES_AUDIO.md`.
- Cada sección tiene su color (`body[data-sec=...]` en `CSS2`, dentro de `generar.py`): cambia `--field`, `--field-ink` y `--accent` para retocarlo.
- La portada (`index.html`) tiene el buscador «Dime tu presupuesto» (usa solo precios y secciones de `productos.json`), un ticker con las marcas y un panel por sección.
- Las animaciones de entrada (`SCRIPT_MOTION`) se desactivan solas con «reducir movimiento» y no ocultan nada si falla el script.

## Ordenadores
Cuarta sección (`seccion: "Ordenadores"`): portátiles gaming, portátiles de trabajo, mini PC y sobremesa (20 modelos). Instrucciones de investigación en `datos/INSTRUCCIONES_ORDENADORES.md`.
Para añadir productos nuevos: deja los JSON en `datos/` y ejecuta `python3 fusionar_datos.py && python3 generar.py`.
Cada precio corresponde a una configuración concreta (CPU/RAM/SSD indicados en la ficha).

## Verificación de precios sin API
- `python3 verificar_precios.py` lee por la web el precio y el stock de cada oferta (datos estructurados de la página), con pausas y respetando robots.txt. Lo dudoso va a `revisar.txt`.
- `python3 aplicar_comprobaciones.py` aplica comprobaciones anotadas a mano (`comprobaciones.json`).
- Una oferta con `"stock": false` se muestra como "Agotado en esta tienda" y no cuenta para "Desde X €".
- Después: `python3 generar.py`.

## Crecimiento semiautomático
- **Estados** (`"estado"` en cada producto): sin campo = ficha revisada por una persona; `"automatica"` = ficha generada con datos técnicos (se publica con aviso "sin análisis propio"); `"borrador"` = no se publica; `"activo": false` = retirado.
- `candidatos.json`: lista de enlaces de tienda a convertir en fichas (formato en la cabecera de `crear_borradores.py`).
- `python3 crear_borradores.py` crea la ficha desde la página de la tienda; pasa a "automatica" si tiene precio, imagen y 3 datos técnicos como mínimo, si no queda en "borrador". `--reevaluar` promueve borradores que ya cumplen.
- `textos_auto.py` genera resumen, descripción, pros/contras comparativos, "ideal para", FAQ y características solo con datos del producto y su grupo. No inventa opiniones y nunca pisa texto escrito a mano.
- Para pasar una ficha a "revisada": añade fuentes y análisis propio, y borra el campo `estado`.
- Retirada automática: un producto agotado en todas sus tiendas 14 días seguidos pasa a `activo: false`; el agotado se confirma en 2 comprobaciones seguidas; una oferta sin comprobar en 7 días muestra "Precio sin actualizar".
- Flujo semanal: `.github/workflows/semanal.yml` (lunes). Diario: `.github/workflows/diario.yml`.

## Descubrimiento automático (de más vendido a menos)
1. En `fuentes_descubrimiento.json` pones las páginas de listado de tiendas (más vendidos, o una categoría ordenada por ventas). Formato en la cabecera de `descubrir.py`.
2. `python3 descubrir.py` añade a `candidatos.json` los productos nuevos con su posición (`rank`), sin repetir los que ya tienes.
3. `python3 crear_borradores.py --max 20` crea las fichas por orden de `rank` (los más vendidos primero), lee la tabla técnica de la página (Ordenadores y Móviles) y las publica como "automatica" si cumplen los mínimos.
4. El lunes lo hace `semanal.yml`. Límite por defecto: 20 fichas por ejecución, para no saturar las tiendas.
- Si hay muchas fichas automáticas, en `productos.json` > `sitio` puedes poner `"indexar_automaticas": false` para que Google no las indexe hasta que las revises.

## Radar de demanda (qué se busca más)
- `semillas.json`: temas de partida. `python3 buscados.py [--max 80]` consulta el autocompletado de Google España (servicio no oficial, sin API) combinando cada tema con letras y palabras como "mejor", "barato", "vs", "opiniones".
- Genera `tendencias.md`: lo más buscado que aún NO tenemos (añadir primero) y lo ya cubierto, con puntuación relativa (no es volumen exacto). `tendencias.json` tiene el detalle.
- Se ejecuta cada lunes en `semanal.yml`; si Google lo limita, el paso falla sin romper el resto.

## Páginas legales, cookies y anuncios
- `generar.py` crea `aviso-legal.html`, `privacidad.html`, `cookies.html`, `afiliacion.html` y `metodologia.html` (enlazadas en el pie). Rellena tus datos en `productos.json` > `sitio.legal` (titular, NIF, domicilio, email, dominio): los huecos vacíos salen resaltados como [RELLENAR]. Son plantillas orientativas: revísalas con un profesional.
- Anuncios: en `sitio.anuncios` pon `"activo": true`, tu `cliente` (ca-pub-…) y el id de cada hueco en `slots` cuando tengas la cuenta aprobada. Mientras `activo` sea false no se carga nada ni se muestra ningún hueco.
- Con anuncios activos aparece un banner de cookies y el script de anuncios solo se carga si el visitante pulsa "Aceptar". `"consentimiento": "externo"` desactiva el banner propio si usas una plataforma de consentimiento certificada (para AdSense en la UE suele exigirse una certificada por Google, p. ej. Funding Choices); en ese caso esa plataforma gestiona el consentimiento.
- `"banner_cookies": true` muestra el banner aunque no haya anuncios (por si añades analítica con cookies).
- Hueco publicitario actual: una posición al final de cada guía (`"guia"`). No hay anuncios en fichas de producto.

## Texto propio + datos (editorial.py)
- `bloques_editoriales.json`: frases escritas por una persona, con huecos `{dato}` que se rellenan con los datos del producto (`{nombre}`, `{ram_gb}`, `{precio}`, `{nivel_precio}`…). Una frase solo sale si tiene todos sus datos y cumple su condición `"si"` (ej. `"ram_gb>=32"`, `"gpu_dedicada=Sí"`, `"nivel_precio=bajo"`).
- Bloques por sección y categoría; la clave `"_"` vale para toda la sección. Los textos incluidos son un primer borrador: reescríbelos con tu voz.
- Campo `criterio` en un producto: texto tuyo (admite los mismos huecos, un párrafo por línea) que se muestra como "Nuestro criterio" sobre el bloque de la categoría.
- Se muestra tras "Nuestra sugerencia" en cada ficha. Si no hay bloque ni criterio, no aparece nada.

## Asistente de redacción
`herramientas/Sugerencias_de_redaccion_fichas.html`: tu asistente con la pestaña "Ficha de producto" y aviso de frases repetidas. Ver `herramientas/LEEME.md`.

## SEO técnico (canonical, sitemap, robots)
En `productos.json` > `sitio`, rellena `"url_base": "https://tudominio.com"`. Con eso `generar.py` añade `canonical` y `og:url` a cada página y crea `sitemap.xml` y `robots.txt` (las páginas con noindex quedan fuera del sitemap). Con `url_base` vacío no hace nada. Después envía el sitemap en Google Search Console.
- `python3 anadir_ofertas.py` incorpora a productos.json las ofertas de `datos/ofertas_extra/<slug>.json` (salta tiendas ya presentes, sin precio o sin stock).

## Televisores
Quinta sección (`seccion: "Televisores"`): OLED, QLED y Mini-LED, y LED (19 modelos). Campos de comparativa: `pulgadas, panel, resolucion, hz, hdr, smart_tv, hdmi_21, peso_kg`. Instrucciones de investigación en `datos/INSTRUCCIONES_TELEVISORES.md`. Cada precio corresponde al tamaño indicado en el nombre del modelo.

## Banner "Otros proyectos" (ads-stock)

Todas las páginas llevan, antes del pie, la banda **Otros proyectos** con tus banners propios de `lhamat123/ads-stock`,
igual que en pdf2docx-app: tarjetas de 2 en 2, rotación cada 3 s y puntos de navegación.
- Lee en directo `https://lhamat123.github.io/ads-stock/ads.json` (activa GitHub Pages en ads-stock). Si añades apps o banners allí, aparecen solos en la web, sin regenerar.
- Si el catálogo no carga o está vacío, la banda se oculta sola.
- Ajustes en `productos.json` → `sitio.banners_propios`: `activo`, `catalogo`, `base`, `titulo`, `subtitulo`, `segundos`.
- Código: `otros_proyectos.py`. Con "reducir movimiento" activado en el sistema no rota ni anima.
- Es publicidad propia (no necesita consentimiento de cookies); los slots de AdSense siguen desactivados.

## Lista de enlaces de afiliado
`python3 enlaces_afiliado.py lista` crea `ENLACES_AFILIADO.csv` (una fila por oferta) y `ENLACES_AFILIADO.md` (resumen por tienda).
Rellena `tu_enlace_afiliado` en el CSV, ejecuta `python3 enlaces_afiliado.py aplicar` y después `python3 generar.py`.

## Idiomas
La web se publica en español y, además, en los idiomas que tengan catálogo en `i18n/<idioma>.json` (ahora: inglés, en `/en/`).
- `i18n.py` traduce las páginas ya generadas con un catálogo (texto en español, con los números sustituidos por `#` → traducción). Los números se escriben con el formato del idioma.
- Una página solo se publica en un idioma si TODOS sus textos están traducidos; si falta alguno, esa página queda solo en español (sin error) y los textos que faltan se guardan en `i18n/pendientes_<idioma>.json`.
- Añade `hreflang`, canonical por idioma, selector ES/EN en la barra superior, aviso discreto según el idioma del navegador y las alternativas en `sitemap.xml`.
- Las páginas legales (aviso legal, privacidad, cookies) solo existen en español.
- Los robots (diario y semanal) regeneran las páginas en inglés solos. Las fichas nuevas que cree el robot semanal salen primero solo en español hasta que se traduzcan sus textos.
- Para traducir textos nuevos: `python3 i18n.py pendientes en` y rellena `i18n/pendientes_en.json`; copia las traducciones a `i18n/en.json` (se comprueba que conserven los `#`). Otros idiomas: crear `i18n/<pt|fr|it|de>.json` con el mismo formato.
- Para desactivar un idioma, pon `"idiomas": []` dentro de `"sitio"` en `productos.json`.


## Estadísticas, mapa, guías y salud (diciembre 2026)
- **`estadisticas.py`**: panel privado `sitio/estadisticas.html` (catálogo + tráfico + salud de robots). Para ver visitas: cuenta en goatcounter.com,
  el código dentro de `goatcounter.txt`, y un token de API (GoatCounter → Settings → API) guardado en GitHub como secreto `GOATCOUNTER_TOKEN`.
- **`extras_web.py`**: historial de precios propio (`registro/precios_historial.json`), página de bajadas, buscador global, favoritos y «Mi comparador».
- **Guías** (`mejores-*.html`, `guias.html`): se generan solas con los datos; el criterio de orden se explica en cada una.
- **Mapa del sitio** (`mapa-del-sitio.html`) con imagen de cada producto, y `sitemap.xml` con imágenes. Registro de altas y bajas en `registro/historial.json`.
- **`auditoria.py`**: informe técnico/SEO diario en `registro/auditoria.md`.
- **`salud.py`**: informe en `registro/salud.md`; si algo empeora mucho el robot diario falla y GitHub te envía un correo.
- **Marca de origen en enlaces de afiliado** (`ascsubtag`, `clickref`, `epi`): automática; reglas extra en `sitio.subid` de `productos.json`. `"subid": false` la apaga.

## Control: Search Console, enlaces, velocidad e ingresos
Workflow `control.yml` (diario 07:30 UTC; enlaces y Lighthouse los miércoles o al lanzarlo a mano). Todo se ve en `estadisticas.html`.
- **Search Console (gratis).** 1) search.google.com/search-console → añadir propiedad «Prefijo de URL» con `https://lhamat123.github.io/shopwow/`;
  verifica con «Archivo HTML»: descarga `googleXXXX.html` y súbelo a la raíz del repo (generar.py lo copia a `sitio/`). 2) Envía `sitemap.xml`.
  3) console.cloud.google.com → proyecto nuevo → activa «Google Search Console API» → Credenciales → cuenta de servicio → clave JSON.
  4) En Search Console → Ajustes → Usuarios y permisos: añade el correo de la cuenta de servicio (permiso restringido).
  5) GitHub → Settings → Secrets → `GSC_CREDENCIALES` = contenido completo del JSON. Si tu propiedad es otra, escríbela en `gsc_propiedad.txt`.
- **Ingresos.** Copia las filas del informe de tu red a `INGRESOS.csv` (fecha, red, subid, tienda, pedidos, comision_eur). El *subid* es el slug de la página que ya añaden los enlaces.
- **Enlaces e imágenes** (`comprobar_enlaces.py`) y **velocidad** (`rendimiento.py`, Lighthouse): automáticos, sin configurar nada.
- **Cobertura, páginas sin clics y precios a revisar primero**: se calculan solos en el panel.
