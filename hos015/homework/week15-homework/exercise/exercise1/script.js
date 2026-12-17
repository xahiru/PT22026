
const navToggle = document.getElementById("navToggle");
const siteNav = document.getElementById("siteNav");

if (navToggle && siteNav) {

    navToggle.addEventListener("click", () => {

        const isOpen = siteNav.classList.toggle("open");

        navToggle.setAttribute("aria-expanded", isOpen);

    });

    document.querySelectorAll(".site-nav a").forEach(link => {

        link.addEventListener("click", () => {

            siteNav.classList.remove("open");

            navToggle.setAttribute("aria-expanded", "false");

        });

    });

}
