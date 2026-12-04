# Infrastructura de pe Raspberry Pi 5 (192.168.0.100)

Tot ce ține de joc în afara containerului lui. Fișierele de aici sunt copii ale celor de pe server; **nu conțin parole sau token-uri** (acestea stau doar pe server).

## Adrese

| Ce | Adresă | Cum |
| --- | --- | --- |
| Jocul (HTTPS, recomandat) | `https://pi5-1.tail813aa2.ts.net:8443` | Tailscale serve din afara casei; în LAN, `lan-https` (nginx) cu același certificat |
| Jocul (LAN) | `http://olimp.lab` → redirect 301 la adresa HTTPS | Nginx Proxy Manager, proxy host 18 |
| Copia de test | `https://pi5-1.tail813aa2.ts.net:8445` / `http://192.168.0.100:8081` | container `olimp-etapa2-test`, fără mementouri (`REMINDERS=0`) |
| ntfy | `https://pi5-1.tail813aa2.ts.net:8444`, `http://ntfy.lab` | `deploy/pi5/ntfy/`; NPM proxy host 19 (doar LAN) |

Microfonul (vorbirea) și instalarea pe ecranul iPhone-ului cer HTTPS, de aceea adresa `…ts.net`.

## Tailscale serve (containerul `tailscale`, rețea host)
```bash
docker exec tailscale tailscale serve --bg --https=8443 http://127.0.0.1:8080   # jocul
docker exec tailscale tailscale serve --bg --https=8444 http://127.0.0.1:2586   # ntfy
docker exec tailscale tailscale serve --bg --https=8445 http://127.0.0.1:8081   # copia de test
```

## HTTPS în LAN (`lan-https/`)
- AdGuard (Pi, sincronizat pe Wyse): rescriere DNS `pi5-1.tail813aa2.ts.net` → `192.168.0.100`.
- `lan-https` (nginx, rețea host) ascultă pe 192.168.0.100:8443/8444/8445 cu certificatul Tailscale exportat în `/opt/docker/tailscale/state/lan-certs`.
- Reînnoirea certificatului: `renew-cert.sh`, din crontab: `17 4 * * 1 /opt/docker/lan-https/renew-cert.sh`.

## ntfy (`ntfy/`)
- `auth-default-access: deny-all`; conturi: `alin` (admin), `robert` (citește `olimp-robert`), `olimp` (scrie `olimp-*`, token-ul e în `server/.env` ca `NTFY_TOKEN`), `kuma` (scrie `alerte`).
- Subiecte: `olimp-parinte`, `olimp-robert`, `alerte`. Pe iPhone, serverul din aplicația ntfy = `https://pi5-1.tail813aa2.ts.net:8444` (exact, fără `/` la final).
- Gestionare: `docker exec ntfy ntfy user|access|token …`.

## Backup și supraveghere
- Jocul face zilnic, la 03:00, un export în `/opt/docker/expeditia-olimp-export` (dosar al uid 10001): `olimp.db`, `photos/`, `rec/`. Backrest (planul `pi-config`, 03:15) îl copiază pe QNAP.
- Restaurare: oprești containerul, pui `olimp.db`, `photos/` și `rec/` în volumul `server_olimp-data` (`/data`), pornești containerul.
- Uptime Kuma (pe Wyse, 192.168.0.101): „Expediția Olimp” (`/healthz`, cuvântul `"ok":true`), „Olimp · Whisper” (`/healthz/deps`, `"whisper":true`), „ntfy” (`/v1/health`); alertele merg pe ntfy, subiectul `alerte`.

## Vocile și Whisper
- Ascultările de engleză (MP3) sunt în depozit. Pentru unele noi: vocile Piper în `/opt/docker/piper/voices` (descărcare: comanda din `content/build_audio.py`), apoi `python3 content/build_audio.py`.
- Whisper (whisper.cpp, compilat pe Pi): `server/whisper/Dockerfile` + `sh server/whisper/download-model.sh`. Wyse nu e potrivit (procesorul fără AVX).

## Robo
Cheia o scrii tu în `server/.env`: `OPENROUTER_API_KEY=` (implicit: model gratuit) sau `ANTHROPIC_API_KEY=` (Claude). Detalii: `server/INSTALL.md`, secțiunea 6.
