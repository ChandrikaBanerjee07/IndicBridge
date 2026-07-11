#!/usr/bin/env bash
# Pushes backend/ to a Hugging Face Docker Space as that Space's repo root,
# without permanently duplicating backend source inside this repository.
#
# A Hugging Face Space is its own git remote, separate from GitHub, and its
# Dockerfile must live at the Space repo's root. Since this project's backend
# lives in backend/ (a subdirectory of a monorepo), this script builds a
# throwaway copy of just what the Space needs (app/, requirements.txt,
# Dockerfile, .dockerignore, plus this directory's Space-specific README.md)
# in a temp directory, commits it there, and pushes it to the Space remote.
# Nothing under that temp directory is committed to the IndicBridge GitHub
# repository.
#
# Usage:
#   1. Create the Space first (see deploy/huggingface/DEPLOY.md), SDK = Docker.
#   2. Run: bash deploy/huggingface/push-to-space.sh <space-git-url>
#      e.g.: bash deploy/huggingface/push-to-space.sh \
#              https://huggingface.co/spaces/<your-username>/indicbridge-backend
#
# Requires: git, and Hugging Face credentials already configured for git push
# (either `huggingface-cli login` beforehand, or you will be prompted for
# your HF username and a *write* access token as the password).

set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <huggingface-space-git-url>" >&2
  echo "Example: $0 https://huggingface.co/spaces/yourname/indicbridge-backend" >&2
  exit 1
fi

SPACE_URL="$1"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BACKEND_DIR="$REPO_ROOT/backend"
STAGING_DIR="$(mktemp -d)"

cleanup() {
  rm -rf "$STAGING_DIR"
}
trap cleanup EXIT

echo "Staging Space contents in $STAGING_DIR ..."

# Copy only what the Docker Space needs to build and run. Explicitly exclude
# secrets, local model cache, and dev-only artifacts — never the whole tree.
cp -r "$BACKEND_DIR/app" "$STAGING_DIR/app"
cp "$BACKEND_DIR/requirements.txt" "$STAGING_DIR/requirements.txt"
cp "$BACKEND_DIR/Dockerfile" "$STAGING_DIR/Dockerfile"
cp "$BACKEND_DIR/.dockerignore" "$STAGING_DIR/.dockerignore"

# Space-specific README.md (with the required SDK/app_port metadata) takes
# the place of the backend's own README (the backend has none of its own;
# the project root README.md documents the monorepo, not this Space).
cp "$REPO_ROOT/deploy/huggingface/README.md" "$STAGING_DIR/README.md"

# Defense in depth: guarantee no .env or downloaded model weights ever reach
# the staging directory, even if someone later changes what gets copied above.
find "$STAGING_DIR" -name ".env" -delete
rm -rf "$STAGING_DIR/app/models" "$STAGING_DIR/models"
find "$STAGING_DIR" -type d -name "__pycache__" -prune -exec rm -rf {} +

cd "$STAGING_DIR"
git init -q
git checkout -q -b main
git add -A
git commit -q -m "Deploy IndicBridge backend to Hugging Face Space"
git remote add space "$SPACE_URL"

echo ""
echo "Pushing to $SPACE_URL ..."
echo "If prompted for credentials: username = your HF username,"
echo "password = a Hugging Face access token with 'write' permission."
git push --force space main

echo ""
echo "Done. Set HF_TOKEN (and optionally MONGODB_URI, CORS_ORIGINS,"
echo "GOOGLE_TRANSLATE_API_KEY) as Space Secrets/Variables in the Space's"
echo "Settings tab, then check the Space's build logs."
