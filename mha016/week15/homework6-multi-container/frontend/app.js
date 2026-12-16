"use strict";

/* ==========================================================================
   CourseReg — Student Course Registration System (frontend logic)
   - Vanilla JavaScript, no build step, no external libraries or CDNs.
   - All API calls go to /api/... and are reverse-proxied by nginx to the
     Flask backend container:  browser -> nginx -> http://backend:5000
   - Every value that comes from the API is inserted with textContent /
     createTextNode and never interpreted as HTML markup, so user-provided text
     cannot inject script or markup into the page.
   ========================================================================== */

const API_BASE = "/api";
const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const AVATAR_TONE_COUNT = 5;

const VIEW_META = {
  dashboard: {
    title: "Dashboard",
    subtitle: "Overview of students, courses and registrations",
  },
  students: {
    title: "Students",
    subtitle: "Manage student records for the registrar's office",
  },
  courses: {
    title: "Courses",
    subtitle: "Browse the catalogue and add new courses",
  },
  registrations: {
    title: "Registrations",
    subtitle: "Enroll students in courses and manage existing registrations",
  },
};

const state = {
  view: "dashboard",
  students: [],
  courses: [],
  registrations: [],
  loading: false,
  loaded: false,
};

const dom = {};

/* --------------------------------------------------------------------------
   Bootstrap
   -------------------------------------------------------------------------- */

document.addEventListener("DOMContentLoaded", init);

function init() {
  cacheDom();
  bindNavigation();
  bindForms();
  bindRefreshActions();

  window.addEventListener("hashchange", handleHashChange);

  setView(getViewFromHash(), { updateHash: false });
  loadAll();

  // Keep the "System online / offline" indicator (and the browser tab title) fresh.
  window.setInterval(refreshHealth, 30000);
}

function cacheDom() {
  dom.banner = byId("app-banner");
  dom.bannerText = byId("app-banner-text");
  dom.refreshBtn = byId("refresh-btn");
  dom.healthBadge = byId("health-badge");
  dom.healthLabel = byId("health-label");
  dom.studentForm = byId("student-form");
  dom.courseForm = byId("course-form");
  dom.registrationForm = byId("registration-form");
  dom.studentSelect = byId("registration-student");
  dom.courseSelect = byId("registration-course");
  dom.toastContainer = byId("toast-container");
}

function byId(id) {
  return document.getElementById(id);
}

/* --------------------------------------------------------------------------
   Small utilities
   -------------------------------------------------------------------------- */

function getErrorMessage(error) {
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return "An unexpected error occurred.";
}

function setBusy(button, busy) {
  if (!button) {
    return;
  }
  button.disabled = busy;
  button.classList.toggle("is-busy", busy);
  if (busy) {
    button.setAttribute("aria-busy", "true");
  } else {
    button.removeAttribute("aria-busy");
  }
}

function readValue(form, name) {
  const field = form.elements.namedItem(name);
  return field && typeof field.value === "string" ? field.value.trim() : "";
}

function parseWholeNumber(value) {
  const text = String(value == null ? "" : value).trim();
  if (!/^[0-9]+$/.test(text)) {
    return null;
  }
  return Number(text);
}

function pluralize(count, singular) {
  return `${count} ${count === 1 ? singular : `${singular}s`}`;
}

function formatDate(value) {
  const date = parseDate(value);
  if (!date) {
    return "—";
  }
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(date);
}

function formatDateTime(value) {
  const date = parseDate(value);
  if (!date) {
    return "—";
  }
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

function parseDate(value) {
  if (!value) {
    return null;
  }
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
}

function createTextElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) {
    element.className = className;
  }
  element.textContent = text == null ? "" : String(text);
  return element;
}

function initials(name) {
  const parts = String(name || "")
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  if (parts.length === 0) {
    return "?";
  }
  return parts
    .slice(0, 2)
    .map((part) => Array.from(part)[0].toUpperCase())
    .join("");
}

function hashString(value) {
  let hash = 0;
  for (let index = 0; index < value.length; index += 1) {
    hash = (hash * 31 + value.charCodeAt(index)) >>> 0;
  }
  return hash;
}

function createAvatar(name) {
  const avatar = document.createElement("span");
  const tone = hashString(String(name || "")) % AVATAR_TONE_COUNT;
  avatar.className = `avatar tone-${tone}`;
  avatar.textContent = initials(name);
  avatar.setAttribute("aria-hidden", "true");
  return avatar;
}

function appendTableMessage(tbody, colspan, message) {
  const row = document.createElement("tr");
  const cell = document.createElement("td");
  cell.colSpan = colspan;
  cell.className = "table-message";
  cell.textContent = message;
  row.appendChild(cell);
  tbody.appendChild(row);
}

function createEmptyBlock(message) {
  const block = document.createElement("div");
  block.className = "empty-block";
  block.textContent = message;
  return block;
}

function listStatusMessage(loadingText, emptyText) {
  if (state.loading) {
    return loadingText;
  }
  if (!state.loaded) {
    return 'Data is unavailable. Use "Try again" above to retry.';
  }
  return emptyText;
}

function dataCount(value) {
  if (state.loading) {
    return "…";
  }
  if (!state.loaded) {
    return "—";
  }
  return String(value);
}

/* --------------------------------------------------------------------------
   Notifications (success / error messages)
   -------------------------------------------------------------------------- */

function showToast(message, type = "info") {
  const container = dom.toastContainer || byId("toast-container");
  const text = message == null ? "" : String(message);

  // Keep at most four toasts on screen at once.
  while (container.children.length >= 4) {
    container.firstElementChild.remove();
  }

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.setAttribute("role", type === "error" ? "alert" : "status");

  const icon = document.createElement("span");
  icon.className = "toast-icon";
  icon.setAttribute("aria-hidden", "true");
  icon.textContent = type === "success" ? "✓" : type === "error" ? "!" : "i";
  toast.appendChild(icon);

  const messageElement = document.createElement("span");
  messageElement.className = "toast-message";
  messageElement.textContent = text;
  toast.appendChild(messageElement);

  let timeoutId = null;
  const dismiss = () => {
    if (timeoutId !== null) {
      window.clearTimeout(timeoutId);
    }
    toast.remove();
  };

  const close = document.createElement("button");
  close.type = "button";
  close.className = "toast-close";
  close.setAttribute("aria-label", "Dismiss notification");
  close.textContent = "×";
  close.addEventListener("click", dismiss);
  toast.appendChild(close);

  container.appendChild(toast);
  timeoutId = window.setTimeout(dismiss, type === "error" ? 7000 : 4500);
}

function showBanner(message) {
  dom.bannerText.textContent = message;
  dom.banner.hidden = false;
}

function hideBanner() {
  dom.banner.hidden = true;
}

/* --------------------------------------------------------------------------
   API client — always parses the JSON response and surfaces { error } messages
   -------------------------------------------------------------------------- */

async function api(path, options = {}) {
  const { method = "GET", body } = options;
  const requestInit = {
    method,
    headers: { Accept: "application/json" },
    cache: "no-store",
  };

  if (body !== undefined) {
    requestInit.headers["Content-Type"] = "application/json";
    requestInit.body = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, requestInit);
  } catch (networkError) {
    throw new Error(
      "Cannot reach the server. Check that the containers are running and try again."
    );
  }

  const contentType = response.headers.get("content-type") || "";
  let payload = null;
  if (contentType.includes("application/json")) {
    try {
      payload = await response.json();
    } catch (parseError) {
      payload = null;
    }
  }

  if (!response.ok) {
    const message =
      payload && typeof payload.error === "string" && payload.error.trim()
        ? payload.error
        : `The server returned an unexpected error (HTTP ${response.status}).`;
    throw new Error(message);
  }

  return payload;
}

async function refreshHealth() {
  try {
    const data = await api("/health");
    const online = Boolean(data && data.status === "ok" && data.database === "connected");
    updateHealthBadge(online ? "online" : "offline");
    return online;
  } catch (error) {
    updateHealthBadge("offline");
    return false;
  }
}

function updateHealthBadge(status) {
  dom.healthBadge.classList.remove("is-online", "is-offline", "is-checking");
  if (status === "online") {
    dom.healthBadge.classList.add("is-online");
    dom.healthLabel.textContent = "System online";
    dom.healthBadge.title = "Frontend, backend API and database are reachable";
  } else {
    dom.healthBadge.classList.add("is-offline");
    dom.healthLabel.textContent = "System offline";
    dom.healthBadge.title =
      "The API or the database is not reachable. Check docker compose ps and logs.";
  }
}

/* --------------------------------------------------------------------------
   Navigation
   -------------------------------------------------------------------------- */

function getViewFromHash() {
  const view = window.location.hash.replace(/^#\/?/, "");
  return Object.prototype.hasOwnProperty.call(VIEW_META, view) ? view : "dashboard";
}

function handleHashChange() {
  setView(getViewFromHash(), { updateHash: false });
}

function setView(view, options = {}) {
  const { updateHash = true } = options;
  const nextView = Object.prototype.hasOwnProperty.call(VIEW_META, view) ? view : "dashboard";
  state.view = nextView;

  document.querySelectorAll(".nav-item").forEach((button) => {
    const isActive = button.dataset.view === nextView;
    button.classList.toggle("active", isActive);
    if (isActive) {
      button.setAttribute("aria-current", "page");
    } else {
      button.removeAttribute("aria-current");
    }
  });

  document.querySelectorAll(".view").forEach((section) => {
    const isActive = section.dataset.view === nextView;
    section.classList.toggle("active", isActive);
    section.hidden = !isActive;
  });

  const meta = VIEW_META[nextView];
  byId("view-title").textContent = meta.title;
  byId("view-subtitle").textContent = meta.subtitle;
  document.title = `${meta.title} · CourseReg`;

  if (updateHash && window.location.hash !== `#${nextView}`) {
    window.history.replaceState(null, "", `#${nextView}`);
  }

  window.scrollTo({ top: 0, behavior: "auto" });
  render();
}

function bindNavigation() {
  document.querySelectorAll(".nav-item").forEach((button) => {
    button.addEventListener("click", () => setView(button.dataset.view));
  });

  document.querySelectorAll("[data-goto]").forEach((button) => {
    button.addEventListener("click", () => setView(button.dataset.goto));
  });
}

/* --------------------------------------------------------------------------
   Data loading
   -------------------------------------------------------------------------- */

async function fetchStudents() {
  const data = await api("/students");
  return data && Array.isArray(data.students) ? data.students : [];
}

async function fetchCourses() {
  const data = await api("/courses");
  return data && Array.isArray(data.courses) ? data.courses : [];
}

async function fetchRegistrations() {
  const data = await api("/registrations");
  return data && Array.isArray(data.registrations) ? data.registrations : [];
}

async function loadAll(options = {}) {
  const { notify = false, silent = false } = options;

  if (!silent && state.loading) {
    return;
  }

  if (!silent) {
    state.loading = true;
    hideBanner();
    render();
  }

  if (notify) {
    setBusy(dom.refreshBtn, true);
  }

  try {
    const [students, courses, registrations] = await Promise.all([
      fetchStudents(),
      fetchCourses(),
      fetchRegistrations(),
    ]);
    state.students = students;
    state.courses = courses;
    state.registrations = registrations;
    state.loaded = true;
    hideBanner();
    if (notify) {
      showToast("Data refreshed successfully.", "success");
    }
  } catch (error) {
    const message = getErrorMessage(error);
    showBanner(`Could not load data from the API. ${message}`);
    if (notify) {
      showToast(message, "error");
    }
  } finally {
    if (!silent) {
      state.loading = false;
    }
    if (notify) {
      setBusy(dom.refreshBtn, false);
    }
    refreshHealth();
    render();
  }
}

function bindRefreshActions() {
  dom.refreshBtn.addEventListener("click", () => loadAll({ notify: true }));
  byId("retry-btn").addEventListener("click", () => loadAll());
}

/* --------------------------------------------------------------------------
   Rendering
   -------------------------------------------------------------------------- */

function render() {
  renderStats();
  renderStudentsTable();
  renderCourses();
  renderRegistrationsTable();
  renderRecentRegistrations();
  renderCourseCapacity();
  populateStudentSelect();
  populateCourseSelect();
}

function renderStats() {
  const stats = [
    ["stat-students", "nav-count-students", state.students.length],
    ["stat-courses", "nav-count-courses", state.courses.length],
    ["stat-registrations", "nav-count-registrations", state.registrations.length],
  ];

  stats.forEach(([statId, navId, count]) => {
    const text = dataCount(count);
    byId(statId).textContent = text;
    byId(navId).textContent = text;
  });

  byId("students-count").textContent = dataCount(state.students.length);
  byId("courses-count").textContent = dataCount(state.courses.length);
  byId("registrations-count").textContent = dataCount(state.registrations.length);
}

function renderStudentsTable() {
  const tbody = byId("students-tbody");
  tbody.replaceChildren();

  if (state.loading || !state.loaded || state.students.length === 0) {
    appendTableMessage(
      tbody,
      4,
      listStatusMessage(
        "Loading students…",
        "No students yet. Add the first student with the form."
      )
    );
    return;
  }

  const fragment = document.createDocumentFragment();

  state.students.forEach((student) => {
    const row = document.createElement("tr");

    const studentCell = document.createElement("td");
    const person = document.createElement("div");
    person.className = "person";
    person.appendChild(createAvatar(student.full_name));
    const info = document.createElement("div");
    info.className = "person-info";
    info.appendChild(createTextElement("span", "person-name", student.full_name || "Unnamed student"));
    info.appendChild(createTextElement("span", "person-sub", student.email || ""));
    person.appendChild(info);
    studentCell.appendChild(person);
    row.appendChild(studentCell);

    row.appendChild(createTextElement("td", "mono", student.student_number || "—"));
    row.appendChild(createTextElement("td", "", student.major || "—"));

    const courseCount = Number(student.registration_count) || 0;
    const courseCell = createTextElement("td", "", pluralize(courseCount, "course"));
    if (courseCount === 0) {
      courseCell.className = "cell-muted";
    }
    row.appendChild(courseCell);

    fragment.appendChild(row);
  });

  tbody.appendChild(fragment);
}

function renderCourses() {
  const grid = byId("courses-grid");
  grid.replaceChildren();

  if (state.loading || !state.loaded || state.courses.length === 0) {
    grid.appendChild(
      createEmptyBlock(
        listStatusMessage(
          "Loading courses…",
          "No courses yet. Add the first course with the form."
        )
      )
    );
    return;
  }

  const fragment = document.createDocumentFragment();

  state.courses.forEach((course) => {
    const registered = Number(course.registered_count) || 0;
    const capacity = Number(course.capacity) || 0;
    const isFull = capacity > 0 && registered >= capacity;
    const percent = capacity > 0 ? Math.min(100, Math.round((registered / capacity) * 100)) : 0;

    const card = document.createElement("article");
    card.className = "course-card";

    const top = document.createElement("div");
    top.className = "course-top";
    top.appendChild(createTextElement("span", "course-code", course.course_code || "—"));
    top.appendChild(createTextElement("span", "course-credits", pluralize(Number(course.credits) || 0, "credit")));
    card.appendChild(top);

    card.appendChild(createTextElement("h3", "course-title", course.title || "Untitled course"));
    card.appendChild(
      createTextElement("p", "course-instructor", `Instructor: ${course.instructor || "TBA"}`)
    );

    const footer = document.createElement("div");
    footer.className = "course-footer";

    const seats = document.createElement("div");
    seats.className = "course-seats";
    seats.appendChild(createTextElement("span", "", `${registered} of ${capacity} seats filled`));
    seats.appendChild(
      createTextElement(
        "span",
        isFull ? "course-full-tag" : "",
        isFull ? "Course full" : `${Math.max(capacity - registered, 0)} left`
      )
    );
    footer.appendChild(seats);

    const progress = document.createElement("div");
    progress.className = "progress";
    progress.setAttribute("role", "progressbar");
    progress.setAttribute("aria-label", `${registered} of ${capacity} seats filled`);
    progress.setAttribute("aria-valuemin", "0");
    progress.setAttribute("aria-valuemax", String(capacity));
    progress.setAttribute("aria-valuenow", String(registered));

    const bar = document.createElement("div");
    bar.className = `progress-bar${isFull ? " is-full" : ""}`;
    bar.style.width = `${percent}%`;
    progress.appendChild(bar);
    footer.appendChild(progress);

    card.appendChild(footer);
    fragment.appendChild(card);
  });

  grid.appendChild(fragment);
}

function renderRegistrationsTable() {
  const tbody = byId("registrations-tbody");
  tbody.replaceChildren();

  if (state.loading || !state.loaded || state.registrations.length === 0) {
    appendTableMessage(
      tbody,
      5,
      listStatusMessage(
        "Loading registrations…",
        "No registrations yet. Register a student using the form above."
      )
    );
    return;
  }

  const fragment = document.createDocumentFragment();

  state.registrations.forEach((registration) => {
    const row = document.createElement("tr");

    const studentCell = document.createElement("td");
    const person = document.createElement("div");
    person.className = "person";
    person.appendChild(createAvatar(registration.student_name));
    const info = document.createElement("div");
    info.className = "person-info";
    info.appendChild(createTextElement("span", "person-name", registration.student_name || "Unknown student"));
    info.appendChild(createTextElement("span", "person-sub", registration.student_number || ""));
    person.appendChild(info);
    studentCell.appendChild(person);
    row.appendChild(studentCell);

    const courseCell = document.createElement("td");
    const courseWrap = document.createElement("div");
    courseWrap.className = "course-cell";
    courseWrap.appendChild(createTextElement("span", "course-code", registration.course_code || "—"));
    courseWrap.appendChild(
      createTextElement("span", "course-cell-title", registration.course_title || "Unknown course")
    );
    courseCell.appendChild(courseWrap);
    row.appendChild(courseCell);

    row.appendChild(createTextElement("td", "", pluralize(Number(registration.credits) || 0, "credit")));
    row.appendChild(createTextElement("td", "cell-muted", formatDateTime(registration.registered_at)));

    const actionCell = document.createElement("td");
    actionCell.className = "cell-actions";
    const cancelButton = document.createElement("button");
    cancelButton.type = "button";
    cancelButton.className = "btn btn-danger-ghost";
    cancelButton.textContent = "Cancel";
    cancelButton.setAttribute(
      "aria-label",
      `Cancel registration of ${registration.student_name || "student"} in ${registration.course_code || "course"}`
    );
    cancelButton.addEventListener("click", () => cancelRegistration(registration, cancelButton));
    actionCell.appendChild(cancelButton);
    row.appendChild(actionCell);

    fragment.appendChild(row);
  });

  tbody.appendChild(fragment);
}

function renderRecentRegistrations() {
  const container = byId("recent-registrations");
  container.replaceChildren();

  if (state.loading || !state.loaded || state.registrations.length === 0) {
    container.appendChild(
      createEmptyBlock(
        listStatusMessage(
          "Loading registrations…",
          "No registrations yet. Register a student from the Registrations tab."
        )
      )
    );
    return;
  }

  const fragment = document.createDocumentFragment();

  state.registrations.slice(0, 5).forEach((registration) => {
    const item = document.createElement("div");
    item.className = "recent-item";
    item.appendChild(createAvatar(registration.student_name));

    const info = document.createElement("div");
    info.className = "recent-info";
    info.appendChild(createTextElement("span", "recent-name", registration.student_name || "Unknown student"));
    info.appendChild(
      createTextElement(
        "span",
        "recent-course",
        `${registration.course_code || "—"} · ${registration.course_title || "Unknown course"}`
      )
    );
    item.appendChild(info);

    item.appendChild(createTextElement("span", "recent-date", formatDate(registration.registered_at)));
    fragment.appendChild(item);
  });

  container.appendChild(fragment);
}

function renderCourseCapacity() {
  const container = byId("course-capacity");
  container.replaceChildren();

  if (state.loading || !state.loaded || state.courses.length === 0) {
    container.appendChild(
      createEmptyBlock(
        listStatusMessage(
          "Loading courses…",
          "No courses yet. Add the first course from the Courses tab."
        )
      )
    );
    return;
  }

  const fragment = document.createDocumentFragment();

  state.courses.forEach((course) => {
    const registered = Number(course.registered_count) || 0;
    const capacity = Number(course.capacity) || 0;
    const isFull = capacity > 0 && registered >= capacity;
    const percent = capacity > 0 ? Math.min(100, Math.round((registered / capacity) * 100)) : 0;

    const item = document.createElement("div");
    item.className = "capacity-item";

    const head = document.createElement("div");
    head.className = "capacity-item-head";

    const name = document.createElement("span");
    name.className = "capacity-name";
    name.appendChild(createTextElement("span", "capacity-code", course.course_code || "—"));
    name.appendChild(document.createTextNode(course.title || "Untitled course"));
    head.appendChild(name);

    head.appendChild(
      createTextElement(
        "span",
        `capacity-meta${isFull ? " is-full" : ""}`,
        isFull ? `${registered}/${capacity} · Full` : `${registered}/${capacity} seats`
      )
    );
    item.appendChild(head);

    const progress = document.createElement("div");
    progress.className = "progress";
    const bar = document.createElement("div");
    bar.className = `progress-bar${isFull ? " is-full" : ""}`;
    bar.style.width = `${percent}%`;
    progress.appendChild(bar);
    item.appendChild(progress);

    fragment.appendChild(item);
  });

  container.appendChild(fragment);
}

function fillSelect(select, placeholderText, options, disabled) {
  const previousValue = select.value;
  select.replaceChildren();

  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = placeholderText;
  select.appendChild(placeholder);

  options.forEach((option) => {
    const element = document.createElement("option");
    element.value = option.value;
    element.textContent = option.label;
    select.appendChild(element);
  });

  const canRestore =
    previousValue !== "" && options.some((option) => option.value === previousValue);
  select.value = canRestore ? previousValue : "";
  select.disabled = disabled;
}

function populateStudentSelect() {
  let placeholderText = "Select a student…";
  if (state.loading) {
    placeholderText = "Loading students…";
  } else if (!state.loaded) {
    placeholderText = "Students unavailable";
  } else if (state.students.length === 0) {
    placeholderText = "No students yet — add a student first";
  }

  const options = state.students.map((student) => ({
    value: String(student.id),
    label: `${student.full_name} — ${student.student_number}`,
  }));

  fillSelect(
    dom.studentSelect,
    placeholderText,
    options,
    state.loading || !state.loaded || state.students.length === 0
  );
}

function populateCourseSelect() {
  let placeholderText = "Select a course…";
  if (state.loading) {
    placeholderText = "Loading courses…";
  } else if (!state.loaded) {
    placeholderText = "Courses unavailable";
  } else if (state.courses.length === 0) {
    placeholderText = "No courses yet — add a course first";
  }

  const options = state.courses.map((course) => {
    const registered = Number(course.registered_count) || 0;
    const capacity = Number(course.capacity) || 0;
    const isFull = capacity > 0 && registered >= capacity;
    return {
      value: String(course.id),
      label: `${course.course_code} — ${course.title} (${registered}/${capacity} seats${
        isFull ? ", full" : ""
      })`,
    };
  });

  fillSelect(
    dom.courseSelect,
    placeholderText,
    options,
    state.loading || !state.loaded || state.courses.length === 0
  );
}

/* --------------------------------------------------------------------------
   Forms
   -------------------------------------------------------------------------- */

function bindForms() {
  dom.studentForm.addEventListener("submit", handleStudentSubmit);
  dom.courseForm.addEventListener("submit", handleCourseSubmit);
  dom.registrationForm.addEventListener("submit", handleRegistrationSubmit);
}

function validateStudent(values) {
  if (!values.full_name) {
    return "Full name is required.";
  }
  if (values.full_name.length > 120) {
    return "Full name must be 120 characters or fewer.";
  }
  if (!values.email) {
    return "Email is required.";
  }
  if (values.email.length > 190) {
    return "Email must be 190 characters or fewer.";
  }
  if (!EMAIL_PATTERN.test(values.email)) {
    return "Please enter a valid email address.";
  }
  if (!values.student_number) {
    return "Student number is required.";
  }
  if (values.student_number.length > 40) {
    return "Student number must be 40 characters or fewer.";
  }
  if (!values.major) {
    return "Major is required.";
  }
  if (values.major.length > 120) {
    return "Major must be 120 characters or fewer.";
  }
  return "";
}

function validateCourse(values) {
  if (!values.course_code) {
    return "Course code is required.";
  }
  if (values.course_code.length > 20) {
    return "Course code must be 20 characters or fewer.";
  }
  if (!values.title) {
    return "Course title is required.";
  }
  if (values.title.length > 150) {
    return "Course title must be 150 characters or fewer.";
  }
  if (!values.instructor) {
    return "Instructor name is required.";
  }
  if (values.instructor.length > 120) {
    return "Instructor name must be 120 characters or fewer.";
  }

  const credits = parseWholeNumber(values.credits);
  if (credits === null || credits < 1 || credits > 12) {
    return "Credits must be a whole number between 1 and 12.";
  }

  const capacity = parseWholeNumber(values.capacity);
  if (capacity === null || capacity < 1 || capacity > 1000) {
    return "Capacity must be a whole number between 1 and 1000.";
  }

  return "";
}

async function handleStudentSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const values = {
    full_name: readValue(form, "full_name"),
    email: readValue(form, "email"),
    student_number: readValue(form, "student_number"),
    major: readValue(form, "major"),
  };

  const validationError = validateStudent(values);
  if (validationError) {
    showToast(validationError, "error");
    return;
  }

  const submitButton = form.querySelector('button[type="submit"]');
  setBusy(submitButton, true);

  try {
    const result = await api("/students", { method: "POST", body: values });
    form.reset();
    showToast((result && result.message) || "Student added successfully.", "success");
    await loadAll({ silent: true });
    form.elements.namedItem("full_name").focus();
  } catch (error) {
    showToast(getErrorMessage(error), "error");
  } finally {
    setBusy(submitButton, false);
  }
}

async function handleCourseSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const rawValues = {
    course_code: readValue(form, "course_code"),
    title: readValue(form, "title"),
    credits: readValue(form, "credits"),
    capacity: readValue(form, "capacity"),
    instructor: readValue(form, "instructor"),
  };

  const validationError = validateCourse(rawValues);
  if (validationError) {
    showToast(validationError, "error");
    return;
  }

  const payload = {
    course_code: rawValues.course_code,
    title: rawValues.title,
    credits: Number(rawValues.credits),
    capacity: Number(rawValues.capacity),
    instructor: rawValues.instructor,
  };

  const submitButton = form.querySelector('button[type="submit"]');
  setBusy(submitButton, true);

  try {
    const result = await api("/courses", { method: "POST", body: payload });
    form.reset();
    showToast((result && result.message) || "Course added successfully.", "success");
    await loadAll({ silent: true });
    form.elements.namedItem("course_code").focus();
  } catch (error) {
    showToast(getErrorMessage(error), "error");
  } finally {
    setBusy(submitButton, false);
  }
}

async function handleRegistrationSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const studentId = parseWholeNumber(dom.studentSelect.value);
  const courseId = parseWholeNumber(dom.courseSelect.value);

  if (studentId === null) {
    showToast("Please select a student.", "error");
    dom.studentSelect.focus();
    return;
  }
  if (courseId === null) {
    showToast("Please select a course.", "error");
    dom.courseSelect.focus();
    return;
  }

  const submitButton = form.querySelector('button[type="submit"]');
  setBusy(submitButton, true);

  try {
    const result = await api("/registrations", {
      method: "POST",
      body: { student_id: studentId, course_id: courseId },
    });
    dom.studentSelect.value = "";
    dom.courseSelect.value = "";
    showToast((result && result.message) || "Student registered successfully.", "success");
    await loadAll({ silent: true });
  } catch (error) {
    showToast(getErrorMessage(error), "error");
  } finally {
    setBusy(submitButton, false);
  }
}

async function cancelRegistration(registration, button) {
  if (button.disabled) {
    return;
  }
  setBusy(button, true);

  try {
    const result = await api(`/registrations/${registration.id}`, { method: "DELETE" });
    // Remove it locally right away so a later refresh failure cannot leave a
    // cancelled registration visible in the table.
    state.registrations = state.registrations.filter((item) => item.id !== registration.id);
    showToast((result && result.message) || "Registration cancelled successfully.", "success");
    await loadAll({ silent: true });
  } catch (error) {
    showToast(getErrorMessage(error), "error");
  } finally {
    setBusy(button, false);
  }
}
