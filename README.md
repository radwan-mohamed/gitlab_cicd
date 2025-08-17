

# Final Project — Rad Counter 

Tiny Flask app with a counter (`/`) that wraps 0–9, a reset endpoint (`/reset`), and Prometheus metrics (`/metrics`).
Comes with tests, Docker, and a Prometheus + Grafana stack for local monitoring.

##  Project layout

```
final_project/
├─ app/
│  ├─ main.py              # Flask app (/, /reset, /metrics)
│  └─ templates/
│     └─ index.html
├─ tests/
│  ├─ conftest.py
│  └─ test_counter.py
├─ Dockerfile
├─ requirements.txt
└─ docker-compose.monitoring.yml   # Dev stack: app + Prometheus + Grafana
```

##  Run (local)

```bash
# 1) Install deps
pip install -r requirements.txt

# 2) Run the app
python app/main.py
# -> http://localhost:5000

# 3) Run tests (with coverage)
pytest -v --cov=app --cov-report=term-missing
```



---

##  Endpoints

| Path       | Method | What it does                   |
| ---------- | ------ | ------------------------------ |
| `/`        | GET    | Shows the counter (0–9, wraps) |
| `/reset`   | GET    | Resets next count to 0         |
| `/metrics` | GET    | Prometheus metrics exposition  |

---


##  Docker 

Build & run:

```bash
docker build -t rad-counter:local .
docker run --rm -p 5000:5000 rad-counter:local
# http://localhost:5000
```

---

##  Monitoring stack (Prometheus + Grafana)

This brings up your app, Prometheus, and Grafana for local dev.

```bash
docker compose -f docker-compose.monitoring.yml up --build
```

* App → [http://localhost:5000](http://localhost:5000)
* Metrics → [http://localhost:5000/metrics](http://localhost:5000/metrics)
* Prometheus → [http://localhost:9090](http://localhost:9090)
* Grafana → [http://localhost:3000](http://localhost:3000) (default admin/admin unless you changed it)


---

## 🚀 GitLab CI/CD

### Stages

```
test → build → push → deploy
```

* **test**: runs `pytest` + coverage, uploads reports.
* **build**: builds the Docker image.
* **push**: pushes to GitLab Container Registry (only on `main` or when you create a Git tag).
* **deploy**: manual placeholder (wire it to your server/K8s when ready).


You don’t need to set any registry secrets manually — GitLab injects:

```
CI_REGISTRY
CI_REGISTRY_IMAGE
CI_REGISTRY_USER
CI_REGISTRY_PASSWORD
```



---

##  Branch protection & approvals (optional but recommended)

* Protect `main`: **Settings → Repository → Protected branches**

  * Allowed to push: **No one**
  * Allowed to merge: **Maintainers** (or Devs+Maintainers)

* Require approvals: **Settings → Merge request approvals**

  * Minimum approvals: **1** (or more)
  * Prevent self-approval & reset on new push
  * (Optional) Require Code Owners

---

## Troubleshooting

* **Grafana empty**
  Add data source: Prometheus URL is `http://prometheus:9090` (that’s the service name inside compose). Then build panels using the queries above, or import a dashboard JSON.

* **Coverage flags fail locally**
  `pip install pytest-cov`.

---
