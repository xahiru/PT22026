/* Shelfwise — catalog interface and REST API client. */
(function () {
  "use strict";

  const state = {
    books: [],
    stats: null,
    filters: { q: "", category: "all", sort: "title" },
    editingId: null,
    booksRequest: 0,
  };

  const headerButton = document.getElementById("openAddBook");
  const heroButton = document.getElementById("heroAddBook");
  const searchInput = document.getElementById("searchInput");
  const clearSearchButton = document.getElementById("clearSearch");
  const sortSelect = document.getElementById("sortSelect");
  const categoryChips = document.getElementById("categoryChips");
  const resultInfo = document.getElementById("resultInfo");
  const bookGrid = document.getElementById("bookGrid");
  const emptyState = document.getElementById("emptyState");
  const emptyMessage = document.getElementById("emptyMessage");
  const clearFiltersButton = document.getElementById("clearFilters");
  const apiStatus = document.getElementById("apiStatus");
  const apiStatusText = document.getElementById("apiStatusText");
  const toastRegion = document.getElementById("toastRegion");
  const categoryOptions = document.getElementById("categoryOptions");

  const bookDialog = document.getElementById("bookDialog");
  const bookForm = document.getElementById("bookForm");
  const modalHeading = document.getElementById("modalHeading");
  const modalEyebrow = document.getElementById("modalEyebrow");
  const saveBookButton = document.getElementById("saveBookButton");
  const closeBookDialogButton = document.getElementById("closeBookDialog");
  const cancelBookDialogButton = document.getElementById("cancelBookDialog");
  const formAlert = document.getElementById("formAlert");
  const saveLabel = saveBookButton.querySelector(".save-label");

  const titleField = document.getElementById("bookTitle");
  const authorField = document.getElementById("bookAuthor");
  const categoryField = document.getElementById("bookCategory");
  const isbnField = document.getElementById("bookIsbn");
  const yearField = document.getElementById("bookYear");
  const totalField = document.getElementById("bookTotal");
  const availableField = document.getElementById("bookAvailable");

  const fields = {
    title: titleField,
    author: authorField,
    category: categoryField,
    isbn: isbnField,
    publication_year: yearField,
    copies_total: totalField,
    copies_available: availableField,
  };

  let searchTimer = null;

  class ApiError extends Error {
    constructor(message, status, fieldsPayload) {
      super(message);
      this.name = "ApiError";
      this.status = status;
      this.fields = fieldsPayload || {};
    }
  }

  function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, function (character) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[character];
    });
  }

  async function apiRequest(url, options) {
    let response;
    try {
      response = await fetch(url, options);
    } catch (networkError) {
      throw new ApiError("Could not reach the server. Check that the containers are running.", 0, {});
    }

    const data = await response.json().catch(function () {
      return null;
    });

    if (!response.ok) {
      throw new ApiError(
        (data && data.error) || "The request could not be completed.",
        response.status,
        (data && data.fields) || {}
      );
    }

    return data;
  }

  function setApiStatus(status) {
    apiStatus.classList.toggle("is-online", status === "online");
    apiStatus.classList.toggle("is-offline", status === "offline");
    apiStatusText.textContent = status === "online" ? "API connected" : "API offline";
  }

  async function checkHealth() {
    try {
      const data = await apiRequest("/api/health");
      setApiStatus(data.status === "ok" ? "online" : "offline");
    } catch (error) {
      setApiStatus("offline");
    }
  }

  function coverTone(category) {
    let hash = 0;
    for (let index = 0; index < category.length; index += 1) {
      hash = (hash * 31 + category.charCodeAt(index)) % 10007;
    }
    return (hash % 7) + 1;
  }

  function formatCount(value) {
    return new Intl.NumberFormat("en-US").format(Number(value) || 0);
  }

  function updateStatsUI(stats) {
    document.getElementById("statTitles").textContent = formatCount(stats.total_books);
    document.getElementById("statCopies").textContent = formatCount(stats.total_copies);
    document.getElementById("statAvailable").textContent = formatCount(stats.available_copies);
    document.getElementById("statLoans").textContent = formatCount(stats.on_loan);
    document.getElementById("heroCollectionCount").textContent =
      `${formatCount(stats.category_count)} collection${stats.category_count === 1 ? "" : "s"}`;
  }

  function renderCategoryChips(categories) {
    const all = ["all"].concat(categories);

    if (state.filters.category !== "all" && !categories.includes(state.filters.category)) {
      state.filters.category = "all";
    }

    categoryChips.innerHTML = "";

    all.forEach(function (category) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "chip" + (category === state.filters.category ? " is-active" : "");
      button.dataset.category = category;
      button.textContent = category === "all" ? "All books" : category;
      button.addEventListener("click", function () {
        if (state.filters.category === category) return;
        state.filters.category = category;
        renderCategoryChips(state.stats ? state.stats.categories : categories);
        loadBooks();
      });
      categoryChips.appendChild(button);
    });
  }

  function updateCategoryDatalist(categories) {
    categoryOptions.innerHTML = "";
    categories.forEach(function (category) {
      const option = document.createElement("option");
      option.value = category;
      categoryOptions.appendChild(option);
    });
  }

  async function loadStats() {
    const stats = await apiRequest("/api/stats");
    state.stats = stats;
    updateStatsUI(stats);
    renderCategoryChips(stats.categories);
    updateCategoryDatalist(stats.categories);
    return stats;
  }

  function availabilityMarkup(book) {
    const available = Number(book.copies_available);
    const total = Number(book.copies_total);
    const ratio = total > 0 ? Math.max(0, Math.min(100, Math.round((available / total) * 100))) : 0;

    let badgeLabel = "Available";
    let badgeClass = "badge-available";
    let fillClass = "";
    if (available === 0) {
      badgeLabel = "All copies out";
      badgeClass = "badge-out";
      fillClass = "is-out";
    } else if (available <= 1) {
      badgeLabel = "Low stock";
      badgeClass = "badge-low";
      fillClass = "is-low";
    }

    return `
      <div class="availability">
        <div class="availability-head">
          <span class="availability-text">${available} of ${total} available</span>
          <span class="availability-badge ${badgeClass}">${badgeLabel}</span>
        </div>
        <div class="availability-track" aria-hidden="true">
          <span class="availability-fill ${fillClass}" style="width: ${ratio}%"></span>
        </div>
      </div>
    `;
  }

  function renderBooks() {
    const books = state.books;

    if (!books.length) {
      bookGrid.innerHTML = "";
      bookGrid.hidden = true;
      emptyState.hidden = false;

      const filtered = state.filters.q !== "" || state.filters.category !== "all";
      emptyMessage.textContent = filtered
        ? "No titles match the current search and category. Try a different combination."
        : "The catalog is empty. Add the first book to start the shelf.";
      clearFiltersButton.hidden = !filtered;
      bookGrid.setAttribute("aria-busy", "false");
      return;
    }

    emptyState.hidden = true;
    bookGrid.hidden = false;
    bookGrid.setAttribute("aria-busy", "false");

    bookGrid.innerHTML = books
      .map(function (book) {
        const tone = coverTone(book.category);
        return `
          <article class="book-card" data-book-id="${book.id}">
            <div class="book-cover cover-tone-${tone}">
              <span class="book-cover-category">${escapeHTML(book.category)}</span>
              <div>
                <div class="book-cover-title">${escapeHTML(book.title)}</div>
                <div class="book-cover-author">${escapeHTML(book.author)}</div>
              </div>
            </div>
            <div class="book-info">
              <div class="book-topline">
                <span class="category-badge" title="${escapeHTML(book.category)}">${escapeHTML(book.category)}</span>
                <span class="book-year">${escapeHTML(book.publication_year)}</span>
              </div>
              <h3>${escapeHTML(book.title)}</h3>
              <p class="book-author">${escapeHTML(book.author)}</p>
              <p class="book-isbn">ISBN ${escapeHTML(book.isbn)}</p>
              ${availabilityMarkup(book)}
              <div class="book-actions">
                <button type="button" class="book-action" data-action="edit" data-id="${book.id}">
                  <svg class="icon" aria-hidden="true"><use href="#i-pencil"></use></svg>
                  Edit
                </button>
                <button type="button" class="book-action book-action-danger" data-action="delete" data-id="${book.id}">
                  <svg class="icon" aria-hidden="true"><use href="#i-trash"></use></svg>
                  Delete
                </button>
              </div>
            </div>
          </article>
        `;
      })
      .join("");
  }

  function updateResultInfo() {
    const filtered = state.filters.q !== "" || state.filters.category !== "all";
    const count = state.books.length;
    const noun = count === 1 ? "title" : "titles";

    if (filtered) {
      resultInfo.textContent = `${count} ${noun} found`;
    } else {
      resultInfo.textContent = `${count} ${noun} on the shelf`;
    }
  }

  async function loadBooks() {
    const requestId = ++state.booksRequest;
    bookGrid.setAttribute("aria-busy", "true");

    const parameters = new URLSearchParams();
    if (state.filters.q) parameters.set("q", state.filters.q);
    if (state.filters.category !== "all") parameters.set("category", state.filters.category);
    parameters.set("sort", state.filters.sort);

    try {
      const data = await apiRequest(`/api/books?${parameters.toString()}`);
      if (requestId !== state.booksRequest) return;

      state.books = data.books;
      renderBooks();
      updateResultInfo();
    } catch (error) {
      if (requestId !== state.booksRequest) return;
      state.books = [];
      bookGrid.innerHTML = "";
      bookGrid.hidden = true;
      emptyState.hidden = false;
      emptyMessage.textContent =
        error.status === 0
          ? "The catalog could not be reached. Check that the frontend, backend, and database containers are running."
          : error.message;
      clearFiltersButton.hidden = true;
      resultInfo.textContent = "Unable to load catalog";
      bookGrid.setAttribute("aria-busy", "false");
      setApiStatus("offline");
      showToast(error.message, "error");
    }
  }

  function refreshCatalog() {
    return loadStats()
      .then(function () {
        return loadBooks();
      })
      .catch(function (error) {
        showToast(error.message, "error");
        setApiStatus("offline");
      });
  }

  function showToast(message, type) {
    const toast = document.createElement("div");
    toast.className = "toast" + (type === "error" ? " is-error" : "");
    toast.innerHTML = `
      <span class="toast-icon"><svg class="icon" aria-hidden="true"><use href="#${type === "error" ? "i-alert" : "i-check"}"></use></svg></span>
      <span>${escapeHTML(message)}</span>
      <button type="button" class="toast-close" aria-label="Dismiss notification">&times;</button>
    `;

    function removeToast() {
      toast.classList.add("is-leaving");
      window.setTimeout(function () {
        toast.remove();
      }, 200);
    }

    toast.querySelector(".toast-close").addEventListener("click", removeToast);
    toastRegion.appendChild(toast);
    window.setTimeout(removeToast, 4500);
  }

  /* -----------------------------------------------------------------------
     Add / edit dialog
     ----------------------------------------------------------------------- */

  function clearFormErrors() {
    formAlert.hidden = true;
    formAlert.textContent = "";
    Object.keys(fields).forEach(function (key) {
      fields[key].setAttribute("aria-invalid", "false");
      const error = document.querySelector(`[data-error="${key}"]`);
      if (error) error.textContent = "";
    });
  }

  function applyFormErrors(error) {
    clearFormErrors();

    const keys = Object.keys(error.fields || {});
    if (!keys.length) {
      formAlert.textContent = error.message || "The book could not be saved.";
      formAlert.hidden = false;
      return;
    }

    let firstInvalid = null;
    keys.forEach(function (key) {
      const message = error.fields[key];
      const input = fields[key];
      const indicator = document.querySelector(`[data-error="${key}"]`);
      if (indicator) indicator.textContent = message;
      if (input) {
        input.setAttribute("aria-invalid", "true");
        if (!firstInvalid) firstInvalid = input;
      }
    });

    formAlert.textContent = "Please correct the highlighted fields.";
    formAlert.hidden = false;
    if (firstInvalid) firstInvalid.focus();
  }

  function openBookDialog(book) {
    bookForm.reset();
    clearFormErrors();

    if (book) {
      state.editingId = book.id;
      modalHeading.textContent = "Edit book details";
      modalEyebrow.textContent = "Update an existing record";
      saveLabel.textContent = "Save changes";
      titleField.value = book.title;
      authorField.value = book.author;
      categoryField.value = book.category;
      isbnField.value = book.isbn;
      yearField.value = book.publication_year;
      totalField.value = book.copies_total;
      availableField.value = book.copies_available;
    } else {
      state.editingId = null;
      modalHeading.textContent = "Add a book";
      modalEyebrow.textContent = "New catalog record";
      saveLabel.textContent = "Add to catalog";
      yearField.value = new Date().getFullYear();
      totalField.value = 3;
      availableField.value = 3;
    }

    document.body.classList.add("modal-open");
    bookDialog.showModal();
    window.setTimeout(function () {
      titleField.focus();
    }, 40);
  }

  function closeBookDialog() {
    if (bookDialog.open) {
      bookDialog.close();
    }
  }

  bookDialog.addEventListener("close", function () {
    document.body.classList.remove("modal-open");
    state.editingId = null;
  });

  bookDialog.addEventListener("click", function (event) {
    if (event.target === bookDialog) {
      closeBookDialog();
    }
  });

  closeBookDialogButton.addEventListener("click", closeBookDialog);
  cancelBookDialogButton.addEventListener("click", closeBookDialog);

  [headerButton, heroButton].forEach(function (button) {
    button.addEventListener("click", function () {
      openBookDialog(null);
    });
  });

  function numberOrNull(input) {
    return input.value.trim() === "" ? null : Number(input.value);
  }

  bookForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearFormErrors();

    const payload = {
      title: titleField.value.trim(),
      author: authorField.value.trim(),
      category: categoryField.value.trim(),
      isbn: isbnField.value.trim(),
      publication_year: numberOrNull(yearField),
      copies_total: numberOrNull(totalField),
      copies_available: numberOrNull(availableField),
    };

    const isEdit = state.editingId !== null;
    const url = isEdit ? `/api/books/${state.editingId}` : "/api/books";
    const method = isEdit ? "PUT" : "POST";

    saveBookButton.disabled = true;
    saveLabel.textContent = "Saving...";

    try {
      const result = await apiRequest(url, {
        method: method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      closeBookDialog();
      showToast(result.message || (isEdit ? "Book updated." : "Book added."), "success");
      await refreshCatalog();
    } catch (error) {
      applyFormErrors(error);
      if (error.status === 0) {
        showToast(error.message, "error");
      }
    } finally {
      saveBookButton.disabled = false;
      saveLabel.textContent = isEdit ? "Save changes" : "Add to catalog";
    }
  });

  /* -----------------------------------------------------------------------
     Catalog interactions
     ----------------------------------------------------------------------- */

  searchInput.addEventListener("input", function () {
    clearSearchButton.hidden = searchInput.value === "";
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(function () {
      state.filters.q = searchInput.value.trim();
      loadBooks();
    }, 280);
  });

  clearSearchButton.addEventListener("click", function () {
    searchInput.value = "";
    clearSearchButton.hidden = true;
    state.filters.q = "";
    loadBooks();
    searchInput.focus();
  });

  sortSelect.addEventListener("change", function () {
    state.filters.sort = sortSelect.value;
    loadBooks();
  });

  clearFiltersButton.addEventListener("click", function () {
    state.filters.q = "";
    state.filters.category = "all";
    searchInput.value = "";
    clearSearchButton.hidden = true;
    renderCategoryChips(state.stats ? state.stats.categories : []);
    loadBooks();
  });

  bookGrid.addEventListener("click", async function (event) {
    const button = event.target.closest("[data-action]");
    if (!button) return;

    const id = Number(button.dataset.id);
    const book = state.books.find(function (item) {
      return item.id === id;
    });
    if (!book) return;

    if (button.dataset.action === "edit") {
      openBookDialog(book);
      return;
    }

    if (button.dataset.action === "delete") {
      const confirmed = window.confirm(
        `Remove "${book.title}" from the catalog? This cannot be undone.`
      );
      if (!confirmed) return;

      button.disabled = true;
      try {
        const result = await apiRequest(`/api/books/${id}`, { method: "DELETE" });
        showToast(result.message || "Book removed.", "success");
        await refreshCatalog();
      } catch (error) {
        showToast(error.message, "error");
        button.disabled = false;
      }
    }
  });

  /* -----------------------------------------------------------------------
     Boot
     ----------------------------------------------------------------------- */

  checkHealth();
  window.setInterval(checkHealth, 20000);

  loadStats()
    .then(function () {
      return loadBooks();
    })
    .catch(function (error) {
      setApiStatus("offline");
      showToast(error.message, "error");
      loadBooks();
    });
})();
