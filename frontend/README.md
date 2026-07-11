# IndicBridge — Frontend

React 19 + TypeScript + Tailwind CSS v4 single-page app for the IndicBridge translation platform. See the [root README](../README.md) for the full project overview, architecture, and API reference.

## Pages

Dashboard, Translate, Speech, OCR, Documents, Analytics, Benchmarks, History, Settings, About — one page per route under `src/pages/`, wired in `src/router/AppRouter.tsx`.

## Running locally

```bash
npm install
cp .env.example .env   # set VITE_API_BASE_URL if the backend isn't on localhost:8000
npm run dev
```

Requires the backend (`../backend`) running for any API-backed page to work — the Dashboard/Translate/etc. pages will show inline errors if it isn't reachable.

## Scripts

| Command | Purpose |
|---|---|
| `npm run dev` | Start the Vite dev server with HMR |
| `npm run build` | Type-check (`tsc -b`) then produce a production build in `dist/` |
| `npm run preview` | Serve the production build locally |
| `npm run lint` | Run Oxlint |

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Base URL the frontend calls for every API request (see `src/config/env.ts`) |

## Architecture

`src/services/` is the only layer that knows about HTTP and the backend's snake_case JSON — every service function maps its response to a camelCase TypeScript type in `src/types/`. `src/hooks/` wrap services with loading/error state for components to consume. `src/store/` holds Context providers for theme, settings, translation history (persisted to `localStorage`), and toast notifications. See the root README's "Frontend architecture" section for the full directory breakdown.
