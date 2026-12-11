#!/usr/bin/env bash
# Script de build Debian 13 (via Docker) et déploiement sur le VPS (34.29.208.55).
# NE COMPILE PAS sur le VPS (964 Mio RAM) pour éviter tout OOM.
#
# Usage :
#   VPS_HOST=toto@34.29.208.55 ./deploy/deploy_vps.sh

set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VPS_HOST="${VPS_HOST:-vps-gcp}"
REMOTE_DIR="/opt/planning-atelier"

MGMT_DIR="$(cd "${APP_DIR}/.." && pwd)"
echo "==> 1. Compilation Rust release compatible Debian 13 (glibc Trixie) via Docker..."
docker run --rm \
  -v "${HOME}/.cargo:/cargo-cache:Z" \
  -e CARGO_HOME=/cargo-cache \
  -v "${MGMT_DIR}:/mgmt:Z" \
  -w /mgmt/app_planning_rust \
  rust:1-trixie \
  cargo build --release --offline --target-dir /mgmt/app_planning_rust/target/debian13

BIN_PATH="${APP_DIR}/target/debian13/release/planning-atelier"
if [[ ! -f "${BIN_PATH}" ]]; then
  echo "[ERREUR] Binaire introuvable : ${BIN_PATH}" >&2
  exit 1
fi
ls -lh "${BIN_PATH}"

echo "==> 2. Préparation des répertoires sur ${VPS_HOST}..."
ssh "${VPS_HOST}" "sudo mkdir -p ${REMOTE_DIR}/data ${REMOTE_DIR}/config && sudo chown -R toto:toto ${REMOTE_DIR}"

echo "==> 3. Transfert du binaire et de la config initiale..."
scp "${BIN_PATH}" "${VPS_HOST}:${REMOTE_DIR}/planning-atelier.new"
scp "${APP_DIR}/../config_atelier.json" "${VPS_HOST}:${REMOTE_DIR}/config/config_atelier.json.seed"
scp "${APP_DIR}/deploy/planning-atelier.service" "${VPS_HOST}:/tmp/planning-atelier.service"

echo "==> 4. Activation du service systemd..."
ssh "${VPS_HOST}" bash -s <<'EOF'
set -euo pipefail
cd /opt/planning-atelier
if [[ ! -f config/config_atelier.json ]]; then
  cp config/config_atelier.json.seed config/config_atelier.json
fi
mv -f planning-atelier.new planning-atelier
chmod +x planning-atelier
if [[ ! -f .env ]]; then
  echo "[ACTION REQUISE] Créez /opt/planning-atelier/.env avant de démarrer le service !"
  exit 2
fi
sudo mv /tmp/planning-atelier.service /etc/systemd/system/planning-atelier.service
sudo systemctl daemon-reload
sudo systemctl enable planning-atelier
sudo systemctl restart planning-atelier
sleep 1
curl -fsS http://127.0.0.1:8085/healthz
echo ""
sudo systemctl status planning-atelier --no-pager -l
EOF

echo "==> Déploiement terminé. Pensez à vérifier /etc/caddy/Caddyfile avec deploy/Caddyfile.snippet."
