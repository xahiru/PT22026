// Small enhancements: mobile menu, active link, footer year, contact form check.
(function () {
  "use strict";

  // footer year
  document.getElementById("year").textContent = new Date().getFullYear();

  // mobile menu
  var btn = document.getElementById("menu-btn");
  var nav = document.getElementById("nav");
  btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", String(open));
  });
  nav.addEventListener("click", function (e) {
    if (e.target.tagName === "A") {
      nav.classList.remove("open");
      btn.setAttribute("aria-expanded", "false");
    }
  });

  // highlight the nav link of the section on screen
  var links = Array.prototype.slice.call(nav.querySelectorAll("a"));
  var sections = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });
  function setActive() {
    var pos = window.scrollY + 120;
    var current = 0;
    sections.forEach(function (s, i) { if (s && s.offsetTop <= pos) current = i; });
    links.forEach(function (a, i) { a.classList.toggle("active", i === current); });
  }
  window.addEventListener("scroll", setActive);
  setActive();

  // contact form (front-end only: no server, nothing is sent)
  var form = document.getElementById("contact-form");
  var status = document.getElementById("form-status");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var name = document.getElementById("name").value.trim();
    var email = document.getElementById("email").value.trim();
    var message = document.getElementById("message").value.trim();
    var emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    status.className = "form-status";
    if (!name || !message || !emailOk) {
      status.classList.add("error");
      status.textContent = "Please enter your name, a valid email and a message.";
      return;
    }
    status.classList.add("ok");
    status.textContent = "Thank you, " + name + "! Your message was received (demo form).";
    form.reset();
  });
})();
