#!/usr/bin/env bash
set -euo pipefail


GITLAB_URL="${GITLAB_URL:-}"
RUNNER_REG_TOKEN="${RUNNER_REG_TOKEN:-}"
RUNNER_NAME="${RUNNER_NAME:-deploy-runner}"
RUNNER_TAGS="${RUNNER_TAGS:-deploy-vm}"
RUN_UNTAGGED="${RUN_UNTAGGED:-false}"
LOCK_TO_PROJECT="${LOCK_TO_PROJECT:-true}"
OPEN_PORTS="${OPEN_PORTS:-true}"

if [[ -z "$GITLAB_URL" || -z "$RUNNER_REG_TOKEN" ]]; then
  echo "ERROR: GITLAB_URL and RUNNER_REG_TOKEN must be set in Vagrantfile." >&2
  exit 1
fi

echo "[1/6] Apt update & prereqs..."
sudo apt-get update -y
sudo apt-get install -y ca-certificates curl gnupg lsb-release ufw

echo "[2/6] Install Docker Engine + Compose plugin..."
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
sudo apt-get update -y
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker

echo "[3/6] Install GitLab Runner..."
curl -L https://packages.gitlab.com/install/repositories/runner/gitlab-runner/script.deb.sh | sudo bash
sudo apt-get install -y gitlab-runner
sudo systemctl enable --now gitlab-runner

echo "[4/6] Ensure runner can use Docker (group membership + service restart)..."
sudo usermod -aG docker gitlab-runner || true

sudo systemctl restart docker
sudo systemctl restart gitlab-runner

echo "[5/6] Register the runner (shell executor, with tag) — idempotent reset..."

sudo systemctl stop gitlab-runner

sudo gitlab-runner unregister --all-runners || true

sudo rm -f /etc/gitlab-runner/config.toml

sudo gitlab-runner register --non-interactive \
  --url "$GITLAB_URL" \
  --registration-token "$RUNNER_REG_TOKEN" \
  --executor "shell" \
  --description "$RUNNER_NAME" \
  --tag-list "$RUNNER_TAGS" \
  --run-untagged="$RUN_UNTAGGED" \
  --locked="$LOCK_TO_PROJECT"

sudo systemctl enable --now gitlab-runner

echo "[6/6] Open firewall ports (optional: $OPEN_PORTS)..."
if [[ "$OPEN_PORTS" == "true" ]]; then
  sudo ufw allow 22/tcp || true
  sudo ufw allow 5000/tcp || true
  sudo ufw allow 9090/tcp || true
  sudo ufw allow 3000/tcp || true
  echo "y" | sudo ufw enable || true
fi

echo "===== DONE ====="
echo "Docker: $(docker --version)"
echo "Compose: $(docker compose version)"
echo "Runner(s):"
sudo gitlab-runner list || true
echo "Tip: In GitLab UI, mark this runner as 'Protected' and make sure it has the tag: $RUNNER_TAGS"
