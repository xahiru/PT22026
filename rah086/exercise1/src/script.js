// Copy the email address to the clipboard and confirm it on the page.
const copyButton = document.getElementById("copy-btn");
const emailLink = document.getElementById("email-link");
const status = document.getElementById("copy-status");

copyButton.addEventListener("click", async () => {
  const email = emailLink.textContent.trim();
  try {
    await navigator.clipboard.writeText(email);
    status.textContent = "Email copied to clipboard.";
  } catch (error) {
    status.textContent = "Copy failed. Select the email address and copy it manually.";
  }
});
