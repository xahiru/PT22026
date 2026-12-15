/* CampusDesk client-side interactions. */
(function () {
  "use strict";

  /* Mobile sidebar ------------------------------------------------------- */
  const body = document.body;
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebarBackdrop");

  function openSidebar() {
    if (!sidebar || !backdrop) return;
    body.classList.add("sidebar-open");
    menuToggle?.setAttribute("aria-expanded", "true");
    backdrop.hidden = false;
    window.requestAnimationFrame(function () {
      backdrop.classList.add("visible");
    });
  }

  function closeSidebar() {
    if (!sidebar || !backdrop) return;
    body.classList.remove("sidebar-open");
    menuToggle?.setAttribute("aria-expanded", "false");
    backdrop.classList.remove("visible");
    window.setTimeout(function () {
      if (!body.classList.contains("sidebar-open")) {
        backdrop.hidden = true;
      }
    }, 280);
  }

  menuToggle?.addEventListener("click", function () {
    if (body.classList.contains("sidebar-open")) {
      closeSidebar();
    } else {
      openSidebar();
    }
  });

  backdrop?.addEventListener("click", closeSidebar);

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeSidebar();
    }
  });

  window.addEventListener("resize", function () {
    if (window.innerWidth > 980) {
      closeSidebar();
    }
  });

  /* Flash messages ------------------------------------------------------- */
  document.querySelectorAll(".flash").forEach(function (flash) {
    const closeButton = flash.querySelector(".flash-close");

    function dismiss() {
      flash.style.transition = "opacity 0.2s ease, transform 0.2s ease";
      flash.style.opacity = "0";
      flash.style.transform = "translateY(-4px)";
      window.setTimeout(function () {
        flash.remove();
      }, 210);
    }

    closeButton?.addEventListener("click", dismiss);
    window.setTimeout(dismiss, 8000);
  });

  /* Delete confirmation -------------------------------------------------- */
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.dataset.confirm || "Are you sure?")) {
        event.preventDefault();
      }
    });
  });

  /* Avoid accidental double submissions --------------------------------- */
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (event.defaultPrevented) return;
      const submitButton = form.querySelector('button[type="submit"]');
      if (submitButton && form.method.toLowerCase() === "post") {
        window.setTimeout(function () {
          submitButton.disabled = true;
        }, 10);
      }
    });
  });
})();
