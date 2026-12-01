# Subir la web al repositorio lhamat123/shopwow

## Una sola vez
1. En github.com → **New repository** → nombre `shopwow`, público, **sin** README ni .gitignore (vacío). Créalo.
2. Descomprime `afiliados.zip`. Entra en la carpeta `afiliados` y abre una terminal ahí (o usa la terminal de Android Studio / Git Bash).
3. Ejecuta:
```
git init -b main
git add .
git commit -m "Primera versión de shopwow"
git remote add origin https://github.com/lhamat123/shopwow.git
git push -u origin main
```
4. En GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
5. En **Settings → Actions → General → Workflow permissions** marca **Read and write permissions** y guarda.
6. Pestaña **Actions** → ejecuta a mano "Publicar web (GitHub Pages)". Tu web quedará en `https://lhamat123.github.io/shopwow/`.

## Después, sola
- `diario.yml`: cada día comprueba precios y stock, regenera y sube cambios.
- `semanal.yml`: busca productos nuevos y radar de búsquedas.
- `pages.yml`: publica la web cada vez que cambia `sitio/`.

## Tus cambios a mano
Edita `productos.json` / `ENLACES_AFILIADO.csv`, ejecuta `python3 generar.py` y `git add . && git commit -m "..." && git push`.

## Banners de ads-stock
La banda "Otros proyectos" ya lee `https://lhamat123.github.io/ads-stock/ads.json`. Activa también Pages en ese repositorio (Source: main / root).

## Dominio propio (opcional)
Cuando lo tengas, cámbialo en `productos.json` → `sitio.url_base` y en Pages → Custom domain.

## Si no ves el index
La web está dentro de la carpeta `sitio/`. Hay dos formas de publicarla; usa **una**:
- **Recomendada:** Settings → Pages → Source: **GitHub Actions** y ejecuta "Publicar web (GitHub Pages)" en Actions. La web queda en `https://lhamat123.github.io/shopwow/`.
- **Alternativa:** Source: *Deploy from a branch* → `main` / `(root)`. En la raíz hay un `index.html` que redirige a `sitio/index.html`, y la web queda en `https://lhamat123.github.io/shopwow/sitio/`.
Tras cambiarlo, espera 1-2 minutos y recarga con Ctrl+F5.
