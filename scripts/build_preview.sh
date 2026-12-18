#!/usr/bin/env bash
# Builds the whole site as a preview: everything except what needs the nightly Gadi run, so the Monitor omits nightly results.
# Read the Docs runs this for pull request previews (see .readthedocs.yaml); you can run it too:
#     pip install -r requirements.txt && bash scripts/build_preview.sh && python3 -m http.server -d build/site
# Usage: scripts/build_preview.sh [output folder; default build/site]
set -euo pipefail
cd "$(dirname "$0")/.."
# MkDocs interprets relative paths from build/mkdocs.yml. Anchor them at the repository root.
OUT=${1:-build/site}
if [[ "$OUT" != /* ]]; then
  OUT="$PWD/$OUT"
fi
# MkDocs cleans its destination. Avoid cleaning an existing source directory such as scripts/.
if [[ -d "$OUT" && ! -f "$OUT/search/search_index.json" && -n "$(ls -A "$OUT")" ]]; then
  echo "Choose an empty output directory or a previous preview" >&2
  exit 1
fi
PY=python; command -v python >/dev/null || PY=python3

# the Experiments page of access-om3-configs (a template filled from experiments.yaml, with its filter script and styles),
# which the Evaluation Summary, the OM3 Monitor's filters and the Config Diff page are built from. CONFIGS_REF picks another
# branch or pull request (e.g. refs/pull/1923/head). Only Experiments.md is required, so older versions of the page still build.
C=https://raw.githubusercontent.com/ACCESS-NRI/access-om3-configs/${CONFIGS_REF:-main}/documentation/docs
curl -fsSL -o Experiments.md "$C/pages/Experiments.md"
for f in pages/experiments.yaml js/experiments-table.js css/experiments.css; do
  curl -fsSL -o "${f#*/}" "$C/$f" || { echo "no $f in access-om3-configs (${CONFIGS_REF:-main})"; rm -f "${f#*/}"; }
done
# the theme comes from access-om3-paper-1 (only the folders the site needs)
rm -rf theme
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/ACCESS-Community-Hub/access-om3-paper-1.git theme
git -C theme sparse-checkout set documentation/overrides documentation/docs/assets documentation/docs/css documentation/docs/fontello
mkdir -p content status
"$PY" scripts/build_site.py Experiments.md
"$PY" -m mkdocs build -f build/mkdocs.yml -d "$OUT"
