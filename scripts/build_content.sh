#!/usr/bin/env bash
# Reconstruiește conținutul jocului după ce modifici content/*.py
# Rezultat: server/static/content.json (public, fără răspunsuri), server/answers.json (doar pe server), server/robo.json
# Node lipsește pe Pi: dacă nu e instalat, pașii cu Node rulează într-un container node:22-alpine.
set -euo pipefail
cd "$(dirname "$0")/../content"
python3 build_content.py
if command -v node >/dev/null; then
  [ -d node_modules/katex ] || npm install --no-audit --no-fund
  node validate.js && node mathml.js
else
  docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/c" -w /c node:22-alpine \
    sh -c '[ -d node_modules/katex ] || npm install --no-audit --no-fund >/dev/null; node validate.js && node mathml.js'
fi
python3 split_content.py
python3 build_robo.py
python3 build_placement.py
python3 build_english.py
python3 build_audio.py    # ascultările de engleză (Piper, local; doar ce lipsește)
