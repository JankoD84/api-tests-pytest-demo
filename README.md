# api-tests-pytest-demo

[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor%20on%20GitHub-ea4aaa?style=flat-square&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/JankoD84)

A compact, production-style API test suite in **Python + pytest**, demonstrating real-world QA automation practice against a small demo API that behaves like real ones: auth, validation, ownership rules, idempotency and a slow endpoint.

```text
$ pytest -q
................................                         [100%]
32 passed in 2.3s
```

## What it covers

| Area | Examples | Marker |
|---|---|---|
| Smoke | `/health`, response time budget on `/products` | `smoke` |
| Contract | Every product and order validated against JSON Schemas in `tests/schemas/` | `contract` |
| Auth | Valid / wrong credentials, missing / invalid / wrong-scheme tokens | `auth` |
| Authorization | Another user's order answers **404, not 403**, so order ids can't be probed | `auth` |
| Validation | Quantity 0 and 11, missing fields, unknown product (404), out of stock (409) | `negative` |
| Idempotency | Same `Idempotency-Key` returns the same order; different keys create different orders | — |
| Resilience | Client timeout is enforced; slow endpoint stays within budget; out-of-range input rejected | — |

## Design choices

- **Real HTTP, not an in-process client.** The suite starts the API with uvicorn on a free port and talks to it over HTTP, the same way it would talk to staging.
- **Any environment via `BASE_URL`.** `BASE_URL=https://staging.example.com pytest` runs the same tests against another deployment.
- **No shared state between tests.** Each test that needs an order gets its own from the `new_order` fixture, so tests can run in any order or in parallel.
- **Contracts live in files.** JSON Schemas with `additionalProperties: false` catch both missing and unexpected fields.
- **Smoke first in CI.** If `-m smoke` fails, the full suite doesn't waste minutes.
- **Explicit timeouts everywhere.** A slow dependency fails a test in seconds instead of hanging the job.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q                 # everything
pytest -m smoke           # fast check
pytest -m "auth or negative"
BASE_URL=http://localhost:8000 pytest   # against a server you started yourself
```

### In containers

```bash
docker compose up --build --abort-on-container-exit --exit-code-from tests
```

The API and the tests run in separate containers. The test container waits for the API health check, then runs the full suite against `http://api:8000`, exactly as it would against a deployed environment.

The API itself (`app/main.py`) is ~120 lines of FastAPI. Run it on its own with `uvicorn app.main:app --reload` and open `/docs`.

## CI

`.github/workflows/ci.yml` has two jobs:

- **api-tests**: Python 3.11 and 3.12, smoke first, then the full suite with a JUnit report uploaded as an artifact.
- **docker**: builds the image and runs API and tests as separate containers with `docker compose`.

## About

Built by **Ján Ďuriš**, QA Automation Engineer (Playwright, Python, CI/CD). Part of a small set of open tools and demos: [flaky-playwright-lab](https://github.com/JankoD84/flaky-playwright-lab) · [release-ready](https://github.com/JankoD84/release-ready) · [gates-doctor](https://github.com/JankoD84/gates-doctor)

Need an API test suite like this for your service, or one you can trust in CI? Find me on [Upwork](https://www.upwork.com/freelancers/~0198692795e824559b) or [LinkedIn](https://www.linkedin.com/in/jduris).

MIT License.

## Support this project

If this project saves you time or helps improve your engineering workflows, consider supporting its continued development.

Your sponsorship helps fund:

- Open-source project maintenance and improvements.
- Documentation, testing, and reliability.
- Development infrastructure and equipment.
- New features and independent technical research.

Both monthly and one-time sponsorships are available.

[Become a GitHub Sponsor](https://github.com/sponsors/JankoD84) · [Learn more about my sponsorship campaign](https://janduris.vercel.app/sponsors)

Financial sponsorship is entirely optional. Bug reports, feedback, contributions, and sharing the project are also valuable ways to support this work.

Thank you for supporting independent open-source development.
