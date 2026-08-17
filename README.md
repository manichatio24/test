# test

A minimal **Task Board** web app used to demonstrate a working Cloud Agent development environment.

## Stack

- Node.js (>= 20) with [Express](https://expressjs.com/)
- Vanilla HTML/CSS/JS frontend served from `public/`
- In-memory task store (no database; state resets on restart)
- Tests via the built-in `node --test` runner

## Getting started

```bash
npm install        # install dependencies
npm start          # start the server on http://localhost:3000
npm run dev        # start with auto-reload (node --watch)
npm test           # run the test suite
```

Then open http://localhost:3000 and add, complete, or delete tasks.

## API

| Method   | Path                    | Description            |
| -------- | ----------------------- | ---------------------- |
| `GET`    | `/api/health`           | Health check           |
| `GET`    | `/api/tasks`            | List all tasks         |
| `POST`   | `/api/tasks`            | Create a task          |
| `POST`   | `/api/tasks/:id/toggle` | Toggle a task's status |
| `DELETE` | `/api/tasks/:id`        | Delete a task          |

## Project layout

```
src/         Express app, server entry point, and task store
public/      Static frontend (HTML/CSS/JS)
test/        Automated API tests
.cursor/     Cloud Agent environment configuration
```

## Cloud Agent environment

`.cursor/environment.json` configures the Cloud Agent environment:

- `install`: `npm ci` installs dependencies from the lockfile
- `terminals`: runs `npm run dev` so the dev server is live with logs visible
- `ports`: exposes `3000`
