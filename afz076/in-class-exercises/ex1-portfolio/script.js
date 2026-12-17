// Simple client-side validation for the contact form (no backend in this exercise).
const form = document.getElementById("contact-form");
const status = document.getElementById("form-status");

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const name = form.name.value.trim();
  const email = form.email.value.trim();
  const message = form.message.value.trim();

  if (!name || !email || !message) {
    status.textContent = "Fill in your name, email, and message.";
    status.className = "error";
    return;
  }
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    status.textContent = "Enter a valid email address.";
    status.className = "error";
    return;
  }

  status.textContent = "Thanks, " + name + ". Your message is ready to send.";
  status.className = "ok";
  form.reset();
});
