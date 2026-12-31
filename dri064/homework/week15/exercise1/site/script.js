// The projects shown on the page
const repo = "https://github.com/wardadriouach633-arch/PT22026";
const projects = [
  { title: "Text Summarization App", text: "A Python app that shortens long English texts with Hugging Face models and a Gradio interface.", link: repo },
  { title: "Hospital Database Design", text: "An entity-relationship diagram and SQL script for a hospital database.", link: repo },
  { title: "Student Management System", text: "A PHP and MySQL application that runs in two Docker containers.", link: repo },
];

// Build one card per project
const list = document.getElementById("project-list");
for (const project of projects) {
  const card = document.createElement("article");
  card.className = "card";

  const title = document.createElement("h3");
  title.textContent = project.title;

  const text = document.createElement("p");
  text.textContent = project.text;

  const link = document.createElement("a");
  link.href = project.link;
  link.textContent = "View code";

  card.append(title, text, link);
  list.append(card);
}

// Switch between light and dark colours
const toggle = document.getElementById("theme-toggle");
toggle.addEventListener("click", () => {
  const isDark = document.documentElement.classList.toggle("dark");
  toggle.textContent = isDark ? "Light mode" : "Dark mode";
});

// Keep the year in the footer up to date
document.getElementById("year").textContent = new Date().getFullYear();
