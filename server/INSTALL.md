# Expediția Olimp — instalare pe serverul de acasă

Jocul rulează în Docker: containerul `expeditia-olimp` și serviciul `olimp-whisper` (transcrierea vorbirii, local). Progresul lui Robert se salvează pe server (într-o bază SQLite din volumul `olimp-data`), deci îl vezi la fel de pe orice telefon, tabletă sau laptop din rețea ori din Tailscale. Infrastructura din jur (HTTPS în LAN, ntfy, backup, supraveghere) e descrisă în [`../deploy/pi5/README.md`](../deploy/pi5/README.md).

## 1. Pornește containerul

```bash
git clone https://github.com/dalin91/expeditia-olimp.git
cd expeditia-olimp/server
sh whisper/download-model.sh      # o singură dată: modelul Whisper (~182 MB)
docker compose up -d --build
```

Verificare: `docker compose ps` trebuie să arate containerul `expeditia-olimp` ca `healthy` după un minut.
Dacă portul 8080 e ocupat, schimbă în `docker-compose.yml` linia `"8080:8080"` în, de exemplu, `"8090:8080"`.

## 2. Prima pornire (o faci tu, nu copilul)

Deschide de pe laptop `http://IP-SERVER:8080`. Apare ecranul „Pregătește expediția”: scrii numele copilului și alegi parola de părinte. Gata.

## 3. Adresă sigură prin Tailscale (recomandat)

Pe server rulează:

```bash
sudo tailscale serve --bg 8080
```

Jocul devine disponibil la `https://NUME-SERVER.NUME-TAILNET.ts.net` (comanda îți afișează adresa exactă). Este nevoie ca în consola Tailscale să fie activate MagicDNS și certificatele HTTPS.
Cu HTTPS, aplicația de pe iPhone păstrează și o copie a jocului, ca să se deschidă chiar dacă serverul nu răspunde pentru moment. Merge și pe `http://IP-SERVER:8080`, dar fără copia aceasta.

## 4. Pe iPhone-ul lui Robert

1. Aplicația Tailscale instalată și conectată (dacă vrea să joace și în afara casei).
2. Deschide adresa jocului în **Safari**.
3. Butonul Partajează → **Adaugă pe ecranul principal** → apare iconița „Olimp”.
4. De acum deschide jocul din iconiță, ca pe o aplicație.

## 5. Zona părintelui

Pe orice dispozitiv: butonul **Părinte** → parola. Vezi pentru fiecare misiune stelele aurii (fără ajutor) și argintii (cu ajutor), indiciile, soluțiile văzute, problemele gemene și timpul. Tot de acolo: deblochezi misiunile, schimbi numele sau parola, descarci o copie a progresului ori resetezi progresul.
Pe telefonul copilului **nu** bifa „Ține-mă minte”: fără bifă, accesul de părinte se închide odată cu aplicația.

## 6. Robo (opțional)

**Varianta gratuită (OpenRouter, aleasă pe 4 dec 2026):** în openrouter.ai → Settings → Keys creezi o cheie; în `.env` scrii `OPENROUTER_API_KEY=...`, apoi `docker compose up -d`. Nu cumpăra credit: fără credit, contul nu poate plăti nimic. Modelul implicit e `baidu/ernie-5.5-flash-preview:free`, cu rezerva `nvidia/nemotron-3-ultra-550b-a55b:free` (cele mai bune la testul din 4 dec 2026). Părintele a acceptat ca furnizorii gratuiți să poată păstra întrebările (`ROBO_DATA_COLLECTION=allow`, implicit); cu `deny` rămân doar furnizorii care nu păstrează nimic (NVIDIA nu mai merge atunci). Răspunsurile trec prin `robo_plain` (formulele `$…$` devin text simplu). Limita OpenRouter: ~50 de întrebări pe zi pe cont fără credit; la limită, Robo dispare până a doua zi. Zona Părinte → „Robo” arată furnizorul, modelul și întrebările lunii.

**Varianta Claude (plătită), descrisă mai jos:**

Robo răspunde la întrebări fără să dea rezultatul, doar la matematică. Are nevoie de o cheie API Anthropic (credit cumpărat în avans în Claude Console):

```bash
cp .env.example .env      # apoi scrie cheia după ANTHROPIC_API_KEY=
docker compose up -d      # repornește cu cheia
```

Fără cheie, butonul lui Robo nu apare. Implicit, Robo poate răspunde de cel mult 30 de ori pe oră (`ROBO_MAX_PER_HOUR`).

**Ca să nu plătești mai mult de 1 $ pe lună:**
1. În Claude Console → Spending → **Spend limits**: „Monthly spend limit” = 1 $. Peste limită, Anthropic refuză cererile până pe 1 ale lunii (00:00 UTC).
2. În Console → Billing: **auto-reload oprit**. Atunci nu poți pierde mai mult decât creditul cumpărat.
3. Jocul are propriul plafon: `ROBO_MONTHLY_USD` (implicit 0,80 $). Adună costul fiecărui răspuns după tokenii raportați de API și, la plafon, ascunde butonul lui Robo până luna viitoare. Zona Părinte → „Robo” arată întrebările și costul lunii.
4. Modelul implicit e **Claude Sonnet 5.5** (`ROBO_MODEL`) cu gândire adaptivă la efort mic: gândește puțin doar când trebuie să verifice calculul lui Robert. Cam 0,2–1 cent pe întrebare (~130 de întrebări la 0,80 $; Robert folosește realist 10–40 pe lună). Dacă Sonnet refuză o întrebare, Anthropic o reia pe alt model (rezerva `fallbacks: "default"`).
5. Robo nu apare la engleză și nici la stațiile de control (simulări de concurs, fără ajutor).

## 6½. Testul de engleză
- Actualizare: `git pull`, apoi în `server/`: `docker compose up -d --build`.
- Robert deschide în Safari `https://<adresa ta>.ts.net/placement/` (sau tu: Zona părintelui → „Deschide testul pe acest telefon”, care te scoate întâi din zona părintelui). Durează 20–30 de minute; dă-i căștile sau volumul mai tare pentru ascultare.
- Rezultatele: Zona părintelui → „Vezi rezultatele testului” (sau `/placement/#parinte`). Acolo evaluezi și scrierea (3 criterii, 0–5).

## 7. Întreținere

| Ce vrei | Comanda |
| --- | --- |
| Ai uitat parola de părinte | `docker compose exec olimp python server.py reset-password` (progresul rămâne) |
| Backup acum | `docker compose exec olimp python server.py backup` |
| Copiezi backup-urile pe server | `docker compose cp olimp:/data/backups ./backups` |
| Vezi jurnalul | `docker compose logs -f olimp` |
| Actualizezi jocul | înlocuiești fișierele, apoi `docker compose up -d --build` (progresul rămâne în volum) |

Serverul face automat câte un backup pe zi și păstrează ultimele 30 de zile.
Nu șterge volumul `olimp-data` (de exemplu cu `docker compose down -v`): acolo sunt progresul și parola.
