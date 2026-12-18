const links = [...document.querySelectorAll("nav a")];
function markSection() {
  const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 3;
  const current = atEnd ? links.at(-1) : links.filter(link =>
    document.querySelector(link.hash).getBoundingClientRect().top <= window.innerHeight * 0.35
  ).at(-1) || links[0];
  links.forEach(link => {
    if (link === current) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
addEventListener("scroll", markSection, {passive:true});
addEventListener("resize", markSection);
markSection();

const copy = document.querySelector("#copy");
copy.hidden = false;
copy.addEventListener("click", async () => {
  const url = document.querySelector("#contact a").href;
  const message = document.querySelector("#message");
  try {
    await navigator.clipboard.writeText(url);
    message.textContent = "Profile link copied.";
  } catch {
    message.textContent = "Copy this link manually — " + url;
  }
});
