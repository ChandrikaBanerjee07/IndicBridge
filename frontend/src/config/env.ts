// Centralized access to build-time environment variables.
// Never read import.meta.env directly outside this file.
//
// VITE_API_BASE_URL is read at build time (Vite inlines import.meta.env.*
// into the production bundle), so it must be set as a build-time environment
// variable wherever the frontend is built — e.g. a Vercel project environment
// variable pointing at the deployed backend, ending in /api/v1. Never
// hardcode a production backend URL here.

export const env = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1',
} as const
