# Changelog

## 1.0.0 — 2026-11-25
- Demo Shop API (FastAPI) with auth, validation, ownership rules, idempotency and a slow endpoint
- 32 pytest tests: smoke, contract (JSON Schema), auth, negative cases, idempotency, timeouts
- Runs against a local server by default or any environment via `BASE_URL`
- GitHub Actions: smoke first, then the full suite, JUnit report uploaded
- Dockerfile (non-root) and docker-compose: API and tests in separate containers, gated on a health check
