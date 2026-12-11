# Frontend — Vue 3 SPA

Vue 3 single-page application built with Vite. Communicates with the FastAPI backend through a single Axios instance. Served in production by Nginx inside a Docker container.

- **Framework:** Vue 3.4 (Composition API, `<script setup>` only)
- **Build tool:** Vite 5
- **State:** Pinia (auth store with `localStorage` persistence)
- **Routing:** Vue Router 4 (history mode, auth guard)
- **HTTP:** Axios (single instance at `src/services/api.js`)
- **Dev server:** http://localhost:5173
- **Production (Docker):** http://localhost:5173 → Nginx on port 80

---

## Prerequisites

| Tool    | Version | Check            |
| ------- | ------- | ---------------- |
| Node.js | 20+     | `node --version` |
| npm     | 9+      | `npm --version`  |

No global build tools are required beyond Node and npm.

---

## Option 1 — Run locally (dev server with HMR)

### 1. Configure the backend URL

Create `frontend/.env.local` (this file is gitignored and never committed):

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

This tells the Axios instance where the backend lives. If the backend is running in Docker, the value is the same — `http://localhost:8000` — because the Docker port is forwarded to your machine.

> The `VITE_` prefix is required for Vite to expose the variable to the browser bundle.

### 2. Install dependencies

```bash
# from project root — uses make
make front-install

# or manually
cd frontend
npm ci
```

Always use `npm ci`, not `npm install`, to get reproducible installs from `package-lock.json`.

### 3. Start the dev server

```bash
# from project root
make front-dev

# or manually
cd frontend
npm run dev
```

Vite starts on **http://localhost:5173** with hot module replacement. Every `.vue` or `.js` change reflects instantly without a full reload.

The dev server proxies `/api/*` requests to `http://localhost:8000` (configured in `vite.config.js`), so CORS is not an issue in development.

---

## Option 2 — Build for production

```bash
# from project root
make front-build      # outputs to frontend/dist/
make front-preview    # preview the dist/ bundle on :4173

# or manually
cd frontend
npm run build
npm run preview
```

The production build is a static bundle in `frontend/dist/`. In Docker, Nginx serves this bundle and proxies `/api/` to the backend container by service name.

---

## Option 3 — Run via Docker Compose (full stack)

See the root `INSTRUCTIONS.md` for full-stack instructions. To build and start only the frontend container:

```bash
# from project root
docker compose up --build frontend
```

The Nginx configuration in `frontend/nginx.conf` handles Vue Router history mode and backend proxying automatically.

---

## Environment variables

| Variable            | Where                       | Description                                                                                                                                                               |
| ------------------- | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `VITE_API_BASE_URL` | `frontend/.env.local` (dev) | Backend base URL seen by the browser. Set to `http://localhost:8000` for local dev. In Docker, Nginx handles routing — this variable is only used by the Vite dev server. |

Never put secrets or tokens in `VITE_*` variables — they are embedded in the browser bundle.

---

## Project layout

```
frontend/
├── Dockerfile               # node:20-alpine build → nginx:alpine serve (multi-stage)
├── nginx.conf               # Serves dist/, proxies /api/ → backend, handles Vue Router history mode
├── vite.config.js           # Plugins + dev proxy config
├── package.json
└── src/
    ├── main.js              # App bootstrap — registers router and Pinia
    ├── App.vue              # Root component with NavBar + <RouterView>
    ├── router/
    │   └── index.js         # Routes + beforeEach auth guard
    ├── stores/
    │   └── auth.js          # Pinia: token, user, role; login/logout
    ├── services/
    │   └── api.js           # Single Axios instance; JWT interceptor
    ├── views/               # One file per route
    │   ├── LoginView.vue
    │   ├── DashboardView.vue
    │   ├── ItemsView.vue
    │   ├── ItemDetailView.vue   # Traceability timeline + AI prediction card
    │   ├── ItemFormView.vue
    │   ├── LoansView.vue
    │   ├── LoanFormView.vue
    │   ├── ReturnFormView.vue
    │   ├── MovementsView.vue    # Tabbed: Entry / Withdrawal / Transfer
    │   ├── ReportsView.vue
    │   └── UsersView.vue
    └── components/
        ├── NavBar.vue
        ├── KpiCard.vue
        ├── DataTable.vue
        └── AlertBanner.vue
```

---

## Route reference

| Name          | Path                | View             | Auth               |
| ------------- | ------------------- | ---------------- | ------------------ |
| `login`       | `/login`            | `LoginView`      | Public             |
| `dashboard`   | `/`                 | `DashboardView`  | Required           |
| `items`       | `/items`            | `ItemsView`      | Required           |
| `item-detail` | `/items/:id`        | `ItemDetailView` | Required           |
| `item-create` | `/items/new`        | `ItemFormView`   | Required           |
| `item-edit`   | `/items/:id/edit`   | `ItemFormView`   | Required           |
| `loans`       | `/loans`            | `LoansView`      | Required           |
| `loan-create` | `/loans/new`        | `LoanFormView`   | Required           |
| `loan-return` | `/loans/:id/return` | `ReturnFormView` | Required           |
| `movements`   | `/movements`        | `MovementsView`  | Required           |
| `reports`     | `/reports`          | `ReportsView`    | Required           |
| `users`       | `/users`            | `UsersView`      | ADMINISTRADOR only |

---

## Conventions

- All components use `<script setup>`. The Options API is never used.
- All HTTP calls go through `src/services/api.js`. Never import Axios directly in a component.
- Every view that fetches data tracks `loading` and `error` refs and renders `<AlertBanner>` on error.
- Form validation runs client-side before submission; server errors surface through `AlertBanner` too.

---

## Troubleshooting

**Blank page after `npm run dev`**
Check the browser console for errors. The most common cause is a missing or wrong `VITE_API_BASE_URL` in `frontend/.env.local`.

**401 errors on every request**
Your JWT token has expired or is missing. Clear `localStorage` in the browser dev tools and log in again.

**`/api/` requests fail in dev (404 or CORS error)**
The backend is not running or is not on port 8000. Start it with `make back-dev` or `docker compose up backend`, then verify http://localhost:8000/docs responds.

**Vue Router direct URL access returns 404 (production / Docker)**
The Nginx `try_files` rule in `nginx.conf` handles this. If you see 404s, the custom `nginx.conf` was not copied into the image — rebuild with `docker compose up --build frontend`.

**`node_modules` out of sync after pulling changes**
Run `npm ci` (or `make front-install`) again after any `package.json` or `package-lock.json` change.
