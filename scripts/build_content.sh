#!/usr/bin/env bash
# Reconstruiește conținutul jocului după ce modifici content/*.py
# Rezultat: server/static/content.json și server/robo.json
set -euo pipefail
cd "$(dirname "$0")/../content"
[ -d node_modules/katex ] || npm install --no-audit --no-fund
python3 build_content.py
node validate.js
node mathml.js
python3 build_robo.py
python3 build_placement.py
