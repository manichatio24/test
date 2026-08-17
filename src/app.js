import express from "express";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { listTasks, createTask, toggleTask, deleteTask } from "./store.js";

const __dirname = dirname(fileURLToPath(import.meta.url));

export function createApp() {
  const app = express();
  app.use(express.json());

  app.get("/api/health", (_req, res) => {
    res.json({ status: "ok" });
  });

  app.get("/api/tasks", (_req, res) => {
    res.json(listTasks());
  });

  app.post("/api/tasks", (req, res, next) => {
    try {
      const task = createTask(req.body?.title);
      res.status(201).json(task);
    } catch (err) {
      next(err);
    }
  });

  app.post("/api/tasks/:id/toggle", (req, res, next) => {
    try {
      const task = toggleTask(Number(req.params.id));
      res.json(task);
    } catch (err) {
      next(err);
    }
  });

  app.delete("/api/tasks/:id", (req, res, next) => {
    try {
      deleteTask(Number(req.params.id));
      res.status(204).end();
    } catch (err) {
      next(err);
    }
  });

  app.use(express.static(join(__dirname, "..", "public")));

  // eslint-disable-next-line no-unused-vars
  app.use((err, _req, res, _next) => {
    res.status(err.statusCode || 500).json({ error: err.message || "internal error" });
  });

  return app;
}
