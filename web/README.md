# Web de dbv-specs-ops

Se publica sola en <https://davidbuenov.github.io/dbv-specs-ops/> al subir cambios de esta carpeta (`.github/workflows/web.yml`). Es del repositorio del framework: los proyectos que lo usan no la necesitan.

- **Añadir una noticia:** crea `_posts/AAAA-MM-DD-titulo-corto.md` con esta cabecera y el texto en Markdown. Aparece sola en la portada, en Noticias y en el feed.

  ```yaml
  ---
  title: "Título"
  resumen: "Una o dos frases."
  tipo: Análisis   # Análisis, Comparativa, Medición, Versión…
  ---
  ```

- **Añadir una aplicación o un vídeo:** edita `_data/apps.yml` o `_data/videos.yml`.
- **Verla en local:** `jekyll serve` y abre `http://localhost:4000/dbv-specs-ops/`.
