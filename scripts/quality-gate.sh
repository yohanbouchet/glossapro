#!/usr/bin/env bash
# Fichier : scripts/quality-gate.sh
# Rôle : démarre un SonarQube temporaire, analyse le code de app/ et échoue
#        si la quality gate n'est pas respectée.
# Utilise : Docker, uv, curl, jq, et app/coverage.xml (créé par pytest).
# Utilisé par : le job « quality » du pipeline ; lancement local possible.
set -euo pipefail

# Version lisible + digest : l'empreinte garantit que l'image n'a pas changé.
# Copie officielle des images Docker chez AWS : Docker Hub limite le nombre
# de téléchargements et bloquait les machines de GitHub.
readonly SERVER_IMAGE="public.ecr.aws/docker/library/sonarqube:26.12.0.136340-community@sha256:823d10b1fb7b1524c9abd339f13caefbe52a5d1e26f5b3d436099b0aa7e941dc"
readonly NAME="sonarqube-quality-gate"
readonly PORT="${SONAR_PORT:-9000}"
readonly SERVER_URL="http://127.0.0.1:${PORT}"
readonly API="${SERVER_URL}/api"
readonly PROJECT="translation-service"
readonly GATE="whole-code"
readonly START_TIMEOUT_SECONDS=240

APP_DIR="$(cd "$(dirname "$0")/../app" && pwd)"
readonly APP_DIR
# Configuration de curl contenant le mot de passe : un fichier lisible par
# son seul propriétaire, car une ligne de commande est visible de tous.
WORK_DIR="$(mktemp --directory)"
readonly WORK_DIR
readonly CURL_CONFIG="$WORK_DIR/curl.conf"

# Appelée par « trap » à la fin du script, même en cas d'erreur.
# shellcheck disable=SC2329
cleanup() {
  docker rm --force "$NAME" >/dev/null 2>&1 || true
  rm -rf "$WORK_DIR"
}
trap cleanup EXIT

set_password() {
  printf 'user = "admin:%s"\n' "$1" >"$CURL_CONFIG"
}

post() {
  local path="$1"
  shift
  curl --silent --show-error --fail-with-body --config "$CURL_CONFIG" \
    --request POST "$API/$path" "$@"
}

get() {
  curl --silent --show-error --fail-with-body --config "$CURL_CONFIG" \
    "$API/$1"
}

if [[ ! -f "$APP_DIR/coverage.xml" ]]; then
  echo "coverage.xml is missing: run the unit tests first" >&2
  exit 1
fi

# 1. Démarrer le serveur. Le port n'est ouvert que sur la machine elle-même.
echo "Starting SonarQube..."
docker run --detach --name "$NAME" \
  --publish "127.0.0.1:${PORT}:9000" "$SERVER_IMAGE" >/dev/null

set_password "admin"
deadline=$((SECONDS + START_TIMEOUT_SECONDS))
until [[ "$(get system/status 2>/dev/null | jq -r .status)" == "UP" ]]; do
  if ((SECONDS > deadline)); then
    echo "SonarQube did not start in time" >&2
    docker logs --tail 30 "$NAME" >&2
    exit 1
  fi
  sleep 3
done

# 2. Remplacer le mot de passe par défaut par un mot de passe jetable.
new_password="Aa1!$(openssl rand -hex 24)"
post users/change_password --data-urlencode "login=admin" \
  --data-urlencode "previousPassword=admin" \
  --data-urlencode "password=$new_password"
set_password "$new_password"

# 3. Créer la quality gate. Seuils de « Sonar way », appliqués à TOUT le
#    code : la version d'origine ne juge que le code nouveau, et un serveur
#    qui vient de démarrer n'a pas de version précédente à comparer.
post qualitygates/create --data "name=$GATE" >/dev/null
add_condition() {
  post qualitygates/create_condition --data "gateName=$GATE" \
    --data "metric=$1" --data "op=$2" --data "error=$3" >/dev/null
}
add_condition violations GT 0
add_condition security_hotspots_reviewed LT 100
add_condition coverage LT 80
add_condition duplicated_lines_density GT 3

post projects/create --data "project=$PROJECT" --data "name=$PROJECT" \
  >/dev/null
post qualitygates/select --data "projectKey=$PROJECT" \
  --data "gateName=$GATE" >/dev/null

# 4. Analyser le code et attendre le verdict. Le token n'a que le droit
#    d'analyser ce projet, et il disparaît avec le serveur.
SONAR_TOKEN="$(post user_tokens/generate --data "name=scanner" \
  --data "type=PROJECT_ANALYSIS_TOKEN" --data "projectKey=$PROJECT" |
  jq -r .token)"
export SONAR_TOKEN
status=0
(
  cd "$APP_DIR"
  uv run --locked --only-group quality pysonar \
    "-Dsonar.host.url=$SERVER_URL" \
    "-Dsonar.projectKey=$PROJECT" \
    -Dsonar.sources=src -Dsonar.tests=tests \
    -Dsonar.python.version=3.14 \
    -Dsonar.python.coverage.reportPaths=coverage.xml \
    -Dsonar.coverage.exclusions=src/translation_service/gunicorn_conf.py \
    "-Dsonar.working.directory=$WORK_DIR/scanner" \
    -Dsonar.scm.disabled=true \
    -Dsonar.qualitygate.wait=true
) || status=$?

# 5. Résumer le résultat, lisible même quand le serveur a disparu : dans les
#    logs, et sur la page de l'exécution quand le script tourne sur GitHub.
gate="$(get "qualitygates/project_status?projectKey=$PROJECT")"
echo
echo "Quality gate conditions:"
jq -r '.projectStatus.conditions[] |
  "  \(.status)\t\(.metricKey): \(.actualValue) (limit \(.errorThreshold))"' \
  <<<"$gate"
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  jq -r '"### SonarQube quality gate: \(.projectStatus.status)", "",
    "| Metric | Result | Limit | Status |", "|---|---|---|---|",
    (.projectStatus.conditions[] |
      "| \(.metricKey) | \(.actualValue) | \(.errorThreshold) | \(.status) |")' \
    <<<"$gate" >>"$GITHUB_STEP_SUMMARY"
fi
echo "Issues to fix:"
get "issues/search?components=$PROJECT&resolved=false&ps=50" |
  jq -r '.issues[] |
    "  \(.component | split(":")[1]):\(.line // 1) \(.message)"'
exit "$status"
