# Expediția Olimp

**v1.0.0 · versiune finală stabilă (6 decembrie 2026)**

Aplicația de pregătire a lui Robert (clasa a V-a): **matematică** pentru olimpiadă și Concursul „Nicolae Popescu” și **engleză** spre Cambridge B1 Preliminary for Schools (mai–iunie 2027). Rulează pe serverul de acasă (Raspberry Pi 5), ca joc instalabil pe telefon.

## Ce conține

| Parte | Unde | Pe scurt |
| --- | --- | --- |
| Fișe de printat | `worksheets/pdf/` | 28 de fișe de matematică + soluții și barem (`worksheets/pdf/Solutii/`) |
| Jocul | `server/static/index.html` | o singură hartă a Matematicii, cu misiuni pe stele, grile și 3 stații de control și Insula Engleză (12 misiuni B1, cu mini-teste) |
| Serverul | `server/server.py` | Python standard + SQLite: verificarea răspunsurilor, cristalele, notificările, Robo, vorbirea |
| Conținutul | `content/` | sursa problemelor, indiciilor (pe puncte), răspunsurilor, misiunilor de engleză și a testului de plasare |
| Ghidul pentru Robert | `server/static/ghid/` | regulile jocului, desenate și interactive (`/ghid/` în joc) |
| Testul de plasare | `server/static/placement/` | testul adaptiv de engleză (A1 → B2) |
| Infrastructura de pe Pi | `deploy/pi5/` | ntfy, HTTPS în LAN, Tailscale, Nginx Proxy Manager, AdGuard, backup, supraveghere |
| Documentația | `CLAUDE.md`, `docs/PLAN.md`, `server/INSTALL.md` | contextul tehnic complet, planul, instalarea pas cu pas |

## Ce face jocul

- **Matematică:** răspunsurile se verifică pe server; **indiciile sunt pe punct** (a, b, c) și costă doar la punctul lor (stele 3 → 2 → 1, argintii); problema geamănă ca a doua șansă; demonstrațiile au pas de control, poză cu foaia și nota părintelui.
- **Engleză (format B1 Preliminary):** citire, ascultare (voci neurale Piper, generate local), scriere (notată de părinte), vorbire înregistrată (transcrisă local cu Whisper, notată de părinte, mod „cu partener”), pronunție (citire cu voce tare verificată), explicația după fiecare răspuns corect, „Gramatica pe scurt”.
- **„10 pe zi” și caietul de greșeli:** greșelile revin după 1, 3, 7 zile; setul zilnic de 5–7 minute, cu serie.
- **Cristale:** obiectivul **200 de cristale până pe 6 martie 2027 = 100 RON credit pentru jocuri pe PC**; insigne, mementouri pe telefon (ntfy) luni, joi, sâmbătă, raportul de vineri pentru părinte.
- **Robo:** ajutor cu un pas mic, nu cu răspunsul (implicit prin OpenRouter, model gratuit; sau Claude), cu plafon lunar de cost.

- **Zona Părinte:** evaluări în așteptare, ajustări de stele și cristale pe probă, raport săptămânal și istoric separat. Accesul cere parola de părinte.
- **Salvare:** progresul se confirmă pe server; browserul păstrează temporar doar ciornele și schimbările neconfirmate.

În verificarea finală au fost parcurse cele 41 de misiuni și stații, grilele și testul de nivel. Corecțiile de navigare și înregistrare nu schimbă punctajul, exercițiile sau ordinea deblocării.

## Pornire rapidă (pe un server cu Docker)

```bash
git clone https://github.com/dalin91/expeditia-olimp.git && cd expeditia-olimp/server
cp .env.example .env              # opțional: notificări ntfy, Robo (cheile le scrii tu, nu intră în git)
sh whisper/download-model.sh      # modelul Whisper (~182 MB) pentru vorbire și pronunție
docker compose up -d --build      # jocul pe :8080 + serviciul Whisper
```
Apoi deschide `http://IP-SERVER:8080`, alegi numele copilului și parola de părinte. Instalarea completă (HTTPS, iPhone, notificări): [`server/INSTALL.md`](server/INSTALL.md) și [`deploy/pi5/README.md`](deploy/pi5/README.md).

Ascultările de engleză (MP3) sunt în depozit (`server/static/audio/`). Dacă schimbi conținutul de engleză: `python3 content/build_english.py && python3 content/build_audio.py` (Piper în Docker, vezi `tools/piper/`).

## Ce NU e în depozit (și de ce)

- `server/.env`: parole, token-uri, chei API. Le scrii tu pe server.
- Datele jocului (progresul lui Robert, poze, înregistrări): volumul Docker `server_olimp-data`. Backup zilnic local + export la 03:00 în `/opt/docker/expeditia-olimp-export`, preluat de Backrest pe QNAP.
- Modelul Whisper (182 MB, peste limita GitHub de 100 MB): îl descarcă `server/whisper/download-model.sh`.
- Fișiere intermediare de build (`content/content.*.json`, `node_modules`).

## Teste

Pe Pi: `bash tests/run_e2e_pi.sh` (testele din browser, fiecare pe o instanță nouă) și testele fără browser (`tests/test_*.py`). Lista completă și ce verifică fiecare: [`CLAUDE.md`](CLAUDE.md), secțiunea „Structura”.
