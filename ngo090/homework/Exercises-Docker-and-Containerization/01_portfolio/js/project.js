// js/project.js
document.addEventListener('DOMContentLoaded', () => {
  const params = new URLSearchParams(window.location.search);
  const id = parseInt(params.get('id'), 10);
  const root = document.getElementById('projectRoot');

  if (!id) {
    root.innerHTML = '<p style="color:#f88;padding:60px;text-align:center">Invalid project id.</p>';
    return;
  }

  fetch('data/projects.json')
    .then(r => r.json())
    .then(data => {
      const project = (data.projects || []).find(p => p.id === id);
      if (!project) {
        root.innerHTML = '<p style="color:#f88;padding:60px;text-align:center">Project not found.</p>';
        return;
      }
      renderProject(project);
    })
    .catch(err => {
      console.error(err);
      root.innerHTML = '<p style="color:#f88;padding:60px;text-align:center">Failed to load project data.</p>';
    });

  function renderProject(p) {
    root.innerHTML = `
      <div class="project-inner">
        <div class="project-cover" style="background-image:url('${p.cover}')"></div>
        <div class="project-meta">
          <h2>${escapeHtml(p.title)}</h2>
          <div class="lead">${escapeHtml(p.description)}</div>
          <div class="details">${escapeHtml(p.details)}</div>
          <div style="margin-top:14px">
          </div>
        </div>
      </div>

      <div class="thumbs" data-project="${p.id}">
        ${ (p.photos || []).map(ph => `<a href="${ph}"><img src="${ph}" alt=""></a>`).join('') }
      </div>
    `;

    initThumbs(root.querySelector('.thumbs'));
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function(m){
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m];
    });
  }

  function initThumbs(container) {
    if (!container) return;
    const links = Array.from(container.querySelectorAll('a'));
    const total = links.length;

    // init lightbox
    if (window.jQuery && jQuery.fn.magnificPopup) {
      jQuery(container).magnificPopup({
        delegate: 'a',
        type: 'image',
        gallery: { enabled: true },
        removalDelay: 300,
        mainClass: 'mfp-fade'
      });
    }

    if (total <= 8) {
      container.classList.add('plain'); // simple grid
      return;
    }

    // >8 photos -> Swiper grouping by 8
    const swiperEl = document.createElement('div');
    swiperEl.className = 'thumbs-swiper swiper';
    const wrapper = document.createElement('div');
    wrapper.className = 'swiper-wrapper';
    swiperEl.appendChild(wrapper);

    for (let i = 0; i < links.length; i += 8) {
      const chunk = links.slice(i, i + 8);
      const slide = document.createElement('div');
      slide.className = 'swiper-slide';
      const grid = document.createElement('div');
      grid.className = 'slide-grid';
      chunk.forEach(a => grid.appendChild(a));
      slide.appendChild(grid);
      wrapper.appendChild(slide);
    }

    container.innerHTML = '';
    container.appendChild(swiperEl);

    // créer navigation
    const prev = document.createElement('div');
    prev.className = 'swiper-button-prev';
    const next = document.createElement('div');
    next.className = 'swiper-button-next';
    /*
    container.appendChild(prev);
    container.appendChild(next);
    */

    // créer bullets
    const pag = document.createElement('div');
    pag.className = 'swiper-pagination swiper-dot-btn';
    container.appendChild(pag);

    // init Swiper avec bullets et flèches
    new Swiper(swiperEl, {
      slidesPerView: 1,
      spaceBetween: 18,
      loop: false,
      grabCursor: true,
      navigation: { nextEl: next, prevEl: prev },
      pagination: { el: pag, clickable: true }
    });
  }
});
