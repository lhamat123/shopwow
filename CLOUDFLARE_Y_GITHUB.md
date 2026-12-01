# Puesta en marcha (GitHub + Cloudflare Pages)

1. Crea un repositorio **privado** en GitHub y sube esta carpeta (`git init`, `git add .`, `git commit`, `git remote add origin ...`, `git push`).
2. En GitHub: Settings > Actions > General > Workflow permissions > "Read and write permissions".
3. En Cloudflare: Workers & Pages > Create > Pages > Connect to Git > elige el repositorio.
   - Build command: `python3 generar.py`
   - Build output directory: `sitio`
   - Variable de entorno: `PYTHON_VERSION` = `3.12`
4. Dominio propio: en el proyecto de Pages, Custom domains > Set up a domain.
5. La rutina `.github/workflows/diario.yml` se ejecuta cada día; también puedes lanzarla a mano desde la pestaña Actions ("Run workflow").
6. Mira `revisar.txt` tras cada ejecución: son las ofertas que hay que comprobar a mano (luego `aplicar_comprobaciones.py`).

Si las tiendas bloquean las IP de GitHub (revisar.txt lleno de errores de descarga), ejecuta `verificar_precios.py` desde tu ordenador, haz commit y deja que GitHub solo publique.
Las claves y los IDs de afiliado van en GitHub > Settings > Secrets, nunca en el código.
