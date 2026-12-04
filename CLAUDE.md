# Expediția Olimp — context pentru Claude Code

## Ce este
Pregătire la matematică pentru **Robert** (11 ani, clasa a V-a, București), pentru **olimpiadă** (etapa pe școală ~mijlocul lui februarie 2027, etapa pe sectoare ~începutul lui martie 2027) și pentru **Concursul „Nicolae Popescu”** (~mijlocul lui ianuarie 2027; ediția 2026 a fost pe 17 ianuarie). Datele 2027 sunt estimate după 2026 — de confirmat la școală/ISMB.
Utilizatorul este părintele. **Toată interfața și toate textele sunt în limba română** (cu diacritice ș, ț cu virgulă).

Proiectul are trei părți:
1. **Fișe PDF** (`worksheets/pdf/`): 28 de fișe de câte 60 de minute (3 probleme × 7 puncte), cu soluții și barem separate în `worksheets/pdf/Solutii/`. Planul: 14 săptămâni, 30 nov 2026 – 6 mar 2027, 2 fișe/săptămână. Fișele 14 și 27 sunt simulări de 3 ore pe subiecte reale; 20 și 21 sunt grile.
2. **Jocul „Expediția Olimp”** (`server/static/index.html`): aplicație web instalabilă pe iPhone (PWA, „Adaugă pe ecranul principal”). Hartă cu 14 planete, 26 de misiuni (fișele), 3 stații finale cu subiecte reale (NP 2026, olimpiada București 2026 etapa pe școală, etapa pe sectoare 2026).
3. **Serverul** (`server/`): Python standard (fără dependențe), SQLite, rulează în Docker pe serverul de acasă (Raspberry Pi 5 / Linux), acces din LAN și prin Tailscale.

## Plan de dezvoltare → `docs/PLAN.md`
Toate schimbările viitoare sunt în [`docs/PLAN.md`](docs/PLAN.md) (versiunea de lucru a planului). Reguli pentru implementare:
- Se lucrează **pe etape, în ordinea din secțiunea „Etape propuse”**. O etapă se încheie doar cu teste trecute (`scripts/verify_answers.sh`, `tests/test_server_e2e.py` pe o instanță de test) și cu actualizarea secțiunii „Stare” de mai jos.
- **Jocul trebuie să se comporte exact ca acum** pentru Robert când se mută verificarea pe server (etapa 2): aceleași mesaje, aceleași stele, același flux.
- Toate valorile de recompensă (cristale) și orele de notificare sunt **setări din zona de părinte**, nu constante în cod. Cristalele au un **jurnal** pe server (câștig/cheltuială + motiv), ca să se poată recalcula.
- Motorul se separă de conținut (etapa 6): matematica devine primul pachet, engleza al doilea. Nu se construiește nimic pentru alte materii până nu se cere.
- Totul rulează local (Pi 5: aplicația, ntfy existent, Piper; Dell Wyse: Whisper, opțional Ollama). API-ul Anthropic doar opțional, cu cheie în `.env`.
- Înainte de etapa de engleză: **research-ul de conținut** (Cambridge A2 Key/B1/B2, programa clasei a V-a, manualul lui Robert, cărțile părintelui) este prioritatea numărul unu și se face împreună cu părintele.
- Întrebările deschise sunt în „De decis la calculator”; nu le ghici, întreabă părintele.

## Reguli de joc (implementate, nu le schimba fără cerere)
- **Indiciile sunt pe punct** (din 4 dec 2026, decizia părintelui): fiecare punct (a, b, c) are indiciile lui, de obicei 2 (`content/hint_units.py`; problemele cu un singur punct păstrează cele 3 indicii din `meta.py`), cu butonul și „Întreabă-l pe Robo” sub ultimul subpunct al punctului. Ajutorul costă **doar la punctul lui**: stele 3 fără ajutor (aurii), 2 cu un ajutor, 1 cu două sau mai multe (argintii); Robo la un punct = un ajutor, o singură dată. Steaua probei = media punctelor, afișată amestecat (aurii din punctele fără ajutor, argintii din cele cu ajutor). În progres: `p.hu` (indicii pe punct), `p.au` (Robo pe punct), `p.solAidU`; `p.h` / `p.ai` rămân totaluri (progresul vechi fără punct contează pentru toată proba).
- **Soluția se deschide pe fiecare punct** (a, b, c; o problemă fără puncte are un singur buton „Soluția”). Dacă deschide soluția unui punct înainte să-l termine, doar părțile acelui punct nu mai primesc stele.
- **Problema geamănă se dă doar pentru punctele deschise**: soluția unui punct nerezolvat → geamăna acelui punct; **ultimul indiciu al unui punct** nerezolvat → geamăna acelui punct. Enunțul gemenei se vede întreg, dar se răspunde doar la punctele corespunzătoare (`TWMAP` în `content/twins.py` pentru gemenele ale căror puncte nu corespund literă cu literă). Stelele se recuperează (argintii) doar dacă o rezolvă singur; misiunea nu se încheie până nu termină/renunță la geamănă.
- **Verificarea e pe server**: telefonul trimite răspunsul, serverul spune corect/greșit cu aceleași mesaje ca înainte. Fără legătură, răspunsul se păstrează și se verifică singur când revine legătura.
- **Grilele** dau rezultatul și explicația după fiecare întrebare („Verifică”); răspunsul nu se mai poate schimba după verificare.
- Soluția văzută DUPĂ ce a rezolvat totul nu e penalizată; la demonstrații soluția e necesară pentru autoevaluare.
- Medalia **SOLO** = misiune fără niciun ajutor. Robo (AI) folosit → stele argintii.
- **Demonstrațiile** („arătați că…”, etapa 3): Robert scrie pe foaie cu toți pașii → **pasul de control** (rezultatul-cheie, verificat de server; `content/controls.py`) → corect = **1★ imediat** → **poză cu foaia** (sau „fără poză”) → soluția → autoevaluarea, care e doar o **propunere** → părintele validează din zona Părinte: **Complet 3★ / Jumătate 2★ / Nimic** (rămâne doar steaua pasului de control) + bifa **„Lipsesc pași”** (mesaj pentru Robert). Până la validare misiunea poate fi terminată („așteaptă confirmarea părintelui”). Soluția deschisă înaintea pasului de control = ajutor (geamănă pentru acel punct, pasul de control pierdut).
- **Pașii pe foaie**: mesajul „ca la concurs, se punctează și rezolvările parțiale; scrie toți pașii” apare la începutul misiunii, la fiecare demonstrație, deasupra soluțiilor și în nota părintelui.

## Structura
```
server/            # ce intră în containerul Docker
  server.py        # HTTP + API + SQLite + backup zilnic + Robo opțional
  Dockerfile, docker-compose.yml, .env.example, INSTALL.md (instrucțiuni pentru părinte)
  robo.json        # GENERAT: enunțuri/indicii/soluții în text, doar pentru promptul lui Robo
  placement_en.json # GENERAT: testul de plasare la engleză, CU chei (serverul le scoate înainte să trimită itemii)
  static/          # jocul: index.html (sursa principală a aplicației), content.json (GENERAT), manifest, sw.js, icons/, fonts/
    placement/index.html  # testul de plasare la engleză (copil) + rezultatele (#parinte)
content/           # SURSA conținutului (probleme, indicii, răspunsuri)
  data_a.py data_b.py data_c.py   # fișele 1–28: enunțuri + soluții (LaTeX)
  meta.py          # indicii (3/problemă) + tipurile de răspuns verificabile + stațiile finale (BOSSES)
  twins.py         # 70 de probleme gemene (+ TWMAP)
  hint_units.py    # indiciile PE PUNCT pentru problemele cu mai multe puncte (56)
  controls.py      # pașii de control ai celor 68 de demonstrații (etapa 3)
  build_content.py → content.latex.json → mathml.js (MathML pre-randat) → content.full.json
  split_content.py → server/static/content.json (PUBLIC, fără răspunsuri) + server/answers.json (doar pe server)
  build_robo.py    → server/robo.json
  english_b1.py (+ _c2: 5–8, _c3: 9–12)  # traseul de engleză B1→B2 (misiuni originale, format B1 Preliminary) → build_english.py → english.json + english_answers.json + audio_manifest.json → build_audio.py (Piper) → server/static/audio/
  english_reference.py # „Gramatica pe scurt” (timpuri, verbe neregulate) + ajutorul la vorbire (expresii, partener)
  placement_en.py  # SURSA testului de engleză (50 de itemi originali, Movers→B2 First, scrieri, grile)
  build_placement.py → validează și scrie server/placement_en.json
  verify_a.py verify_bc.py verify_tw.py verify_controls.py   # verifică PRIN CALCUL toate răspunsurile și pașii de control
worksheets/        # build.py (LaTeX → PDF) + pdf/ (fișele gata de printat)
scripts/           # build_content.sh, verify_answers.sh
tests/             # DOAR pe o instanță de test cu DATA_DIR gol:
  test_server_e2e.py    # fluxul de bază (Playwright)
  test_etapa2_e2e.py    # etapa 2: verificare pe server, soluție/geamănă pe puncte, offline, grile (cu aserțiuni)
  test_check_parity.py  # verificarea din Python = vechea verificare din JS (legacy_check.js) pe ~8 700 de cazuri
  test_etapa3_e2e.py    # etapa 3: pas de control, poză, validare, notificări (server ntfy fals pe :8097)
  test_etapa4_e2e.py    # etapa 4: cristale (sume exacte, reguli, recompense, obiectiv)
  test_week.py          # etapa 4: săptămâna și mementourile (fără browser)
  test_engleza_e2e.py   # etapa 7: traseul de engleză
  test_engleza_misiuni.py # toate misiunile de engleză (răspunsuri, fișiere, mini-teste)
  test_imbunatatiri.py  # îmbunătățirile 1–7 (fără browser)
  test_robo.py          # Robo cu Claude: model, plafon lunar, limita din Console (API fals, fără browser)
  test_robo_openrouter.py # Robo prin OpenRouter, model gratuit (OpenRouter fals)
  test_caiet_zilnic.py  # caietul de greșeli și „10 pe zi” (fără browser, ceas mutat)
  test_ghid_e2e.py      # ghidul exploratorului (/ghid/)
  test_parinte_insigne_e2e.py # zona Părinte după reîmprospătare, insignele, felicitarea
  test_zilnic_e2e.py    # „10 pe zi” în browser (+ seed_zilnic_e2e.py: date de ieri)
  test_engleza_a1_a3.py # explicația după răspuns, vorbirea cu partener, „Gramatica pe scurt”
  test_indicii_pe_punct.py # indiciile pe punct: butoane, stele aurii/argintii, cristale 1 / 0,5 / 0,25, geamăna pe punct
  test_placement_e2e.py  # testul de engleză
  run_e2e_pi.sh         # pe Pi: rulează testele e2e, fiecare pe o instanță nouă (Playwright în Docker)
tools/             # make_icons.py (regenerează iconițele)
legacy/claude-artifact/index.html   # versiunea veche din Claude (salvare în contul Claude); nu se mai folosește
```

## Fluxuri de lucru
- **Modifici o problemă/indiciu/răspuns**: editezi `content/*.py` → `scripts/build_content.sh` (pe Pi nu există Node: pașii cu Node rulează automat în `node:22-alpine`) → `scripts/verify_answers.sh` (adaugă verificarea noului răspuns în scriptul potrivit) → `python3 tests/test_check_parity.py` → rebuild container. `split_content.py` oprește build-ul dacă vreun răspuns ar ajunge în `content.json`.
- **Teste pe Pi** (fără Playwright instalat): pornești o instanță de test (`cd server && DATA_DIR=<dir gol> PORT=8099 python3 server.py`), apoi `docker run --rm --network host -v "$PWD:/w:ro" -e OLIMP_URL=http://127.0.0.1:8099/ mcr.microsoft.com/playwright/python:v1.49.1-noble sh -c 'pip install -q playwright==1.49.1; python /w/tests/test_etapa2_e2e.py'`.
- **Modifici testul de engleză**: editezi `content/placement_en.py` → `python3 content/build_placement.py` (validează: 10 itemi/nivel, chei valide, poziții variate) → rebuild container. Itemii sunt originali, scriși după formatul public Cambridge; nu se copiază din teste oficiale sau culegeri.
- **Regenerezi PDF-urile**: `cd worksheets && python3 build.py pdf data_a data_b data_c` (cere `pdflatex`, pachetele `enumitem`, `tabularx`, `fancyhdr`, `lmodern`).
- **Rulezi local fără Docker**: `cd server && DATA_DIR=/tmp/olimp-test PORT=8099 python3 server.py`, apoi `OLIMP_URL=http://localhost:8099/ python3 tests/test_server_e2e.py` (cere `pip install playwright && playwright install chromium`).
- **Formulele** sunt MathML pre-randat (nu există bibliotecă de matematică în pagină). Notația cu bară $\overline{abc}$ este randată ca `<span class="ovl">` (MathML-ul nu o întindea corect). Formulele inline lungi sunt tăiate la = / + / · ca să încapă pe telefon.

## API (server.py)
| Metodă | Cale | Auth | Rol |
| --- | --- | --- | --- |
| GET | /api/state | — | setup?, settings {name, unlockAll}, progress {m}, robo activ? |
| POST | /api/setup | — | doar la prima pornire: {password, name} → token |
| POST | /api/login | — | {password} → token (5 greșeli → blocare 60 s) |
| PUT | /api/progress | — | {progress:{m}} — salvează progresul copilului |
| PUT | /api/settings | părinte | {name?, unlockAll?} |
| DELETE | /api/progress | părinte | resetare (face backup înainte) |
| POST | /api/password | părinte | {old, new} |
| GET | /api/export | părinte | copie JSON |
| POST | /api/robo | — | {key, pi, h, q}; promptul se construiește pe server din robo.json; limită/oră |
| POST | /api/check | — | {key, pi, sc:'o'/'t', j, val} → {ok, msg}; singura sursă de „corect” (tabela `checks`) |
| POST | /api/solution | — | {key, pi, sc, u, us?} → {html, answers}; soluția unui punct (sau a punctelor gemenei) + răspunsurile corecte ale lui |
| POST | /api/twin | — | {key, pi} → {html, parts, map}; geamăna fără răspunsuri |
| POST | /api/grid | — | {key, i, k} → {ok, k, a, why}; definitiv după prima verificare |
| POST | /api/reset-mission | părinte | {key}; golește evidența unei misiuni (folosit la „Resetează grila”) |
| POST | /api/check (sc 'oc'/'tc') | — | pasul de control al demonstrației j (problemă / geamănă) |
| POST | /api/proof | — | {key, pi, sc, j, self, photo: dataURL JPEG\|null} → demonstrația trimisă spre validare (poza în `/data/photos`, 60 de zile) |
| GET | /api/proofs | părinte | demonstrațiile de validat + cele validate în ultimele 7 zile (pas de control, propunerea lui Robert, barem) |
| GET | /api/photo?key&pi&sc&j | părinte | poza foii |
| POST | /api/grade | părinte | {key, pi, sc, j, grade: 3\|2\|0, miss} → nota (tabela `proofs`); notificare pentru copil |
`GET /api/state` întoarce și `cv` (versiunea lui answers.json; telefonul își golește copia locală de soluții/gemene când se schimbă). La `PUT /api/progress` serverul **înlocuiește** orice `ok` cu ce a verificat el (`sanitize_progress`). Tabela `events` e jurnalul de verificări / soluții / gemene deschise (`parent=1` când e părintele) — baza pentru cristale (etapa 4) și recapitulare (etapa 5). Migrarea `migrate_v2` (o singură dată, flag `migrated_v2` în kv) preia „corect”-urile din progresul vechi.
| GET | /api/placement/test | — | itemii testului de engleză FĂRĂ răspunsuri |
| POST | /api/placement/start | — | {about, voice} → {id, expect}; maximum 40 de teste salvate |
| GET | /api/placement/status?id= | — | {expect, writingTask, finished} — pentru reluare |
| POST | /api/placement/block | — | {id, level, answers, skipped, secs} → serverul notează; ≥70% → nivelul următor, altfel scrierea; un nivel trimis nu se reface |
| POST | /api/placement/writing | — | {id, text, skipped, secs} → test terminat |
| GET | /api/placement | părinte | toate testele + rezumat (nivel estimat, pe abilități) + banca cu chei |
| POST | /api/placement/review | părinte | {id, writing:{c,o,l,note}, speaking:{f,a,v,note}} (0–5) |
| DELETE | /api/placement?id= | părinte | șterge un test |
Parola: PBKDF2-SHA256 200k. Sesiuni de părinte: 12 h. Date: volumul Docker `olimp-data` → `/data/olimp.db`, backup zilnic în `/data/backups` (30 de zile).
CLI: `python server.py reset-password` | `python server.py backup`.

## Stare la predare (3 dec 2026)
Verificat în sesiunea cloud:
- toate răspunsurile (fișe, joc, 70 de gemene) — prin calcul (`scripts/verify_answers.sh` → ALL OK);
- toate cele 2162 de formule se randează; nicio pagină nu depășește lățimea de 360 px;
- server rulat direct cu Python: prima pornire, salvare, redeschidere într-un browser nou (progresul vine de pe server), login greșit/corect, endpoint-urile de părinte refuză fără token (401), setup repetat refuzat (409), backup, reset-password, Robo cu răspuns simulat, limita pe oră.

## Instalarea pe Pi 5 (etapa 1, 3 dec 2026)
Verificat pe Pi 5:
1. `docker compose up -d --build` din `server/` → imaginea arm64 se construiește; containerul `expeditia-olimp` e `healthy`; `/data`, `olimp.db`, `backups/` aparțin uid 10001.
2. Prima pornire făcută de părinte din browser (numele „Robert” + parola).
3. `scripts/verify_answers.sh` → ALL OK; `tests/test_server_e2e.py` trecut pe o instanță de test separată (container temporar pe :8099, șters după).
4. Adrese:
   - LAN: `http://192.168.0.100:8080`; `olimp.lab` (proxy host 18 în Nginx Proxy Manager) face din 4 dec 2026 **redirect 301 la `https://pi5-1.tail813aa2.ts.net:8443`** (microfonul și instalarea pe ecran cer HTTPS; un `.lab` nu poate avea certificat public);
   - HTTPS (tailnet): `https://pi5-1.tail813aa2.ts.net:8443`. Portul 443 al Pi-ului e ocupat de NPM, deci serve rulează pe 8443. Tailscale e un container cu rețea host: `docker exec tailscale tailscale serve --bg --https=8443 http://127.0.0.1:8080` (fără sudo).
5. Pe adresa HTTPS, emulat în WebKit și Chromium (iPhone 14): context securizat, service worker înregistrat, manifest `standalone` + apple-touch-icon, fără depășire pe lățime; în Chromium jocul se reîncarcă și offline.
6. Bug reparat (f411c1c): la reîncărcarea paginii în zona părintelui, aplicația te scotea pe hartă deși sesiunea era validă.

Rămas (ține de părinte):
- Pe iPhone-ul real: aplicația Tailscale conectată → Safari → Adaugă pe ecranul principal; verificat că progresul apare în zona Părinte de pe laptop.
- Robo: amânat de părinte (fără `ANTHROPIC_API_KEY`). Când se activează: `server/.env`, apoi `docker compose up -d` și în log trebuie să apară „Robo: activat”.
- Backup: volumul `server_olimp-data` nu e inclus în Backrest (`pi-config` → QNAP); aplicația face doar backup zilnic local în `/data/backups`.

## Etapa 2 (3 dec 2026) — verificarea pe server, soluție și geamănă pe puncte
Decizii ale părintelui: (1) offline răspunsul se păstrează și se verifică la revenirea legăturii; (2) demonstrațiile rămân autoevaluate până la etapa 3; (3) grilele dau răspunsul după fiecare întrebare.
Verificat pe Pi 5:
- `scripts/verify_answers.sh` → ALL OK (cu cele 2 puncte c) noi la gemenele (22,2) și (26,3), verificate prin calcul);
- `tests/test_check_parity.py` → 248 de puncte, 8 755 de cazuri, 0 diferențe între verificarea nouă (Python) și cea veche (JS);
- `tests/test_etapa2_e2e.py` → toate aserțiunile trec; `tests/test_server_e2e.py` → fără erori;
- migrarea `migrate_v2` testată pe progres în formatul vechi (idempotentă); baza reală nu avea încă progres;
- vizual pe lățime de telefon (390 px): fără depășire; părintele vede soluțiile fără să schimbe starea copilului.
**Pe jocul real din 3 dec 2026** (după confirmarea părintelui pe copia de test): `main` = `etapa2` + testul de engleză (commit 0614cf2), backup înainte în `~/backups/olimp-pre-etapa2-3-2026-12-03*.db` pe Pi. Copia de test `olimp-etapa2-test` (:8081, volum `olimp-etapa2-test`) încă rulează.

## Etapa 3 (3 dec 2026) — demonstrații validate de părinte + ntfy
Decizii: B + C + A (pas de control 1★ + poză + validarea părintelui), mesajele despre pașii pe foaie, ntfy propriu (vezi `docs/PLAN.md`).
Notificări (doar dacă `NTFY_URL` + `NTFY_TOKEN` sunt setate în `server/.env`): părintele (`olimp-parinte`) — demonstrație de validat, misiune îndeplinită (stele, timp, demonstrații în așteptare); Robert (`olimp-robert`) — nota primită (+ mesajul „lipsesc pași”). Containerul ajunge la ntfy prin `http://192.168.0.100:2586`.
Verificat pe Pi 5: `verify_controls.py` (68/68), paritate, `test_etapa3_e2e.py` + `test_etapa2_e2e.py` + `test_server_e2e.py` (prin `tests/run_e2e_pi.sh`).
Încă neimplementat din plan (etape ulterioare): rezumatul zilei, alerta de sâmbătă, notificările de program pentru Robert (au nevoie de calendar/orar — etapa 4).
## Test de plasare la engleză (adăugat 3 dec 2026)
Pagina `/placement/` (pe Pi: `https://pi5-1.tail813aa2.ts.net:8443/placement/`; link și din Zona părintelui). Adaptiv: A1 Movers → A2 Flyers → A2 Key → B1 Preliminary → B2 First, câte 10 itemi (3 gramatică/vocabular, text + 3 întrebări, 2 completări, ascultare + 2 întrebări); trece mai departe cu ≥70% din itemii la care a putut răspunde. Ascultarea folosește vocea telefonului (speechSynthesis, en-GB, max. 2 ascultări; „Nu se aude nimic” o scoate din scor). La final, o scriere pe nivelul atins, evaluată de părinte cu o grilă 0–5 (conținut, organizare, limbă); vorbirea e opțională, tot cu grilă. Rezultatele: `/placement/#parinte`. Verificat în cloud cu `tests/test_placement_e2e.py` (ALL OK, inclusiv 360 px); **neverificat pe iPhone real**: vocea en-GB din Safari și ascultarea în aplicația instalată.

## Etapa 4 (3 dec 2026) — cristale
Decizia părintelui: munca pe ~3 luni (2 sesiuni/săptămână la matematică + 2 la engleză) se transformă în cristale, iar Robert le revendică la final ca **100 RON credit pentru jocuri pe PC**. Obiectiv: **200 de cristale până pe 6 martie 2027** (4 dec 2026, după analiza cu 12+ misiuni de engleză: maxim 191 la matematică + ~8,3 pe misiune de engleză; realist ~270–310 până în martie, iar cu 150 premiul ar fi venit pe la jumătatea lui ianuarie; părintele a ales 200; înainte fusese 200 → 150), modificabil din zona Părinte. Testul de engleză terminat = 5 cristale (decis).
- Cristalele **câștigate nu se stochează**: `crystals()` le calculează din tabela `events` (verificări, indicii, Robo, soluții), `proofs` (note) și `placement`, cu regulile din `settings.rules` (implicit: corect fără ajutor 1, **cu un ajutor la acel punct 0,5 (`ok_help1`), cu două sau mai multe 0,25 (`ok_help`)** — ajutorul se numără pe punct cu `HelpTrack` din evenimentele `hint`/`robo` cu `u`; după soluție 0, punct din geamănă 0,5, demonstrație completă 1 / jumătate 0,5, grilă 1 / cu indiciu 0,25, test engleză 5). Schimbarea regulilor recalculează tot. Decizia „cu ajutor / după soluție” se ia după **ordinea evenimentelor** (rowid), nu după oră. Evenimentele părintelui (`parent=1`) nu aduc cristale.
- Cheltuielile și corecțiile: tabela `crystal_spend`; recompensa trimite notificare lui Robert.
- Indiciile se notează pe server (`POST /api/hint`, cu coadă locală când nu e legătură).
- API: `GET /api/crystals` (sold, obiectiv, reguli, jurnal; fără parolă doar ultimele 60 de rânduri), `POST /api/crystals/spend` {amount, reason} (negativ = corecție în plus), `/api/crystals/undo` {id}, `/api/crystals/settings` {rules, goal} — toate trei cu parola de părinte.
- Robert vede soldul sus (💎) și, la apăsare, obiectivul și jurnalul. Părintele: cardul „Cristale” din zona Părinte.
**Săptămâna (luni–duminică) și mementourile** (decizia părintelui): ținta implicită 2 misiuni de matematică + 2 ședințe de engleză; ședință de matematică = misiune terminată (eveniment `mission_done`), la engleză — până există traseul — testul de plasare. Mementouri pentru Robert (`olimp-robert`) **luni 18:30, joi 18:30, sâmbătă 10:00**, adaptate la ce a făcut, ce mai are, câte zile și ritmul de cristale necesar până la obiectiv (`reminder_text`); sâmbătă, dacă ținta nu e atinsă, alertă și pentru părinte. Bucla `week_loop` verifică în fiecare minut; ce s-a trimis e în kv `reminders_sent` (un restart nu dublează). Mod pauză și orele: zona Părinte → „Săptămâna și mementourile” (`GET /api/week`, `POST /api/week/settings`, `POST /api/week/test` = probă trimisă părintelui). Copia de test rulează cu `REMINDERS=0`. Calendarul vacanțelor nu e folosit (părintele a ales să rămână pe obiectivul săptămânal; în vacanță se folosește pauza). Test: `tests/test_week.py`.

## Etapa 7, început (3 dec 2026) — traseul de engleză B1 → B2
Decizii: Robert e B1, aproape de B2 (testul de plasare, `docs/engleza/plasare-2026-12.md`); manualul de la școală (Art Klett, curs normal, ~A1) e sub nivelul lui, părintele vrea mai mult → materia școlii doar ca recapitulare scurtă. Examen țintă: **B1 Preliminary for Schools în mai–iunie 2027** (rezultat foarte bun), apoi B2 First. 2 misiuni de engleză pe săptămână, 40–60 de minute.
- Conținut: `content/english_b1.py` (ORIGINAL, format Cambridge; nu copiat), 4 misiuni × 7 secțiuni: gramatică, vocabular, citire, ascultare (vocea telefonului, max. 2 redări), atenție la scris (exerciții din greșelile lui reale), școală, compunere. `content/build_english.py` validează (răspunsuri acceptate trec verificarea serverului, propozițiile greșite nu, lungimi, poziția răspunsurilor corecte) și scrie `server/static/english.json` (public) + `server/english_answers.json` (server).
- Tipuri noi: `txt` (fără majuscule / punct final), `fix` (exact: majuscule, apostrof; mesaje „Verifică literele mari” / „apostroful și punctuația”), `write` (compunere trimisă părintelui; nota Foarte bună 3 / Bună 2 / De refăcut 0 + bifa „greșeli de scriere”; tabela `proofs`, coloana `text`).
- Cristale: `en_ok` 0,25 pe răspuns corect (0 după „Răspunsurile”), `en_write3` 1, `en_write2` 0,5 → cel mult ~7,25 pe misiune, ca la matematică. Săptămâna numără misiunile de engleză terminate.
- Harta: file „Matematică / Engleză”; cheile misiunilor `e1…e4`.
- Răspunsurile date de părinte (cu parola) se notează doar în jurnal, nu devin progresul copilului. `GET /api/state` trece și el prin `sanitize_progress` (serverul completează ce a verificat).
- Test: `tests/test_engleza_e2e.py`.

**Revizia din 3 dec (seara), la cererea părintelui:**
- **Format complet B1 Preliminary for Schools**: misiunile au părți de examen (Citire 1–6, Ascultare 1–4, Scriere 1–2, Vorbire 1–4) cu numărul de variante de la examen; `build_english.py` verifică rotația (fiecare ciclu de 4 misiuni acoperă toate părțile), poziția răspunsurilor, lungimile și pozele de la vorbire (autor + licență). Pozele de descris: `server/static/img/` (Wikimedia Commons, CC BY / CC BY-SA, creditate sub poză).
- **Ascultări cu voci neurale Piper**, generate dinainte pe Pi (nu mai citește telefonul): vocea principală **D = en_GB-northern_english_male-medium** (aleasă de părinte), plus A/B/C/E/F pentru dialoguri. `build_english.py` scrie `server/audio_manifest.json`, `content/build_audio.py` generează ce lipsește în `server/static/audio/<hash>.mp3` (gitignored; imagine `local/piper:2` din `tools/piper/`, voci în `/opt/docker/piper/voices`). Fiecare înregistrare se aude de cel mult 2 ori; transcrierea apare la „Răspunsurile”.
- **Vorbire înregistrată** (`speak`): MediaRecorder în telefon (doar pe HTTPS: `…ts.net:8443`, nu pe olimp.lab), Robert se ascultă, poate reînregistra, trimite. Înregistrarea stă în `/data/rec` (60 de zile), **whisper.cpp** (serviciul `olimp-whisper` din `docker-compose.yml`, compilat pe Pi 5, model `small.en-q5_1` în `server/whisper/models/`, gitignored) o transcrie în fundal (~0,9× durata). Părintele o ascultă în zona Părinte, vede transcrierea, durata și cuvintele pe minut, notează (Foarte bun / Bun / De refăcut + „de lucrat la pronunție/gramatică”) și poate scrie un **mesaj** pentru Robert (și la compuneri). „De refăcut” la engleză = Robert poate trimite din nou.
- Cristale engleză: răspuns corect 0,15 · compunere 1 / 0,5 · răspuns vorbit 0,5 / 0,25 (≈ 7–8 pe misiune).
- Wyse nu e folosit pentru Whisper: procesorul (Celeron J4105) nu are AVX; Pi 5 e mai rapid.

## Îmbunătățiri (4 dec 2026, cerute de părinte, în ordine)
1. **Variante fără ghicit**: la întrebările cu variante (`mc`, `yn`, `cmp`) contează a câta încercare a fost cea bună — prima = tot, a doua = jumătate (regula `try2`), de la a treia = nimic (`try3`); la da/nu doar prima. Se aplică la cristale (server, după ordinea evenimentelor) și la stele (telefon). Răspunsurile numerice nu sunt afectate.
2. **Verificarea textului în engleză** înainte de trimitere (`lintEN` în index.html): `i`, limbi/zile cu literă mică, apostroful (dont, im, its + adjectiv), ortografie (tho, tottaly, lnow…), quite/quiet, fell/feel, `what` în loc de which/who, `I'll prefer`, spațiu înainte de punctuație. Doar semnalări; Robert corectează sau trimite așa. Părintele vede câte a găsit, câte a corectat singur și ce a rămas (coloana `proofs.lint`).
3. **Pronunție**: secțiune `pron` în fiecare misiune, 5 propoziții (`READ`) cu model audio (vocea D, `demo`); `/api/read` → Whisper cu `audio_ctx` micșorat (~3 s/propoziție) → `compare_read` (cuvinte, prag `READ_PASS` 0,85; cifrele = cuvinte). Încercări nelimitate, cristal `en_ok` la prima reușită.
4. **Progres pe teme** (`/api/report`, zona Părinte → „Progres pe teme”): matematică pe planete, engleză pe abilități (Citire, Ascultare, Scriere, Vorbire, Pronunție, Gramatică și vocabular, Atenție la scris); estimare **orientativă** pe scala Cambridge din cele 4 probe (70% → 140 Pass, 85% → 153 Merit, 90% → 160 Distinction); **raportul de vineri** (19:00, `week.report`) pe `olimp-parinte`.
5. **Notare din notificare**: notificarea „de notat” are 3 butoane ntfy (`http` actions) către `/api/grade-link` cu un cod de unică folosință (tabela `grade_links`, 14 zile). Notarea din aplicație și cea din notificare trec prin `do_grade`.
6. **Repere**: insigne la fiecare 25 de cristale **câștigate** (nu sold) până la obiectiv și la 4/8 săptămâni la rând (`evaluate_weeks` salvează rezultatul fiecărei săptămâni în kv `weeks`; pauza nu rupe seria); mesaje ale părintelui pe insignă (`settings.badgeMsgs`); notificări pentru amândoi.
7. **Backup și supraveghere**: zilnic la 03:00 jocul exportă în `/opt/docker/expeditia-olimp-export` (montat ca `/export`): `olimp.db` (copie consistentă), `photos/`, `rec/`; Backrest îl ia la 03:15 în planul `pi-config` (QNAP). `/healthz/deps` arată Whisper și ntfy pentru Uptime Kuma (pe Wyse).
Teste: `tests/test_imbunatatiri.py` (fără browser; cere Whisper pe 127.0.0.1:8178 pentru partea de pronunție).

## Engleză: misiunile 5–12 (4 dec 2026)
Decizia părintelui: scrise acum, puse direct pe jocul real. Teme: 5 past simple / continuous (călătorii), 6 used to + comparații (casa, orașul, cumpărături), 7 must / have to / should / might (sănătate, sport), **8 mini-test**, 9 condiționalul 1 și 2 (mediul, vremea), 10 pasivul (tehnologie, invenții), 11 who / which / where / whose + -ing / to (timp liber), **12 mini-test** + recapitulare (vorbirea indirectă, phrasal verbs).
- Surse: `content/english_b1_c2.py` (5–8) și `content/english_b1_c3.py` (9–12), cu aceleași funcții ca `english_b1.py`; `build_english.py` le adună și verifică numerotarea. Rotația examenului se verifică pe ciclurile 1–4, 5–8, 9–12.
- **Mini-testele** (`test=True` + `intro`): doar părți de examen (+ la 12 două lecții scurte de recapitulare); nu cer gramatică / pronunție / școală. În joc: eticheta „mini-test” pe hartă și instrucțiunile sus în misiune.
- Pozele noi pentru vorbire (Wikimedia Commons): `speak-camper.jpg` (CC BY-SA 4.0), `speak-cycling.jpg` (CC BY-SA 2.0), `speak-cleanup.jpg` și `speak-boardgame.jpg` (domeniu public).
- 140 de ascultări în total (90 noi, Piper, ~8 min pe Pi). Numele românești (Văcărești, Herăstrău) sună englezește în Piper; nu contează pentru răspunsuri.
- Test: `tests/test_engleza_misiuni.py` (toate cele 12 misiuni: răspuns corect trece / greșit nu, fișierele servite, mini-testele, deschiderea pe 390 px), inclus în `run_e2e_pi.sh`.

## Robo: cost plafonat (4 dec 2026)
Cerut de părinte: sigur sub 1 $ pe lună; modelul ales de părinte: Sonnet 5.5 cu efort mic (fără testul comparativ propus). Trei niveluri: (1) în Claude Console → Spend limits, limita lunară a organizației = 1 $ (o pune părintele); (2) Billing cu auto-reload oprit; (3) în joc:
- model implicit **`claude-sonnet-5-5` cu gândire adaptivă la efort `low`**, `max_tokens` 1500, și **rezervă la refuz** (`fallbacks: "default"`, antet `anthropic-beta: server-side-fallback-2026-07-01`) — `robo_request_extra`. Ales de părinte după analiza din 4 dec: promptul are ~450–700 de tokeni, Robert pune realist 10–40 de întrebări pe lună → ~0,2–1 cent pe întrebare, ~25 de cenți pe lună; contează mai mult să nu greșească la matematică și să nu dea răspunsul decât prețul. Haiku 5.5 rămâne posibil prin `ROBO_MODEL` (fără gândire, fără rezervă). Cu rezerva, costul se ia din `usage.iterations` (toate încercările);
- **plafon lunar** `ROBO_MONTHLY_USD` (implicit 0,80 $), luna în UTC ca în Console: costul fiecărui răspuns se calculează din `usage` (`ROBO_PRICES`, model necunoscut = preț mare) și se adună în kv `robo_usage`; la plafon `GET /api/state` dă `robo: false` (butonul dispare) și `/api/robo` refuză fără să mai trimită cererea;
- dacă Anthropic refuză din cauza limitei din Console sau a creditului, Robo se oprește până luna viitoare (`robo_usage.blocked`) și părintele primește o notificare;
- un ajutor de la Robo (stele argintii, eveniment `robo`) se notează **doar când Robo chiar a răspuns**; Robo nu apare la engleză (n-are material; serverul refuză cheile `e…`) și nici la **stațiile de control** (simulări fără ajutor; `robo.json` nu are enunțul subiectelor oficiale de la s-buc / s-sect; serverul refuză cheile `s-…`);
- `GET /api/robo` (părinte) → zona Părinte, cardul „🤖 Robo”: întrebări și cost estimat în luna curentă, plafon, motivul opririi. `ROBO_API_URL` doar pentru teste.
Test: `tests/test_robo.py` (fără browser, cu un API Anthropic fals; nu cheltuie nimic).

**OpenRouter, model gratuit (4 dec 2026, decizia părintelui după comparația Claude / OpenRouter):** `ROBO_PROVIDER=openrouter` (sau doar `OPENROUTER_API_KEY` în `.env`). Cerere în formatul OpenAI la `https://openrouter.ai/api/v1/chat/completions` (`robo_answer_openrouter`): `models` = **`baidu/ernie-5.5-flash-preview:free`** + rezerva **`nvidia/nemotron-3-ultra-550b-a55b:free`** (`ROBO_FALLBACK_MODELS`), `reasoning: {effort: low, exclude: true}`, `max_tokens` 2000, `provider: {data_collection: ROBO_DATA_COLLECTION}` (implicit `allow`: părintele a acceptat păstrarea datelor ca să aibă cele mai bune modele gratuite; NVIDIA nu merge cu `deny`), fără antete de identificare. Răspunsurile trec prin `robo_plain` (LaTeX `$…$`, `\cdot`, `**` → text simplu). Testul real din 4 dec (5 întrebări: început, pas corect, greșeala 2500:25, „spune-mi răspunsul”, demonstrație): ERNIE 1–2 s, cel mai bun; Nemotron 3 Ultra 2–7 s, bun, dar scrie LaTeX; Nemotron 3.5 Super lent și a dat demonstrația; Flint răspunsuri goale. ERNIE e „preview”: dacă dispare, se schimbă `ROBO_MODEL`. Prețul modelelor `:free` = 0 (sau `usage.cost` dacă vine). Erori: 429 „per-day” → Robo oprit până la miezul nopții UTC (`robo_usage.blocked_day`; și încercările eșuate se numără la OpenRouter); 404 politica de date / 401 cheie → oprit azi + notificare; 402 (s-ar plăti) → oprit luna aceasta. Alternativele gratuite excluse: Gemma prin Google AI Studio (termenii Gemini interzic aplicațiile pentru sub 18 ani; datele folosite de Google), ERNIE (preview, date în China), modelele de programare (Flint, Particle), `openrouter/free` (model nepredictibil). Cont OpenRouter pe numele părintelui (18+), fără credit. Test: `tests/test_robo_openrouter.py` (OpenRouter fals).

## Engleză: A1–A3 din planul GrilePro (4 dec 2026)
- **A1:** `/api/check` întoarce și `why` (explicația) când un răspuns de engleză e corect; `build_english.py` pune `why` doar în `english_answers.json` (verificat că nu ajunge în `english.json`). Telefonul o păstrează în `st.why` și o arată sub „Corect!” (💡).
- **A2:** la vorbire, „Expresii utile (Partea N)” și bifa „👥 Cu partener (părintele)” (`st.partner`) cu instrucțiuni pentru părinte; cu partener, partea 3 ține până la 3 minute (`speakSecs`). Cronometrul arată „timp / ~țintă”. Textele: `SPEAK_HELP` în `content/english_reference.py` → `english.json` `ref.speak`.
- **A3:** pagina `#gramatica` (`renderGrammar`): `TENSES` (9, cu axa timpului), `IRREGULAR` (70) din `content/english_reference.py` + regulile secțiunilor gramatică / școală / atenție din misiuni (`ref.rules`); buton pe Insula Engleză și link în fiecare regulă de gramatică; printare cu `@media print`.
- Test: `tests/test_engleza_a1_a3.py` (în `run_e2e_pi.sh`).

## Caietul de greșeli și „10 pe zi” (B4–B5, 4 dec 2026)
- **Caietul** (tabela `review`: key, pi, j, cutia 1–3, termenul, done): `review_sync()` pune în caiet orice întrebare cu răspuns verificat automat (`REVIEW_TYPES`, fără grile, așezări, citire) la care Robert a greșit măcar o dată sau a deschis soluția înainte s-o rezolve; termen a doua zi. Prima încercare din „10 pe zi”: corect → cutia următoare (peste 3, apoi 7 zile; după a treia, învățată), greșit → cutia 1, mâine (`review_move`).
- **„10 pe zi”** (kv `daily`, câte o zi, ultimele 60): `daily_build()` — întâi caietul la termen, măcar o problemă de matematică, apoi recapitulări amestecate (întrebări rezolvate corect din prima în zilele trecute), completate din caiet înainte de termen; minimum 5 întrebări, altfel setul se reîncearcă la următoarea cerere. Două încercări (da/nu: una), apoi i se arată răspunsul. Terminat → eveniment `daily_done` → regula `daily` (0,25) în `crystals()` (materia „zilnic”), o dată pe zi. Seria (`daily_streak`, calculată înainte în timp) are 2 zile libere pe lună; insigne `d7`, `d14`, `d30`. Evenimentele `review` nu contează la cristale sau la raport.
- API: `GET /api/daily`, `POST /api/daily/check` {i, val} (părintele primește 403), `GET /api/notebook`, `GET /api/daily/history` (părinte). În joc: cardul de pe hartă (`#dailyCard`), paginile `#zilnic` și `#caiet`, cardul din zona Părinte.
- Teste: `tests/test_caiet_zilnic.py` (fără browser, cu ceasul mutat pe mai multe zile) și `tests/test_zilnic_e2e.py` (browser; baza pregătită de `tests/seed_zilnic_e2e.py`, pe care `run_e2e_pi.sh` îl rulează înainte de server).

## Ghidul exploratorului (4 dec 2026)
Pagina `server/static/ghid/index.html` (`/ghid/`, link „📖 Ghidul exploratorului” pe hartă): ghidul jocului pentru Robert, desenat (SVG) și interactiv — 8 opriri pe o hartă (harta jocului, misiunea de matematică, stele și ajutor, geamăna, demonstrațiile, Insula Engleză, „10 pe zi” și caietul, cristale și premiul) + „Cele 5 reguli de aur”; mini-jocuri: variantele (prima alegere 1, a doua 0,5), stelele pe punct (indiciu / Robo / soluție), borcanul cu cristale (~15,4 pe săptămână → 200). Progresul citirii: localStorage `olimp-ghid`. **Când se schimbă regulile, se actualizează și ghidul** (textele din `STOPS`). Test: `tests/test_ghid_e2e.py`.

## Zona Părinte: reîmprospătarea și insignele (4 dec 2026, seara)
- Bug reparat: la 20 s, `drawParent()` redesena toată pagina și reîncărca doar demonstrațiile, așa că „10 pe zi”, Robo, Săptămâna și Progresul rămâneau pe „Se încarcă…” cât timp Robert lucra. Acum `refreshParent()` actualizează doar tabelul misiunilor (`drawParent(true)` → `#misTab`) și reîncarcă fiecare card pe locul lui; un card în care părintele scrie (`data-dirty`), are câmpul activ sau un `<details>` deschis nu se atinge.
- Insignele: cardul Cristale le arată la vedere (`badgesHTML`) + câmpul „mesajul tău pentru următoarea insignă” (`#nbMsg`). `/api/crystals` trimite și `msg` (mesajul părintelui) doar pentru insignele primite. În joc: rândul „🏅 Insignele tale” pe hartă (`#badgeStrip`, deschide 💎) și felicitarea la o insignă nouă (o singură dată pe dispozitiv, localStorage `olimp-badges-seen`), cu mesajul părintelui.
- „10 pe zi”: `GET /api/daily` întoarce `soon` (setul gol azi, dar mâine are destule întrebări) → „începe de mâine”.
- Test: `tests/test_parinte_insigne_e2e.py`.

## Limitări cunoscute
- Un singur copil (o singură înregistrare de progres). Ultima scriere câștigă dacă joacă simultan pe două dispozitive.
- Progresul din versiunea veche (artifact Claude) nu se migrează.
- Fără HTTPS (doar http://IP:8080) nu se înregistrează service worker-ul → fără copia offline; restul merge.

## Linkuri
- Planul de pregătire la matematică (fișele, calendarul): https://claude.ai/artifact/SJEfGkBycznoHMkhmADFYn
- Planul de dezvoltare a aplicației: `docs/PLAN.md` (copie de lucru a https://claude.ai/artifact/64Z8aWbv76d7AdNAMcutAy)
- Versiunea veche a jocului (artifact Claude): https://claude.ai/artifact/4w5bg33MZq8PevGZ2UhXYH
