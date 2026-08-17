const form = document.getElementById("new-task-form");
const input = document.getElementById("task-input");
const list = document.getElementById("task-list");
const emptyState = document.getElementById("empty-state");

async function api(path, options) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok && res.status !== 204) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${res.status}`);
  }
  return res.status === 204 ? null : res.json();
}

function render(tasks) {
  list.innerHTML = "";
  emptyState.classList.toggle("hidden", tasks.length > 0);

  for (const task of tasks) {
    const li = document.createElement("li");
    li.className = `task-item${task.done ? " done" : ""}`;

    const title = document.createElement("span");
    title.className = "title";
    title.textContent = task.title;
    title.addEventListener("click", () => toggle(task.id));

    const del = document.createElement("button");
    del.setAttribute("aria-label", "Delete task");
    del.textContent = "\u00d7";
    del.addEventListener("click", () => remove(task.id));

    li.append(title, del);
    list.append(li);
  }
}

async function refresh() {
  render(await api("/api/tasks"));
}

async function toggle(id) {
  await api(`/api/tasks/${id}/toggle`, { method: "POST" });
  await refresh();
}

async function remove(id) {
  await api(`/api/tasks/${id}`, { method: "DELETE" });
  await refresh();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = input.value.trim();
  if (!title) return;
  await api("/api/tasks", { method: "POST", body: JSON.stringify({ title }) });
  input.value = "";
  await refresh();
});

refresh().catch((err) => console.error(err));
