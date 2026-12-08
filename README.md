# Nexus EMS – Employee Management System

![CI](https://github.com/varadpatil72/NEXUS-EMS-Dev/actions/workflows/ci-cd.yml/badge.svg)
Streamlit + SQLite workforce portal (login/registration, employee CRUD, payroll dashboard).Default demo login: `admin` / `admin123`.

## Project layout

| Path | Purpose |
|------|---------|
| `ems.py` | Streamlit UI |
| `db.py` | SQLite data layer (no UI dependency, unit-tested) |
| `tests/` | pytest unit tests + Streamlit `AppTest` smoke tests |
| `Dockerfile`, `.dockerignore` | Multi-stage, non-root container image with healthcheck |
| `docker-compose.yml` | One-command run with a persistent data volume |
| `.github/workflows/ci.yml` | CI: lint → test (3.11 & 3.12) → Docker build + health smoke test |
| `.github/workflows/cd.yml` | CD: build, Trivy scan, push image to GitHub Container Registry |
| `.github/dependabot.yml` | Weekly dependency / base-image / action updates |
| `Makefile` | Shortcuts for common tasks |

## Run locally

```bash
pip install -r requirements-dev.txt
streamlit run ems.py        # http://localhost:8501
make test                   # pytest
make lint                   # flake8
```

## Run with Docker

```bash
docker compose up --build -d     # http://localhost:8501
docker compose down              # data stays in the nexus_data volume
docker compose down -v           # ...and this also deletes the data
```

Or without compose:

```bash
docker build -t nexus-ems .
docker run --rm -p 8501:8501 -v nexus_data:/data nexus-ems
```

The database path is set by `NEXUS_DB_PATH` (default `/data/nexus_india.db` in the container),
so employee records survive container restarts when `/data` is a volume.

## CI/CD pipeline (GitHub Actions)

**CI** (`ci.yml`) – runs on every pull request and push to `main`:
1. `lint` – flake8
2. `test` – pytest on Python 3.11 and 3.12 (matrix)
3. `docker` – builds the image, starts it, and polls Streamlit's `/_stcore/health` endpoint

**CD** (`cd.yml`) – runs on push to `main` and on `v*.*.*` tags:
builds the image, scans it with Trivy (fails on fixable CRITICAL CVEs), then pushes to
`ghcr.io/<owner>/<repo>` tagged `latest`, the commit SHA, and the semver version for tags.
It uses the built-in `GITHUB_TOKEN`, so no secrets need to be configured.

Pull a published image:

```bash
docker run -p 8501:8501 -v nexus_data:/data ghcr.io/<owner>/<repo>:latest
```

Release: `git tag v1.0.0 && git push origin v1.0.0`.

## DevOps practices applied

- **Containerization:** multi-stage build, slim base image, non-root user, healthcheck, volume for state, config via env vars.
- **Continuous integration:** automated lint, tests and container smoke test on every PR; dependency and Docker layer caching.
- **Continuous delivery:** versioned images published to a registry, with a vulnerability scan gate.
- **Automation & least privilege:** workflow `permissions` scoped per job; concurrency control cancels stale runs.
- **Dependency hygiene:** Dependabot for pip, Docker and Actions.
- **Reproducibility:** `.dockerignore`, `.gitignore`, version-bounded requirements, `Makefile`.

## Suggested next steps

- Move password hashing from plain SHA-256 to bcrypt/argon2 with salts.
- Replace the SQLite file with PostgreSQL (add a `db` service in compose) for multi-instance deployments.
- Add a deploy job (e.g. to a VM over SSH, Render, or Kubernetes) after the image push.
