

# Final Project — Rad Counter 

Tiny Flask app with a counter (`/`) that wraps 0–9, a reset endpoint (`/reset`), and Prometheus metrics (`/metrics`).
Comes with tests, Docker, and a Prometheus + Grafana stack for local monitoring.

---
## Project Overview

**Final Project — Rad Counter** is a tiny Flask service with a rolling counter and Prometheus metrics, shipped with tests, Docker, and a ready-to-use monitoring stack (Prometheus + Grafana). The repo includes a full CI/CD flow and demonstrates **two runner types**:

- **Docker-in-Docker (shared runner) — for build/push**
  - Jobs: `build_image`, `push_image`
  - Runs in `docker:…` with a `docker:dind` service
  - Builds the app image and pushes it to **Docker Hub**
  - Uses job-scoped `DOCKER_HOST=tcp://docker:2375` (not global) to avoid leaking into other stages

- **Self-managed shell runner (VMware + Vagrant) — for deploy**
  - Job: `deploy_review` (manual)
  - Runs directly on a VM you control (provisioned via Vagrant + VMware)
  - Talks to the **local** Docker socket (`DOCKER_HOST=unix:///var/run/docker.sock`)
  - Pulls the image from Docker Hub and brings up the stack with  
    `docker-compose.monitoring.yml` (App, Prometheus, Grafana)
  - Tagged **`deploy-vm`** and marked **Protected** to run on protected branches like `main`

**Pipeline:** `test → build → push → deploy`  
- `test`: pytest + coverage (threshold 90%), publishes JUnit & coverage reports  
- `build/push`: containerize and publish the image (`docker.io/$DOCKERHUB_USERNAME/$CI_PROJECT_NAME:<tag>`; `:latest` on `main`)  
- `deploy`: pulls the published image (`APP_IMAGE`) and runs `docker compose` on the self-hosted runner

**Environment URL:** set via `DEPLOY_HOST` CI variable (e.g., `http://$DEPLOY_HOST:5000`).  
**Compose:** ensure `app` uses `image: ${APP_IMAGE}` so deploy pulls, not builds.  
**Runner files:** see [`Gitlab_runner_selfmanged/`](Gitlab_runner_selfmanged/) → [`Vagrantfile`](Gitlab_runner_selfmanged/Vagrantfile), [`provision.sh`](Gitlab_runner_selfmanged/provision.sh).

---

##  Project layout

```
final_project/
├─ app/
│ ├─ main.py # Flask app (/, /reset, /metrics)
│ └─ templates/
│ └─ index.html
├─ tests/
│ ├─ conftest.py
│ └─ test_counter.py
├─ GrafanaDashboard/  
│ └─ (dashboard files)
├─ prometheus/
│ └─ prometheus.yml 
├─ Gitlab_runner_selfmanged/ 
│ ├─ Vagrantfile
│ └─ provision.sh
├─ docker-compose.monitoring.yml 
├─ Dockerfile
├─ requirements.txt
├─ .gitlab-ci.yml 
└─ README.md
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
* **deploy**: manual placeholder (shell runner on your VM): pulls the image and runs docker compose using `docker-compose.monitoring.yml`.


You don’t need to set any registry secrets manually — GitLab injects:

```
CI_REGISTRY
CI_REGISTRY_IMAGE
CI_REGISTRY_USER
CI_REGISTRY_PASSWORD
```
### GitLab CI/CD variables (Project → Settings → CI/CD → Variables)

Create these variables (mask/protect where sensible):

| Key                  | Value / Notes                                     |
| -------------------- | ------------------------------------------------- |
| `DOCKERHUB_USERNAME` | Your Docker Hub username                          |
| `DOCKERHUB_TOKEN`    | Docker Hub access token                           |
| `DEPLOY_HOST`        | IP/DNS of your runner VM (e.g. `192.168.188.155`) |
| `COMPOSE_FILE`       | `docker-compose.monitoring.yml`                   |


---
### Ensure the compose uses the pushed image
---


## Self-hosted GitLab Runner (VMware + Vagrant)

Use a small Ubuntu VM that runs the **shell** executor and has Docker installed. The VM will execute the **deploy** job.

In **GitLab → Settings → CI/CD → Runners**:

* Find **deploy-runner**, edit and set:

  * **Tags**: `deploy-vm`
  * **Protected**: **ON** (so it can run on `main`)
  * **Active**: **ON**
  *  **Locked to current project**: **ON**

---

## How to deploy

1. Push to **main** (or create a Git **tag**) → the pipeline runs: **test → build → push**.
2. In the pipeline, click **Play** on **`deploy_review`**.
3. Open:

   * **App** → `http://<VM-IP>:5000`
   * **Prometheus** → `http://<VM-IP>:9090`
   * **Grafana** → `http://<VM-IP>:3000`

> Set `DEPLOY_HOST` (CI/CD variable) to the VM IP so the GitLab **Environment URL** works.

---

## Gitlab\_runner\_selfmanged

Folder structure:

```
Gitlab_runner_selfmanged/
├─ Vagrantfile
└─ provision.sh
```

## GitLab Runner (self-managed) files

Folder: [Gitlab_runner_selfmanged/](Gitlab_runner_selfmanged/)

- [`Vagrantfile`](Gitlab_runner_selfmanged/Vagrantfile)
- [`provision.sh`](Gitlab_runner_selfmanged/provision.sh)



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
