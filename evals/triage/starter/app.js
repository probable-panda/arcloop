"use strict";

const byId = id => document.getElementById(id);
const search = byId("search");
const editor = byId("editor");
const title = byId("title");
const assignee = byId("assignee");
const saveError = byId("save-error");
const storageMessage = saveError.textContent;
const dates = new Intl.DateTimeFormat("en", { month: "short", day: "numeric", year: "numeric" });
let data;
let editingId = null;

function memberName(id) {
  if (id === null) return "Unassigned";
  return data.assignees.find(person => person.id === id)?.name ?? "Former member (" + id + ")";
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

function rowFor(issue) {
  const row = element("li", "grid row", "");
  const button = element("button", "issue", "");
  button.id = "issue-" + issue.id;
  button.type = "button";
  button.append(element("span", "number", "#" + issue.id), element("span", "", issue.title));
  button.addEventListener("click", () => openEditor(issue));

  const status = element("span", "badge " + issue.status, issue.status === "open" ? "Open" : "Closed");
  const person = element("span", "person", memberName(issue.assigneeId));
  const updated = element("time", "", dates.format(new Date(issue.updatedAt)));
  updated.dateTime = issue.updatedAt;
  row.append(button, status, person, updated);
  return row;
}

function render() {
  const matches = Issues.search(data.issues, search.value, byId("sort").value);
  byId("rows").replaceChildren(...matches.map(rowFor));
  byId("empty").hidden = matches.length > 0;
  byId("empty-message").textContent = search.value.trim() ? "No issues match your search" : "No issues yet";
  byId("clear").hidden = !search.value.trim();
  byId("count").textContent = matches.length + (matches.length === 1 ? " issue" : " issues");
}

function openEditor(issue) {
  editingId = issue?.id ?? null;
  byId("editor-title").textContent = issue ? "Edit issue #" + issue.id : "New issue";
  title.value = issue?.title ?? "";
  title.setCustomValidity("");
  byId("description").value = issue?.description ?? "";
  byId("status").value = issue?.status ?? "open";
  assignee.replaceChildren(new Option("Unassigned", ""));
  for (const person of data.assignees) assignee.add(new Option(person.name, person.id));
  const current = issue?.assigneeId;
  if (current && !data.assignees.some(person => person.id === current)) {
    assignee.add(new Option(memberName(current), current));
  }
  assignee.value = current ?? "";
  saveError.hidden = true;
  editor.showModal();
}

title.addEventListener("input", () => title.setCustomValidity(""));
byId("issue-form").addEventListener("submit", event => {
  event.preventDefault();
  if (!title.value.trim()) {
    title.setCustomValidity("Enter an issue title.");
    title.reportValidity();
    return;
  }
  try {
    data = Issues.save(localStorage, data, editingId, {
      title: title.value,
      description: byId("description").value,
      status: byId("status").value,
      assigneeId: assignee.value || null
    });
  } catch (error) {
    saveError.textContent = error instanceof RangeError ? error.message : storageMessage;
    saveError.hidden = false;
    return;
  }

  if (editingId === null) search.value = "";
  render();
  editor.close();
});

editor.addEventListener("close", () => {
  const opener = editingId === null ? byId("create") : byId("issue-" + editingId);
  (opener ?? search).focus();
});
byId("cancel").addEventListener("click", () => editor.close());
byId("create").addEventListener("click", () => openEditor());
search.addEventListener("input", render);
byId("sort").addEventListener("change", render);
byId("clear").addEventListener("click", () => {
  search.value = "";
  render();
  search.focus();
});
byId("retry").addEventListener("click", () => location.reload());

try {
  data = Issues.read(localStorage, legacyStore);
} catch {
  byId("create").disabled = true;
  byId("list").hidden = true;
  byId("load-error").hidden = false;
}
if (data) render();
