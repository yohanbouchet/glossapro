#!/usr/bin/env bash
# Fichier : scripts/rollback-test.sh
# Rôle : prouve que le rollback fonctionne. On installe volontairement une
#        version défectueuse : Ansible doit la refuser, remettre la bonne
#        version, et garder les données.
# Utilise : le paquet donné en argument, déjà installé et en service.
# Utilisé par : le job « integration » du pipeline.
# Exemple : ./scripts/rollback-test.sh dist/translation-service-1.2.0.tar.gz
set -euo pipefail

if [[ ! -f "${1:-}" ]]; then
  echo "Usage: $0 PACKAGE" >&2
  exit 1
fi
PACKAGE="$(realpath "$1")"
readonly PACKAGE
readonly BROKEN_VERSION="99.0.0"
readonly URL="${SERVICE_URL:-http://127.0.0.1:8080}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
readonly ROOT

fail() {
  echo "ROLLBACK TEST FAILED: $1" >&2
  exit 1
}

# 1. État avant l'essai : une version en service et une donnée enregistrée.
version_before="$(curl --silent --fail "$URL/health" | jq -r .version)"
curl --silent --fail --output /dev/null "$URL/translations" \
  --json '{"source":"en","target":"fr","text":"rollback","translation":"ok"}'

# 2. Installer le même paquet sous un faux numéro : le service démarre, mais
#    annonce une autre version que prévu. Les smoke tests doivent le voir.
echo "Installing a faulty version ($BROKEN_VERSION)..."
if (cd "$ROOT/infrastructure" && uv run --locked ansible-playbook \
  --inventory "${INVENTORY:-inventories/integration}" playbooks/deploy.yml \
  --extra-vars "translation_version=$BROKEN_VERSION" \
  --extra-vars "translation_package=$PACKAGE"); then
  fail "the faulty version was accepted"
fi

# 3. La bonne version est-elle revenue, avec ses données ?
version_after="$(curl --silent --fail "$URL/health" | jq -r .version)"
[[ "$version_after" == "$version_before" ]] ||
  fail "expected $version_before, found $version_after"
[[ "$(readlink /opt/translation-service/current)" == *"/$version_before" ]] ||
  fail "the faulty version is still selected"
saved="$(curl --silent --fail \
  "$URL/translations?source=en&target=fr&text=rollback" | jq -r .translation)"
[[ "$saved" == "ok" ]] || fail "data was lost"

echo "Rollback OK: $version_before is back in service, data is intact."
