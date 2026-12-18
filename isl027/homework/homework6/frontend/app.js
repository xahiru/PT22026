const state = {
    students: [],
    courses: [],
    registrations: []
};

const $ = id => document.getElementById(id);

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

async function api(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed.");
    }

    return data;
}

function notify(message, type = "success") {
    const box = $("notice");
    box.textContent = message;
    box.className = `notice ${type}`;
    box.hidden = false;

    window.clearTimeout(notify.timer);
    notify.timer = window.setTimeout(() => {
        box.hidden = true;
    }, 4500);
}

function showView(name, title) {
    document.querySelectorAll(".view").forEach(view => {
        view.hidden = view.id !== `${name}View`;
    });

    document.querySelectorAll(".nav-link").forEach(button => {
        button.classList.toggle("active", button.dataset.view === name);
    });

    $("pageTitle").textContent = title;
}

function renderStats() {
    $("totalStudents").textContent = state.students.length;
    $("totalCourses").textContent = state.courses.length;
    $("totalRegistrations").textContent = state.registrations.length;

    $("availableSeats").textContent = state.courses.reduce(
        (sum, course) => sum + Number(course.available_seats), 0
    );
}

function renderFeaturedCourses() {
    $("featuredCourses").innerHTML = state.courses.slice(0, 4).map(course => `
        <div class="course-item">
            <div>
                <div class="course-code">${escapeHTML(course.course_code)}</div>
                <div class="course-title">${escapeHTML(course.title)}</div>
                <div class="course-info">${escapeHTML(course.instructor)} · ${course.credits} credits</div>
            </div>
            <span class="seat-tag">${course.available_seats} seats left</span>
        </div>
    `).join("") || '<p class="empty">No courses available.</p>';
}

function renderCourses() {
    const query = $("courseSearch").value.toLowerCase();

    const filtered = state.courses.filter(course =>
        `${course.course_code} ${course.title} ${course.instructor}`
            .toLowerCase().includes(query)
    );

    $("courseCount").textContent = `${filtered.length} courses`;

    $("coursesTableBody").innerHTML = filtered.map(course => `
        <tr>
            <td>
                <span class="course-code-cell">${escapeHTML(course.course_code)}</span>
                <br>${escapeHTML(course.title)}
            </td>
            <td>${escapeHTML(course.instructor)}</td>
            <td>${course.credits}</td>
            <td>${course.enrolled} / ${course.capacity}</td>
            <td>${course.available_seats}</td>
            <td>
                <span class="badge ${course.available_seats > 0 ? "available" : "full"}">
                    ${course.available_seats > 0 ? "Available" : "Full"}
                </span>
            </td>
        </tr>
    `).join("") || '<tr><td colspan="6" class="empty">No matching courses.</td></tr>';
}

function renderStudents() {
    $("studentCount").textContent = `${state.students.length} students`;

    $("studentsTableBody").innerHTML = state.students.map(student => `
        <tr>
            <td>${student.id}</td>
            <td><span class="course-code-cell">${escapeHTML(student.student_number)}</span></td>
            <td>${escapeHTML(student.name)}</td>
            <td>${escapeHTML(student.email)}</td>
        </tr>
    `).join("") || '<tr><td colspan="4" class="empty">No students found.</td></tr>';
}

function renderRegistrations() {
    $("registrationCount").textContent =
        `${state.registrations.length} registrations`;

    $("registrationTableBody").innerHTML = state.registrations.map(reg => `
        <tr>
            <td>${reg.id}</td>
            <td>${escapeHTML(reg.student_number)} · ${escapeHTML(reg.student_name)}</td>
            <td>${escapeHTML(reg.course_code)} · ${escapeHTML(reg.course_title)}</td>
            <td>${escapeHTML(reg.registered_at)}</td>
            <td><button class="cancel-button" data-cancel="${reg.id}">Cancel</button></td>
        </tr>
    `).join("") || '<tr><td colspan="5" class="empty">No registrations found.</td></tr>';

    $("recentTableBody").innerHTML = state.registrations.slice(0, 5).map(reg => `
        <tr>
            <td>${escapeHTML(reg.student_name)}</td>
            <td><span class="course-code-cell">${escapeHTML(reg.course_code)}</span></td>
        </tr>
    `).join("") || '<tr><td colspan="2" class="empty">No recent registrations.</td></tr>';
}

function renderSelects() {
    $("studentSelect").innerHTML = state.students.map(student => `
        <option value="${student.id}">
            ${escapeHTML(student.student_number)} — ${escapeHTML(student.name)}
        </option>
    `).join("");

    $("courseSelect").innerHTML = state.courses.map(course => `
        <option value="${course.id}" ${course.available_seats <= 0 ? "disabled" : ""}>
            ${escapeHTML(course.course_code)} — ${escapeHTML(course.title)}
            (${course.available_seats} seats)
        </option>
    `).join("");

    $("studentSelect").disabled = state.students.length === 0;
    $("courseSelect").disabled = !state.courses.some(c => c.available_seats > 0);
    $("registrationForm").querySelector("button").disabled =
        state.students.length === 0 ||
        !state.courses.some(c => c.available_seats > 0);
}

async function refresh() {
    try {
        const [students, courses, registrations] = await Promise.all([
            api("/api/students"),
            api("/api/courses"),
            api("/api/registrations")
        ]);

        state.students = students;
        state.courses = courses;
        state.registrations = registrations;

        renderStats();
        renderFeaturedCourses();
        renderCourses();
        renderStudents();
        renderRegistrations();
        renderSelects();

        $("statusDot").className = "status-dot online";
        $("statusText").textContent = "Connected";
    } catch (error) {
        $("statusDot").className = "status-dot offline";
        $("statusText").textContent = "Connection error";
        notify(error.message, "error");
    }
}

document.querySelectorAll(".nav-link").forEach(button => {
    button.addEventListener("click", () => {
        showView(button.dataset.view, button.dataset.title);
    });
});

document.querySelectorAll("[data-go]").forEach(button => {
    button.addEventListener("click", () => {
        const name = button.dataset.go;
        const nav = document.querySelector(`[data-view="${name}"]`);
        showView(name, nav.dataset.title);
    });
});

$("courseSearch").addEventListener("input", renderCourses);

$("studentForm").addEventListener("submit", async event => {
    event.preventDefault();

    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    const button = event.currentTarget.querySelector("button");
    button.disabled = true;

    try {
        await api("/api/students", {
            method: "POST",
            body: JSON.stringify(Object.fromEntries(form))
        });

        formElement.reset();
        await refresh();
        notify("Student added successfully.");
    } catch (error) {
        notify(error.message, "error");
    } finally {
        button.disabled = false;
    }
});

$("registrationForm").addEventListener("submit", async event => {
    event.preventDefault();

    const button = event.currentTarget.querySelector("button");
    button.disabled = true;

    try {
        await api("/api/registrations", {
            method: "POST",
            body: JSON.stringify({
                student_id: Number($("studentSelect").value),
                course_id: Number($("courseSelect").value)
            })
        });

        await refresh();
        notify("Course registration completed successfully.");
    } catch (error) {
        notify(error.message, "error");
    } finally {
        renderSelects();
    }
});

$("registrationTableBody").addEventListener("click", async event => {
    const button = event.target.closest("[data-cancel]");
    if (!button) return;

    if (!window.confirm("Cancel this course registration?")) return;

    button.disabled = true;

    try {
        await api(`/api/registrations/${button.dataset.cancel}`, {
            method: "DELETE"
        });

        await refresh();
        notify("Registration cancelled successfully.");
    } catch (error) {
        notify(error.message, "error");
        button.disabled = false;
    }
});

refresh();
