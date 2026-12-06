#!/usr/bin/env python3
"""Expediția Olimp — server mic, fără dependențe externe (doar Python standard).

Salvează progresul copilului în SQLite (/data/olimp.db), servește jocul și,
opțional, îl lasă pe Robo să răspundă prin API-ul Anthropic.

Comenzi utile (din directorul cu docker-compose.yml):
  docker compose exec olimp python server.py reset-password   # uiți parola de părinte
  docker compose exec olimp python server.py backup           # backup manual acum
"""
import datetime, gzip, hashlib, hmac, json, os, random, re, secrets, sqlite3, sys, threading, time, urllib.parse, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

APP = Path(__file__).resolve().parent
STATIC = APP / "static"
DATA = Path(os.environ.get("DATA_DIR", "/data"))
DB_PATH = DATA / "olimp.db"
PORT = int(os.environ.get("PORT", "8080"))
# Robo: furnizorul se alege din .env. „anthropic” (Claude direct, cheia ANTHROPIC_API_KEY) sau „openrouter” (cheia OPENROUTER_API_KEY;
# implicit un model GRATUIT, decizia părintelui din 4 dec 2026). Fără ROBO_PROVIDER: openrouter dacă există doar cheia OpenRouter.
_ANTH_KEY, _OR_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip(), os.environ.get("OPENROUTER_API_KEY", "").strip()
ROBO_PROVIDER = (os.environ.get("ROBO_PROVIDER", "").strip().lower() or ("openrouter" if _OR_KEY and not _ANTH_KEY else "anthropic"))
API_KEY = _OR_KEY if ROBO_PROVIDER == "openrouter" else _ANTH_KEY
# OpenRouter, implicit (testat pe 4 dec 2026 cu 5 întrebări reale): ERNIE 5.5 Flash — cel mai bun (1–2 s, un pas, fără să dea răspunsul,
# română firească); rezervă Nemotron 3 Ultra (bun, 2–7 s). Excluse: Nemotron 3.5 Super (lent, a dat demonstrația), Flint (răspunsuri goale),
# Gemma prin Google AI Studio (termenii interzic aplicațiile pentru sub 18 ani).
ROBO_MODEL = os.environ.get("ROBO_MODEL", "").strip() or ("baidu/ernie-5.5-flash-preview:free" if ROBO_PROVIDER == "openrouter" else "claude-sonnet-5-5")
# OpenRouter: modele de rezervă încercate în ordine când primul e ocupat sau indisponibil (doar gratuite, ca să nu coste nimic)
ROBO_FALLBACK_MODELS = [m.strip() for m in (os.environ.get("ROBO_FALLBACK_MODELS", "").strip() or ("nvidia/nemotron-3-ultra-550b-a55b:free" if ROBO_PROVIDER == "openrouter" else "")).split(",") if m.strip()]
# OpenRouter: „allow” = acceptă și furnizori care păstrează / antrenează pe întrebări (decizia părintelui, 4 dec 2026: cele mai bune modele
# gratuite, NVIDIA, cer asta); „deny” = doar furnizori care nu păstrează nimic
ROBO_DATA_COLLECTION = "deny" if os.environ.get("ROBO_DATA_COLLECTION", "").strip().lower() == "deny" else "allow"
ROBO_PER_HOUR = int(os.environ.get("ROBO_MAX_PER_HOUR", "30"))
ROBO_BUDGET = float(os.environ.get("ROBO_MONTHLY_USD", "0.80"))          # plafonul lunar al jocului (în $), sub limita din Console
ROBO_API_URL = os.environ.get("ROBO_API_URL", "https://openrouter.ai/api" if ROBO_PROVIDER == "openrouter" else "https://api.anthropic.com").rstrip("/")
# $ pe milion de tokeni (intrare, ieșire), prețurile Anthropic din nov. 2026; un model necunoscut e socotit scump, ca plafonul să protejeze
ROBO_PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0), "claude-opus-5-5": (4.0, 20.0)}
ROBO_PRICE = (float(os.environ["ROBO_PRICE_IN"]), float(os.environ["ROBO_PRICE_OUT"])) if os.environ.get("ROBO_PRICE_IN") and os.environ.get("ROBO_PRICE_OUT") \
    else (0.0, 0.0) if ROBO_MODEL.endswith(":free") else ROBO_PRICES.get(ROBO_MODEL, (10.0, 50.0))
BACKUP_DAYS = int(os.environ.get("BACKUP_KEEP_DAYS", "30"))
SESSION_HOURS = int(os.environ.get("PARENT_SESSION_HOURS", "12"))
MAX_BODY = 8_000_000      # o poză cu foaia (JPEG micșorat în telefon) are de obicei sub 1 MB
PHOTO_DAYS = int(os.environ.get("PHOTO_KEEP_DAYS", "60"))
# notificări ntfy (etapa 3); fără NTFY_URL/NTFY_TOKEN nu se trimite nimic
NTFY_URL = os.environ.get("NTFY_URL", "").strip().rstrip("/")
NTFY_TOKEN = os.environ.get("NTFY_TOKEN", "").strip()
NTFY_PARENT = os.environ.get("NTFY_TOPIC_PARENT", "olimp-parinte").strip()
NTFY_CHILD = os.environ.get("NTFY_TOPIC_CHILD", "olimp-robert").strip()
APP_URL = os.environ.get("APP_URL", "").strip()
WHISPER_URL = os.environ.get("WHISPER_URL", "").strip().rstrip("/")
READ_PASS = float(os.environ.get("READ_PASS", "0.85"))   # citit cu voce tare: cât din propoziție trebuie să se înțeleagă   # transcriere locală (whisper.cpp) pentru proba de vorbire
REMINDERS = os.environ.get("REMINDERS", "1").strip() not in ("0", "no", "off")   # copia de test: REMINDERS=0

LOCK = threading.Lock()
MIME = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".webmanifest": "application/manifest+json", ".png": "image/png", ".svg": "image/svg+xml", ".ico": "image/x-icon", ".css": "text/css",
        ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".webm": "audio/webm", ".ogg": "audio/ogg", ".wav": "audio/wav", ".jpg": "image/jpeg"}

# ---------------- bază de date ----------------
def db():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    return con

def init_db():
    DATA.mkdir(parents=True, exist_ok=True)
    with db() as con:
        con.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT NOT NULL, updated INTEGER NOT NULL)")
        # caietul de greșeli (planul B4): cutia 1–3, termenul următoarei repetări; done = învățată
        con.execute("CREATE TABLE IF NOT EXISTS review (key TEXT NOT NULL, pi INTEGER NOT NULL, j INTEGER NOT NULL, box INTEGER NOT NULL DEFAULT 1, "
                    "due TEXT NOT NULL, added INTEGER NOT NULL, last INTEGER, done INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (key, pi, j))")
        con.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, expires INTEGER NOT NULL)")
        con.execute("CREATE TABLE IF NOT EXISTS robo_log (ts INTEGER NOT NULL)")
        # etapa 2: serverul ține evidența răspunsurilor verificate (sursa de adevăr pentru „corect”)
        con.execute("CREATE TABLE IF NOT EXISTS checks (key TEXT NOT NULL, pi INTEGER NOT NULL, sc TEXT NOT NULL, j INTEGER NOT NULL, "
                    "ok INTEGER NOT NULL DEFAULT 0, tries INTEGER NOT NULL DEFAULT 0, val TEXT, ts INTEGER NOT NULL, PRIMARY KEY (key, pi, sc, j))")
        con.execute("CREATE TABLE IF NOT EXISTS probe_awards (key TEXT NOT NULL, pi INTEGER NOT NULL, stars INTEGER, crystals REAL, updated INTEGER NOT NULL, PRIMARY KEY (key, pi))")
        con.execute("CREATE TABLE IF NOT EXISTS sync_attempts (id TEXT PRIMARY KEY, ts INTEGER NOT NULL)")
        con.execute("CREATE INDEX IF NOT EXISTS sync_attempts_ts ON sync_attempts (ts)")
        con.execute("DELETE FROM sync_attempts WHERE ts < ?", (int(time.time()) - 30 * 86400,))
        # jurnal de evenimente (verificări, soluții și gemene deschise) — baza pentru cristale și recapitulare
        con.execute("CREATE TABLE IF NOT EXISTS events (ts INTEGER NOT NULL, kind TEXT NOT NULL, key TEXT, pi INTEGER, sc TEXT, j INTEGER, "
                    "u TEXT, val TEXT, ok INTEGER, parent INTEGER NOT NULL DEFAULT 0)")
        # etapa 3: demonstrațiile trimise spre validare (poză + autoevaluare) și nota părintelui
        con.execute("CREATE TABLE IF NOT EXISTS proofs (key TEXT NOT NULL, pi INTEGER NOT NULL, sc TEXT NOT NULL, j INTEGER NOT NULL, "
                    "photo TEXT, self INTEGER, grade INTEGER, miss INTEGER NOT NULL DEFAULT 0, submitted INTEGER NOT NULL, graded INTEGER, "
                    "PRIMARY KEY (key, pi, sc, j))")
        con.execute("CREATE TABLE IF NOT EXISTS grade_links (token TEXT PRIMARY KEY, key TEXT, pi INTEGER, sc TEXT, j INTEGER, expires INTEGER, used INTEGER)")
        for col in ("text TEXT", "audio TEXT", "transcript TEXT", "asr TEXT", "note TEXT", "lint TEXT"):   # etapa 7: compuneri, vorbire, comentariul părintelui
            try:
                con.execute("ALTER TABLE proofs ADD COLUMN " + col)
            except sqlite3.OperationalError:
                pass
        con.execute("CREATE TABLE IF NOT EXISTS placement (id TEXT PRIMARY KEY, created INTEGER NOT NULL, updated INTEGER NOT NULL, data TEXT NOT NULL)")
        # etapa 4: cristalele CHELTUITE / corecțiile părintelui (cele câștigate se calculează din jurnal, vezi crystals())
        con.execute("CREATE TABLE IF NOT EXISTS crystal_spend (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER NOT NULL, amount REAL NOT NULL, reason TEXT NOT NULL)")

def kv_get(k, default=None):
    with db() as con:
        r = con.execute("SELECT v, updated FROM kv WHERE k=?", (k,)).fetchone()
    return (json.loads(r[0]), r[1]) if r else (default, 0)

def kv_set(k, v):
    now = int(time.time() * 1000)
    with LOCK, db() as con:
        con.execute("INSERT INTO kv(k,v,updated) VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, updated=excluded.updated",
                    (k, json.dumps(v, ensure_ascii=False), now))
    return now

def kv_del(k):
    with LOCK, db() as con:
        con.execute("DELETE FROM kv WHERE k=?", (k,))

# ---------------- parolă și sesiuni ----------------
def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000).hex()
    return {"salt": salt, "hash": h}

def check_pw(pw):
    auth, _ = kv_get("auth")
    if not auth:
        return False
    return hmac.compare_digest(hash_pw(pw, auth["salt"])["hash"], auth["hash"])

def new_session():
    tok = secrets.token_urlsafe(32)
    with LOCK, db() as con:
        con.execute("DELETE FROM sessions WHERE expires < ?", (int(time.time()),))
        con.execute("INSERT INTO sessions VALUES (?,?)", (tok, int(time.time()) + SESSION_HOURS * 3600))
    return tok

def valid_session(tok):
    if not tok:
        return False
    with db() as con:
        r = con.execute("SELECT expires FROM sessions WHERE token=?", (tok,)).fetchone()
    return bool(r and r[0] > time.time())

def end_session(tok):
    with LOCK, db() as con:
        con.execute("DELETE FROM sessions WHERE token=?", (tok,))

FAILS = {"n": 0, "until": 0}

# ---------------- backup ----------------
def backup_now():
    bdir = DATA / "backups"
    bdir.mkdir(exist_ok=True)
    dest = bdir / time.strftime("olimp-%Y-%m-%d.db")
    with db() as src, sqlite3.connect(dest) as dst:
        src.backup(dst)
    cutoff = time.time() - BACKUP_DAYS * 86400
    for f in bdir.glob("olimp-*.db"):
        if f.stat().st_mtime < cutoff:
            f.unlink()
    pcut = time.time() - PHOTO_DAYS * 86400
    for f in list((DATA / "photos").glob("*.jpg")) + list((DATA / "rec").glob("*")):
        if f.stat().st_mtime < pcut:
            f.unlink()
    return dest

EXPORT_DIR = os.environ.get("EXPORT_DIR", "").strip()   # copie pentru backup-ul de noapte al serverului (Backrest → QNAP)

def export_now():
    """Copiază în EXPORT_DIR: baza de date (copie consistentă), pozele și înregistrările. Fișierele șterse aici se șterg și acolo."""
    if not EXPORT_DIR:
        return None
    import shutil
    dst = Path(EXPORT_DIR); dst.mkdir(parents=True, exist_ok=True)
    tmp = dst / "olimp.db.tmp"
    with db() as src, sqlite3.connect(tmp) as out:
        src.backup(out)
    tmp.replace(dst / "olimp.db")
    n = 0
    for sub in ("photos", "rec"):
        s, d = DATA / sub, dst / sub
        d.mkdir(exist_ok=True)
        have = {f.name for f in s.glob("*")} if s.is_dir() else set()
        for f in d.glob("*"):
            if f.name not in have:
                f.unlink()
        for name in have:
            if not (d / name).exists():
                shutil.copy2(s / name, d / name); n += 1
    (dst / "CITESTE-MA.txt").write_text("Copia de siguranță a jocului Expediția Olimp (făcută zilnic la 03:00, apoi preluată de Backrest pe QNAP).\n"
                                     "Restaurare: oprești containerul, pui olimp.db, photos/ și rec/ înapoi în volumul /data, pornești containerul.\n", encoding="utf-8")
    return n

def backup_loop():
    """Backup local la pornire și apoi în fiecare zi la 03:00, cu export pentru backup-ul de pe QNAP (03:15)."""
    while True:
        try:
            backup_now()
            n = export_now()
            if n is not None:
                print(f"export pentru backup: baza de date + {n} fișiere noi", flush=True)
        except Exception as e:
            print("backup failed:", e, flush=True)
        now = time.time()
        nxt = datetime.datetime.now().replace(hour=3, minute=0, second=0, microsecond=0)
        if nxt.timestamp() <= now + 60:
            nxt += datetime.timedelta(days=1)
        time.sleep(max(60, nxt.timestamp() - now))

# ---------------- Robo ----------------
ROBO_DATA = {}
def load_robo():
    global ROBO_DATA
    p = APP / "robo.json"
    if p.exists():
        ROBO_DATA = json.loads(p.read_text(encoding="utf-8"))

def robo_allowed():
    hour_ago = int(time.time()) - 3600
    with LOCK, db() as con:
        con.execute("DELETE FROM robo_log WHERE ts < ?", (hour_ago,))
        n = con.execute("SELECT COUNT(*) FROM robo_log").fetchone()[0]
        if n >= ROBO_PER_HOUR:
            return False
        con.execute("INSERT INTO robo_log VALUES (?)", (int(time.time()),))
    return True

ROBO_LOCK = threading.Lock()

def robo_month():
    return time.strftime("%Y-%m", time.gmtime())   # luna în UTC, ca limita din Console (se resetează pe 1, 00:00 UTC)

def robo_usage():
    u, _ = kv_get("robo_usage", {})
    m = u.get("months", {}).get(robo_month(), {})
    blk = u.get("blocked") if (u.get("blocked") or {}).get("month") == robo_month() else None
    day = u.get("blocked_day") if (u.get("blocked_day") or {}).get("day") == time.strftime("%Y-%m-%d", time.gmtime()) else None
    return {"month": robo_month(), "usd": round(m.get("usd", 0.0), 6), "n": m.get("n", 0), "in": m.get("in", 0), "out": m.get("out", 0),
            "budget": ROBO_BUDGET, "blocked": blk, "blocked_day": day}

def robo_today():
    return time.strftime("%Y-%m-%d", time.gmtime())

def robo_over():
    u = robo_usage()
    return u["usd"] >= ROBO_BUDGET or bool(u["blocked"]) or bool(u["blocked_day"])

def robo_block_day(reason, notify=False):
    """Oprește Robo până la miezul nopții UTC (limita zilnică a modelelor gratuite sau o setare de corectat la furnizor)."""
    with ROBO_LOCK:
        u, _ = kv_get("robo_usage", {})
        u["blocked_day"] = {"day": robo_today(), "at": int(time.time()), "reason": reason}
        kv_set("robo_usage", u)
    if notify:
        ntfy(NTFY_PARENT, "Robo s-a oprit azi", reason, click=(APP_URL + "#parinte") if APP_URL else None, tags=["robot"])

def robo_record(usage, usd=None):
    """Adună costul unui răspuns (din tokenii raportați de API) la luna curentă. Dacă a răspuns modelul de rezervă,
    `usage.iterations` are câte o intrare pe încercare (cea refuzată + cea de rezervă): se adună toate."""
    parts = [x for x in (usage.get("iterations") or []) if isinstance(x, dict)] or [usage]
    tok = lambda x, k: int(x.get(k, 0) or 0)
    tin = sum(tok(x, "input_tokens") + tok(x, "cache_creation_input_tokens") + tok(x, "cache_read_input_tokens") + tok(x, "prompt_tokens") for x in parts)
    tout = sum(tok(x, "output_tokens") + tok(x, "completion_tokens") for x in parts)
    if usd is None:
        usd = (tin * ROBO_PRICE[0] + tout * ROBO_PRICE[1]) / 1e6
    with ROBO_LOCK:   # LOCK îl ia kv_set; aici doar citire-modificare-scriere
        u, _ = kv_get("robo_usage", {})
        m = u.setdefault("months", {}).setdefault(robo_month(), {"usd": 0.0, "n": 0, "in": 0, "out": 0})
        m["usd"] += usd; m["n"] += 1; m["in"] += tin; m["out"] += tout
        kv_set("robo_usage", u)
    return usd

def robo_block(reason):
    """Anthropic a refuzat din cauza limitei din Console sau a creditului: Robo se oprește până luna viitoare."""
    with ROBO_LOCK:
        u, _ = kv_get("robo_usage", {})
        u["blocked"] = {"month": robo_month(), "at": int(time.time()), "reason": reason}
        kv_set("robo_usage", u)
    ntfy(NTFY_PARENT, "Robo s-a oprit luna aceasta", reason, click=(APP_URL + "#parinte") if APP_URL else None, tags=["robot"])

ROBO_FALLBACK_BETA = "server-side-fallback-2026-07-01"

def robo_request_extra(model):
    """(câmpuri în plus, max_tokens, antete beta) pentru model.
    Implicit (decizia părintelui, 4 dec 2026): Sonnet 5.5 cu gândire adaptivă la efort MIC — gândește puțin doar când trebuie
    să verifice calculul lui Robert — și rezervă la refuz (`fallbacks: "default"`: Anthropic reia cererea pe alt model).
    Haiku 5.5: fără gândire, fără rezervă (nu există pentru Haiku). Alte modele: efort mic."""
    if "haiku" in model:
        return {"thinking": {"type": "disabled"}}, 400, []
    extra = {"thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}
    if model in ("claude-sonnet-5-5", "claude-opus-5-5"):
        extra["fallbacks"] = "default"
        return extra, 1500, [ROBO_FALLBACK_BETA]
    return {"output_config": {"effort": "low"}}, 2000, []

class RoboRefused(Exception):
    pass

def robo_answer(key, pi, hints_seen, question, unit=None):
    pr = (ROBO_DATA.get(key) or [None] * 10)[pi] if key in ROBO_DATA and 0 <= pi < len(ROBO_DATA[key]) else None
    if not pr:
        raise ValueError("problemă necunoscută")
    hu = pr.get("hu") or []
    mine = [h for h, x in zip(pr["hints"], hu) if x == unit] if unit and len(hu) == len(pr["hints"]) else pr["hints"]
    seen = mine[:max(0, min(len(mine), hints_seen))]
    system = ("Ești Robo, copilotul prietenos al unui elev de clasa a V-a (11 ani) care se pregătește pentru olimpiada de "
              "matematică din România. Răspunzi DOAR în limba română, cald și încurajator. REGULI: nu da niciodată rezultatul "
              "final și nici rezolvarea completă; dă cel mult un pas mic sau pune o întrebare care îl ghidează; maximum 4 "
              "propoziții scurte; scrie formulele simplu (2^10, 3·4), fără LaTeX și fără markdown. Dacă întrebarea nu este "
              "despre problemă, readu-l politicos la problemă.")
    user = (f"PROBLEMA: {pr['statement'] or '(enunțul este în subiectul oficial al concursului)'}\n"
            f"CERINȚE: {' | '.join(pr['parts'])}\n"
            f"INDICII DEJA PRIMITE: {' | '.join(seen) or 'niciunul'}\n"
            f"TOATE INDICIILE (pentru tine, nu le dezvălui deodată): {' | '.join(pr['hints'])}\n"
            + (f"SOLUȚIA (doar pentru tine, NU o dezvălui): {pr['sol']}\n" if pr.get("sol") else "")
            + (f"PUNCTUL LA CARE ÎNTREABĂ: {unit})\n" if unit and unit != "*" else "")
            + f"ÎNTREBAREA ELEVULUI: {question[:600]}")
    if ROBO_PROVIDER == "openrouter":
        return robo_answer_openrouter(system, user)
    extra, max_tokens, betas = robo_request_extra(ROBO_MODEL)
    body = json.dumps({"model": ROBO_MODEL, "max_tokens": max_tokens, "system": system,
                       "messages": [{"role": "user", "content": user}], **extra}).encode()
    headers = {"x-api-key": API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    if betas:
        headers["anthropic-beta"] = ",".join(betas)
    req = urllib.request.Request(ROBO_API_URL + "/v1/messages", data=body, method="POST", headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.loads(r.read())
    robo_record(out.get("usage") or {})
    text = "".join(b.get("text", "") for b in out.get("content", []) if b.get("type") == "text").strip()
    if out.get("stop_reason") == "refusal" or not text:
        raise RoboRefused(out.get("stop_reason"))
    return robo_plain(text)

def robo_answer_openrouter(system, user):
    """OpenRouter: `models` = modelul ales + rezervele (încercate în ordine dacă primul e ocupat), gândire scurtă (efort mic, nearătată),
    `data_collection: deny` = doar furnizori care NU păstrează / nu antrenează pe întrebările lui Robert. Fără antete de identificare."""
    models = [ROBO_MODEL] + [m for m in ROBO_FALLBACK_MODELS if m != ROBO_MODEL]
    body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "max_tokens": 2000,
            "reasoning": {"effort": "low", "exclude": True}, "provider": {"data_collection": ROBO_DATA_COLLECTION}}
    body.update({"models": models} if len(models) > 1 else {"model": ROBO_MODEL})
    req = urllib.request.Request(ROBO_API_URL + "/v1/chat/completions", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + API_KEY, "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        out = json.loads(r.read())
    usage = out.get("usage") or {}
    cost = usage.get("cost")
    robo_record(usage, float(cost) if isinstance(cost, (int, float)) else None)
    ch = (out.get("choices") or [{}])[0]
    text = ((ch.get("message") or {}).get("content") or "").strip() if isinstance((ch.get("message") or {}).get("content"), str) else ""
    if not text or ch.get("finish_reason") in ("content_filter",):
        raise RoboRefused(ch.get("finish_reason"))
    return robo_plain(text)

ROBO_TEX = [(r"\\cdot", "·"), (r"\\times", "×"), (r"\\ldots|\\dots|\\cdots", "…"), (r"\\le(?![a-z])|\\leq", "≤"), (r"\\ge(?![a-z])|\\geq", "≥"),
            (r"\\ne(?![a-z])|\\neq", "≠"), (r"\\overline\{([^{}]*)\}", r"\1"), (r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)"),
            (r"\^\{([^{}]*)\}", r"^\1"), (r"\\(left|right)", ""), (r"\\text\{([^{}]*)\}", r"\1"), (r"\\quad", " ")]

def robo_plain(text):
    """Robert vede text simplu: unele modele scriu formule LaTeX ($2^{29}$, \\cdot) sau markdown (**…**) deși li se cere să nu o facă."""
    t = text.replace("$", "").replace("**", "").replace("__", "")
    for a, b in ROBO_TEX:
        t = re.sub(a, b, t)
    return re.sub(r"[ \t]+\n", "\n", t).strip()

# ---------------- verificarea răspunsurilor (etapa 2) ----------------
# Răspunsurile stau doar aici, în answers.json; telefonul primește doar corect/greșit și mesajul de ajutor.
# Funcțiile de mai jos sunt traducerea exactă a verificării care rula înainte în index.html (aceleași mesaje).
ANSWERS = {}
CONTENT_VERSION = ""
def load_answers():
    global ANSWERS, CONTENT_VERSION
    p = APP / "answers.json"
    raw = p.read_bytes() if p.exists() else b"{}"
    ANSWERS = json.loads(raw)
    pe = APP / "english_answers.json"          # traseul de engleză (cheile e1, e2, …)
    if pe.exists():
        raw_en = pe.read_bytes(); ANSWERS.update(json.loads(raw_en)); raw += raw_en
    CONTENT_VERSION = hashlib.md5(raw).hexdigest()[:12]   # telefonul își golește copia de soluții/gemene când se schimbă

def nums(s):
    return [int(x) for x in re.findall(r"\d+", str(s))]

def is_perm(a, n):
    return len(a) == n and set(a) == set(range(1, n + 1))

def check_arr(part, a):
    P = part.get("p") or {}
    k = part.get("k")
    if k == "sum2sq":
        if len(a) != 2:
            return False, "Scrie două numere."
        s = a[0] * a[0] + a[1] * a[1]
        return (True, "") if s == P["n"] else (False, f"{a[0]}² + {a[1]}² = {s}, nu {P['n']}.")
    if k == "circle":
        n = P["n"]
        if not is_perm(a, n):
            return False, f"Folosește fiecare număr de la 1 la {n} exact o dată."
        for i in range(n):
            t = [a[i], a[(i + 1) % n], a[(i + 2) % n]]
            if sum(t) > P["k"]:
                return False, f"Vecinii {', '.join(map(str, t))} au suma {sum(t)} > {P['k']}."
        return True, ""
    if k in ("rows3", "rowsT"):
        if not is_perm(a, 9):
            return False, "Folosește numerele 1–9 exact o dată."
        r = sorted(a[3 * i] + a[3 * i + 1] + a[3 * i + 2] for i in range(3))
        if k == "rows3":
            return (True, "") if r[1] == r[0] + 1 and r[2] == r[1] + 1 else (False, f"Sumele pe linii sunt {', '.join(map(str, r))} — nu sunt consecutive.")
        return (True, "") if r == sorted(P["t"]) else (False, f"Sumele pe linii sunt {', '.join(map(str, r))}.")
    if k == "cols":
        R, Cc = P["r"], P["c"]
        if not is_perm(a, R * Cc):
            return False, f"Folosește numerele 1–{R * Cc} exact o dată."
        cs = [sum(a[i * Cc + j] for i in range(R)) for j in range(Cc)]
        so = sorted(cs)
        if P.get("mode") == "equal":
            return (True, "") if all(x == cs[0] for x in cs) else (False, f"Sumele pe coloane: {', '.join(map(str, cs))}.")
        return (True, "") if all(i == 0 or x == so[i - 1] + 1 for i, x in enumerate(so)) else (False, f"Sumele pe coloane: {', '.join(map(str, cs))} — nu sunt consecutive.")
    return False, ""

def check_part(part, raw):
    t, raw = part["t"], str(raw)
    if t == "num":
        v = nums(re.sub(r"[ .]", "", raw))
        if len(v) != 1:
            return False, "Scrie un singur număr."
        return (True, "") if v[0] == part["v"] else (False, "Nu încă. Mai verifică o dată calculul.")
    if t == "str":
        return (True, "") if re.sub(r"\s", "", raw) in part["v"] else (False, "Nu încă.")
    if t == "set":
        v = sorted(set(nums(raw)))
        if not v:
            return False, "Scrie numerele, separate prin virgulă."
        alt = part.get("alt") or []
        if v == part["v"] or (alt and v == alt):
            return True, ""
        bad = [x for x in v if x not in part["v"] and x not in alt]
        if bad:
            return False, "Un număr nu verifică condițiile." if len(bad) == 1 else "Câteva numere nu verifică condițiile."
        return False, f"Ai găsit {len(v)} din {len(part['v'])}. Mai sunt — caută toate cazurile."
    if t == "pairs":
        v = nums(raw)
        if len(v) % 2:
            return False, "Scrie perechile complet, ex: (2,5)"
        u = list(dict.fromkeys(f"{v[i]},{v[i + 1]}" for i in range(0, len(v), 2)))
        want = [",".join(map(str, x)) for x in part["v"]]
        if len(u) == len(want) and all(x in want for x in u):
            return True, ""
        return False, "O pereche nu verifică." if any(x not in want for x in u) else "Mai sunt perechi."
    if t in ("yn", "cmp", "mc"):
        return (True, "") if raw == part["v"] else (False, "Nu e varianta corectă. Gândește-te din nou.")
    if t == "txt":      # engleză: fără diferență de majuscule, spații în plus sau punct final
        return (True, "") if en_norm(raw) in [en_norm(x) for x in part["v"]] else (False, "Nu încă. Mai citește o dată regula de sus.")
    if t == "read":     # se verifică doar prin /api/read (înregistrare + Whisper)
        return False, "Citește propoziția cu voce tare: apasă pe microfon."
    if t == "fix":      # engleză, „corectează propoziția”: EXACT (majuscule, apostrof, punctuație)
        r = en_ws(raw)
        if r in [en_ws(x) for x in part["v"]]:
            return True, ""
        if r.lower() in [en_ws(x).lower() for x in part["v"]]:
            return False, "Aproape! Verifică literele mari."
        if en_norm(raw) in [en_norm(x) for x in part["v"]]:
            return False, "Aproape! Verifică apostroful și punctuația."
        return False, "Mai sunt greșeli în propoziție. Citește-o cuvânt cu cuvânt."
    if t == "arr":
        return check_arr(part, nums(raw))
    return False, ""

def en_ws(x):
    return re.sub(r"\s+", " ", str(x).replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip()

def en_norm(x):
    return re.sub(r"[\s.!?,]+$", "", en_ws(x).lower()).strip().strip('"')

def answer_text(part):
    t = part["t"]
    if t == "set":
        return ", ".join(map(str, part["v"]))
    if t == "pairs":
        return ", ".join("(" + ", ".join(map(str, x)) + ")" for x in part["v"])
    if t in ("str", "txt", "fix"):
        return part["v"][0]
    if t == "arr":
        return "vezi soluția"
    return str(part.get("v", ""))

AUTO_TYPES = ("num", "set", "str", "pairs", "yn", "cmp", "mc", "arr", "txt", "fix", "read")
VALIDATED = ("proof", "write", "speak")   # le notează părintele

def find_prob(key, pi):
    a = ANSWERS.get(key) or {}
    probs = a.get("probs") or []
    if not (isinstance(pi, int) and 0 <= pi < len(probs)):
        raise ValueError("problemă necunoscută")
    return probs[pi]

def find_part(key, pi, sc, j):
    """sc: 'o' problema, 't' geamăna; 'oc' / 'tc' = pasul de control al demonstrației j (etapa 3)."""
    pr = find_prob(key, pi)
    base = sc[:1]
    parts = pr["parts"] if base == "o" else (pr.get("tw") or {}).get("parts") if base == "t" else None
    if not parts or sc not in ("o", "t", "oc", "tc") or not (isinstance(j, int) and 0 <= j < len(parts)):
        raise ValueError("punct necunoscut")
    if sc.endswith("c"):
        if not parts[j].get("c"):
            raise ValueError("punctul nu are pas de control")
        return parts[j]["c"]
    return parts[j]

def log_event(con, kind, key=None, pi=None, sc=None, j=None, u=None, val=None, ok=None, parent=False):
    con.execute("INSERT INTO events (ts, kind, key, pi, sc, j, u, val, ok, parent) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (int(time.time()), kind, key, pi, sc, j, u, None if val is None else str(val)[:200], ok, 1 if parent else 0))

def record_check(key, pi, sc, j, val, ok, parent=False, attempt=None):
    """Înregistrează verificarea o singură dată. Răspunsurile părintelui rămân doar în jurnal."""
    now = int(time.time())
    with LOCK, db() as con:
        if attempt:
            con.execute("DELETE FROM sync_attempts WHERE ts < ?", (now - 30 * 86400,))
            if not con.execute("INSERT OR IGNORE INTO sync_attempts VALUES (?,?)", (attempt, now)).rowcount:
                return
        if parent:
            log_event(con, "check", key, pi, sc, j, val=val, ok=1 if ok else 0, parent=True)
            return
        con.execute("INSERT INTO checks (key, pi, sc, j, ok, tries, val, ts) VALUES (?,?,?,?,?,1,?,?) "
                    "ON CONFLICT(key, pi, sc, j) DO UPDATE SET ok = MAX(ok, excluded.ok), tries = tries + 1, val = excluded.val, ts = excluded.ts",
                    (key, pi, sc, j, 1 if ok else 0, str(val)[:200], now))
        log_event(con, "check", key, pi, sc, j, val=val, ok=1 if ok else 0, parent=parent)
    if ok:
        threading.Thread(target=award_badges, daemon=True).start()

def checks_for(key=None):
    with db() as con:
        q = "SELECT key, pi, sc, j, ok, val FROM checks" + (" WHERE key=?" if key else "")
        return con.execute(q, (key,) if key else ()).fetchall()

def sanitize_progress(prog):
    """„Corect” vine doar de la server: orice ok trimis de telefon e înlocuit cu ce s-a verificat aici."""
    m = prog.get("m") or {}
    ver = {}
    for key, pi, sc, j, ok, val in checks_for():
        ver[(key, pi, sc, j)] = (ok, val)
    pf = {}
    with db() as con:
        for key, pi, sc, j, self_, grade, miss, sub, gr, note in con.execute("SELECT key, pi, sc, j, self, grade, miss, submitted, graded, note FROM proofs"):
            pf[(key, pi, sc, j)] = (self_, grade, miss, sub, gr, note)
    # ce a verificat serverul apare în progres chiar dacă telefonul nu l-a trimis încă (alt dispozitiv, verificare din coadă)
    for (key, pi, sc, j), (ok, val) in ver.items():
        if not ok or sc not in ("o", "t") or key not in ANSWERS or "grid" in ANSWERS[key]:
            continue
        mk = m.setdefault(key, {"p": {}, "done": False, "t": 0, "stars": 0})
        p = mk.setdefault("p", {}).setdefault(str(pi), {"h": 0, "ai": 0, "sol": False, "parts": {}})
        if sc == "t" and not isinstance(p.get("tw"), dict):
            continue
        parts = p.setdefault("parts", {}) if sc == "o" else p["tw"].setdefault("parts", {})
        parts.setdefault(str(j), {"ok": True, "tries": 1, "gave": False, "self": None, "val": val or ""})
    # Proba trimisă și nota sunt confirmate în tabelul proofs chiar dacă telefonul
    # nu mai apucă să sincronizeze starea locală după trimitere.
    for key, pi, sc, j in pf:
        if sc != "o" or key not in ANSWERS or "grid" in ANSWERS[key]:
            continue
        try:
            if find_part(key, pi, sc, j)["t"] not in VALIDATED:
                continue
        except (ValueError, KeyError, TypeError):
            continue
        mk = m.setdefault(key, {"p": {}, "done": False, "t": 0, "stars": 0})
        p = mk.setdefault("p", {}).setdefault(str(pi), {"h": 0, "ai": 0, "sol": False, "parts": {}})
        p.setdefault("parts", {}).setdefault(str(j), {})
    def fix_proof(st, key, pi, sc, j):
        c = st.get("c") if isinstance(st.get("c"), dict) else {}
        c["ok"] = bool(ver.get((key, pi, sc + "c", j), (0,))[0]); st["c"] = c
        r = pf.get((key, pi, sc, j))
        st["sub"] = bool(r); st["grade"] = r[1] if r else None; st["miss"] = bool(r and r[2]); st["note"] = r[5] if r else None
        if r:
            st["self"] = r[0]
    for key, mk in m.items():
        if not isinstance(mk, dict):
            continue
        a = ANSWERS.get(key) or {}
        if "grid" in a:
            g = mk.get("g")
            if not isinstance(g, dict):
                continue
            ans, res = {}, {}
            for i, q in enumerate(a["grid"]):
                r = ver.get((key, i, "g", 0))
                if r:
                    k = int(r[1])
                    ans[str(i)] = k
                    res[str(i)] = {"ok": bool(r[0]), "a": q["a"], "why": q["why"]}
            g["ans"], g["res"] = ans, res
            g["correct"] = sum(1 for x in res.values() if x["ok"])
            g["sub"] = len(res) == len(a["grid"])
            continue
        for spi, p in (mk.get("p") or {}).items():
            if not isinstance(p, dict) or not spi.isdigit():
                continue
            try:
                pr = find_prob(key, int(spi))
            except ValueError:
                continue
            for sc, parts, defs in (("o", p.get("parts") or {}, pr["parts"]), ("t", (p.get("tw") or {}).get("parts") or {} if isinstance(p.get("tw"), dict) else {}, (pr.get("tw") or {}).get("parts") or [])):
                for sj, st in parts.items():
                    if not (isinstance(st, dict) and sj.isdigit()):
                        continue
                    j = int(sj)
                    st["ok"] = bool(ver.get((key, int(spi), sc, j), (0,))[0])
                    if j < len(defs) and defs[j]["t"] == "proof":
                        fix_proof(st, key, int(spi), sc, j)
                    elif j < len(defs) and defs[j]["t"] in ("write", "speak"):
                        r = pf.get((key, int(spi), sc, j))
                        st["sub"] = bool(r); st["grade"] = r[1] if r else None; st["miss"] = bool(r and r[2]); st["note"] = r[5] if r else None
    return {"m": m}

def migrate_v2():
    """O singură dată: progresul salvat înainte de etapa 2 (când telefonul decidea „corect”) devine verificat pe server."""
    done, _ = kv_get("migrated_v2")
    if done:
        return
    prog, _ = kv_get("progress", {"m": {}})
    n = 0
    now = int(time.time())
    with LOCK, db() as con:
        for key, mk in (prog.get("m") or {}).items():
            a = ANSWERS.get(key) or {}
            if "grid" in a:
                for si, k in ((mk.get("g") or {}).get("ans") or {}).items():
                    i = int(si)
                    if 0 <= i < len(a["grid"]):
                        con.execute("INSERT OR IGNORE INTO checks VALUES (?,?,?,?,?,?,?,?)", (key, i, "g", 0, int(a["grid"][i]["a"] == k), 1, str(k), now)); n += 1
                continue
            for spi, p in (mk.get("p") or {}).items():
                for sc, parts in (("o", p.get("parts") or {}), ("t", (p.get("tw") or {}).get("parts") or {})):
                    for sj, st in parts.items():
                        if isinstance(st, dict) and st.get("ok"):
                            con.execute("INSERT OR IGNORE INTO checks VALUES (?,?,?,?,?,?,?,?)", (key, int(spi), sc, int(sj), 1, st.get("tries") or 1, str(st.get("val", "")), now)); n += 1
        log_event(con, "migrate_v2", val=n)
    kv_set("migrated_v2", {"at": now, "rows": n})
    print("migrare etapa 2:", n, "răspunsuri preluate din progresul vechi", flush=True)

# ---------------- transcrierea înregistrărilor (whisper.cpp, local) ----------------
REC_EXT = {"audio/mp4": "m4a", "audio/aac": "m4a", "audio/x-m4a": "m4a", "audio/webm": "webm", "audio/ogg": "ogg", "audio/wav": "wav", "audio/mpeg": "mp3"}
REC_MIME = {"m4a": "audio/mp4", "webm": "audio/webm", "ogg": "audio/ogg", "wav": "audio/wav", "mp3": "audio/mpeg"}

def whisper_text(path, timeout=600, secs=None):
    """Trimite un fișier audio la whisper.cpp → (text, secunde). Pentru clipuri scurte (secs știut) se micșorează
    fereastra audio (audio_ctx, 50 pe secundă): o propoziție se verifică în ~3 s în loc de ~10 s."""
    data = path.read_bytes(); b = "----olimp" + secrets.token_hex(8)
    fields = [("response_format", "verbose_json"), ("temperature", "0")]
    if secs:
        fields.append(("audio_ctx", str(max(256, min(1500, int(secs * 50) + 100)))))
    body = b"".join([f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in fields])
    body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode() + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(WHISPER_URL + "/inference", data=body, method="POST", headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    out = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
    return re.sub(r"\s+", " ", out.get("text") or "").strip(), float(out.get("duration") or 0)

NUMW = {str(i): w for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
def read_words(x):
    x = x.lower().replace("’", "'").replace("-", " ")
    return [NUMW.get(w, w) for w in re.findall(r"[a-z0-9']+", x.replace("'", ""))]

def compare_read(target, heard):
    """Ce cuvinte din propoziție s-au înțeles (cea mai lungă subsecvență comună) → (cuvinte cu ok, scor 0–1)."""
    t, h = read_words(target), read_words(heard)
    L = [[0] * (len(h) + 1) for _ in range(len(t) + 1)]
    for i in range(len(t) - 1, -1, -1):
        for j in range(len(h) - 1, -1, -1):
            L[i][j] = L[i + 1][j + 1] + 1 if t[i] == h[j] else max(L[i + 1][j], L[i][j + 1])
    ok, i, j = [False] * len(t), 0, 0
    while i < len(t) and j < len(h):
        if t[i] == h[j]: ok[i] = True; i += 1; j += 1
        elif L[i + 1][j] >= L[i][j + 1]: i += 1
        else: j += 1
    words = re.findall(r"\S+", target)
    flags = []
    k = 0
    for w in words:   # cuvintele afișate (cu punctuație) ↔ cuvintele comparate
        n = len(read_words(w))
        flags.append(all(ok[k:k + n]) if n else True); k += n
    return [{"w": w, "ok": f} for w, f in zip(words, flags)], (sum(ok) / len(t) if t else 0)

def transcribe(key, pi, sc, j, path):
    """Trimite înregistrarea la whisper.cpp și salvează textul + durata + cuvinte pe minut. Rulează în fundal."""
    if not WHISPER_URL:
        return
    def go():
        try:
            data = path.read_bytes(); b = "----olimp" + secrets.token_hex(8)
            body = b"".join([f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
                             for k, v in (("response_format", "verbose_json"), ("temperature", "0"))])
            body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode() + data + f"\r\n--{b}--\r\n".encode()
            req = urllib.request.Request(WHISPER_URL + "/inference", data=body, method="POST", headers={"Content-Type": f"multipart/form-data; boundary={b}"})
            out = json.loads(urllib.request.urlopen(req, timeout=600).read())
            text = re.sub(r"\s+", " ", out.get("text") or "").strip()
            secs = float(out.get("duration") or 0)
            n = len(re.findall(r"[A-Za-z']+", text))
            asr = {"secs": round(secs, 1), "words": n, "wpm": round(n / secs * 60) if secs > 3 else None}
            with LOCK, db() as con:
                con.execute("UPDATE proofs SET transcript=?, asr=? WHERE key=? AND pi=? AND sc=? AND j=?", (text, json.dumps(asr), key, pi, sc, j))
        except Exception as e:
            print("whisper:", e, flush=True)
            with LOCK, db() as con:
                con.execute("UPDATE proofs SET asr=? WHERE key=? AND pi=? AND sc=? AND j=?", (json.dumps({"error": "transcrierea nu a mers"}), key, pi, sc, j))
    threading.Thread(target=go, daemon=True).start()

# ---------------- notificări ntfy și etichete (etapa 3) ----------------
PUBLIC = {}
PUBLIC_EN = {}
def load_public():
    global PUBLIC, PUBLIC_EN
    p = STATIC / "content.json"
    PUBLIC = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    pe = STATIC / "english.json"
    PUBLIC_EN = json.loads(pe.read_text(encoding="utf-8")) if pe.exists() else {}

def do_grade(key, pi, sc, j, grade, miss=False, note=None):
    """Nota părintelui pentru o demonstrație / compunere / înregistrare + notificarea pentru copil. False dacă nu a fost trimisă."""
    with LOCK, db() as con:
        cur = con.execute("UPDATE proofs SET grade=?, miss=?, graded=?, note=? WHERE key=? AND pi=? AND sc=? AND j=?",
                          (grade, int(miss), int(time.time()), note, key, pi, sc, j))
        kind = con.execute("SELECT audio IS NOT NULL FROM proofs WHERE key=? AND pi=? AND sc=? AND j=?", (key, pi, sc, j)).fetchone()
        if not cur.rowcount:
            return False
        log_event(con, "proof_grade", key, pi, sc, j, val=grade, ok=int(miss), parent=True)
        ctl_ok = con.execute("SELECT ok FROM checks WHERE key=? AND pi=? AND sc=? AND j=?", (key, pi, sc + "c", j)).fetchone()
        con.execute("UPDATE grade_links SET used=? WHERE key=? AND pi=? AND sc=? AND j=? AND used IS NULL", (int(time.time()), key, pi, sc, j))
    stars = grade if grade else (1 if ctl_ok and ctl_ok[0] else 0)
    lbl, q = part_label(key, pi, sc, j)
    verdict = {3: "complet", 2: "jumătate", 0: "nu e încă bună"}[grade]
    if key.startswith("e"):
        verdict = {3: "foarte bună", 2: "bună, cu de lucru", 0: "de refăcut"}[grade]
    msg = f"{mission_label(key)} · {lbl}: {verdict} · {'★' * stars or 'fără stele'}"
    if miss and key.startswith("e") and kind and kind[0]:
        msg += "\nMai lucrează la pronunție și la gramatică: ascultă-te din nou și repetă propozițiile mai rar."
    elif miss and key.startswith("e"):
        msg += "\nIdeile sunt bune, dar sunt greșeli de scriere (majuscule, apostrof, ortografie). La examen contează, așa că recitește înainte să trimiți."
    elif miss:
        msg += "\nRezultatul e bun, dar pe foaie lipsesc pași. La concurs ai fi pierdut puncte, așa că data viitoare scrie fiecare pas."
    if note:
        msg += "\nMesaj: " + note
    ntfy(NTFY_CHILD, "Părintele a verificat " + ("înregistrarea" if kind and kind[0] else "compunerea" if key.startswith("e") else "demonstrația"), msg, click=APP_URL or None, tags=["star"])
    prog, _ = kv_get("progress", {"m": {}})
    kv_set("progress", sanitize_progress(prog))
    award_badges()
    return True

def grade_actions(key, pi, sc, j):
    """Trei butoane în notificarea părintelui (ntfy „http” actions), cu un cod de unică folosință, valabil 14 zile."""
    if not APP_URL:
        return None
    t = secrets.token_urlsafe(24)
    with LOCK, db() as con:
        con.execute("DELETE FROM grade_links WHERE expires < ?", (int(time.time()),))
        con.execute("INSERT INTO grade_links (token, key, pi, sc, j, expires, used) VALUES (?,?,?,?,?,?,NULL)", (t, key, pi, sc, j, int(time.time()) + 14 * 86400))
    labels = [("Foarte bun ★★★", 3), ("Bun ★★", 2), ("De refăcut", 0)] if key.startswith("e") else [("Complet ★★★", 3), ("Jumătate ★★", 2), ("Nimic", 0)]
    return [{"action": "http", "label": lb, "url": APP_URL + "api/grade-link", "method": "POST", "clear": True,
             "headers": {"Content-Type": "application/json"}, "body": json.dumps({"t": t, "g": g})} for lb, g in labels]

def mission_label(key):
    if key.startswith("e"):
        for m in PUBLIC_EN.get("missions") or []:
            if f"e{m['nr']}" == key:
                return f"Engleză {m['nr']} · {m['tema']}"
    if key.startswith("f"):
        f = (PUBLIC.get("fise") or {}).get(key[1:]) or {}
        return f"Misiunea {key[1:]} · {f.get('tema', '')}".strip(" ·")
    for b in PUBLIC.get("bosses") or []:
        if "s-" + b["id"] == key:
            return b["titlu"]
    return key

def part_label(key, pi, sc, j):
    if key.startswith("e"):
        try:
            sec = next(m for m in PUBLIC_EN["missions"] if f"e{m['nr']}" == key)["probs"][pi]
            return sec["title"], re.sub(r"<[^>]+>", "", sec["parts"][j]["q"])
        except Exception:
            return f"Secțiunea {pi + 1}", ""
    boss = key.startswith("s-")
    try:
        parts = find_prob(key, pi)["parts"] if sc == "o" else find_prob(key, pi)["tw"]["parts"]
        u = parts[j].get("u", "*")
    except Exception:
        u = "*"
    pub_q = ""
    try:
        pp = (PUBLIC["fise"][key[1:]]["probs"] if not boss else next(b for b in PUBLIC["bosses"] if "s-" + b["id"] == key)["probs"])[pi]
        pub_q = pp["parts"][j]["q"] if sc == "o" else ""
    except Exception:
        pass
    lbl = f"{'Problema' if boss else 'Proba'} {pi + 1}" + ("" if u == "*" else f", punctul {u})") + (" · geamăna" if sc == "t" else "")
    return lbl, re.sub(r"<[^>]+>", "", pub_q)

def ntfy(topic, title, msg, click=None, tags=None, priority=None, actions=None):
    if not (NTFY_URL and NTFY_TOKEN and topic):
        return
    def go():
        try:
            body = {"topic": topic, "title": title, "message": msg}
            if click: body["click"] = click
            if tags: body["tags"] = tags
            if priority: body["priority"] = priority
            if actions: body["actions"] = actions
            req = urllib.request.Request(NTFY_URL, data=json.dumps(body).encode(), method="POST",
                                         headers={"Authorization": "Bearer " + NTFY_TOKEN, "Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=10).read()
        except Exception as e:
            print("ntfy:", e, flush=True)
    threading.Thread(target=go, daemon=True).start()

def stars_txt(gold, silver):
    return "★" * gold + ("" if not silver else f" + {silver} argintii")

def notify_done(old_m, new_m):
    """Misiune terminată → mesaj pentru părinte (stele, timp)."""
    for key, mk in new_m.items():
        if not isinstance(mk, dict) or not mk.get("done") or (old_m.get(key) or {}).get("done"):
            continue
        with LOCK, db() as con:
            log_event(con, "mission_done", key, val=mk.get("stars"))
        t = int(mk.get("t") or 0)
        pend = sum(1 for p in (mk.get("p") or {}).values() if isinstance(p, dict)
                   for st in list((p.get("parts") or {}).values()) + list(((p.get("tw") or {}).get("parts") or {}).values())
                   if isinstance(st, dict) and st.get("sub") and st.get("grade") is None)
        gold, silver = int(mk.get("gold") or 0), int(mk.get("silver") or 0)
        msg = (f"{gold} stele aurii, {silver} argintii · timp {t // 60} min" + (" · medalia SOLO" if mk.get("solo") else "")
               + (f"\n{pend} demonstrați{'e' if pend == 1 else 'i'} de validat" if pend else ""))
        ntfy(NTFY_PARENT, f"Misiune îndeplinită: {mission_label(key)}", msg, click=(APP_URL + "#parinte") if APP_URL else None, tags=["trophy"])

def pub_part_q(key, pi, sc, j):
    """Întrebarea, poza și indicațiile, așa cum le vede copilul (pentru înregistrări)."""
    if not key.startswith("e"):
        return None
    try:
        p = next(m for m in PUBLIC_EN["missions"] if f"e{m['nr']}" == key)["probs"][pi]["parts"][j]
        return {k: p.get(k) for k in ("q", "img", "credit", "tips", "secs")}
    except Exception:
        return None

def placement_pending_count():
    with db() as con:
        rows = con.execute("SELECT data FROM placement").fetchall()
    count = 0
    for (raw,) in rows:
        try:
            a = json.loads(raw)
            w = a.get("writing") or {}
            review = (a.get("review") or {}).get("writing") or {}
            if a.get("finished") and not w.get("skipped") and (w.get("text") or "").strip() and not all(
                type(review.get(k)) is int for k in ("c", "o", "l")
            ):
                count += 1
        except (ValueError, TypeError, AttributeError):
            continue
    return count


def proof_list(include_graded_days=7):
    cut = int(time.time()) - include_graded_days * 86400
    out = []
    with db() as con:
        rows = con.execute("SELECT key, pi, sc, j, photo, self, grade, miss, submitted, graded, text, audio, transcript, asr, note, lint FROM proofs "
                           "WHERE grade IS NULL OR graded >= ? ORDER BY grade IS NOT NULL, submitted", (cut,)).fetchall()
        ctl = {(k, pi, sc, j): (ok, tries) for k, pi, sc, j, ok, tries in con.execute("SELECT key, pi, sc, j, ok, tries FROM checks WHERE sc IN ('oc','tc')")}
    for key, pi, sc, j, photo, self_, grade, miss, sub, gr, text, audio, transcript, asr, note, lint in rows:
        try:
            pr = find_prob(key, pi); src = pr if sc == "o" else pr["tw"]; part = src["parts"][j]
        except Exception:
            continue
        lbl, q = part_label(key, pi, sc, j)
        sols = src.get("sols") or {}
        c = ctl.get((key, pi, sc + "c", j), (0, 0))
        out.append({"key": key, "pi": pi, "sc": sc, "j": j, "mission": mission_label(key), "label": lbl,
                    "q": part.get("q") or q, "ctlQ": (part.get("c") or {}).get("q"), "ctlOk": bool(c[0]), "ctlTries": c[1],
                    "ctlAns": answer_text(part["c"]) if part.get("c") else None,
                    "self": self_, "grade": grade, "miss": bool(miss), "submitted": sub, "graded": gr, "photo": bool(photo),
                    "sol": sols.get(part.get("u", "*")) or None, "twinHtml": pr["tw"]["html"] if sc == "t" else None,
                    "kind": part["t"], "text": text, "words": len(re.findall(r"[A-Za-z']+", text or "")), "check": part.get("check"),
                    "audio": bool(audio), "transcript": transcript, "asr": json.loads(asr) if asr else None, "note": note,
                    "lint": json.loads(lint) if lint else None,
                    "pubq": pub_part_q(key, pi, sc, j)})
    return out

# ---------------- test de plasare la engleză ----------------
# Banca de itemi (cu chei) stă doar pe server: server/placement_en.json, generat din content/placement_en.py.
# Copilul primește itemii fără răspunsuri; serverul notează și decide nivelul următor.
PLACEMENT, PLACEMENT_PUBLIC = {}, {}
PL_MAX_ATTEMPTS = int(os.environ.get("PLACEMENT_MAX_ATTEMPTS", "40"))

def load_placement():
    global PLACEMENT, PLACEMENT_PUBLIC
    p = APP / "placement_en.json"
    if not p.exists():
        return
    PLACEMENT = json.loads(p.read_text(encoding="utf-8"))
    pub = json.loads(json.dumps(PLACEMENT))
    for L in pub["levels"]:
        for s in L["screens"]:
            for it in s["items"]:
                for k in ("answer", "answers", "focus"):
                    it.pop(k, None)
    writing = {k: {f: w[f] for f in ("level", "min", "target", "ro", "en")} for k, w in pub["writing"].items()}
    PLACEMENT_PUBLIC = {"version": pub["version"], "levels": pub["levels"], "writing": writing, "about": pub["about"]}

def pl_items(level_id):
    for L in PLACEMENT.get("levels", []):
        if L["id"] == level_id:
            return {it["id"]: it for s in L["screens"] for it in s["items"]}
    return None

def pl_norm(x):
    x = str(x or "").lower().replace("’", "'").replace("‘", "'").replace("`", "'")
    return re.sub(r"\s+", " ", re.sub(r"[.,!?;:\"]+", " ", x)).strip()

def pl_check(it, given):
    if given is None:
        return False
    if it["type"] == "mc":
        return isinstance(given, int) and not isinstance(given, bool) and given == it["answer"]
    return pl_norm(given) in it["answers"]

def pl_get(aid):
    with db() as con:
        r = con.execute("SELECT data FROM placement WHERE id=?", (str(aid),)).fetchone()
    return json.loads(r[0]) if r else None

def pl_put(att):
    now = int(time.time() * 1000)
    att["updated"] = now
    with LOCK, db() as con:
        con.execute("INSERT INTO placement(id,created,updated,data) VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET updated=excluded.updated, data=excluded.data",
                    (att["id"], att["created"], now, json.dumps(att, ensure_ascii=False)))

def pl_summary(att):
    levels = PLACEMENT.get("levels", [])
    res = att.get("levels", {})
    tried = [L for L in levels if L["id"] in res]
    passed = []
    for L in levels:
        if L["id"] in res and res[L["id"]]["passed"]:
            passed.append(L)
        else:
            break
    skills = {}
    for L in tried:
        items = pl_items(L["id"])
        for iid, r in res[L["id"]]["items"].items():
            if r.get("skipped") or iid not in items:
                continue
            sk = skills.setdefault(items[iid]["skill"], {}).setdefault(L["id"], [0, 0])
            sk[0] += 1 if r["ok"] else 0
            sk[1] += 1
    out = {"passed": [L["id"] for L in passed], "skills": skills,
           "minutes": round(sum(r.get("secs", 0) for r in res.values()) / 60 + (att.get("writing") or {}).get("secs", 0) / 60, 1)}
    if not tried:
        return {**out, "estimate": "—", "target": None}
    last = tried[-1]
    lr = res[last["id"]]
    ratio = lr["score"] / max(1, lr["counted"])
    if len(passed) == len(levels):
        out.update(estimate="B2 sau peste", target="B2 First pentru consolidare, apoi C1")
    elif not passed:
        out.update(estimate="A1 parțial (Movers aproape)" if ratio >= 0.5 else "sub A1 (nivel Starters)", target=levels[0]["name"])
    else:
        top = passed[-1]
        out.update(estimate=top["label"] + (f", aproape de {last['label']}" if ratio >= 0.5 else ""), target=last["name"])
    return out


# ---------------- cristale (etapa 4) ----------------
# Cristalele CÂȘTIGATE nu se stochează: se calculează din jurnalul de pe server (verificări, indicii, soluții, gemene,
# note la demonstrații, testul de engleză) cu regulile din setări. Dacă părintele schimbă regulile, totul se recalculează.
# Cele CHELTUITE (recompense) și corecțiile sunt în tabela crystal_spend.
DEFAULT_RULES = {"daily": 0.25, "ok": 1.0, "ok_help1": 0.5, "ok_help": 0.25, "twin": 0.5, "proof3": 1.0, "proof2": 0.5, "grid": 1.0, "grid_help": 0.25, "placement": 5.0,
                 "en_ok": 0.15, "en_write3": 1.0, "en_write2": 0.5, "en_speak3": 0.5, "en_speak2": 0.25,
                 "try2": 0.5, "try3": 0.0}
RULE_TXT = {"daily": "„10 pe zi” terminat (o dată pe zi)", "ok": "răspuns corect fără ajutor", "ok_help1": "răspuns corect cu un ajutor la acel punct (un indiciu sau Robo)",
            "ok_help": "răspuns corect cu două sau mai multe ajutoare la acel punct", "twin": "punct din geamănă rezolvat singur",
            "proof3": "demonstrație validată complet", "proof2": "demonstrație validată pe jumătate", "grid": "întrebare de grilă corectă fără indiciu",
            "grid_help": "întrebare de grilă corectă cu indiciu", "placement": "testul de engleză terminat",
            "en_ok": "engleză: răspuns corect (înainte de răspunsuri)", "en_write3": "engleză: compunere foarte bună", "en_write2": "engleză: compunere bună, cu de lucru",
            "en_speak3": "engleză: răspuns vorbit foarte bun", "en_speak2": "engleză: răspuns vorbit bun, cu de lucru",
            "try2": "cu variante: partea din cristale la a doua încercare (la da/nu: 0)", "try3": "cu variante: partea din cristale de la a treia încercare"}
CHOICE = ("mc", "yn", "cmp")   # întrebări cu variante: se pot ghici, deci contează a câta încercare a fost cea bună

def try_factor(part, wrong, rules):
    """Cât din cristale primește un răspuns cu variante, după numărul de încercări greșite dinainte."""
    if part.get("t") not in CHOICE or wrong <= 0:
        return 1.0, ""
    if wrong == 1 and part["t"] != "yn":
        return rules["try2"], " (a doua încercare)"
    return rules["try3"], f" (încercarea {wrong + 1})"
DEFAULT_GOAL = {"label": "100 RON credit pentru jocuri pe PC", "crystals": 200, "until": "2027-03-06"}   # 200: decizia părintelui, 4 dec 2026

class HelpTrack:
    """Ajutoarele cerute, PE PUNCT (decizia părintelui, 4 dec 2026): indiciile și întrebările la Robo contează doar la punctul
    lor (evenimentul are `u`). Robo contează o singură dată pe punct. Evenimentele vechi, fără punct, contau pentru toată proba."""
    def __init__(self):
        self.h, self.all_h, self.robo, self.all_robo, self.grid = {}, {}, set(), set(), set()
    def add(self, kind, key, pi, sc, u):
        if sc == "g":
            self.grid.add((key, pi))
        elif kind == "hint" and u:
            self.h[(key, pi, u)] = self.h.get((key, pi, u), 0) + 1
        elif kind == "hint":
            self.all_h[(key, pi)] = self.all_h.get((key, pi), 0) + 1
        elif u:
            self.robo.add((key, pi, u))
        else:
            self.all_robo.add((key, pi))
    def aids(self, key, pi, u):
        robo = (key, pi, u) in self.robo or (key, pi) in self.all_robo
        return self.h.get((key, pi, u), 0) + self.all_h.get((key, pi), 0) + (1 if robo else 0)

def crystal_settings():
    st, _ = kv_get("settings", {})
    rules = dict(DEFAULT_RULES); rules.update({k: float(v) for k, v in (st.get("rules") or {}).items() if k in DEFAULT_RULES})
    goal = dict(DEFAULT_GOAL); goal.update(st.get("goal") or {})
    return rules, goal

def probe_award_rows():
    with db() as con:
        return con.execute("SELECT key, pi, stars, crystals, updated FROM probe_awards").fetchall()


def probe_star_awards():
    return {f"{key}:{pi}": stars for key, pi, stars, _, _ in probe_award_rows() if stars is not None}


def probe_limits(key, pi):
    node = ANSWERS[key]
    if "grid" in node:
        if pi != -1:
            raise ValueError
        return 9
    if pi < 0 or pi >= len(node.get("probs") or []):
        raise ValueError
    return 3


def crystals(with_probes=False):
    rules, goal = crystal_settings()
    earned = []   # (ts, delta, materie, motiv)
    probe_totals = {}
    def earn_probe(key, pi, ts, delta, subject, reason):
        earned.append((ts, delta, subject, reason))
        code = f"{key}:{pi}"
        probe_totals[code] = probe_totals.get(code, 0) + delta
    with db() as con:
        ev = con.execute("SELECT ts, kind, key, pi, sc, j, u, val, ok FROM events WHERE parent=0 ORDER BY ts, rowid").fetchall()
        proofs = con.execute("SELECT key, pi, sc, j, grade, graded, audio IS NOT NULL FROM proofs WHERE grade IS NOT NULL").fetchall()
        pls = con.execute("SELECT data FROM placement").fetchall()
    # Evenimentele se parcurg în ordinea în care au fost scrise (rowid), nu după oră: în aceeași secundă pot fi
    # și un răspuns corect, și o soluție deschisă, iar ordinea decide dacă răspunsul a fost dat cu ajutor.
    helped = HelpTrack()   # indicii / Robo, pe punct
    solved = set()     # (key, pi, u) — a deschis soluția punctului
    first_ok = {}      # (key, pi, sc, j) -> (ts, ajutat, după soluție, încercări greșite înainte)
    wrong = {}         # (key, pi, sc, j) -> încercări greșite înainte de primul răspuns corect
    daily_days = set()
    for ts, kind, key, pi, sc, j, u, val, ok in ev:
        if kind == "daily_done" and val and val not in daily_days:
            daily_days.add(val)
            earned.append((ts, rules["daily"], "zilnic", f"{RULE_TXT['daily']} · {val}"))
        elif kind in ("hint", "robo"):
            helped.add(kind, key, pi, sc, u)
        elif kind == "solution" and sc == "o":
            for x in (u or "").split(","):
                solved.add((key, pi, x))
        elif kind == "check" and not ok and (key, pi, sc, j) not in first_ok:
            wrong[(key, pi, sc, j)] = wrong.get((key, pi, sc, j), 0) + 1
        elif kind == "check" and ok and sc in ("o", "t", "g") and (key, pi, sc, j) not in first_ok:
            uu = None
            if sc == "o":
                try:
                    uu = find_part(key, pi, "o", j).get("u", "*")
                except ValueError:
                    pass
            aids = int((key, pi) in helped.grid) if sc == "g" else helped.aids(key, pi, uu) if sc == "o" else 0
            first_ok[(key, pi, sc, j)] = (ts, aids, (key, pi, uu) in solved, wrong.get((key, pi, sc, j), 0))
    for (key, pi, sc, j), (ts, was_helped, after_sol, nwrong) in first_ok.items():
        lbl = mission_label(key)
        if sc == "g":
            r = "grid_help" if was_helped else "grid"
            earn_probe(key, -1, ts, rules[r], "mate", f"{lbl} · întrebarea {pi + 1}: {RULE_TXT[r]}")
            continue
        try:
            part = find_part(key, pi, sc, j)
        except ValueError:
            continue
        if part["t"] not in AUTO_TYPES:
            continue
        where = f"{lbl} · {part_label(key, pi, sc, j)[0]}"
        fac, why = try_factor(part, nwrong, rules)
        if key.startswith("e"):
            if not after_sol:
                earn_probe(key, pi, ts, round(rules["en_ok"] * fac, 3), "engleza", f"{where}: răspuns corect{why}")
            continue
        if sc == "t":
            earn_probe(key, pi, ts, round(rules["twin"] * fac, 3), "mate", f"{where}: {RULE_TXT['twin']}{why}")
            continue
        if after_sol:
            continue   # după soluție: 0 cristale
        r = "ok" if not was_helped else "ok_help1" if was_helped == 1 else "ok_help"
        earn_probe(key, pi, ts, round(rules[r] * fac, 3), "mate", f"{where}: {RULE_TXT[r]}{why}")
    for key, pi, sc, j, grade, graded, is_rec in proofs:
        en = key.startswith("e")
        r = ({3: "en_speak3", 2: "en_speak2"} if en and is_rec else {3: "en_write3", 2: "en_write2"} if en else {3: "proof3", 2: "proof2"}).get(grade)
        if r:
            earn_probe(key, pi, graded or 0, rules[r], "engleza" if en else "mate", f"{mission_label(key)} · {part_label(key, pi, sc, j)[0]}: {RULE_TXT[r]}")
    done = sorted(json.loads(d[0]).get("finishedAt") or json.loads(d[0]).get("updated", 0) // 1000 for d in pls if json.loads(d[0]).get("finished"))
    if done:
        earned.append((int(done[0]), rules["placement"], "engleza", RULE_TXT["placement"]))
    with db() as con:
        spend = con.execute("SELECT id, ts, amount, reason FROM crystal_spend ORDER BY ts").fetchall()
    adjustments = {}
    for key, pi, stars, amount, ts in probe_award_rows():
        code = f"{key}:{pi}"
        base = probe_totals.get(code, 0)
        adjustments[code] = {"stars": stars, "crystals": amount}
        if amount is not None:
            label = "grilă" if pi == -1 else f"proba {pi + 1}"
            delta = round(amount - base, 6)
            if delta:
                earned.append((ts, delta, "engleza" if key.startswith("e") else "mate",
                               f"{mission_label(key)} · {label}: ajustare părinte"))
    tot_e = round(sum(x[1] for x in earned), 2)
    tot_s = round(sum(x[2] for x in spend), 2)
    journal = [{"ts": ts, "delta": d, "subject": sub, "reason": why} for ts, d, sub, why in earned if d] + \
              [{"ts": ts, "delta": -a, "subject": "recompensă" if a > 0 else "corecție", "reason": why, "id": i} for i, ts, a, why in spend]
    journal.sort(key=lambda x: x["ts"], reverse=True)
    by_sub = {}
    for _, d, sub, _ in earned:
        by_sub[sub] = round(by_sub.get(sub, 0) + d, 2)
    result = {"balance": round(tot_e - tot_s, 2), "earned": tot_e, "spent": tot_s, "bySubject": by_sub,
              "goal": goal, "rules": rules, "ruleText": RULE_TXT, "journal": journal}
    if with_probes:
        result["probeTotals"] = {key: round(amount, 2) for key, amount in probe_totals.items()}
        result["probeOverrides"] = adjustments
    return result



# ---------------- progresul pe teme și abilități (îmbunătățirea 4) ----------------
EN_SKILL = {"R": "Citire", "L": "Ascultare", "W": "Scriere", "speaking": "Vorbire", "pron": "Pronunție",
            "grammar": "Gramatică și vocabular", "vocab": "Gramatică și vocabular", "school": "Gramatică și vocabular", "accuracy": "Atenție la scris"}
CAMBRIDGE = [(0.0, 100), (0.45, 120), (0.70, 140), (0.85, 153), (0.90, 160), (1.0, 170)]   # orientativ: procent → scala Cambridge (B1 Preliminary)

def cambridge_scale(p):
    for (a, x), (b, y) in zip(CAMBRIDGE, CAMBRIDGE[1:]):
        if p <= b:
            return round(x + (y - x) * (p - a) / (b - a))
    return 170

def cambridge_band(s):
    return ("Pass with Distinction (nivel B2)" if s >= 160 else "Pass with Merit" if s >= 153 else "Pass (nivel B1)" if s >= 140
            else "nivel A2 (sub pragul B1)" if s >= 120 else "sub A2")

def en_skill(kind):
    return EN_SKILL.get(kind) or EN_SKILL.get(kind[:1], "Altele")

def progress_report():
    """Pe fiecare punct: rezolvat singur din prima / după greșeli / cu ajutor / după soluție. Grupat pe planete (matematică)
    și pe abilități (engleză). Doar din evenimentele copilului (parent=0)."""
    with db() as con:
        ev = con.execute("SELECT kind, key, pi, sc, j, u, ok FROM events WHERE parent=0 AND key IS NOT NULL ORDER BY ts, rowid").fetchall()
        proofs = con.execute("SELECT key, pi, sc, j, grade FROM proofs WHERE grade IS NOT NULL").fetchall()
    st = {}          # (key, pi, sc, j) -> dict
    helped, solved = HelpTrack(), set()
    for kind, key, pi, sc, j, u, ok in ev:
        if kind in ("hint", "robo"):
            helped.add(kind, key, pi, sc, u)
        elif kind == "solution" and sc == "o":
            for x in (u or "").split(","):
                solved.add((key, pi, x))
        elif kind == "check" and sc in ("o", "g"):
            d = st.setdefault((key, pi, sc, j), {"wrong": 0, "ok": False, "help": False, "sol": False})
            if d["ok"]:
                continue
            if ok:
                d["ok"] = True; d["help"] = (key, pi) in helped.grid
                try:
                    uu = find_part(key, pi, "o", j).get("u", "*") if sc == "o" else None
                    d["sol"] = sc == "o" and (key, pi, uu) in solved
                    if sc == "o":
                        d["help"] = helped.aids(key, pi, uu) > 0
                except ValueError:
                    pass
            else:
                d["wrong"] += 1
    def bucket():
        return {"done": 0, "first": 0, "alone": 0, "help": 0, "sol": 0, "wrong": 0, "grades": []}
    math, eng = {}, {}
    planet_of = {}
    for pl in PUBLIC.get("planets") or []:
        for nr in pl["fise"]:
            planet_of["f" + str(nr)] = pl["name"] + " · " + pl["sub"]
    for b in PUBLIC.get("bosses") or []:
        planet_of["s-" + b["id"]] = "Stații de control"
    def add(bk, d):
        bk["done"] += 1; bk["wrong"] += d["wrong"]
        if d["sol"]: bk["sol"] += 1
        elif d["help"]: bk["help"] += 1
        else:
            bk["alone"] += 1
            if d["wrong"] == 0: bk["first"] += 1
    for (key, pi, sc, j), d in st.items():
        if not d["ok"] and not d["wrong"]:
            continue
        if key.startswith("e"):
            try:
                kind = next(m for m in PUBLIC_EN["missions"] if f"e{m['nr']}" == key)["probs"][pi]["kind"]
            except Exception:
                continue
            bk = eng.setdefault(en_skill(kind), bucket())
            if d["ok"]:
                add(bk, d)
            else:
                bk["wrong"] += d["wrong"]
        elif key in planet_of:
            if d["ok"]:
                add(math.setdefault(planet_of[key], bucket()), d)
            else:
                math.setdefault(planet_of[key], bucket())["wrong"] += d["wrong"]
    for key, pi, sc, j, grade in proofs:
        g = {3: 1.0, 2: 0.67, 0: 0.0}.get(grade, 0)
        if key.startswith("e"):
            try:
                kind = next(m for m in PUBLIC_EN["missions"] if f"e{m['nr']}" == key)["probs"][pi]["kind"]
            except Exception:
                continue
            eng.setdefault(en_skill(kind), bucket())["grades"].append(g)
        elif key in planet_of:
            math.setdefault(planet_of[key], bucket())["grades"].append(g)
    def finish(bk):
        n = bk["done"] + len(bk["grades"])
        auto = bk["first"] / bk["done"] if bk["done"] else None
        grade = sum(bk["grades"]) / len(bk["grades"]) if bk["grades"] else None
        parts = [x for x in (auto, grade) if x is not None]
        bk["score"] = round(sum(parts) / len(parts), 2) if parts else None
        bk["n"] = n
        return bk
    math = {k: finish(v) for k, v in math.items()}
    eng = {k: finish(v) for k, v in eng.items()}
    cam = None
    papers = [eng.get(k) for k in ("Citire", "Ascultare", "Scriere", "Vorbire")]
    if all(x and x["score"] is not None and x["n"] >= 3 for x in papers):
        avg = sum(x["score"] for x in papers) / 4
        s = cambridge_scale(avg)
        cam = {"scale": s, "band": cambridge_band(s), "pct": round(avg, 2)}
    weak = sorted([(v["score"], k, "mate") for k, v in math.items() if v["score"] is not None and v["n"] >= 4] +
                  [(v["score"], k, "engleza") for k, v in eng.items() if v["score"] is not None and v["n"] >= 4])[:3]
    strong = max([(v["score"], k) for k, v in list(math.items()) + list(eng.items()) if v["score"] is not None and v["n"] >= 4], default=None)
    return {"math": math, "english": eng, "cambridge": cam, "weak": [{"name": k, "subject": s, "score": sc} for sc, k, s in weak],
            "strong": {"name": strong[1], "score": strong[0]} if strong else None}

def weekly_report_text():
    st = week_status()
    r = progress_report()
    with db() as con:
        waiting = con.execute("SELECT COUNT(*) FROM proofs WHERE grade IS NULL").fetchone()[0]
    lines = [f"Matematică: {st['mate']['done']}/{st['mate']['target']} misiuni" + (f", engleză: {st['engleza']['done']}/{st['engleza']['target']}" if st["engleza"]["target"] else ""),
             f"💎 +{ro(st['crystalsWeek'])} săptămâna asta, {ro(st['balance'])} din {ro(st['goal']['crystals'])} în total"]
    if r["strong"]:
        lines.append(f"Cel mai bine: {r['strong']['name']} ({round(r['strong']['score'] * 100)}%)")
    if r["weak"]:
        lines.append("De lucrat: " + ", ".join(f"{w['name']} ({round(w['score'] * 100)}%)" for w in r["weak"]))
    if r["cambridge"]:
        lines.append(f"Engleză, estimare orientativă: {r['cambridge']['scale']} pe scala Cambridge — {r['cambridge']['band']}")
    if waiting:
        lines.append(f"{waiting} de notat în zona Părinte")
    return "Raportul săptămânii", "\n".join(lines)

# ---------------- săptămâna: obiectiv + mementouri (etapa 4) ----------------
# Săptămâna = luni–duminică (ora României, TZ din container). Ședință de matematică = o misiune terminată;
# ședință de engleză = (până există traseul de engleză) testul de plasare terminat.
# Mementouri către Robert: luni, joi, sâmbătă, adaptate la cât a lucrat, cât mai are și cât timp a rămas.
# Sâmbătă, dacă nu a atins ținta, primește și părintele o alertă. Mod pauză (teze, concursuri, vacanță) = fără mementouri.
import datetime
DEFAULT_WEEK = {"mate": 2, "engleza": 2, "times": {"0": "18:30", "3": "18:30", "5": "10:00"}, "pause": False, "parentAlert": True,
                "report": "19:00"}   # raportul de vineri pentru părinte
DAY_RO = {0: "luni", 3: "joi", 5: "sâmbătă"}

def week_settings():
    st, _ = kv_get("settings", {})
    w = json.loads(json.dumps(DEFAULT_WEEK)); w.update({k: v for k, v in (st.get("week") or {}).items() if k in DEFAULT_WEEK})
    return w

def week_bounds(now=None):
    now = now or datetime.datetime.now()
    start = (now - datetime.timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    return start, start + datetime.timedelta(days=7)

def week_status(now=None):
    now = now or datetime.datetime.now()
    w = week_settings()
    start, end = week_bounds(now)
    t0, t1 = int(start.timestamp()), int(end.timestamp())
    with db() as con:
        done_keys = [r[0] for r in con.execute("SELECT key FROM events WHERE kind='mission_done' AND parent=0 AND ts>=? AND ts<?", (t0, t1))]
        mate = [k for k in done_keys if not k.startswith("e")]
        eng_missions = [k for k in done_keys if k.startswith("e")]
        pls = [json.loads(r[0]) for r in con.execute("SELECT data FROM placement")]
    eng_done = [a for a in pls if a.get("finished") and t0 <= int(a.get("finishedAt") or a.get("updated", 0) // 1000) < t1]
    placement_ever = any(a.get("finished") for a in pls)
    english_ready = bool(PUBLIC_EN.get("missions"))      # traseul de engleză există (etapa 7)
    if english_ready:
        eng_done = eng_missions
    eng_target = w["engleza"] if english_ready else (0 if placement_ever and not eng_done else 1)
    c = crystals()
    week_cry = round(sum(x["delta"] for x in c["journal"] if x["delta"] > 0 and t0 <= x["ts"] < t1), 2)
    g = c["goal"]
    try:
        until = datetime.datetime.strptime(g.get("until") or "", "%Y-%m-%d")
        weeks_left = max(1, -(-(until - now).days // 7))
    except ValueError:
        until, weeks_left = None, None
    need = max(0.0, g["crystals"] - c["balance"])
    return {"start": start.strftime("%Y-%m-%d"), "mate": {"done": len(mate), "target": w["mate"], "missions": [mission_label(k) for k in mate]},
            "engleza": {"done": len(eng_done), "target": eng_target, "ready": english_ready, "placementDone": placement_ever,
                        "missions": [mission_label(k) for k in eng_missions] if english_ready else []},
            "crystalsWeek": week_cry, "balance": c["balance"], "goal": g, "need": round(need, 2), "weeksLeft": weeks_left,
            "pace": round(need / weeks_left, 1) if weeks_left else None, "daysLeft": (end - now).days + (1 if (end - now).seconds else 0),
            "pause": w["pause"], "settings": w}

def ro(x):
    """Număr cu virgulă, ca în română (11,5)."""
    return f"{x:g}".replace(".", ",")

def reminder_text(slot, st):
    """slot 0 = luni, 3 = joi, 5 = sâmbătă → (titlu, mesaj) pentru Robert."""
    m, e, g = st["mate"], st["engleza"], st["goal"]
    left_m, left_e = max(0, m["target"] - m["done"]), max(0, e["target"] - e["done"])
    todo = []
    if left_m: todo.append(f"{left_m} {'misiune' if left_m == 1 else 'misiuni'} de matematică")
    if left_e: todo.append("testul de engleză" if not e["ready"] else f"{left_e} {'misiune' if left_e == 1 else 'misiuni'} de engleză")
    goal_line = (f"💎 {ro(st['balance'])} din {ro(g['crystals'])} pentru {g['label']}"
                 + (f"; ca să ajungi la timp, cam {ro(st['pace'])} pe săptămână" if st["pace"] and st["need"] > 0 else "")
                 + ("; obiectivul e atins!" if st["need"] <= 0 else "") + ".")
    if slot == 0:
        title = "Săptămână nouă la Expediția Olimp"
        body = (f"Ținta săptămânii: {' și '.join(todo) if todo else 'ce ai de făcut'}. "
                + (f"Mai sunt {st['weeksLeft']} săptămâni până pe {datetime.datetime.strptime(g['until'], '%Y-%m-%d').strftime('%d.%m')}. " if st["weeksLeft"] else "")
                + goal_line)
    elif slot == 3:
        if not todo:
            title, body = "Bravo, ai terminat ținta săptămânii!", f"Săptămâna asta ai strâns {ro(st['crystalsWeek'])} cristale. Orice misiune în plus te apropie de obiectiv. " + goal_line
        else:
            eng = "" if not e["target"] else (f", {e['done']} din {e['target']} la engleză" if e["ready"] else f", testul de engleză: {'gata' if e['done'] else 'încă nu'}")
            done_txt = f"Până acum: {m['done']} din {m['target']} la matematică{eng}."
            title, body = "Jumătate de săptămână", f"{done_txt} Mai ai de făcut: {' și '.join(todo)}. Ai {st['daysLeft']} zile la dispoziție (joi–duminică). " + goal_line
    else:
        if not todo:
            title, body = "Săptămână reușită! 🎉", f"Ai făcut tot ce era de făcut și ai strâns {ro(st['crystalsWeek'])} cristale săptămâna asta. " + goal_line
        else:
            title, body = "Mai ai weekendul", f"Îți mai lipsesc: {' și '.join(todo)}. Ai sâmbătă și duminică. " + goal_line
    return title, body

def week_loop():
    """Verifică în fiecare minut dacă e ora unui memento; ce s-a trimis se ține minte în kv, deci un restart nu dublează."""
    while True:
        try:
            now = datetime.datetime.now()
            w = week_settings()
            if evaluate_weeks(now) and now.minute % 10 == 0:
                award_badges()
            slot = str(now.weekday())
            if slot == "4" and w.get("report") and w["report"] <= now.strftime("%H:%M") < "22:00":
                start, _ = week_bounds(now)
                tag = f"{start.strftime('%Y-%m-%d')}:raport"
                sent, _ = kv_get("reminders_sent", {})
                if tag not in sent:
                    title, body = weekly_report_text()
                    ntfy(NTFY_PARENT, title, body, click=(APP_URL + "#parinte") if APP_URL else None, tags=["bar_chart"])
                    sent[tag] = int(time.time()); kv_set("reminders_sent", sent)
            hhmm = w["times"].get(slot)
            if hhmm and not w["pause"] and now.strftime("%H:%M") >= hhmm:
                start, _ = week_bounds(now)
                tag = f"{start.strftime('%Y-%m-%d')}:{slot}"
                sent, _ = kv_get("reminders_sent", {})
                if tag not in sent and now.strftime("%H:%M") < "22:00":
                    st = week_status(now)
                    title, body = reminder_text(int(slot), st)
                    ntfy(NTFY_CHILD, title, body, click=APP_URL or None, tags=["rocket"])
                    if slot == "5" and w.get("parentAlert") and (st["mate"]["done"] < st["mate"]["target"] or st["engleza"]["done"] < st["engleza"]["target"]):
                        ntfy(NTFY_PARENT, "Ținta săptămânii nu e atinsă încă",
                             f"Matematică {st['mate']['done']}/{st['mate']['target']}" + (f", engleză {st['engleza']['done']}/{st['engleza']['target']}" if st["engleza"]["target"] else "")
                             + f". Cristale săptămâna asta: {ro(st['crystalsWeek'])}.", click=(APP_URL + "#parinte") if APP_URL else None, tags=["warning"])
                    sent = {k: v for k, v in sent.items() if k >= (start - datetime.timedelta(days=60)).strftime("%Y-%m-%d")}
                    sent[tag] = int(time.time())
                    kv_set("reminders_sent", sent)
                    with LOCK, db() as con:
                        log_event(con, "reminder", val=f"{slot} {title}", parent=False)
        except Exception as e:
            print("mementouri:", e, flush=True)
        time.sleep(60)

# ---------------- repere: insigne și seria de săptămâni (îmbunătățirea 6) ----------------
STREAK_BADGES = (4, 8)

def badge_list():
    """Insignele posibile: la fiecare 25 de cristale câștigate (până la obiectiv) + 4 și 8 săptămâni la rând."""
    _, goal = crystal_settings()
    top = int(goal["crystals"])
    out = [{"id": f"c{n}", "label": f"{n} de cristale", "icon": "💎"} for n in range(25, top + 1, 25)]
    if top % 25:
        out.append({"id": f"c{top}", "label": f"{top} de cristale (obiectivul)", "icon": "🏆"})
    elif out:
        out[-1].update(icon="🏆", label=out[-1]["label"] + " (obiectivul)")
    out += [{"id": f"s{n}", "label": f"{n} săptămâni la rând", "icon": "🔥"} for n in STREAK_BADGES]
    out += [{"id": f"d{n}", "label": f"{n} zile la rând cu „10 pe zi”", "icon": "⚡"} for n in DAILY_BADGES]
    return out

def evaluate_weeks(now=None):
    """Rezultatul fiecărei săptămâni încheiate (ținta atinsă sau nu, pauză), salvat o singură dată, la începutul săptămânii următoare."""
    now = now or datetime.datetime.now()
    weeks, _ = kv_get("weeks", {})
    start, _ = week_bounds(now)
    prev = start - datetime.timedelta(days=7)
    with db() as con:
        first = con.execute("SELECT MIN(ts) FROM events WHERE parent=0 AND kind IN ('check','mission_done')").fetchone()[0]
    if not first:
        return weeks
    k = prev.strftime("%Y-%m-%d")
    if k not in weeks and datetime.datetime.fromtimestamp(first) < start:
        st = week_status(prev + datetime.timedelta(days=6, hours=23))
        met = st["mate"]["done"] >= st["mate"]["target"] and st["engleza"]["done"] >= st["engleza"]["target"]
        weeks[k] = {"met": met, "pause": bool(st["pause"]), "mate": [st["mate"]["done"], st["mate"]["target"]], "en": [st["engleza"]["done"], st["engleza"]["target"]]}
        kv_set("weeks", weeks)
    return weeks

def streak(weeks=None):
    weeks = weeks if weeks is not None else kv_get("weeks", {})[0]
    n = 0
    for k in sorted(weeks, reverse=True):
        w = weeks[k]
        if w.get("pause"):
            continue
        if not w.get("met"):
            break
        n += 1
    return n

BADGE_LOCK = threading.Lock()
def award_badges():
    """Acordă insignele noi și anunță: Robert (cu mesajul părintelui, dacă există) și părintele."""
    with BADGE_LOCK:
        return _award_badges()

def _award_badges():
    try:
        got, _ = kv_get("badges", {})
        earned = crystals()["earned"]
        s = streak()
        ds = daily_streak()[0]
        st, _ = kv_get("settings", {})
        msgs = st.get("badgeMsgs") or {}
        new = []
        for b in badge_list():
            if b["id"] in got:
                continue
            if (b["id"][0] == "c" and earned >= int(b["id"][1:])) or (b["id"][0] == "s" and s >= int(b["id"][1:])) or \
                    (b["id"][0] == "d" and ds >= int(b["id"][1:])):
                got[b["id"]] = int(time.time()); new.append(b)
        if not new:
            return []
        kv_set("badges", got)
        for b in new:
            extra = msgs.get(b["id"])
            ntfy(NTFY_CHILD, f"{b['icon']} Insignă nouă: {b['label']}!", (f"Mesaj de la părinte: {extra}" if extra else "Bravo! Continuă tot așa."), click=APP_URL or None, tags=["medal"])
            ntfy(NTFY_PARENT, f"Robert a primit insigna: {b['label']}", "Poți să-i scrii un mesaj pentru următoarea insignă din zona Părinte → Cristale.", click=(APP_URL + "#parinte") if APP_URL else None, tags=["medal"])
            with LOCK, db() as con:
                log_event(con, "badge", val=b["id"])
        return new
    except Exception as e:
        print("insigne:", e, flush=True)
        return []


# ---------------- caietul de greșeli și „10 pe zi” (planul B4–B5, aprobat de părinte pe 4 dec 2026) ----------------
# Caietul: o întrebare (matematică sau engleză, cu răspuns verificat automat) la care Robert a greșit măcar o dată, sau la care a
# deschis soluția înainte s-o rezolve, revine după 1, 3 și 7 zile; dacă o nimerește din prima de 3 ori la rând, e învățată.
# „10 pe zi”: un set zilnic de până la 10 întrebări — întâi cele din caiet ajunse la termen, apoi recapitulări din ce a rezolvat
# (măcar una de matematică). Terminat = toate răspunse (corect, sau după 2 încercări i se arată răspunsul) → cristale (regula
# `daily`, 0,25) o dată pe zi. Seria zilnică are 2 zile libere pe lună; insigne la 7, 14, 30 de zile.
REVIEW_STEPS = (1, 3, 7)
REVIEW_TYPES = ("num", "set", "str", "pairs", "yn", "cmp", "mc", "txt", "fix")
DAILY_N, DAILY_MIN, DAILY_FREEZES, DAILY_BADGES = 10, 5, 2, (7, 14, 30)
DAILY_LOCK = threading.Lock()

def day_of(ts):
    return datetime.date.fromtimestamp(ts).isoformat()

def add_days(d, n):
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=n)).isoformat()

def review_ok_part(key, pi, j):
    try:
        return find_prob(key, pi)["parts"][j]["t"] in REVIEW_TYPES
    except (ValueError, IndexError, KeyError, TypeError):
        return False

def review_sync():
    """Pune în caiet întrebările noi greșite (sau cu soluția deschisă înainte de rezolvare), din jurnalul copilului."""
    with db() as con:
        ev = con.execute("SELECT ts, kind, key, pi, sc, j, u, ok FROM events WHERE parent=0 AND key IS NOT NULL AND kind IN ('check','solution') "
                         "ORDER BY ts, rowid").fetchall()
        have = {(k, p, j) for k, p, j in con.execute("SELECT key, pi, j FROM review")}
    okd, bad = set(), {}
    for ts, kind, key, pi, sc, j, u, ok in ev:
        if sc != "o" or key.startswith("f20") or key.startswith("f21"):
            continue
        if kind == "check":
            if ok:
                okd.add((key, pi, j))
            elif (key, pi, j) not in okd:
                bad.setdefault((key, pi, j), ts)
        elif kind == "solution":
            try:
                parts = find_prob(key, pi)["parts"]
            except ValueError:
                continue
            for jj, part in enumerate(parts):
                if part.get("u", "*") in (u or "").split(",") and (key, pi, jj) not in okd:
                    bad.setdefault((key, pi, jj), ts)
    new = [(k, p, j, ts) for (k, p, j), ts in bad.items() if (k, p, j) not in have and review_ok_part(k, p, j)]
    if new:
        with LOCK, db() as con:
            for k, p, j, ts in new:
                con.execute("INSERT OR IGNORE INTO review (key, pi, j, box, due, added) VALUES (?,?,?,1,?,?)", (k, p, j, add_days(day_of(ts), 1), ts))
    return len(new)

def review_item(key, pi, j):
    """Ce vede Robert: întrebarea (fără răspuns), contextul (enunțul / textul secțiunii) și ascultarea, dacă e cazul."""
    if key.startswith("e"):
        m = next(m for m in PUBLIC_EN["missions"] if f"e{m['nr']}" == key)
        sec = m["probs"][pi]; p = sec["parts"][j]
        return {"key": key, "pi": pi, "j": j, "subj": "engleza", "mission": mission_label(key), "label": sec["title"], "t": p["t"],
                "q": p["q"], "o": p.get("o"), "orig": p.get("orig"), "ctx": sec.get("html") or "", "audio": sec.get("audio"), "iaudio": p.get("audio")}
    boss = key.startswith("s-")
    pr = (next(b for b in PUBLIC["bosses"] if "s-" + b["id"] == key)["probs"] if boss else PUBLIC["fise"][key[1:]]["probs"])[pi]
    p = pr["parts"][j]
    return {"key": key, "pi": pi, "j": j, "subj": "mate", "mission": mission_label(key), "label": part_label(key, pi, "o", j)[0], "t": p["t"],
            "q": p["q"], "o": p.get("o"), "ctx": pr.get("html") or "<i>Enunțul este în subiectul oficial al concursului.</i>", "audio": None, "iaudio": None}

def practice_pool(today):
    """Recapitulări: întrebări rezolvate corect din prima, în zilele de dinainte, care nu sunt în caiet."""
    with db() as con:
        ev = con.execute("SELECT ts, key, pi, j, ok FROM events WHERE parent=0 AND kind='check' AND sc='o' AND key IS NOT NULL ORDER BY ts, rowid").fetchall()
        inrev = {(k, p, j) for k, p, j in con.execute("SELECT key, pi, j FROM review")}
    first = {}
    for ts, key, pi, j, ok in ev:
        first.setdefault((key, pi, j), (ts, ok))
    return sorted(k for k, (ts, ok) in first.items() if ok and day_of(ts) < today and k not in inrev and review_ok_part(*k) and not k[0] in ("f20", "f21"))

def daily_build(today):
    review_sync()
    with db() as con:
        due = con.execute("SELECT key, pi, j FROM review WHERE done=0 AND due<=? ORDER BY due, added", (today,)).fetchall()
        ahead = con.execute("SELECT key, pi, j FROM review WHERE done=0 AND due>? ORDER BY due, added", (today,)).fetchall()
    items = [["caiet", k, p, j] for k, p, j in due][:DAILY_N]
    rnd = random.Random(today)
    pool = practice_pool(today); rnd.shuffle(pool)
    math_p = [x for x in pool if not x[0].startswith("e")]; en_p = [x for x in pool if x[0].startswith("e")]
    if math_p and len(items) < DAILY_N and not any(not x[1].startswith("e") for x in items):
        items.append(["recap", *math_p.pop(0)])   # măcar o problemă de matematică de încălzire
    while len(items) < DAILY_N and (math_p or en_p):
        src = en_p if (len(items) % 2 == 0 and en_p) or not math_p else math_p
        items.append(["recap", *src.pop(0)])
    for k, p, j in ahead:   # dacă tot nu sunt 10: din caiet, înainte de termen
        if len(items) >= DAILY_N:
            break
        items.append(["caiet", k, p, j])
    return {"items": items if len(items) >= DAILY_MIN else [], "st": {}, "completed": None}

def daily_today(create=True):
    today = datetime.date.today().isoformat()
    d, _ = kv_get("daily", {})
    if create and (today not in d or (not d[today].get("items") and not d[today].get("completed"))):   # gol = încă prea puține exerciții: se reîncearcă
        d[today] = daily_build(today)
        for k in sorted(d)[:-60]:
            d.pop(k)
        kv_set("daily", d)
    return today, d, d.get(today)

def daily_streak():
    with db() as con:
        days = {r[0] for r in con.execute("SELECT val FROM events WHERE parent=0 AND kind='daily_done'")}
    if not days:
        return 0, DAILY_FREEZES
    t = datetime.date.today()
    d = datetime.date.fromisoformat(min(days))
    n, used = 0, {}
    while d < t:   # în ordine, de la prima zi: o zi lipsă folosește o zi liberă a lunii (doar dacă există o serie), altfel seria o ia de la 0
        if d.isoformat() in days:
            n += 1
        elif n:
            mk = d.strftime("%Y-%m")
            if used.get(mk, 0) < DAILY_FREEZES:
                used[mk] = used.get(mk, 0) + 1
            else:
                n = 0
        d += datetime.timedelta(days=1)
    if t.isoformat() in days:   # azi, dacă e făcut; dacă nu, seria încă nu e pierdută
        n += 1
    return n, DAILY_FREEZES - used.get(t.strftime("%Y-%m"), 0)

def notebook_counts(today=None):
    today = today or datetime.date.today().isoformat()
    with db() as con:
        r = con.execute("SELECT SUM(done=0), SUM(done=0 AND due<=?), SUM(done=1) FROM review", (today,)).fetchone()
    return {"open": r[0] or 0, "due": r[1] or 0, "learned": r[2] or 0}

def daily_state(today, day):
    items = []
    for i, (src, k, p, j) in enumerate((day or {}).get("items") or []):
        try:
            it = review_item(k, p, j)
        except Exception:
            continue
        it.update(i=i, src=src, st=(day.get("st") or {}).get(str(i)) or {})
        items.append(it)
    n, freezes = daily_streak()
    done = sum(1 for x in items if x["st"].get("done"))
    soon = False
    if not items:   # setul de azi e gol: are destule întrebări pentru mâine?
        tomorrow = add_days(today, 1)
        with db() as con:
            due_t = con.execute("SELECT COUNT(*) FROM review WHERE done=0 AND due<=?", (tomorrow,)).fetchone()[0]
        soon = due_t + len(practice_pool(tomorrow)) >= DAILY_MIN
    return {"date": today, "items": items, "done": done, "total": len(items), "completed": (day or {}).get("completed"),
            "streak": n, "freezes": freezes, "notebook": notebook_counts(today), "min": DAILY_MIN, "soon": soon}

def review_move(con, key, pi, j, ok, today):
    """Prima încercare de azi la o întrebare: corect → cutia următoare (3, apoi 7 zile; după a treia, învățată); greșit → de la capăt."""
    r = con.execute("SELECT box FROM review WHERE key=? AND pi=? AND j=?", (key, pi, j)).fetchone()
    if not r:
        if not ok:
            con.execute("INSERT OR IGNORE INTO review (key, pi, j, box, due, added) VALUES (?,?,?,1,?,?)", (key, pi, j, add_days(today, 1), int(time.time())))
        return
    box = r[0]
    if ok and box >= len(REVIEW_STEPS):
        con.execute("UPDATE review SET done=1, last=? WHERE key=? AND pi=? AND j=?", (int(time.time()), key, pi, j))
    elif ok:
        con.execute("UPDATE review SET box=?, due=?, last=? WHERE key=? AND pi=? AND j=?", (box + 1, add_days(today, REVIEW_STEPS[box]), int(time.time()), key, pi, j))
    else:
        con.execute("UPDATE review SET box=1, due=?, last=? WHERE key=? AND pi=? AND j=?", (add_days(today, 1), int(time.time()), key, pi, j))

def daily_check(i, val):
    with DAILY_LOCK:
        today, d, day = daily_today()
        if not day or not (0 <= i < len(day["items"])):
            raise ValueError("întrebare necunoscută")
        src, key, pi, j = day["items"][i]
        st = day["st"].setdefault(str(i), {"tries": 0, "ok": False, "done": False})
        if st["done"]:
            return {"ok": st["ok"], "st": st}
        part = find_prob(key, pi)["parts"][j]
        ok, msg = check_part(part, str(val)[:500])
        st["tries"] += 1; st["val"] = str(val)[:200]
        with LOCK, db() as con:
            if st["tries"] == 1:
                review_move(con, key, pi, j, ok, today)
            log_event(con, "review", key, pi, "o", j, val=val, ok=1 if ok else 0)
        out = {"ok": ok, "msg": msg}
        if ok:
            st.update(ok=True, done=True)
            if key.startswith("e") and part.get("why"):
                st["why"] = part["why"]
        elif st["tries"] >= (1 if part["t"] == "yn" else 2):
            st.update(done=True, ans=answer_text(part))
        finished = all(str(k) in day["st"] and day["st"][str(k)]["done"] for k in range(len(day["items"])))
        newly = finished and not day.get("completed")
        if newly:
            day["completed"] = int(time.time())
            with LOCK, db() as con:
                log_event(con, "daily_done", val=today)
        kv_set("daily", d)
    if newly:
        threading.Thread(target=award_badges, daemon=True).start()
    out.update(st=st, completed=day.get("completed"), newly=newly)
    return out

def notebook_list():
    review_sync()
    today = datetime.date.today().isoformat()
    with db() as con:
        rows = con.execute("SELECT key, pi, j, box, due, done FROM review ORDER BY done, due, added").fetchall()
    out = []
    for key, pi, j, box, due, done in rows:
        try:
            it = review_item(key, pi, j)
        except Exception:
            continue
        out.append({"subj": it["subj"], "mission": it["mission"], "label": it["label"], "q": it["q"],   # HTML din conținutul nostru (formulele rămân formule)
                    "box": box, "due": due, "done": bool(done), "today": not done and due <= today})
    return {"items": out, "counts": notebook_counts(today), "steps": REVIEW_STEPS}

# ---------------- HTTP ----------------
GZ_CACHE = {}

class H(BaseHTTPRequestHandler):
    server_version = "Olimp/1.0"

    def log_message(self, fmt, *a):
        if os.environ.get("LOG_REQUESTS"):
            super().log_message(fmt, *a)

    def send(self, code, obj=None, ctype="application/json; charset=utf-8", raw=None, extra=None):
        data = raw if raw is not None else (json.dumps(obj, ensure_ascii=False).encode() if obj is not None else b"")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        extra = dict(extra or {})
        if self.path.split("?", 1)[0].startswith("/api/"):
            extra["Cache-Control"] = "no-store"
        for k, v in extra.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            raise ValueError("prea mare")
        return json.loads(self.rfile.read(n) or b"{}")

    def token(self):
        a = self.headers.get("Authorization", "")
        return a[7:] if a.startswith("Bearer ") else ""

    def need_parent(self):
        if valid_session(self.token()):
            return True
        self.send(401, {"error": "Este nevoie de parola de părinte."})
        return False

    # ----- statice
    def static(self, path):
        if path in ("", "/"):
            path = "/index.html"
        f = (STATIC / path.lstrip("/")).resolve()
        if f.is_dir() and STATIC.resolve() in f.parents and (f / "index.html").is_file():
            if not path.endswith("/"):
                return self.send(301, extra={"Location": path + "/"})
            f = f / "index.html"
        if STATIC.resolve() not in f.parents or not f.is_file():
            return self.send(404, {"error": "nu există"})
        data = f.read_bytes()
        ctype = MIME.get(f.suffix, "application/octet-stream")
        extra = {"Cache-Control": "no-cache" if f.suffix in (".html", ".js", ".webmanifest", ".json") else "public, max-age=604800"}
        if f.suffix in (".html", ".json", ".js") and "gzip" in (self.headers.get("Accept-Encoding") or ""):
            key = (str(f), f.stat().st_mtime)
            if key not in GZ_CACHE:
                GZ_CACHE[key] = gzip.compress(data, 6)
            data = GZ_CACHE[key]
            extra["Content-Encoding"] = "gzip"
        etag = '"%s"' % hashlib.md5(data).hexdigest()
        extra["ETag"] = etag
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304); self.send_header("ETag", etag); self.end_headers(); return
        self.send(200, raw=data, ctype=ctype, extra=extra)

    # ----- rute
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/api/state":
            auth, _ = kv_get("auth")
            settings, _ = kv_get("settings", {"name": "", "unlockAll": False})
            progress, upd = kv_get("progress", {"m": {}})
            progress = sanitize_progress(progress)
            return self.send(200, {"setup": bool(auth), "hasName": bool(settings.get("name")), "settings": settings,
                                   "progress": progress, "updatedAt": upd, "probeStars": probe_star_awards(), "robo": bool(API_KEY) and not robo_over(), "cv": CONTENT_VERSION},
                             extra={"Cache-Control": "no-store"})
        if p == "/api/export":
            if not self.need_parent():
                return
            settings, _ = kv_get("settings", {}); progress, upd = kv_get("progress", {"m": {}})
            return self.send(200, {"exported": time.strftime("%Y-%m-%d %H:%M"), "settings": settings, "progress": progress},
                             extra={"Content-Disposition": 'attachment; filename="expeditia-olimp-backup.json"'})
        if p == "/api/report":
            if not self.need_parent():
                return
            return self.send(200, progress_report(), extra={"Cache-Control": "no-store"})
        if p == "/api/daily":     # „10 pe zi” de azi (se construiește la prima cerere a zilei)
            with DAILY_LOCK:
                today, _, day = daily_today()
            return self.send(200, daily_state(today, day), extra={"Cache-Control": "no-store"})
        if p == "/api/notebook":  # caietul de greșeli
            return self.send(200, notebook_list(), extra={"Cache-Control": "no-store"})
        if p == "/api/daily/history":   # zona Părinte: ultimele 14 zile
            if not self.need_parent():
                return
            d, _ = kv_get("daily", {})
            n, fr = daily_streak()
            return self.send(200, {"days": {k: {"total": len(v.get("items") or []), "done": sum(1 for x in (v.get("st") or {}).values() if x.get("done")),
                                                "completed": bool(v.get("completed"))} for k, v in sorted(d.items())[-14:]},
                                   "streak": n, "freezes": fr, "notebook": notebook_counts()}, extra={"Cache-Control": "no-store"})
        if p == "/api/robo":   # zona Părinte: cât a costat Robo luna aceasta
            if not self.need_parent():
                return
            return self.send(200, dict(robo_usage(), active=bool(API_KEY), provider=ROBO_PROVIDER, model=ROBO_MODEL, fallbacks=ROBO_FALLBACK_MODELS,
                                       over=robo_over()), extra={"Cache-Control": "no-store"})
        if p == "/api/week":
            return self.send(200, week_status(), extra={"Cache-Control": "no-store"})
        if p == "/api/crystals":
            c = crystals()
            got, _ = kv_get("badges", {})
            msgs = kv_get("settings", {})[0].get("badgeMsgs") or {}
            c["badges"] = [dict(b, at=got.get(b["id"]), msg=msgs.get(b["id"]) if got.get(b["id"]) else None) for b in badge_list()]
            c["streak"] = streak()
            if valid_session(self.token()):
                c["badgeMsgs"] = (kv_get("settings", {})[0].get("badgeMsgs") or {})
            if not valid_session(self.token()):
                c["journal"] = c["journal"][:60]
            return self.send(200, c, extra={"Cache-Control": "no-store"})
        if p == "/api/probe-awards":
            if not self.need_parent():
                return
            c = crystals(with_probes=True)
            return self.send(200, {"totals": c["probeTotals"], "overrides": c["probeOverrides"]})
        if p == "/api/proofs":
            if not self.need_parent():
                return
            return self.send(200, {"proofs": proof_list(), "placementPending": placement_pending_count()}, extra={"Cache-Control": "no-store"})
        if p == "/api/read":
            return self.send(405, {"error": "folosește POST"})
        if p == "/api/recording":
            if not self.need_parent():
                return
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            try:
                with db() as con:
                    r = con.execute("SELECT audio FROM proofs WHERE key=? AND pi=? AND sc=? AND j=?",
                                    ((q.get("key") or [""])[0], int((q.get("pi") or ["-1"])[0]), (q.get("sc") or [""])[0], int((q.get("j") or ["-1"])[0]))).fetchone()
            except ValueError:
                r = None
            f = (DATA / "rec" / r[0]) if r and r[0] else None
            if not f or not f.is_file():
                return self.send(404, {"error": "nu există înregistrare"})
            return self.send(200, raw=f.read_bytes(), ctype=REC_MIME.get(f.suffix.lstrip("."), "application/octet-stream"), extra={"Cache-Control": "private, max-age=86400"})
        if p == "/api/photo":
            if not self.need_parent():
                return
            q = dict(x.split("=", 1) for x in (self.path.split("?", 1)[1] if "?" in self.path else "").split("&") if "=" in x)
            try:
                with db() as con:
                    r = con.execute("SELECT photo FROM proofs WHERE key=? AND pi=? AND sc=? AND j=?",
                                    (q.get("key", ""), int(q.get("pi", -1)), q.get("sc", ""), int(q.get("j", -1)))).fetchone()
            except ValueError:
                r = None
            f = (DATA / "photos" / r[0]) if r and r[0] else None
            if not f or not f.is_file():
                return self.send(404, {"error": "nu există poză"})
            return self.send(200, raw=f.read_bytes(), ctype="image/jpeg", extra={"Cache-Control": "private, max-age=86400"})
        if p == "/api/placement/test":
            if not PLACEMENT_PUBLIC:
                return self.send(404, {"error": "Testul nu este instalat pe server."})
            return self.send(200, PLACEMENT_PUBLIC)
        if p == "/api/placement/status":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            att = pl_get((q.get("id") or [""])[0])
            if not att:
                return self.send(404, {"error": "Testul nu mai există."})
            return self.send(200, {"expect": att["expect"], "writingTask": att.get("writingTask"), "finished": att["finished"],
                                   "done": att.get("order", [])}, extra={"Cache-Control": "no-store"})
        if p == "/api/placement":
            if not self.need_parent():
                return
            with db() as con:
                rows = con.execute("SELECT data FROM placement ORDER BY created DESC").fetchall()
            atts = [json.loads(r[0]) for r in rows]
            for a in atts:
                a["summary"] = pl_summary(a)
            return self.send(200, {"attempts": atts, "bank": PLACEMENT}, extra={"Cache-Control": "no-store"})
        if p == "/healthz":
            return self.send(200, {"ok": True})
        if p == "/healthz/deps":   # pentru Uptime Kuma: transcrierea (Whisper) și notificările (ntfy)
            def up(url):
                try:
                    return urllib.request.urlopen(url, timeout=4).status < 500
                except Exception:
                    return False
            w = up(WHISPER_URL + "/") if WHISPER_URL else None
            n = up(NTFY_URL + "/v1/health") if NTFY_URL else None
            return self.send(200, {"whisper": w, "ntfy": n, "ok": w is not False and n is not False}, extra={"Cache-Control": "no-store"})
        if p.startswith("/api/"):
            return self.send(404, {"error": "nu există"})
        return self.static(p)

    def do_POST(self):
        p = self.path.split("?")[0]
        try:
            b = self.body()
        except Exception:
            return self.send(400, {"error": "cerere invalidă"})
        if p == "/api/setup":
            auth, _ = kv_get("auth")
            if auth:
                return self.send(409, {"error": "Parola de părinte este deja setată."})
            pw = str(b.get("password", ""))
            if len(pw) < 4:
                return self.send(400, {"error": "Parola trebuie să aibă cel puțin 4 caractere."})
            kv_set("auth", hash_pw(pw))
            settings, _ = kv_get("settings", {"name": "", "unlockAll": False})
            if b.get("name"):
                settings["name"] = str(b["name"])[:24]
            kv_set("settings", settings)
            return self.send(200, {"token": new_session()})
        if p == "/api/login":
            if FAILS["until"] > time.time():
                return self.send(429, {"error": "Prea multe încercări. Așteaptă un minut."})
            if check_pw(str(b.get("password", ""))):
                FAILS["n"] = 0
                return self.send(200, {"token": new_session()})
            FAILS["n"] += 1
            if FAILS["n"] >= 5:
                FAILS["n"], FAILS["until"] = 0, time.time() + 60
            return self.send(401, {"error": "Parolă greșită."})
        if p == "/api/logout":
            end_session(self.token())
            return self.send(200, {"ok": True})
        if p == "/api/password":
            if not self.need_parent():
                return
            if not check_pw(str(b.get("old", ""))):
                return self.send(401, {"error": "Parola veche nu este corectă."})
            new = str(b.get("new", ""))
            if len(new) < 4:
                return self.send(400, {"error": "Parola nouă trebuie să aibă cel puțin 4 caractere."})
            kv_set("auth", hash_pw(new))
            return self.send(200, {"ok": True})
        if p == "/api/check":
            try:
                key, pi, sc, j = str(b.get("key", "")), b.get("pi"), str(b.get("sc", "o")), b.get("j")
                part = find_part(key, pi, sc, j)
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "punct necunoscut"})
            if part["t"] not in AUTO_TYPES:
                return self.send(400, {"error": "acest punct nu se verifică automat"})   # (pasul de control al unei demonstrații e num/set/mc)
            val = str(b.get("val", ""))[:500]
            ok, msg = check_part(part, val)
            attempt = b.get("attempt")
            if attempt is not None and (not isinstance(attempt, str) or not re.fullmatch(r"[a-zA-Z0-9-]{16,80}", attempt)):
                return self.send(400, {"error": "Încercare necunoscută"})
            record_check(key, pi, sc, j, val, ok, parent=valid_session(self.token()), attempt=attempt)
            if ok and key.startswith("e") and part.get("why"):   # engleză: explicația imediat după răspunsul corect (planul A1)
                return self.send(200, {"ok": ok, "msg": msg, "why": part["why"]})
            return self.send(200, {"ok": ok, "msg": msg})
        if p == "/api/solution":
            try:
                key, pi, sc, u = str(b.get("key", "")), b.get("pi"), str(b.get("sc", "o")), str(b.get("u", "*"))
                pr = find_prob(key, pi)
                src = pr if sc == "o" else pr.get("tw")
                if not src:
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "problemă necunoscută"})
            units = [u] if sc == "o" else (b.get("us") if isinstance(b.get("us"), list) else [u])
            sols = src.get("sols") or {}
            html = "<br>".join(sols[x] for x in units if x in sols) or None
            parts = src["parts"]
            want = [j for j, x in enumerate(parts) if x.get("u") in units]
            answers = {str(j): answer_text(parts[j]) for j in want if parts[j]["t"] in AUTO_TYPES}
            answers.update({"c" + str(j): answer_text(parts[j]["c"]) for j in want if parts[j].get("c")})   # pașii de control
            with LOCK, db() as con:
                log_event(con, "solution", key, pi, sc, u=",".join(units), parent=valid_session(self.token()))
            return self.send(200, {"html": html, "answers": answers})
        if p == "/api/twin":
            try:
                key, pi = str(b.get("key", "")), b.get("pi")
                tw = find_prob(key, pi).get("tw")
                if not tw:
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "problema nu are geamănă"})
            pubf = lambda x: {k: x[k] for k in ("t", "q", "u", "o", "k", "p") if k in x}
            pub = [dict(pubf(x), **({"c": pubf(x["c"])} if x.get("c") else {})) for x in tw["parts"]]
            with LOCK, db() as con:
                log_event(con, "twin", key, pi, "t", parent=valid_session(self.token()))
            return self.send(200, {"html": tw["html"], "parts": pub, "map": tw["map"]})
        if p == "/api/grid":
            try:
                key, i, k = str(b.get("key", "")), b.get("i"), b.get("k")
                grid = ANSWERS[key]["grid"]
                if not (isinstance(i, int) and 0 <= i < len(grid) and isinstance(k, int) and 0 <= k < 5):
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "întrebare necunoscută"})
            q = grid[i]
            with db() as con:
                prev = con.execute("SELECT ok, val FROM checks WHERE key=? AND pi=? AND sc='g' AND j=0", (key, i)).fetchone()
            if prev:   # răspunsul la grilă e definitiv: nu se mai poate schimba după ce a aflat dacă e corect
                return self.send(200, {"ok": bool(prev[0]), "k": int(prev[1]), "a": q["a"], "why": q["why"]})
            record_check(key, i, "g", 0, k, k == q["a"], parent=valid_session(self.token()))
            return self.send(200, {"ok": k == q["a"], "k": k, "a": q["a"], "why": q["why"]})
        if p == "/api/read":
            if not WHISPER_URL:
                return self.send(503, {"error": "Verificarea vocii nu e pornită pe server."})
            try:
                key, pi, sc, j = str(b.get("key", "")), b.get("pi"), str(b.get("sc", "o")), b.get("j")
                part = find_part(key, pi, sc, j)
                if part["t"] != "read":
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "propoziție necunoscută"})
            m = re.match(r"^data:(audio/[a-z0-9.+-]+)(?:;[^,]*)?;base64,([A-Za-z0-9+/=]+)$", str(b.get("audio") or ""))
            if not m or m.group(1) not in REC_EXT:
                return self.send(400, {"error": "Înregistrarea nu a ajuns. Încearcă din nou."})
            import base64, tempfile
            data = base64.b64decode(m.group(2))
            if len(data) < 1000 or len(data) > 3_000_000:
                return self.send(400, {"error": "Înregistrarea e prea scurtă sau prea lungă."})
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / ("read." + REC_EXT[m.group(1)]); path.write_bytes(data)
                try:
                    heard, secs = whisper_text(path, timeout=90, secs=max(2.0, min(16.0, float(b.get("secs") or 15))))
                except Exception as e:
                    print("whisper (citire):", e, flush=True)
                    return self.send(502, {"error": "Verificarea vocii nu răspunde acum. Încearcă puțin mai târziu."})
            words, score = compare_read(part["v"][0], heard)
            good = score >= READ_PASS
            record_check(key, pi, sc, j, heard[:200], good, parent=valid_session(self.token()))
            return self.send(200, {"ok": good, "heard": heard, "words": words, "score": round(score, 2)})
        if p == "/api/daily/check":
            if valid_session(self.token()):
                return self.send(403, {"error": "„10 pe zi” îl face Robert; părintele doar îl vede."})
            try:
                return self.send(200, daily_check(int(b.get("i")), b.get("val", "")))
            except (ValueError, TypeError):
                return self.send(400, {"error": "întrebare necunoscută"})
        if p == "/api/hint":
            try:
                key, pi, grid = str(b.get("key", "")), int(b.get("pi")), bool(b.get("grid"))
            except (ValueError, TypeError):
                return self.send(400, {"error": "cerere invalidă"})
            with LOCK, db() as con:
                u = str(b.get("u") or "")[:2] or None   # punctul (a, b, c sau *); lipsește la grile și în cozile vechi
                log_event(con, "hint", key, pi, "g" if grid else None, u=None if grid else u, val=b.get("n"), parent=valid_session(self.token()))
            return self.send(200, {"ok": True})
        if p == "/api/probe-awards":
            if not self.need_parent():
                return
            try:
                key, pi = str(b.get("key", "")), b.get("pi")
                if type(pi) is not int:
                    raise ValueError
                max_stars = probe_limits(key, pi)
                stars, amount = b["stars"], b["crystals"]
                if stars is not None and (type(stars) is not int or not 0 <= stars <= max_stars):
                    raise ValueError
                if amount is not None:
                    if type(amount) not in (int, float) or not 0 <= amount <= 1000:
                        raise ValueError
                    amount = round(amount, 2)
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "Alege o probă și introdu valori valide pentru stele și cristale."})
            with LOCK, db() as con:
                if stars is None and amount is None:
                    con.execute("DELETE FROM probe_awards WHERE key=? AND pi=?", (key, pi))
                else:
                    con.execute("INSERT INTO probe_awards (key, pi, stars, crystals, updated) VALUES (?,?,?,?,?) "
                                "ON CONFLICT(key, pi) DO UPDATE SET stars=excluded.stars, crystals=excluded.crystals, updated=excluded.updated",
                                (key, pi, stars, amount, int(time.time())))
            c = crystals(with_probes=True)
            return self.send(200, {"totals": c["probeTotals"], "overrides": c["probeOverrides"], "probeStars": probe_star_awards()})
        if p == "/api/crystals/spend":
            if not self.need_parent():
                return
            try:
                amount = round(float(b.get("amount")), 2)
                reason = str(b.get("reason", "")).strip()[:200]
                if not reason or amount == 0 or abs(amount) > 100000:
                    raise ValueError
            except (ValueError, TypeError):
                return self.send(400, {"error": "Scrie câte cristale și pentru ce."})
            with LOCK, db() as con:
                con.execute("INSERT INTO crystal_spend (ts, amount, reason) VALUES (?,?,?)", (int(time.time()), amount, reason))
                log_event(con, "crystal_spend", val=f"{amount} {reason}", parent=True)
            c = crystals()
            if amount > 0:
                ntfy(NTFY_CHILD, "Recompensă primită!", f"{reason} · ai folosit {amount:g} cristale, îți rămân {c['balance']:g}.", click=APP_URL or None, tags=["gift"])
            return self.send(200, c)
        if p == "/api/week/settings":
            if not self.need_parent():
                return
            st, _ = kv_get("settings", {"name": "", "unlockAll": False})
            w = week_settings()
            try:
                for k in ("mate", "engleza"):
                    if k in b: w[k] = max(0, min(14, int(b[k])))
                for k in ("pause", "parentAlert"):
                    if k in b: w[k] = bool(b[k])
                if "report" in b:
                    w["report"] = str(b["report"]) if re.match(r"^([01]\d|2[0-3]):[0-5]\d$", str(b["report"])) else ""
                if isinstance(b.get("times"), dict):
                    w["times"] = {d: t for d, t in b["times"].items() if d in ("0", "1", "2", "3", "4", "5", "6") and re.match(r"^([01]\d|2[0-3]):[0-5]\d$", str(t))}
            except (ValueError, TypeError):
                return self.send(400, {"error": "valori invalide"})
            st["week"] = w
            kv_set("settings", st)
            return self.send(200, week_status())
        if p == "/api/week/test":
            if not self.need_parent():
                return
            if b.get("slot") == "raport":
                title, body = weekly_report_text()
                ntfy(NTFY_PARENT, "[probă] " + title, body, click=(APP_URL + "#parinte") if APP_URL else None, tags=["bar_chart"])
                return self.send(200, {"title": title, "body": body})
            slot = int(b.get("slot", 0))
            title, body = reminder_text(slot if slot in (0, 3, 5) else 0, week_status())
            ntfy(NTFY_PARENT, "[probă] " + title, body, click=APP_URL or None, tags=["rocket"])
            return self.send(200, {"title": title, "body": body})
        if p == "/api/crystals/undo":
            if not self.need_parent():
                return
            with LOCK, db() as con:
                con.execute("DELETE FROM crystal_spend WHERE id=?", (int(b.get("id", 0)),))
            return self.send(200, crystals())
        if p == "/api/crystals/settings":
            if not self.need_parent():
                return
            st, _ = kv_get("settings", {"name": "", "unlockAll": False})
            try:
                if isinstance(b.get("rules"), dict):
                    st["rules"] = {k: max(0.0, min(100.0, float(v))) for k, v in b["rules"].items() if k in DEFAULT_RULES}
                if isinstance(b.get("badgeMsgs"), dict):
                    st["badgeMsgs"] = {str(k)[:8]: str(v).strip()[:200] for k, v in b["badgeMsgs"].items() if str(v).strip()}
                if isinstance(b.get("goal"), dict):
                    g = b["goal"]
                    st["goal"] = {"label": str(g.get("label", DEFAULT_GOAL["label"]))[:80], "crystals": max(1, int(float(g.get("crystals", 200)))),
                                  "until": str(g.get("until", ""))[:10]}
            except (ValueError, TypeError):
                return self.send(400, {"error": "valori invalide"})
            kv_set("settings", st)
            return self.send(200, crystals())
        if p == "/api/proof":
            try:
                key, pi, sc, j = str(b.get("key", "")), b.get("pi"), str(b.get("sc", "o")), b.get("j")
                part = find_part(key, pi, sc, j)
                if part["t"] not in VALIDATED or sc not in ("o", "t"):
                    raise ValueError
                self_ = int(b.get("self")) if b.get("self") is not None else None
                if self_ is not None and not 0 <= self_ <= 3:
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "demonstrație necunoscută"})
            with db() as con:
                prev = con.execute("SELECT grade FROM proofs WHERE key=? AND pi=? AND sc=? AND j=?", (key, pi, sc, j)).fetchone()
            redo = bool(prev and prev[0] == 0 and part["t"] in ("write", "speak"))   # „De refăcut”: se poate trimite din nou
            if prev and prev[0] is not None and not redo:
                return self.send(409, {"error": "Demonstrația a fost deja validată de părinte."})
            rec = None
            if part["t"] == "speak":
                m = re.match(r"^data:(audio/[a-z0-9.+-]+)(?:;[^,]*)?;base64,([A-Za-z0-9+/=]+)$", str(b.get("audio") or ""))
                if not m or m.group(1) not in REC_EXT:
                    return self.send(400, {"error": "Înregistrarea nu a ajuns. Încearcă din nou."})
                import base64
                data = base64.b64decode(m.group(2))
                if len(data) < 1000 or len(data) > 6_000_000:
                    return self.send(400, {"error": "Înregistrarea e prea scurtă sau prea lungă."})
                (DATA / "rec").mkdir(exist_ok=True)
                rec = f"{re.sub(r'[^a-z0-9-]', '', key)}_{pi}_{sc}_{j}_{int(time.time())}.{REC_EXT[m.group(1)]}"
                (DATA / "rec" / rec).write_bytes(data)
            name = None
            photo = str(b.get("photo") or "")
            if photo:
                m = re.match(r"^data:image/jpeg;base64,([A-Za-z0-9+/=]+)$", photo)
                if not m:
                    return self.send(400, {"error": "poza nu are formatul așteptat"})
                import base64
                data = base64.b64decode(m.group(1))
                if not data.startswith(b"\xff\xd8") or len(data) > 6_000_000:
                    return self.send(400, {"error": "poza nu are formatul așteptat"})
                (DATA / "photos").mkdir(exist_ok=True)
                name = f"{re.sub(r'[^a-z0-9-]', '', key)}_{pi}_{sc}_{j}_{int(time.time())}.jpg"
                (DATA / "photos" / name).write_bytes(data)
            now = int(time.time())
            text = str(b.get("text") or "")[:6000] or None
            lint = b.get("lint") if isinstance(b.get("lint"), dict) else None   # verificarea automată a textului, făcută în telefon
            lint = json.dumps({"found": int(lint.get("found", 0)), "left": int(lint.get("left", 0))}) if lint else None
            if part["t"] == "write" and not (text and text.strip()):
                return self.send(400, {"error": "Scrie compunerea înainte s-o trimiți."})
            with LOCK, db() as con:
                con.execute("INSERT INTO proofs (key, pi, sc, j, photo, self, grade, miss, submitted, graded, text, audio, transcript, asr, note) "
                            "VALUES (?,?,?,?,?,?,NULL,0,?,NULL,?,?,NULL,NULL,NULL) "
                            "ON CONFLICT(key, pi, sc, j) DO UPDATE SET photo = COALESCE(excluded.photo, photo), self = excluded.self, submitted = excluded.submitted, "
                            "text = COALESCE(excluded.text, text), audio = COALESCE(excluded.audio, audio), "
                            "transcript = CASE WHEN excluded.audio IS NULL THEN transcript END, asr = CASE WHEN excluded.audio IS NULL THEN asr END, "
                            "grade = NULL, miss = 0, graded = NULL, lint = excluded.lint",
                            (key, pi, sc, j, name, self_, now, text, rec))
                con.execute("UPDATE proofs SET lint=? WHERE key=? AND pi=? AND sc=? AND j=?", (lint, key, pi, sc, j))
                log_event(con, "proof_submit", key, pi, sc, j, val=self_, parent=valid_session(self.token()))
            lbl, q = part_label(key, pi, sc, j)
            if rec:
                transcribe(key, pi, sc, j, DATA / "rec" / rec)
            ntfy(NTFY_PARENT, {"write": "Compunere de notat", "speak": "Înregistrare de ascultat"}.get(part["t"], "Demonstrație de validat") + (" (refăcută)" if redo else ""),
                 f"{mission_label(key)} · {lbl}" + ("" if name or part["t"] != "proof" else " (fără poză)")
                 + ("\nPoți nota direct de aici sau deschide aplicația ca să vezi / asculți." if APP_URL else ""),
                 actions=grade_actions(key, pi, sc, j),
                 click=(APP_URL + "#parinte") if APP_URL else None, tags=["pencil"])
            return self.send(200, {"ok": True, "photo": bool(name)})
        if p == "/api/grade":
            if not self.need_parent():
                return
            try:
                key, pi, sc, j = str(b.get("key", "")), int(b.get("pi")), str(b.get("sc", "o")), int(b.get("j"))
                grade = int(b.get("grade"))
                if grade not in (0, 2, 3):
                    raise ValueError
                miss = bool(b.get("miss"))
                note = str(b.get("note") or "").strip()[:300] or None
            except (ValueError, KeyError, TypeError):
                return self.send(400, {"error": "notă invalidă"})
            if not do_grade(key, pi, sc, j, grade, miss, note):
                return self.send(404, {"error": "demonstrația nu a fost trimisă"})
            return self.send(200, {"ok": True})
        if p == "/api/grade-link":   # butoanele din notificarea ntfy: cod de unică folosință, fără parolă
            t, g = str(b.get("t", "")), b.get("g")
            with LOCK, db() as con:
                r = con.execute("SELECT key, pi, sc, j, expires, used FROM grade_links WHERE token=?", (t,)).fetchone()
                if not r or r[4] < time.time() or g not in (0, 2, 3):
                    return self.send(403, {"error": "Linkul nu mai e valabil. Notează din zona Părinte."})
                if r[5]:
                    return self.send(409, {"error": "Deja notat. Poți schimba nota din zona Părinte."})
                con.execute("UPDATE grade_links SET used=? WHERE token=?", (int(time.time()), t))
            do_grade(r[0], r[1], r[2], r[3], g, False, None)
            return self.send(200, {"ok": True})
        if p == "/api/reset-mission":
            if not self.need_parent():
                return
            key = str(b.get("key", ""))
            with LOCK, db() as con:
                con.execute("DELETE FROM probe_awards WHERE key=?", (key,))
                con.execute("DELETE FROM checks WHERE key=?", (key,))
                con.execute("DELETE FROM proofs WHERE key=?", (key,))
                log_event(con, "reset_mission", key, parent=True)
            return self.send(200, {"ok": True})
        if p == "/api/robo":
            if not API_KEY:
                return self.send(404, {"error": "Robo nu este activat pe server."})
            key = str(b.get("key", ""))
            if key not in ROBO_DATA:
                return self.send(400, {"error": "Robo ajută doar la matematică."})
            if key.startswith("s-"):   # stațiile de control sunt simulări de concurs, fără ajutor (și Robo n-are enunțul subiectelor oficiale)
                return self.send(400, {"error": "La stațiile de control lucrezi ca la concurs, fără Robo."})
            if robo_over():
                return self.send(429, {"error": "Robo s-a odihnit luna aceasta. Folosește indiciile."})
            if not robo_allowed():
                return self.send(429, {"error": "Robo are nevoie de o pauză. Încearcă mai târziu."})
            try:
                pi = int(b.get("pi", -1))
                pr = ROBO_DATA[key][pi] if 0 <= pi < len(ROBO_DATA[key]) else {}
                unit = str(b.get("u") or "")[:2] or None
                unit = unit if unit in (pr.get("units") or []) else None
                text = robo_answer(key, pi, int(b.get("h", 0)), str(b.get("q", "")), unit)
            except urllib.error.HTTPError as e:
                raw = e.read()[:600]
                print("robo http error", e.code, raw[:300], flush=True)
                msg = raw.decode("utf-8", "replace")
                if ROBO_PROVIDER == "openrouter":
                    if e.code == 429 and "per-day" in msg:
                        robo_block_day("OpenRouter: s-a atins limita zilnică a modelelor gratuite. Robo revine mâine (la 2–3 noaptea, ora României).")
                    elif e.code == 402:
                        robo_block("OpenRouter a cerut credit: modelul ales nu e gratuit. Verifică ROBO_MODEL în server/.env.")
                    elif e.code == 404 and ("data policy" in msg or "privacy" in msg):
                        robo_block_day("OpenRouter: niciun furnizor al modelului nu respectă regula „fără păstrarea datelor”. Alege alt model sau schimbă setările de confidențialitate.", notify=True)
                    elif e.code in (401, 403):
                        robo_block_day("OpenRouter a refuzat cheia (OPENROUTER_API_KEY). Verifică cheia din server/.env.", notify=True)
                elif "usage limits" in msg or "enforced_spend_limit_reached" in msg:
                    robo_block("Anthropic a refuzat: s-a atins limita lunară de cheltuieli din Console. Robo revine pe 1 ale lunii.")
                elif "credit balance" in msg:
                    robo_block("Anthropic a refuzat: creditul din contul API s-a terminat. Robo revine după ce adaugi credit (sau luna viitoare).")
                return self.send(502, {"error": "Robo nu poate răspunde acum. Folosește indiciile."})
            except RoboRefused:
                return self.send(502, {"error": "Robo nu poate răspunde la asta. Folosește indiciile."})
            except Exception as e:
                print("robo error", e, flush=True)
                return self.send(502, {"error": "Robo nu poate răspunde acum. Folosește indiciile."})
            with LOCK, db() as con:   # doar un răspuns primit contează ca ajutor, și doar la punctul lui
                log_event(con, "robo", key, pi, u=unit, parent=valid_session(self.token()))
            return self.send(200, {"text": text})
        if p.startswith("/api/placement"):
            return self.placement_post(p, b)
        return self.send(404, {"error": "nu există"})

    def placement_post(self, p, b):
        if not PLACEMENT:
            return self.send(404, {"error": "Testul nu este instalat pe server."})
        if p == "/api/placement/start":
            with db() as con:
                n = con.execute("SELECT COUNT(*) FROM placement").fetchone()[0]
            if n >= PL_MAX_ATTEMPTS:
                return self.send(429, {"error": "Sunt prea multe teste salvate. Părintele poate șterge din cele vechi."})
            keys = {q["k"]: q["options"] for q in PLACEMENT["about"]}
            about = {k: str(v)[:80] for k, v in (b.get("about") or {}).items() if k in keys and str(v) in keys[k]}
            now = int(time.time() * 1000)
            att = {"id": secrets.token_urlsafe(12), "created": now, "about": about, "voice": str(b.get("voice") or "")[:80],
                   "levels": {}, "order": [], "expect": PLACEMENT["levels"][0]["id"], "writingTask": None,
                   "writing": None, "finished": False, "review": {}}
            pl_put(att)
            return self.send(200, {"id": att["id"], "expect": att["expect"]})
        att = pl_get(b.get("id"))
        if not att:
            return self.send(404, {"error": "Testul nu mai există."})
        if p == "/api/placement/block":
            lvl = str(b.get("level", ""))
            if att["finished"] or lvl in att["levels"]:   # trimis deja: nu se poate reface un nivel
                return self.send(200, {"expect": att["expect"], "writingTask": att.get("writingTask")})
            if lvl != att["expect"]:
                return self.send(409, {"error": "Nivel neașteptat.", "expect": att["expect"]})
            items = pl_items(lvl)
            given = b.get("answers") or {}
            skipped = set(b.get("skipped") or [])
            res, score, counted = {}, 0, 0
            for iid, it in items.items():
                if iid in skipped and it["skill"] == "listening":
                    res[iid] = {"given": None, "ok": False, "skipped": True}
                    continue
                g = given.get(iid)
                g = g[:120] if isinstance(g, str) else g
                ok = pl_check(it, g)
                res[iid] = {"given": g, "ok": ok}
                counted += 1
                score += ok
            passed = counted > 0 and score / counted >= PLACEMENT["pass_ratio"]
            att["levels"][lvl] = {"score": score, "counted": counted, "total": len(items), "passed": passed,
                                  "secs": max(0, min(7200, int(b.get("secs") or 0))), "items": res}
            att["order"].append(lvl)
            ids = [L["id"] for L in PLACEMENT["levels"]]
            i = ids.index(lvl)
            if passed and i + 1 < len(ids):
                att["expect"] = ids[i + 1]
            else:
                att["expect"], att["writingTask"] = "writing", PLACEMENT["writing_for"][lvl]
            pl_put(att)
            return self.send(200, {"expect": att["expect"], "writingTask": att.get("writingTask")})
        if p == "/api/placement/writing":
            if att["expect"] != "writing":
                return self.send(200 if att["finished"] else 409, {"expect": att["expect"]})
            text = str(b.get("text") or "")[:6000]
            att["writing"] = {"task": att["writingTask"], "text": text, "words": len(re.findall(r"[A-Za-z']+", text)),
                              "secs": max(0, min(7200, int(b.get("secs") or 0))), "skipped": bool(b.get("skipped"))}
            att["expect"], att["finished"] = "done", True
            att["finishedAt"] = int(time.time())
            pl_put(att)
            ntfy(NTFY_PARENT, "Testul de engleză e gata", "Rezultatul și compunerea de notat sunt în Zona părintelui → Vezi rezultatele testului.",
                 click=(APP_URL + "placement/#parinte") if APP_URL else None, tags=["books"])
            return self.send(200, {"expect": "done"})
        if p == "/api/placement/review":
            if not self.need_parent():
                return
            def clean(d, keys):
                d = d if isinstance(d, dict) else {}
                out = {k: max(0, min(5, int(d[k]))) for k in keys if isinstance(d.get(k), (int, float)) and not isinstance(d.get(k), bool)}
                if d.get("note"):
                    out["note"] = str(d["note"])[:2000]
                return out
            if "writing" in b:
                att["review"]["writing"] = clean(b["writing"], ("c", "o", "l"))
            if "speaking" in b:
                att["review"]["speaking"] = clean(b["speaking"], ("f", "a", "v"))
            pl_put(att)
            return self.send(200, {"review": att["review"]})
        return self.send(404, {"error": "nu există"})

    def do_PUT(self):
        p = self.path.split("?")[0]
        try:
            b = self.body()
        except Exception:
            return self.send(400, {"error": "cerere invalidă"})
        if p == "/api/progress":
            patch = b.get("patch") if isinstance(b, dict) else None
            if not isinstance(patch, list):
                return self.send(409, {"error": "Aplicația a fost actualizată. Redeschide-o pentru a sincroniza progresul."})
            if len(patch) > 40000:
                return self.send(400, {"error": "Prea multe modificări."})
            with LOCK, db() as con:
                row = con.execute("SELECT v, updated FROM kv WHERE k='progress'").fetchone()
                old = json.loads(row[0]) if row else {"m": {}}
                merged = json.loads(json.dumps(old["m"]))
                try:
                    for path, value in patch:
                        if (not isinstance(path, list) or not 1 <= len(path) <= 16 or
                                any(not isinstance(k, str) or not 1 <= len(k) <= 100 for k in path)):
                            raise ValueError
                        dst = merged
                        for k in path[:-1]:
                            if not isinstance(dst.get(k), dict):
                                dst[k] = {}
                            dst = dst[k]
                        dst[path[-1]] = value
                    new = sanitize_progress({"m": merged})
                except (TypeError, ValueError, AttributeError, IndexError, KeyError):
                    return self.send(400, {"error": "Modificări de progres invalide."})
                upd = max(int(time.time() * 1000), (row[1] + 1) if row else 0)
                con.execute("INSERT INTO kv(k,v,updated) VALUES('progress',?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, updated=excluded.updated",
                            (json.dumps(new, ensure_ascii=False), upd))
            try:
                notify_done(old.get("m") or {}, new["m"])
            except Exception as e:
                print("notify:", e, flush=True)
            return self.send(200, {"updatedAt": upd})
        if p == "/api/settings":
            if not self.need_parent():
                return
            settings, _ = kv_get("settings", {"name": "", "unlockAll": False})
            if "name" in b:
                settings["name"] = str(b["name"])[:24]
            if "unlockAll" in b:
                settings["unlockAll"] = bool(b["unlockAll"])
            kv_set("settings", settings)
            return self.send(200, {"settings": settings})
        return self.send(404, {"error": "nu există"})

    def do_DELETE(self):
        p = self.path.split("?")[0]
        if p == "/api/progress":
            if not self.need_parent():
                return
            backup_now()
            kv_set("progress", {"m": {}})
            with LOCK, db() as con:
                con.execute("DELETE FROM checks")
                con.execute("DELETE FROM proofs")
                con.execute("DELETE FROM probe_awards")
                log_event(con, "reset_all", parent=True)
            return self.send(200, {"ok": True})
        if p == "/api/placement":
            if not self.need_parent():
                return
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            with LOCK, db() as con:
                con.execute("DELETE FROM placement WHERE id=?", ((q.get("id") or [""])[0],))
            return self.send(200, {"ok": True})
        return self.send(404, {"error": "nu există"})


def main():
    init_db()
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "reset-password":
            kv_del("auth")
            with db() as con:
                con.execute("DELETE FROM sessions")
            print("Parola de părinte a fost ștearsă. La următoarea deschidere a jocului alegi una nouă. Progresul a rămas neatins.")
        elif cmd == "backup":
            print("Backup salvat în", backup_now())
            if EXPORT_DIR:
                print("Export pentru backup-ul de noapte în", EXPORT_DIR, "·", export_now(), "fișiere noi")
        else:
            print("Comenzi: reset-password, backup")
        return
    load_robo()
    load_answers()
    load_public()
    load_placement()
    migrate_v2()
    threading.Thread(target=backup_loop, daemon=True).start()
    if REMINDERS:
        threading.Thread(target=week_loop, daemon=True).start()
    print(f"Expediția Olimp pornește pe portul {PORT} · Robo: {'activ (' + ROBO_PROVIDER + ': ' + ROBO_MODEL + f', plafon {ROBO_BUDGET:.2f} $/lună)' if API_KEY else 'dezactivat'}"
          f" · ntfy: {'activ (' + NTFY_PARENT + ', ' + NTFY_CHILD + ')' if NTFY_URL and NTFY_TOKEN else 'dezactivat'}"
          f" · test engleză: {'da' if PLACEMENT else 'nu'}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
