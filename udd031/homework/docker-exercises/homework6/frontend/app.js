const API = "/api/books";

const form = document.getElementById("book-form");
const bookId = document.getElementById("book-id");
const titleInput = document.getElementById("title");
const authorInput = document.getElementById("author");
const categoryInput = document.getElementById("category");
const yearInput = document.getElementById("year");
const saveBtn = document.getElementById("save-btn");
const cancelBtn = document.getElementById("cancel-btn");
const list = document.getElementById("book-list");

// Load all books and show them in the table
async function loadBooks() {
  const res = await fetch(API);
  const books = await res.json();

  list.innerHTML = books.map(function (b) {
    return `<tr>
      <td>${b.id}</td>
      <td>${b.title}</td>
      <td>${b.author}</td>
      <td>${b.category}</td>
      <td>${b.year}</td>
      <td>
        <button class="link" onclick="editBook(${b.id})">Edit</button>
        <button class="link danger" onclick="deleteBook(${b.id})">Delete</button>
      </td>
    </tr>`;
  }).join("");
}

// Add a new book or save an edited book
form.addEventListener("submit", async function (e) {
  e.preventDefault();

  const book = {
    title: titleInput.value,
    author: authorInput.value,
    category: categoryInput.value,
    year: Number(yearInput.value),
  };

  if (bookId.value) {
    await fetch(`${API}/${bookId.value}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(book),
    });
  } else {
    await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(book),
    });
  }

  resetForm();
  loadBooks();
});

function editBook(id) {
  // Load the book from the API and fill the form for editing
  fetch(API).then(r => r.json()).then(function (books) {
    const b = books.find(x => x.id === id);
    if (!b) return;
    bookId.value = b.id;
    titleInput.value = b.title;
    authorInput.value = b.author;
    categoryInput.value = b.category;
    yearInput.value = b.year;
    saveBtn.textContent = "Update Book";
    cancelBtn.classList.remove("hidden");
    titleInput.focus();
  });
}

async function deleteBook(id) {
  if (!confirm("Delete this book?")) return;
  await fetch(`${API}/${id}`, { method: "DELETE" });
  loadBooks();
}

cancelBtn.addEventListener("click", resetForm);

function resetForm() {
  form.reset();
  bookId.value = "";
  saveBtn.textContent = "Add Book";
  cancelBtn.classList.add("hidden");
}

loadBooks();