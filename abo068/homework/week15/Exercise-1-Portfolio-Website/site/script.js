/* Portfolio interactions: navigation, active section tracking, and form validation. */
(function () {
  "use strict";

  const header = document.getElementById("siteHeader");
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  const links = Array.from(document.querySelectorAll(".nav-link"));
  const year = document.getElementById("year");

  if (year) {
    year.textContent = String(new Date().getFullYear());
  }

  /* Sticky header state */
  function updateHeader() {
    header.classList.toggle("scrolled", window.scrollY > 24);
  }
  updateHeader();
  window.addEventListener("scroll", updateHeader, { passive: true });

  /* Mobile navigation */
  function closeMenu() {
    navLinks.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
  }

  navToggle.addEventListener("click", function () {
    const willOpen = navToggle.getAttribute("aria-expanded") !== "true";
    navToggle.setAttribute("aria-expanded", String(willOpen));
    navLinks.classList.toggle("open", willOpen);
  });

  links.forEach(function (link) {
    link.addEventListener("click", closeMenu);
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeMenu();
    }
  });

  document.addEventListener("click", function (event) {
    if (
      navLinks.classList.contains("open") &&
      !navLinks.contains(event.target) &&
      !navToggle.contains(event.target)
    ) {
      closeMenu();
    }
  });

  /* Highlight the navigation item for the section currently in view */
  const sections = links
    .map(function (link) {
      const id = link.getAttribute("href");
      return id && id.startsWith("#") ? document.querySelector(id) : null;
    })
    .filter(Boolean);

  if ("IntersectionObserver" in window && sections.length > 0) {
    const observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          links.forEach(function (link) {
            link.classList.toggle(
              "active",
              link.getAttribute("href") === "#" + entry.target.id
            );
          });
        });
      },
      { rootMargin: "-35% 0px -58% 0px", threshold: 0.01 }
    );

    sections.forEach(function (section) {
      observer.observe(section);
    });
  }

  /* Contact form validation and demo submission */
  const form = document.getElementById("contactForm");
  const feedback = document.getElementById("formFeedback");
  const submitButton = document.getElementById("submitBtn");
  const fields = {
    name: document.getElementById("name"),
    email: document.getElementById("email"),
    message: document.getElementById("message"),
  };
  const errors = {
    name: document.getElementById("nameError"),
    email: document.getElementById("emailError"),
    message: document.getElementById("messageError"),
  };

  function setError(field, message) {
    const input = fields[field];
    const error = errors[field];
    input.classList.toggle("invalid", Boolean(message));
    input.setAttribute("aria-invalid", message ? "true" : "false");
    error.textContent = message || "";
  }

  function validate() {
    let valid = true;
    const name = fields.name.value.trim();
    const email = fields.email.value.trim();
    const message = fields.message.value.trim();

    if (name.length < 2) {
      setError("name", "Please enter your full name.");
      valid = false;
    } else {
      setError("name", "");
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setError("email", "Please enter a valid email address.");
      valid = false;
    } else {
      setError("email", "");
    }

    if (message.length < 10) {
      setError("message", "Please write at least 10 characters.");
      valid = false;
    } else {
      setError("message", "");
    }

    return valid;
  }

  Object.keys(fields).forEach(function (key) {
    fields[key].addEventListener("input", function () {
      if (fields[key].classList.contains("invalid")) {
        validate();
      }
      feedback.textContent = "";
    });
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    feedback.textContent = "";

    if (!validate()) {
      const firstInvalid = form.querySelector(".invalid");
      if (firstInvalid) firstInvalid.focus();
      return;
    }

    const label = submitButton.querySelector(".btn-label");
    submitButton.disabled = true;
    submitButton.setAttribute("aria-busy", "true");
    label.textContent = "Sending...";

    /* This static demo has no backend. Replace this timeout with a fetch() request
       to your form endpoint to deliver real messages. */
    window.setTimeout(function () {
      label.textContent = "Message ready";
      submitButton.disabled = false;
      submitButton.removeAttribute("aria-busy");
      feedback.textContent =
        "Thank you, " +
        fields.name.value.trim().split(" ")[0] +
        "! Your message passed validation. Connect a form backend to deliver it.";
      form.reset();
      Object.keys(fields).forEach(function (key) {
        setError(key, "");
      });
    }, 650);
  });
})();
