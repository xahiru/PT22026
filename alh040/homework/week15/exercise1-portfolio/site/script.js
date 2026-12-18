// Current year in the footer
document.getElementById("year").textContent = new Date().getFullYear();

// Highlight the menu link of the section that is on screen
const sections = document.querySelectorAll("section");
const links = document.querySelectorAll(".nav-links a");
window.addEventListener("scroll", () => {
  let current = "home";
  sections.forEach((s) => {
    if (window.scrollY >= s.offsetTop - 80) current = s.id;
  });
  links.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + current));
});

// Contact form: no backend, just show a confirmation message
document.getElementById("contact-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const name = document.getElementById("name").value.trim();
  document.getElementById("form-status").textContent =
    "Thank you, " + name + "! Your message has been received.";
  e.target.reset();
});
