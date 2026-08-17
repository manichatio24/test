// Simple in-memory task store. Not persistent; state resets when the server restarts.
let nextId = 1;
const tasks = new Map();

export function listTasks() {
  return [...tasks.values()].sort((a, b) => a.id - b.id);
}

export function createTask(title) {
  const trimmed = typeof title === "string" ? title.trim() : "";
  if (!trimmed) {
    const err = new Error("title is required");
    err.statusCode = 400;
    throw err;
  }
  const task = { id: nextId++, title: trimmed, done: false };
  tasks.set(task.id, task);
  return task;
}

export function toggleTask(id) {
  const task = tasks.get(id);
  if (!task) {
    const err = new Error("task not found");
    err.statusCode = 404;
    throw err;
  }
  task.done = !task.done;
  return task;
}

export function deleteTask(id) {
  if (!tasks.has(id)) {
    const err = new Error("task not found");
    err.statusCode = 404;
    throw err;
  }
  tasks.delete(id);
}

// Test-only helper to reset state between tests.
export function _reset() {
  tasks.clear();
  nextId = 1;
}
