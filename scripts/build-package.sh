#!/usr/bin/env bash
# Fichier : scripts/build-package.sh
# Rôle : fabrique le paquet installé sur les serveurs : le service, TOUTES
#        ses dépendances et le schéma de la base, dans une seule archive ;
#        et, à côté, son empreinte et la liste de ses composants (SBOM).
# Utilise : uv, et le code de app/.
# Utilisé par : le job « build » du pipeline ; lancement local possible.
# Exemple : ./scripts/build-package.sh 1.2.0
set -euo pipefail

if [[ ! "${1:-}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "Usage: $0 MAJOR.MINOR.PATCH" >&2
  exit 1
fi
readonly VERSION="$1"
readonly NAME="translation-service"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
readonly ROOT

WORK_DIR="$(mktemp --directory)"
readonly WORK_DIR
trap 'rm -rf "$WORK_DIR"' EXIT
readonly PACKAGE_DIR="$WORK_DIR/package"
mkdir -p "$PACKAGE_DIR" "$ROOT/dist"

# On travaille sur une copie : écrire la version ne modifie pas le dépôt.
cp -r "$ROOT/app" "$WORK_DIR/app"
cd "$WORK_DIR/app"
uv version --quiet --no-sync "$VERSION"
uv build --quiet --wheel --no-create-gitignore \
  --out-dir "$PACKAGE_DIR/wheels"

# Liste des dépendances de production, avec l'empreinte de chacune.
uv export --quiet --frozen --no-dev --no-emit-project --no-header \
  --output-file "$PACKAGE_DIR/requirements.txt"

# Les dépendances voyagent dans le paquet : le serveur n'a pas besoin
# d'accéder à Internet, et installe exactement ce qui a été testé.
uv run --quiet --frozen --only-group release pip download --quiet \
  --require-hashes --only-binary=:all: \
  --python-version 3.14 --platform manylinux_2_28_x86_64 \
  --platform manylinux2014_x86_64 \
  --requirement "$PACKAGE_DIR/requirements.txt" \
  --dest "$PACKAGE_DIR/wheels"
cp database/schema.sql "$PACKAGE_DIR/"

# SBOM : liste des composants de cette version. Quand une faille est publiée,
# elle dit aussitôt si la version en production est touchée.
uv export --quiet --frozen --no-dev --format cyclonedx1.5 \
  --output-file "$ROOT/dist/$NAME-$VERSION.cdx.json" >/dev/null

cd "$ROOT/dist"
tar --create --gzip --file "$NAME-$VERSION.tar.gz" \
  --directory "$PACKAGE_DIR" .
sha256sum "$NAME-$VERSION.tar.gz" >"$NAME-$VERSION.tar.gz.sha256"
echo "dist/$NAME-$VERSION.tar.gz"
