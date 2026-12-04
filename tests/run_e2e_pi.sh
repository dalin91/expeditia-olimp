#!/usr/bin/env bash
# Rulează testele cap-coadă pe Pi (fără Playwright instalat): pentru fiecare test pornește o instanță de TEST nouă,
# cu un folder de date gol (nou la fiecare rulare), pe portul 8099, și rulează testul într-un container Playwright.
#   bash tests/run_e2e_pi.sh                 # toate
#   bash tests/run_e2e_pi.sh test_etapa3_e2e.py
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TESTS="${*:-test_etapa3_e2e.py test_etapa2_e2e.py test_server_e2e.py test_placement_e2e.py test_etapa4_e2e.py test_engleza_e2e.py test_engleza_misiuni.py test_indicii_pe_punct.py test_engleza_a1_a3.py test_zilnic_e2e.py test_ghid_e2e.py test_parinte_insigne_e2e.py}"
fail=0
for t in $TESTS; do
  data="$(mktemp -d /tmp/olimp-test.XXXXXX)"
  seed="$ROOT/tests/seed_${t#test_}"   # unele teste au nevoie de date „din zilele trecute”
  [ -f "$seed" ] && DATA_DIR="$data" python3 "$seed" >/dev/null
  ( cd "$ROOT/server" && DATA_DIR="$data" PORT=8099 NTFY_URL=http://127.0.0.1:8097 NTFY_TOKEN=test APP_URL=http://x/ REMINDERS=0 WHISPER_URL=http://127.0.0.1:8178 \
      exec python3 server.py > "$data/server.log" 2>&1 ) &
  srv=$!
  for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -m1 http://127.0.0.1:8099/healthz >/dev/null && break; sleep 0.5; done
  echo "== $t"
  docker run --rm --network host --ipc=host -v "$ROOT:/w" -e OLIMP_URL=http://127.0.0.1:8099/ mcr.microsoft.com/playwright/python:v1.49.1-noble \
    sh -c "pip install -q playwright==1.49.1 >/dev/null 2>&1; python /w/tests/$t" 2>&1 | grep -E 'REZULTAT|FAIL|errors:|Error' || true
  kill "$srv" 2>/dev/null; wait "$srv" 2>/dev/null || true
done
