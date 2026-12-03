#!/usr/bin/env bash
# Verifică prin calcul toate răspunsurile din fișe, din joc și din problemele gemene.
set -euo pipefail
cd "$(dirname "$0")/../content"
python3 verify_a.py | tail -1
python3 verify_bc.py | tail -1
python3 verify_tw.py | tail -1
python3 verify_controls.py | tail -1
python3 build_placement.py | tail -1   # testul de engleză: structură și chei
python3 build_english.py | tail -1   # traseul de engleză: structură, răspunsuri, poziții
