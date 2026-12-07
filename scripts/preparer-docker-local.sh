#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export DOCKER_SECRETS_DIR="${DOCKER_SECRETS_DIR:-/var/lib/jenkins/deploy/docker-secrets}"
umask 077
mkdir -p "$DOCKER_SECRETS_DIR"
for name in db_password db_root_password; do
  if [ ! -s "$DOCKER_SECRETS_DIR/$name" ]; then
    openssl rand -hex 24 > "$DOCKER_SECRETS_DIR/$name"
    chmod 444 "$DOCKER_SECRETS_DIR/$name"
  fi
done
# Le compte non privilégié de l'image doit lire le secret monté par Compose.
# Le répertoire parent reste privé (0700) sur l'hôte.
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=/opt/aminedevops-tools/maven/bin:$PATH
cd backend
mvn clean package -DskipTests
cd ..
docker build -t studentmang-app .
docker compose up -d --build --wait --wait-timeout 300
docker compose ps
curl --fail http://127.0.0.1:8282/api/entreprise/all
