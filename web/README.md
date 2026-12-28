# Web de dbv-specs-ops

Se publica sola en <https://davidbuenov.github.io/dbv-specs-ops/> al subir cambios de esta carpeta (`.github/workflows/web.yml`). Es del repositorio del framework: los proyectos que lo usan no la necesitan.

- **Añadir una noticia:** crea `_posts/AAAA-MM-DD-titulo-corto.md` con esta cabecera y el texto en Markdown. Aparece sola en la portada, en Noticias y en el feed.

  ```yaml
  ---
  title: "Título"
  resumen: "Una o dos frases."
  otro: /en/news/short-title/   # la misma noticia en inglés
  tipo: Análisis   # Análisis, Comparativa, Medición, Versión…
  ---
  ```

- **En inglés:** crea también `_news/short-title.md`, con `date:` y `otro: /noticias/titulo-corto/`. La portada en inglés es `en/index.html` y los textos comunes de los dos idiomas están en `_data/textos.yml`.
- **Añadir una aplicación o un vídeo:** edita `_data/apps.yml` o `_data/videos.yml` (cada texto lleva su versión inglesa: `text`, `title`, `context`, `name`).
- **Verla en local:** `jekyll serve` y abre `http://localhost:4000/dbv-specs-ops/`.
