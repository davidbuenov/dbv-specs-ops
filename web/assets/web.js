// Vídeos: la miniatura es un enlace normal a YouTube; con JavaScript se reproduce aquí mismo.
document.querySelectorAll('a[data-video]').forEach((enlace) => {
  enlace.addEventListener('click', (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    const marco = document.createElement('iframe');
    marco.src = `https://www.youtube-nocookie.com/embed/${enlace.dataset.video}?autoplay=1`;
    marco.title = enlace.dataset.titulo;
    marco.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    marco.referrerPolicy = 'strict-origin-when-cross-origin';
    marco.className = 'reproductor';
    enlace.replaceWith(marco);
    marco.focus();
  });
});

const boton = document.querySelector('[data-copiar]');
if (boton && navigator.clipboard) {
  boton.hidden = false;
  boton.addEventListener('click', async () => {
    const aviso = document.getElementById('copiado');
    try {
      await navigator.clipboard.writeText(document.getElementById('frase').textContent.trim());
      aviso.textContent = boton.dataset.ok;
    } catch {
      aviso.textContent = boton.dataset.error;
    }
  });
}
