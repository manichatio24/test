import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import { createApp } from "../src/app.js";
import { _reset } from "../src/store.js";

beforeEach(() => {
  _reset();
});

// Start the app on an ephemeral port and return its base URL + a close fn.
async function withServer(run) {
  const server = createApp().listen(0);
  await new Promise((resolve) => server.once("listening", resolve));
  const { port } = server.address();
  const base = `http://127.0.0.1:${port}`;
  try {
    await run(base);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
}

test("health endpoint reports ok", async () => {
  await withServer(async (base) => {
    const res = await fetch(`${base}/api/health`);
    assert.equal(res.status, 200);
    assert.deepEqual(await res.json(), { status: "ok" });
  });
});

test("tasks start empty", async () => {
  await withServer(async (base) => {
    const res = await fetch(`${base}/api/tasks`);
    assert.equal(res.status, 200);
    assert.deepEqual(await res.json(), []);
  });
});

test("create, toggle, and delete a task end to end", async () => {
  await withServer(async (base) => {
    const created = await fetch(`${base}/api/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: "Write docs" }),
    });
    assert.equal(created.status, 201);
    const task = await created.json();
    assert.equal(task.title, "Write docs");
    assert.equal(task.done, false);

    const toggled = await fetch(`${base}/api/tasks/${task.id}/toggle`, {
      method: "POST",
    });
    assert.equal(toggled.status, 200);
    assert.equal((await toggled.json()).done, true);

    const removed = await fetch(`${base}/api/tasks/${task.id}`, {
      method: "DELETE",
    });
    assert.equal(removed.status, 204);

    const list = await (await fetch(`${base}/api/tasks`)).json();
    assert.deepEqual(list, []);
  });
});

test("rejects a task without a title", async () => {
  await withServer(async (base) => {
    const res = await fetch(`${base}/api/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: "   " }),
    });
    assert.equal(res.status, 400);
  });
});
