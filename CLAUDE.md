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
- 3 indicii pe problemă; fiecare indiciu scade o stea și face stelele probei **argintii** (aurii = fără ajutor).
- După indiciul 3 sau dacă vede soluția înainte să termine → **problemă geamănă** (aceeași idee, alte numere, fără indicii). *(Etapa 2 din plan schimbă asta: soluția și geamăna devin pe fiecare punct a/b/c.)* Stelele se recuperează (argintii) doar dacă o rezolvă singur; misiunea nu se încheie până nu termină/renunță la geamănă.
- Soluția văzută DUPĂ ce a rezolvat totul nu e penalizată; la demonstrații soluția e necesară pentru autoevaluare.
- Medalia **SOLO** = misiune fără niciun ajutor. Robo (AI) folosit → stele argintii.
- Demonstrațiile („arătați că…”) sunt autoevaluate: Complet (3★), Aproape (2★), Ideea (1★), Nu (0★).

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
  twins.py         # 70 de probleme gemene
  build_content.py → content.latex.json → mathml.js (MathML pre-randat) → server/static/content.json
  build_robo.py    → server/robo.json
  placement_en.py  # SURSA testului de engleză (50 de itemi originali, Movers→B2 First, scrieri, grile)
  build_placement.py → validează și scrie server/placement_en.json
  verify_a.py verify_bc.py verify_tw.py   # verifică PRIN CALCUL toate răspunsurile
worksheets/        # build.py (LaTeX → PDF) + pdf/ (fișele gata de printat)
scripts/           # build_content.sh, verify_answers.sh
tests/             # test_server_e2e.py, test_placement_e2e.py (Playwright) — DOAR pe o instanță de test cu DATA_DIR gol
tools/             # make_icons.py (regenerează iconițele)
legacy/claude-artifact/index.html   # versiunea veche din Claude (salvare în contul Claude); nu se mai folosește
```

## Fluxuri de lucru
- **Modifici o problemă/indiciu/răspuns**: editezi `content/*.py` → `scripts/build_content.sh` → `scripts/verify_answers.sh` (adaugă verificarea noului răspuns în scriptul potrivit) → rebuild container.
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
   - LAN: `http://192.168.0.100:8080` și `http://olimp.lab` (proxy host 18 în Nginx Proxy Manager, doar LAN + Tailscale);
   - HTTPS (tailnet): `https://pi5-1.tail813aa2.ts.net:8443`. Portul 443 al Pi-ului e ocupat de NPM, deci serve rulează pe 8443. Tailscale e un container cu rețea host: `docker exec tailscale tailscale serve --bg --https=8443 http://127.0.0.1:8080` (fără sudo).
5. Pe adresa HTTPS, emulat în WebKit și Chromium (iPhone 14): context securizat, service worker înregistrat, manifest `standalone` + apple-touch-icon, fără depășire pe lățime; în Chromium jocul se reîncarcă și offline.
6. Bug reparat (f411c1c): la reîncărcarea paginii în zona părintelui, aplicația te scotea pe hartă deși sesiunea era validă.

Rămas (ține de părinte):
- Pe iPhone-ul real: aplicația Tailscale conectată → Safari → Adaugă pe ecranul principal; verificat că progresul apare în zona Părinte de pe laptop.
- Robo: amânat de părinte (fără `ANTHROPIC_API_KEY`). Când se activează: `server/.env`, apoi `docker compose up -d` și în log trebuie să apară „Robo: activat”.
- Backup: volumul `server_olimp-data` nu e inclus în Backrest (`pi-config` → QNAP); aplicația face doar backup zilnic local în `/data/backups`.

## Test de plasare la engleză (adăugat 3 dec 2026)
Pagina `/placement/` (pe Pi: `https://pi5-1.tail813aa2.ts.net:8443/placement/`; link și din Zona părintelui). Adaptiv: A1 Movers → A2 Flyers → A2 Key → B1 Preliminary → B2 First, câte 10 itemi (3 gramatică/vocabular, text + 3 întrebări, 2 completări, ascultare + 2 întrebări); trece mai departe cu ≥70% din itemii la care a putut răspunde. Ascultarea folosește vocea telefonului (speechSynthesis, en-GB, max. 2 ascultări; „Nu se aude nimic” o scoate din scor). La final, o scriere pe nivelul atins, evaluată de părinte cu o grilă 0–5 (conținut, organizare, limbă); vorbirea e opțională, tot cu grilă. Rezultatele: `/placement/#parinte`. Verificat în cloud cu `tests/test_placement_e2e.py` (ALL OK, inclusiv 360 px); **neverificat pe iPhone real**: vocea en-GB din Safari și ascultarea în aplicația instalată.

## Limitări cunoscute
- Un singur copil (o singură înregistrare de progres). Ultima scriere câștigă dacă joacă simultan pe două dispozitive.
- Progresul din versiunea veche (artifact Claude) nu se migrează.
- Fără HTTPS (doar http://IP:8080) nu se înregistrează service worker-ul → fără copia offline; restul merge.

## Linkuri
- Planul de pregătire la matematică (fișele, calendarul): https://claude.ai/artifact/SJEfGkBycznoHMkhmADFYn
- Planul de dezvoltare a aplicației: `docs/PLAN.md` (copie de lucru a https://claude.ai/artifact/64Z8aWbv76d7AdNAMcutAy)
- Versiunea veche a jocului (artifact Claude): https://claude.ai/artifact/4w5bg33MZq8PevGZ2UhXYH
