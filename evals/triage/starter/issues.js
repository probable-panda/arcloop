const Issues = (() => {
  const key = "fieldwork.issues.v1";

  function validStore(data) {
    return data?.version === 1 && Array.isArray(data.assignees) &&
      data.assignees.every(p => typeof p?.id === "string" && p.id && typeof p.name === "string") &&
      Array.isArray(data.issues) && data.issues.every(issue =>
        Number.isSafeInteger(issue?.id) && issue.id > 0 &&
        typeof issue.title === "string" && typeof issue.description === "string" &&
        ["open", "closed"].includes(issue.status) &&
        (issue.assigneeId === null || typeof issue.assigneeId === "string") &&
        typeof issue.updatedAt === "string" && Number.isFinite(Date.parse(issue.updatedAt))) &&
      new Set(data.issues.map(issue => issue.id)).size === data.issues.length;
  }

  function read(storage, seed) {
    const raw = storage.getItem(key);
    const data = raw === null ? structuredClone(seed) : JSON.parse(raw);
    if (!validStore(data)) throw new Error("Unrecognized issue data.");
    if (raw === null) storage.setItem(key, JSON.stringify(data));
    return data;
  }

  function save(storage, data, id, fields) {
    const previous = data.issues.find(issue => issue.id === id);
    if (id !== null && !previous) throw new Error("Issue missing.");
    const { title, description, status, assigneeId } = fields;
    if (!title.trim() || !["open", "closed"].includes(status)) throw new Error("Invalid issue.");
    if (assigneeId !== null && assigneeId !== previous?.assigneeId &&
        !data.assignees.some(person => person.id === assigneeId)) {
      throw new Error("Invalid assignee.");
    }

    const issue = {
      ...previous,
      id: id ?? data.issues.reduce((max, row) => Math.max(max, row.id), 0) + 1,
      title: title.trim(),
      description,
      status,
      assigneeId,
      updatedAt: new Date().toISOString()
    };
    if (!Number.isSafeInteger(issue.id)) {
      throw new RangeError("No higher issue number is available. You can still edit existing issues.");
    }
    const issues = previous
      ? data.issues.map(row => row.id === id ? issue : row)
      : [...data.issues, issue];
    const next = { ...data, issues };
    // Publish changes to the UI only after a successful write.
    storage.setItem(key, JSON.stringify(next));
    return next;
  }

  function search(issues, query, sort) {
    const term = query.trim().toLowerCase();
    const matches = issues.filter(issue =>
      [issue.title, issue.description, "#" + issue.id].some(text => text.toLowerCase().includes(term))
    );
    return matches.sort((a, b) => {
      if (sort === "title") return a.title.localeCompare(b.title, "en") || a.id - b.id;
      const difference = Date.parse(a.updatedAt) - Date.parse(b.updatedAt) || a.id - b.id;
      return sort === "oldest" ? difference : -difference;
    });
  }

  return { key, read, save, search };
})();

if (typeof module !== "undefined") module.exports = Issues;
