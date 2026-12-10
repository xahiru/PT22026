// GPA calculator - plain JavaScript (works on a Hugging Face Static Space)

// 4.0 scale
var GRADE_POINTS = {
  "A+": 4.0, "A": 4.0, "A-": 3.7,
  "B+": 3.3, "B": 3.0, "B-": 2.7,
  "C+": 2.3, "C": 2.0, "C-": 1.7,
  "D+": 1.3, "D": 1.0, "F": 0.0
};

var EXAMPLE = [
  ["Calculus I", 4, "B+"],
  ["English 101", 3, "A"],
  ["Intro to Python", 3, "A-"],
  ["Physics", 4, "B"]
];

var STORAGE_KEY = "gpa-calculator-courses";

var rowsBox = document.getElementById("rows");
var resultCard = document.getElementById("resultCard");
var resultsDiv = document.getElementById("results");

// ---------- helpers ----------

// stops weird characters in course names from breaking the page
function escapeHtml(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// localStorage can be blocked (private mode etc.) so always use try/catch
function saveCourses() {
  try {
    var data = [];
    var trs = rowsBox.querySelectorAll("tr");
    for (var i = 0; i < trs.length; i++) {
      data.push([
        trs[i].querySelector(".course").value,
        trs[i].querySelector(".credits").value,
        trs[i].querySelector(".grade").value
      ]);
    }
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  } catch (e) {
    // not a big deal, just don't save
  }
}

function loadSaved() {
  try {
    var text = localStorage.getItem(STORAGE_KEY);
    if (!text) return null;
    var data = JSON.parse(text);
    if (Array.isArray(data) && data.length > 0) return data;
  } catch (e) {
    // ignore broken data
  }
  return null;
}

// ---------- table rows ----------

function addRow(course, credits, grade) {
  var tr = document.createElement("tr");

  var options = '<option value="">--</option>';
  for (var g in GRADE_POINTS) {
    options += '<option value="' + g + '"' + (g === grade ? " selected" : "") + ">" + g + "</option>";
  }

  var creditsValue = (credits === null || credits === undefined) ? "" : credits;

  tr.innerHTML =
    '<td><input type="text" class="course" placeholder="Course name" value="' + escapeHtml(course || "") + '"></td>' +
    '<td><input type="number" class="credits" min="0" step="0.5" value="' + escapeHtml(creditsValue) + '"></td>' +
    '<td><select class="grade">' + options + "</select></td>" +
    '<td><button class="btn del" title="Remove this course">x</button></td>';

  // remove row button
  tr.querySelector(".del").addEventListener("click", function () {
    tr.remove();
    saveCourses();
  });

  // save whenever something changes and take away the red mark
  var fields = tr.querySelectorAll("input, select");
  for (var i = 0; i < fields.length; i++) {
    fields[i].addEventListener("input", function (e) {
      e.target.classList.remove("bad");
      saveCourses();
    });
    fields[i].addEventListener("change", function (e) {
      e.target.classList.remove("bad");
      saveCourses();
    });
  }

  rowsBox.appendChild(tr);
}

function fillRows(list) {
  rowsBox.innerHTML = "";
  for (var i = 0; i < list.length; i++) {
    addRow(list[i][0], list[i][1], list[i][2]);
  }
}

function hideResults() {
  resultCard.hidden = true;
  resultsDiv.innerHTML = "";
}

// ---------- main calculation ----------

function calculate() {
  var trs = rowsBox.querySelectorAll("tr");

  var totalPoints = 0;
  var totalCredits = 0;
  var problems = [];
  var good = [];

  // clear old red marks first
  var oldBad = document.querySelectorAll(".bad");
  for (var b = 0; b < oldBad.length; b++) oldBad[b].classList.remove("bad");

  for (var i = 0; i < trs.length; i++) {
    var courseInput = trs[i].querySelector(".course");
    var creditsInput = trs[i].querySelector(".credits");
    var gradeSelect = trs[i].querySelector(".grade");

    var course = courseInput.value.trim();
    var creditsText = creditsInput.value.trim();
    var grade = gradeSelect.value;

    // totally empty row -> just skip it
    if (course === "" && creditsText === "" && grade === "") continue;

    var name = course !== "" ? course : "Row " + (i + 1);
    var credits = parseFloat(creditsText);

    if (creditsText === "" || isNaN(credits)) {
      problems.push("<b>" + escapeHtml(name) + "</b>: enter the credits as a number.");
      creditsInput.classList.add("bad");
      continue;
    }
    if (credits <= 0) {
      problems.push("<b>" + escapeHtml(name) + "</b>: credits must be more than 0.");
      creditsInput.classList.add("bad");
      continue;
    }
    if (grade === "") {
      problems.push("<b>" + escapeHtml(name) + "</b>: pick a grade.");
      gradeSelect.classList.add("bad");
      continue;
    }

    var points = GRADE_POINTS[grade];
    totalPoints += points * credits;
    totalCredits += credits;
    good.push({ name: name, credits: credits, grade: grade, points: points, quality: points * credits });
  }

  resultCard.hidden = false;

  if (totalCredits === 0) {
    var msg = '<div class="warn">Could not calculate a GPA because there are no valid courses yet.';
    if (problems.length > 0) msg += "<ul><li>" + problems.join("</li><li>") + "</li></ul>";
    resultsDiv.innerHTML = msg + "</div>";
    return;
  }

  var semesterGpa = totalPoints / totalCredits;

  var comment;
  if (semesterGpa >= 3.7) comment = "Amazing work! Dean's list territory.";
  else if (semesterGpa >= 3.3) comment = "Really good, keep it up!";
  else if (semesterGpa >= 3.0) comment = "Solid GPA.";
  else if (semesterGpa >= 2.0) comment = "You're passing. A bit more effort can lift it.";
  else comment = "Below 2.0, so it might be worth talking to an advisor.";

  var html = '<div class="stats">';
  html += '<div class="stat"><div class="gpa-label">Semester GPA</div><div class="gpa-big">' + semesterGpa.toFixed(2) + "</div>" +
          "<div>" + Number(totalCredits.toFixed(2)) + " credits counted</div></div>";

  // ----- optional cumulative part -----
  var prevGpaText = document.getElementById("prevGpa").value.trim();
  var prevCreditsText = document.getElementById("prevCredits").value.trim();
  var targetText = document.getElementById("targetGpa").value.trim();

  var prevGpa = parseFloat(prevGpaText);
  var prevCredits = parseFloat(prevCreditsText);
  var target = parseFloat(targetText);

  var extra = "";
  var haveCumulative = false;

  if (prevGpaText !== "" || prevCreditsText !== "") {
    if (isNaN(prevGpa) || isNaN(prevCredits) || prevGpa < 0 || prevGpa > 4 || prevCredits < 0) {
      extra += '<div class="warn">For the cumulative GPA, enter a previous GPA between 0 and 4 and the credits you already have.</div>';
    } else {
      haveCumulative = true;
      var cumGpa = (prevGpa * prevCredits + totalPoints) / (prevCredits + totalCredits);
      html += '<div class="stat"><div class="gpa-label">New cumulative GPA</div><div class="gpa-big">' + cumGpa.toFixed(2) + "</div>" +
              "<div>" + Number((prevCredits + totalCredits).toFixed(2)) + " credits in total</div></div>";
    }
  }
  html += "</div>";

  html += '<div class="comment">' + comment + "</div>";

  // target GPA helper (needs the previous info too)
  if (targetText !== "") {
    if (isNaN(target) || target < 0 || target > 4) {
      extra += '<div class="warn">Target GPA must be between 0 and 4.</div>';
    } else if (!haveCumulative) {
      extra += '<div class="warn">To use the target GPA, also fill in your current cumulative GPA and credits.</div>';
    } else {
      var needed = (target * (prevCredits + totalCredits) - prevGpa * prevCredits) / totalCredits;
      if (needed > 4) {
        extra += '<div class="note">To reach a <b>' + target.toFixed(2) + "</b> cumulative GPA you would need a semester GPA of <b>" +
                 needed.toFixed(2) + "</b>, which is over 4.0, so it is not possible with these credits alone. Try a lower target or more credits.</div>";
      } else if (needed <= 0) {
        extra += '<div class="note">You already reach a <b>' + target.toFixed(2) + "</b> cumulative GPA with these courses (even a 0.00 semester would still be enough).</div>";
      } else {
        extra += '<div class="note">To reach a <b>' + target.toFixed(2) + "</b> cumulative GPA you need a semester GPA of about <b>" +
                 needed.toFixed(2) + "</b> with these courses.</div>";
      }
    }
  }
  html += extra;

  if (problems.length > 0) {
    html += '<div class="warn">Some rows were skipped:<ul><li>' + problems.join("</li><li>") + "</li></ul></div>";
  }

  html += '<table class="breakdown"><thead><tr><th>Course</th><th>Credits</th><th>Grade</th><th>Grade points</th><th>Quality points</th></tr></thead><tbody>';
  for (var j = 0; j < good.length; j++) {
    html += "<tr><td>" + escapeHtml(good[j].name) + "</td><td>" + good[j].credits + "</td><td>" + good[j].grade +
            "</td><td>" + good[j].points.toFixed(1) + "</td><td>" + good[j].quality.toFixed(2) + "</td></tr>";
  }
  html += "</tbody></table>";

  resultsDiv.innerHTML = html;
}

// ---------- buttons ----------

document.getElementById("addBtn").addEventListener("click", function () {
  addRow("", null, "");
  saveCourses();
});

document.getElementById("exampleBtn").addEventListener("click", function () {
  fillRows(EXAMPLE);
  saveCourses();
  hideResults();
});

document.getElementById("clearBtn").addEventListener("click", function () {
  fillRows([["", null, ""], ["", null, ""], ["", null, ""], ["", null, ""]]);
  document.getElementById("prevGpa").value = "";
  document.getElementById("prevCredits").value = "";
  document.getElementById("targetGpa").value = "";
  saveCourses();
  hideResults();
});

document.getElementById("calcBtn").addEventListener("click", calculate);

// ---------- start ----------
var saved = loadSaved();
fillRows(saved ? saved : EXAMPLE);
