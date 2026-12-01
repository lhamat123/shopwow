# Guía para ampliar, monetizar y mantener al día la web de comparativas

Documento de trabajo para continuar el proyecto desde **Android Studio** (o cualquier editor con terminal).
Resume cómo está montado el sitio, cómo añadir secciones y productos, cómo conectar programas de afiliación
y cómo **verificar cada día precios y disponibilidad**.

> Regla de oro del proyecto: **nada inventado**. Precios, stock, reseñas y descuentos solo se muestran si salen de una fuente real y reciente. Si no hay dato, se muestra "Ver precio" o se oculta.

---

## 1. Cómo está montado

```
afiliados/
├── generar.py              # Generador: lee productos.json y escribe sitio/*.html y promo/*.md
├── productos.json          # Base de datos única (hoy 80 productos en 4 secciones)
├── fusionar_datos.py       # Mete en productos.json los JSON nuevos de datos/
├── registrar_precio.py     # Añade un punto (fecha, precio) al historial de un producto
├── datos/                  # Un JSON por producto + INSTRUCCIONES_*.md por sección
├── sitio/                  # SALIDA: HTML estático listo para publicar
├── promo/                  # SALIDA: textos para redes (.md)
└── LEEME.md
```

Flujo básico:

```bash
python3 fusionar_datos.py   # incorpora datos/*.json nuevos
python3 generar.py          # regenera todo el sitio
```

Secciones actuales (`"seccion"` en cada producto): **Auriculares, Móviles, Audio, Ordenadores**.
Cada una genera: `<slug>.html` (guía), `comparativa-<slug>.html` (tabla) y una página por producto. La portada (`index.html`) tiene buscador por presupuesto y un panel por sección.

Esquema de un producto (resumen): `slug, nombre, marca, categoria, seccion, gancho, resumen, descripcion, beneficios, pros, contras, ideal_para, evitar_si, caracteristicas, destacados, comparativa{...}, faq, etiquetas, ofertas[], fecha_precio, historial[], imagenes[], credito_imagen, fuentes[]`.
Cada oferta: `{"tienda","precio","envio","enlace","afiliado"}`.

---

## 2. Trabajar desde Android Studio

Android Studio (basado en IntelliJ) sirve bien para este proyecto:

1. **Abrir**: `File > Open` y elige la carpeta `afiliados`.
2. **Python**: instala el plugin *Python Community Edition* (`Settings > Plugins`). Configura un intérprete Python 3.10+ (`Settings > Python Interpreter`). El proyecto no necesita librerías externas para generar el sitio.
3. **Terminal integrado** (`View > Tool Windows > Terminal`): ejecuta `python3 generar.py`.
4. **Vista previa**: abre `sitio/index.html` y usa el icono del navegador que aparece arriba a la derecha del editor, o sirve la carpeta con:
   ```bash
   cd sitio && python3 -m http.server 8000
   ```
   y abre `http://localhost:8000`.
5. **Git**: `VCS > Enable Version Control Integration > Git`. Haz commit de `productos.json`, `datos/` y `generar.py`. Puedes ignorar `sitio/` si lo generas en el servidor (ver sección 7).
6. **Editar JSON**: IntelliJ valida y formatea JSON (`Ctrl+Alt+L`). Conviene mantener `ensure_ascii=False` y sangría de 2 espacios.

Consejo: crea una *Run Configuration* de tipo Python para `generar.py` y otra para `verificar_precios.py` (sección 5).

---

## 3. Añadir productos

### 3.1 Manualmente
1. Copia un JSON existente de `datos/` como plantilla (mismo tipo de producto).
2. Rellena todos los campos con datos verificados. Cita en `fuentes` los análisis de los que salgan pros y contras.
3. `python3 fusionar_datos.py && python3 generar.py`.

### 3.2 Con Claude (investigación asistida)
Usa los `datos/INSTRUCCIONES_<SECCION>.md` como prompt base. Pide lotes de **5 productos** cada vez y que guarde un JSON por producto. Revisa siempre:
- que el precio corresponde a la **configuración exacta** (RAM, almacenamiento, color);
- que las imágenes salen de la tienda o del fabricante;
- que los juicios no vienen de otra generación del producto (si es así, que lo diga la ficha).

### 3.3 Checklist de calidad antes de publicar un producto
- [ ] 2 o más ofertas con precio verificado (ideal 3).
- [ ] 3 o más imágenes con URL válida.
- [ ] `fuentes` con 2 o más análisis reales.
- [ ] `comparativa` completa para su sección.
- [ ] Sin frases tipo "el mejor del mundo", "última unidad", "oferta limitada".

---

## 4. Crear nuevas secciones (nuevos apartados)

Ideas de nichos con buena demanda y compra frecuente en España:
televisores, tablets, relojes y pulseras, cámaras, monitores, teclados y ratones, robots aspirador, aspiradoras, cafeteras, freidoras de aire, patinetes eléctricos, routers y mesh, almacenamiento (SSD, discos), consolas y accesorios, domótica, pequeño electrodoméstico de cocina, material de running.

Pasos para añadir una sección (ejemplo "Televisores"):

1. **`generar.py` → `SECCIONES`**: añade una entrada.
   ```python
   "Televisores": {"slug": "televisores", "plural": "televisores",
                   "orden": ["OLED", "QLED", "LED"],
                   "titular": "Guía de televisores: {n} modelos comparados",
                   "subtitulo": "…", "sort": "Más pulgadas"},
   ```
2. **Colores**: añade un bloque `body[data-sec=televisores],.panel[data-sec=televisores]{--tint:…;--tag:…;--field:…;--field-ink:…;--accent:…;--accent-ink:…}` y su variante oscura. Usa tonos **apagados** (el criterio del proyecto es evitar colores chillones) y comprueba contraste ≥ 4,5.
3. **Picks** ("Más barato", "Más pulgadas", …) en la función `picks`.
4. **Comparativa**: define las columnas propias del nicho (como se hizo con `pcs`, `audio`, `phones`).
5. **Navegación y pie**: añade los enlaces en `site_header` y `footer`.
6. **`fusionar_datos.py`**: añade una clave exclusiva de la sección a `CLAVES` para asignar `seccion` automáticamente.
7. **Instrucciones de investigación**: crea `datos/INSTRUCCIONES_TELEVISORES.md` copiando otra y cambiando campos de `comparativa`.
8. Investiga 15 a 20 productos, fusiona, genera y revisa en móvil y escritorio.

Mejora recomendada: convertir `SECCIONES` y las columnas de comparativa en un fichero de configuración (`secciones.json`) para no tocar código al crear un apartado nuevo.

---

## 5. Verificación diaria de precios y disponibilidad

Objetivo: cada día comprobar cada oferta, actualizar el precio, registrar el historial y marcar agotados.

### 5.1 Qué hay que comprobar por oferta
| Estado | Acción en la web |
|---|---|
| Precio cambió | Actualizar `precio`, añadir punto al `historial`, actualizar `fecha_precio` |
| Agotado / no disponible | Marcar `"stock": false` y **ocultar el precio** de esa tienda (o mostrar "Agotado") |
| Enlace roto (404) | Marcar la oferta como caída y revisarla a mano |
| Producto descatalogado en todas las tiendas | Marcar `"activo": false` y retirar de las guías o mostrar aviso |
| Precio anómalo (±40 % respecto al día anterior) | No publicar; dejar en cola de revisión manual |

### 5.2 Campos nuevos recomendados en cada oferta
```json
{"tienda": "Amazon.es", "precio": 129.9, "stock": true,
 "ultima_comprobacion": "2026-11-15T07:30:00+01:00",
 "enlace": "https://…", "afiliado": true}
```
`generar.py` debe leer `stock` y `ultima_comprobacion`: si `stock` es `false`, no cuenta para "Desde X €" ni para "Mejor precio"; si la comprobación tiene más de 7 días, mostrar "Precio sin actualizar" en lugar del importe.

### 5.3 Script `verificar_precios.py` (esqueleto)
Crearlo en la raíz del proyecto. Usa la **API oficial** de cada programa de afiliación siempre que exista, y no scrapees páginas que lo prohíban en sus condiciones.

```python
#!/usr/bin/env python3
"""Recorre productos.json, consulta el precio/stock de cada oferta y actualiza el historial."""
import json, sys, datetime as dt
from pathlib import Path

RUTA = Path(__file__).parent / "productos.json"
UMBRAL_ANOMALO = 0.40  # variación máxima aceptada sin revisión

def consultar(oferta):
    """Devuelve (precio: float|None, en_stock: bool) o lanza excepción.
    Implementar por tienda: API de Amazon (PA-API), feed de producto de Awin,
    o la API/ feed que ofrezca cada programa."""
    raise NotImplementedError

def main():
    datos = json.loads(RUTA.read_text(encoding="utf-8"))
    hoy = dt.date.today().isoformat()
    revisar = []
    for p in datos["productos"]:
        mejores = []
        for o in p.get("ofertas", []):
            try:
                precio, stock = consultar(o)
            except Exception as e:
                revisar.append((p["slug"], o["tienda"], f"error: {e}"))
                continue
            anterior = o.get("precio")
            if precio and anterior and abs(precio - anterior) / anterior > UMBRAL_ANOMALO:
                revisar.append((p["slug"], o["tienda"], f"salto {anterior}→{precio}"))
                continue
            o["stock"] = stock
            o["precio"] = precio if stock else o.get("precio")
            o["ultima_comprobacion"] = dt.datetime.now().astimezone().isoformat(timespec="minutes")
            if stock and precio:
                mejores.append(precio)
        if mejores:
            hist = [h for h in p.get("historial", []) if h["fecha"] != hoy]
            hist.append({"fecha": hoy, "precio": min(mejores)})
            p["historial"] = sorted(hist, key=lambda h: h["fecha"])
            p["fecha_precio"] = hoy
    RUTA.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    if revisar:
        Path("revisar.txt").write_text("\n".join(map(str, revisar)), encoding="utf-8")
        print(f"{len(revisar)} ofertas necesitan revisión manual (ver revisar.txt)")

if __name__ == "__main__":
    main()
```

### 5.4 Fuentes de datos para el precio
- **Amazon**: API de publicidad de productos (PA-API) para afiliados; exige cuenta activa con ventas.
- **Redes de afiliación (Awin, Tradedoubler, Effiliation, etc.)**: ofrecen **feeds de producto** (CSV/XML) con precio y disponibilidad que se descargan a diario. Es la vía más estable y legal.
- **Comparadores** (idealo, Kelkoo, Geeknetic): útiles para investigar, pero revisa sus condiciones antes de automatizar lecturas.
- Si una tienda no ofrece API ni feed, comprobarla a mano o con una revisión semanal, no diaria.

### 5.5 Automatizar la ejecución diaria
Opción recomendada: **GitHub Actions** con cron (gratis y sin servidor propio). Fichero `.github/workflows/diario.yml`:

```yaml
name: Actualización diaria
on:
  schedule:
    - cron: "30 5 * * *"      # 06:30 hora de Madrid en invierno
  workflow_dispatch: {}
jobs:
  actualizar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: python3 verificar_precios.py
        env:
          AWIN_API_TOKEN: ${{ secrets.AWIN_API_TOKEN }}
      - run: python3 generar.py
      - name: Publicar cambios
        run: |
          git config user.name "bot-precios"
          git config user.email "bot@example.invalid"
          git add productos.json sitio
          git diff --staged --quiet || git commit -m "Actualización diaria de precios"
          git push
```
Las claves van siempre en **Secrets**, nunca en el repositorio. Alternativas: cron en un VPS pequeño, o una tarea programada en tu ordenador.

El historial de precios del producto se alimenta solo con esta rutina, y es lo que da valor real a las gráficas de evolución.

---

## 6. Ganar comisiones por ventas

### 6.1 Programas de afiliación para España (comprobar condiciones vigentes en cada web)
- **Amazon Afiliados (Amazon.es)**: comisión por categoría; suele exigir ventas cualificadas en los primeros 180 días para mantener la cuenta.
- **Awin** y **Tradedoubler**: redes que agrupan muchas tiendas. Busca en ellas tiendas de electrónica y hogar; comprueba qué programas aceptan tu solicitud, porque no todas las marcas están disponibles.
- **Programas propios de marcas**: algunas fabricantes (audio, móviles, informática) tienen afiliación directa.
- Otras categorías con comisiones a veces mayores: servicios, suscripciones, seguros, VPN, hosting.

No des por hecho que una tienda concreta tiene programa: se confirma dentro de cada red.

### 6.2 Cómo conectar los enlaces
1. Una vez aprobado el programa, obtén tu **ID de afiliado** y el formato del deep link.
2. En `productos.json`, cambia `"afiliado": false` por `true` y pon el enlace con tu tracking en `enlace` de esa oferta.
3. Guarda los IDs en un fichero `config_afiliados.json` (fuera del repositorio público) y genera los enlaces desde código para no editarlos a mano:
   ```python
   def link_afiliado(tienda, url):
       plantilla = CONFIG[tienda]      # p. ej. "https://red.example/click?id={id}&u={url}"
       return plantilla.format(id=ID[tienda], url=quote(url, safe=""))
   ```
4. El HTML ya emite `rel="sponsored nofollow noopener"` en estos enlaces; no lo quites.

### 6.3 Obligaciones legales y de confianza (España/UE)
- **Aviso claro de afiliación** visible antes del primer enlace y en el pie ("Si compras desde un enlace ganamos una comisión, sin coste para ti").
- Amazon exige además su frase de asociado: *"Como afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables."*
- Páginas de **aviso legal, política de privacidad y cookies** (RGPD/LSSI). Si usas analítica o píxeles, necesitas banner de consentimiento.
- Los precios deben indicar la **fecha de consulta**. No mostrar "antes/ahora" salvo que el precio anterior sea real y verificable (historial propio).
- No presentar como reseñas propias lo que no se ha probado: el proyecto usa "lo que dicen los análisis publicados".

### 6.4 Medir qué vende
- Usa **sub-IDs** por página o por posición del botón (`?subid=ficha-sony-wh1000xm6`) para saber qué contenido convierte.
- Analítica respetuosa (Plausible, Umami o GoatCounter) para ver visitas, páginas y clics en "Ver precio".
- Revisa cada mes: productos con visitas y sin clics (mejorar ficha), con clics y sin ventas (revisar precio o stock), y secciones con más ingresos (ampliar).

---

## 7. Publicación y dominio

- Al ser HTML estático, se publica gratis en **Cloudflare Pages, Netlify, GitHub Pages o Vercel**. Conecta el repositorio y deja que construya con `python3 generar.py` (directorio de salida `sitio`).
- Dominio propio (unos 10 €/año), HTTPS automático.
- Añade `sitemap.xml` y `robots.txt` (pendiente en el generador: una función que recorra `sitio/*.html`).
- Cada página debería tener `title`, `meta description`, `canonical` y datos estructurados `Product` con `offers` (precio, moneda, disponibilidad real a partir de `stock`). Los datos estructurados de **reseña** solo si hay reseñas reales.

---

## 8. Mejoras de contenido que aumentan conversiones

1. **Guías de compra por intención**: "mejores móviles por menos de 300 €", "portátil para estudiar", "auriculares para running". Se generan filtrando `productos.json`.
2. **Comparativas 1 contra 1** ("A vs B") generadas automáticamente entre productos de la misma sección.
3. **Páginas de marca** y de **rango de precio**.
4. **Gráfica de precio** con mínimo histórico real (ya existe; se enriquece con la rutina diaria).
5. **Alertas por correo** de bajada de precio (formulario + servicio de email); necesita consentimiento explícito.
6. **Calendario de ofertas** (Black Friday, Prime Day, rebajas) con páginas preparadas semanas antes.
7. **Buscador interno** ligero en el cliente (JSON de índice).
8. **Contenido de apoyo**: "cómo elegir", glosarios, errores comunes. Atrae tráfico informativo y lo lleva a las fichas.
9. **Newsletter** semanal con las mejores bajadas verificadas.
10. **Promo para redes**: `promo/*.md` ya genera textos; añade formatos para vídeo corto y hilos.

---

## 9. Plan de trabajo sugerido

| Semana | Tarea |
|---|---|
| 1 | Páginas legales y aviso de afiliación; publicar el sitio en un hosting; analítica |
| 1 | Solicitar Amazon Afiliados y una o dos redes (Awin, Tradedoubler) |
| 2 | Añadir `stock` y `ultima_comprobacion` a `generar.py`; crear `verificar_precios.py` con el primer proveedor |
| 3 | Programar la ejecución diaria (GitHub Actions) y la cola `revisar.txt` |
| 3 | Sustituir enlaces por enlaces de afiliado; sub-IDs |
| 4 | Nueva sección #5 (por ejemplo televisores o tablets) con 15 a 20 productos |
| Mensual | Revisar métricas, retirar descatalogados, ampliar las secciones que venden |

---

## 10. Errores a evitar

- Inventar valoraciones, escasez ("quedan 2"), descuentos o testimonios.
- Mostrar un precio sin fecha o con stock agotado como si estuviera disponible.
- Copiar fotos o textos de medios y blogs (usa imágenes de tienda o fabricante, y texto propio).
- Publicar claves de API o IDs privados en el repositorio.
- Scrapear tiendas que lo prohíben en sus condiciones o saturarlas con peticiones.
- Colores muy saturados y animaciones bruscas: el diseño del proyecto es sobrio y con movimiento sutil.

---

## 11. Datos pendientes de mejorar en el catálogo actual

- Casi todas las ofertas tienen `afiliado: false` (enlaces sin comisión todavía).
- Varios productos tienen una sola oferta con precio; objetivo 2 a 3.
- Sin precio verificado: MSI Thin 15 y Beelink SER9 Pro. HP Victus 15L solo con precio de reacondicionado y sin imágenes.
- Algunos juicios proceden de análisis de una variante o generación cercana; la ficha lo indica y debe sustituirse cuando exista análisis propio del modelo.
- Los precios de móviles y audio proceden en buena parte de comparadores; tras activar la rutina diaria conviene sustituirlos por feeds oficiales.
