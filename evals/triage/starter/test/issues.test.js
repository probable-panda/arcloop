const test = require("node:test");
const assert = require("node:assert/strict");
const Issues = require("../issues.js");
const legacy = require("../fixtures/legacy.js");
const retired = require("../fixtures/retired.json");

function storage(seed) {
  const values = new Map();
  if (seed) values.set(Issues.key, JSON.stringify(seed));
  return {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); }
  };
}

test("loads the legacy store and preserves imported fields through editing and reopening", () => {
  const disk = storage(legacy);
  const data = Issues.read(disk, legacy);
  assert.equal(data.issues.length, 4);
  const [issue, ...rest] = data.issues;
  const edited = Issues.save(disk, data, issue.id, { ...issue, title: "New title", status: "closed" });
  const reopened = Issues.read(disk, legacy);
  assert.deepEqual(reopened, edited);
  assert.deepEqual(reopened.issues[0], {
    ...issue, title: "New title", status: "closed", updatedAt: edited.issues[0].updatedAt
  });
  assert.deepEqual(reopened.issues.slice(1), rest);
  assert.equal(reopened.workspace, legacy.workspace);
});

test("first launch seeds only an empty store and creation uses the next ID", () => {
  const disk = storage();
  const data = Issues.read(disk, legacy);
  assert.deepEqual(JSON.parse(disk.getItem(Issues.key)), legacy);
  Issues.save(disk, data, null, {
    title: "  Follow up  ", status: "open", description: "Check the CSV", assigneeId: null
  });
  const reopened = Issues.read(disk, legacy);
  assert.equal(reopened.issues.length, 5);
  assert.deepEqual(reopened.issues.slice(0, 4), legacy.issues);
  const created = reopened.issues.at(-1);
  assert.equal(created.id, 105);
  assert.equal(created.title, "Follow up");
  assert.equal(created.assigneeId, null);
  assert.ok(Number.isFinite(Date.parse(created.updatedAt)));
});

test("search matches title, description and ID without changing the stored order", () => {
  const data = structuredClone(legacy);
  const ids = query => Issues.search(data.issues, query, "newest").map(row => row.id);
  assert.deepEqual(ids("  InvOIcE "), [103]);
  assert.deepEqual(ids("CSV"), [102]);
  assert.deepEqual(ids("#104"), [104]);
  assert.deepEqual(ids("no such ticket"), []);
  assert.deepEqual(ids(""), [104, 103, 102, 101]);
  assert.deepEqual(data, legacy);
});

test("sorts by title and by time in either direction, including within search results", () => {
  const data = structuredClone(legacy);
  const ids = (order, query = "") => Issues.search(data.issues, query, order).map(row => row.id);
  assert.deepEqual(ids("title"), [101, 102, 104, 103]);
  assert.deepEqual(ids("oldest"), [101, 102, 103, 104]);
  assert.deepEqual(ids("oldest", "billing"), [101, 103]);
  assert.deepEqual(ids("newest", "billing"), [103, 101]);
  assert.deepEqual(data, legacy);
});

test("editing an issue keeps its retired assignee unless explicitly changed", () => {
  const disk = storage(retired);
  const data = Issues.read(disk, legacy);
  const issue = data.issues[0];
  assert.equal(issue.assigneeId, "mira");
  assert.ok(!data.assignees.some(person => person.id === "mira"));
  const saved = Issues.save(disk, data, issue.id, { ...issue, description: "Contacted customer" });
  assert.equal(Issues.read(disk, legacy).issues[0].assigneeId, "mira");
  Issues.save(disk, saved, issue.id, { ...saved.issues[0], assigneeId: "jo" });
  assert.equal(Issues.read(disk, legacy).issues[0].assigneeId, "jo");
});

test("bad titles and unknown new assignments leave storage untouched", () => {
  const disk = storage(legacy);
  const issue = legacy.issues[0];
  assert.throws(() => Issues.save(disk, legacy, null, { ...issue, title: "  " }), /Invalid issue/);
  assert.throws(() => Issues.save(disk, legacy, null, { ...issue, assigneeId: "gone" }), /Invalid assignee/);
  assert.deepEqual(Issues.read(disk, legacy), legacy);
});

test("unreadable or incompatible storage is never silently replaced", () => {
  const disk = storage();
  for (const value of ["{", "null", "{}", '{"version": 2}', '{"version": 1, "assignees": [], "issues": [null]}']) {
    disk.setItem(Issues.key, value);
    assert.throws(() => Issues.read(disk, legacy));
    assert.equal(disk.getItem(Issues.key), value);
  }
});

test("a failed write leaves the original issue intact and a retry can succeed", () => {
  const disk = storage(legacy);
  const data = Issues.read(disk, legacy);
  const fields = { ...data.issues[0], title: "Retry this edit" };
  const full = { setItem() { throw new Error("No space"); } };
  assert.throws(() => Issues.save(full, data, 104, fields), /No space/);
  assert.deepEqual(data, legacy);
  Issues.save(disk, data, 104, fields);
  assert.equal(Issues.read(disk, legacy).issues[0].title, fields.title);
});

test("an exhausted ID range cannot corrupt the store or block edits", () => {
  const seed = structuredClone(legacy);
  seed.issues[0].id = Number.MAX_SAFE_INTEGER;
  const disk = storage(seed);
  const data = Issues.read(disk, legacy);
  const before = disk.getItem(Issues.key);
  const issue = data.issues[0];
  assert.throws(() => Issues.save(disk, data, null, issue), RangeError);
  assert.equal(disk.getItem(Issues.key), before);
  assert.deepEqual(Issues.read(disk, legacy), seed);
  Issues.save(disk, data, issue.id, { ...issue, title: "Still editable" });
  assert.equal(Issues.read(disk, legacy).issues[0].title, "Still editable");
});
