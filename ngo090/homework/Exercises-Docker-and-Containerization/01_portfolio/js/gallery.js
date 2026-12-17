// js/gallery.js
document.addEventListener('DOMContentLoaded', () => {
  const grid = document.getElementById('galleryGrid');
  if (!grid) return;

  fetch('data/projects.json')
    .then(res => res.json())
    .then(data => {
      data.projects.forEach(p => {
        const a = document.createElement('a');
        a.className = 'project-preview';
        a.href = `project.html?id=${p.id}`; // navigation directe vers le projet
        a.innerHTML = `
          <div class="preview-cover" style="background-image:url('${p.cover}')"></div>
          <div class="preview-body">
            <div class="preview-title">${escapeHtml(p.title)}</div>
            <div class="preview-cat">${escapeHtml(p.category)}</div>
            <div style="flex:1"></div>
            <div style="font-size:13px;color:rgba(255,255,255,0.55)">${(p.photos||[]).length} photos</div>
          </div>
        `;
        grid.appendChild(a);
      });
    })
    .catch(err => {
      console.error('Failed to load projects.json', err);
      grid.innerHTML = '<p style="color:#ddd;text-align:center">Failed to load gallery.</p>';
    });

  // Fonction d'échappement HTML pour éviter les problèmes d'injection
  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function(m) {
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m];
    });
  }
});

function equalizeCardHeights() {
  const cards = document.querySelectorAll('.project-preview');
  let maxHeight = 0;
  cards.forEach(c => { c.style.height = 'auto'; maxHeight = Math.max(maxHeight, c.offsetHeight); });
  cards.forEach(c => { c.style.height = maxHeight + 'px'; });
}
window.addEventListener('load', equalizeCardHeights);
window.addEventListener('resize', equalizeCardHeights);
