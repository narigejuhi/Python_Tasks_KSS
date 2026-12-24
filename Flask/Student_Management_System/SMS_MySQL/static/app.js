const $ = (s) => document.querySelector(s);
const form = $("#student-form");
const API = `http://${location.hostname}:8000`;
$("#docs").href = API + "/docs";
let editingId = null;
let timer;

function notify(text, isError = false) {
  const box = $("#notice");
  box.textContent = text;
  box.className = isError ? "error" : "";
  clearTimeout(timer);
  timer = setTimeout(() => (box.textContent = ""), 4000);
}

async function api(path, method = "GET", body) {
  const res = await fetch(API + "/students" + path, {
    method,
    headers: body && { "Content-Type": "application/json" },
    body: body && JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) {
    const d = data.detail;
    throw new Error(Array.isArray(d) ? d.map((e) => `${e.loc.at(-1)}: ${e.msg}`).join("; ") : d);
  }
  return data;
}

function table(rows) {
  const el = document.createElement("table");
  el.innerHTML = "<tr><th>ID<th>Name<th>Age<th>Course<th>Marks<th>Actions</tr>";
  for (const s of rows) {
    const tr = el.insertRow();
    for (const key of ["id", "name", "age", "course", "marks"]) tr.insertCell().textContent = s[key];
    const cell = tr.insertCell();
    for (const [label, cls, action] of [["Edit", "plain", edit], ["Delete", "danger", remove]]) {
      const button = cell.appendChild(document.createElement("button"));
      button.textContent = label;
      button.className = cls;
      button.onclick = () => action(s);
    }
  }
  return el;
}

async function loadAll() {
  $("#list").textContent = "Loading students…";
  try {
    const rows = await api("");
    $("#list").replaceChildren(rows.length ? table(rows) : "No students yet. Use Add Student to create one.");
  } catch (e) {
    $("#list").textContent = "Could not load students. Check that server.py is running on port 8000.";
  }
}

function resetForm() {
  editingId = null;
  form.reset();
  $("#form-title").textContent = $("#save").textContent = "Add student";
  $("#cancel").hidden = true;
}

function edit(s) {
  editingId = s.id;
  for (const key of ["name", "age", "course", "marks"]) form.elements[key].value = s[key];
  $("#form-title").textContent = `Edit student ${s.id}`;
  $("#save").textContent = "Save changes";
  $("#cancel").hidden = false;
  location.hash = "add";
}

async function remove(s) {
  if (!confirm(`Delete ${s.name} (ID ${s.id})?`)) return;
  try {
    notify((await api(`/${s.id}`, "DELETE")).message);
    if (editingId === s.id) resetForm();
    $("#result").replaceChildren();
    loadAll();
  } catch (e) {
    notify(e.message, true);
  }
}

form.onsubmit = async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  data.age = Number(data.age);
  data.marks = Number(data.marks);
  $("#save").disabled = true;
  try {
    const out = await api(editingId ? `/${editingId}` : "", editingId ? "PUT" : "POST", data);
    notify(out.message);
    resetForm();
    $("#result").replaceChildren();
    location.hash = "all";
  } catch (e) {
    notify(e.message, true);
  } finally {
    $("#save").disabled = false;
  }
};

$("#search-form").onsubmit = async (event) => {
  event.preventDefault();
  $("#result").textContent = "Searching…";
  try {
    $("#result").replaceChildren(table([await api("/" + event.target.elements.id.value)]));
  } catch (e) {
    $("#result").textContent = e.message;
  }
};

$("#cancel").onclick = resetForm;

async function loadDetails() {
  const box = $("#details");
  try {
    const rows = await api("");
    box.replaceChildren(...rows.map((s) => {
      const card = document.createElement("dl");
      for (const key of ["id", "name", "age", "course", "marks"]) {
        card.appendChild(document.createElement("dt")).textContent = key === "id" ? "ID" : key[0].toUpperCase() + key.slice(1);
        card.appendChild(document.createElement("dd")).textContent = s[key];
      }
      return card;
    }));
    if (!rows.length) box.textContent = "No students yet. Added students appear here.";
  } catch (e) {
    box.textContent = "Could not load students. Check that server.py is running on port 8000.";
  }
}

function showTab() {
  const tab = location.hash.slice(1) || "home";
  document.querySelectorAll("main section").forEach((s) => (s.hidden = s.id !== tab));
  document.querySelectorAll("nav a").forEach((a) =>
    a.hash === "#" + tab ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  if (tab === "all") loadAll();
  if (tab === "home") loadDetails();
}
window.onhashchange = showTab;
showTab();
