#!/usr/bin/env python3
"""Expediția Olimp — server mic, fără dependențe externe (doar Python standard).

Salvează progresul copilului în SQLite (/data/olimp.db), servește jocul și,
opțional, îl lasă pe Robo să răspundă prin API-ul Anthropic.

Comenzi utile (din directorul cu docker-compose.yml):
  docker compose exec olimp python server.py reset-password   # uiți parola de părinte
  docker compose exec olimp python server.py backup           # backup manual acum
"""
import gzip, hashlib, hmac, json, os, re, secrets, sqlite3, sys, threading, time, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

APP = Path(__file__).resolve().parent
STATIC = APP / "static"
DATA = Path(os.environ.get("DATA_DIR", "/data"))
DB_PATH = DATA / "olimp.db"
PORT = int(os.environ.get("PORT", "8080"))
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
ROBO_MODEL = os.environ.get("ROBO_MODEL", "claude-sonnet-5-5").strip()
ROBO_PER_HOUR = int(os.environ.get("ROBO_MAX_PER_HOUR", "30"))
BACKUP_DAYS = int(os.environ.get("BACKUP_KEEP_DAYS", "30"))
SESSION_HOURS = int(os.environ.get("PARENT_SESSION_HOURS", "12"))
MAX_BODY = 2_000_000

LOCK = threading.Lock()
MIME = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".webmanifest": "application/manifest+json", ".png": "image/png", ".svg": "image/svg+xml", ".ico": "image/x-icon", ".css": "text/css"}

# ---------------- bază de date ----------------
def db():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    return con

def init_db():
    DATA.mkdir(parents=True, exist_ok=True)
    with db() as con:
        con.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT NOT NULL, updated INTEGER NOT NULL)")
        con.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, expires INTEGER NOT NULL)")
        con.execute("CREATE TABLE IF NOT EXISTS robo_log (ts INTEGER NOT NULL)")
        # etapa 2: serverul ține evidența răspunsurilor verificate (sursa de adevăr pentru „corect”)
        con.execute("CREATE TABLE IF NOT EXISTS checks (key TEXT NOT NULL, pi INTEGER NOT NULL, sc TEXT NOT NULL, j INTEGER NOT NULL, "
                    "ok INTEGER NOT NULL DEFAULT 0, tries INTEGER NOT NULL DEFAULT 0, val TEXT, ts INTEGER NOT NULL, PRIMARY KEY (key, pi, sc, j))")
        # jurnal de evenimente (verificări, soluții și gemene deschise) — baza pentru cristale și recapitulare
        con.execute("CREATE TABLE IF NOT EXISTS events (ts INTEGER NOT NULL, kind TEXT NOT NULL, key TEXT, pi INTEGER, sc TEXT, j INTEGER, "
                    "u TEXT, val TEXT, ok INTEGER, parent INTEGER NOT NULL DEFAULT 0)")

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
    return dest

def backup_loop():
    while True:
        try:
            backup_now()
        except Exception as e:
            print("backup failed:", e, flush=True)
        time.sleep(24 * 3600)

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

def robo_answer(key, pi, hints_seen, question):
    pr = (ROBO_DATA.get(key) or [None] * 10)[pi] if key in ROBO_DATA and 0 <= pi < len(ROBO_DATA[key]) else None
    if not pr:
        raise ValueError("problemă necunoscută")
    seen = pr["hints"][:max(0, min(3, hints_seen))]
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
            + f"ÎNTREBAREA ELEVULUI: {question[:600]}")
    body = json.dumps({"model": ROBO_MODEL, "max_tokens": 400, "system": system,
                       "messages": [{"role": "user", "content": user}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST",
                                 headers={"x-api-key": API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.loads(r.read())
    return "".join(b.get("text", "") for b in out.get("content", []) if b.get("type") == "text").strip()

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
    if t == "arr":
        return check_arr(part, nums(raw))
    return False, ""

def answer_text(part):
    t = part["t"]
    if t == "set":
        return ", ".join(map(str, part["v"]))
    if t == "pairs":
        return ", ".join("(" + ", ".join(map(str, x)) + ")" for x in part["v"])
    if t == "str":
        return part["v"][0]
    if t == "arr":
        return "vezi soluția"
    return str(part.get("v", ""))

AUTO_TYPES = ("num", "set", "str", "pairs", "yn", "cmp", "mc", "arr")

def find_prob(key, pi):
    a = ANSWERS.get(key) or {}
    probs = a.get("probs") or []
    if not (isinstance(pi, int) and 0 <= pi < len(probs)):
        raise ValueError("problemă necunoscută")
    return probs[pi]

def find_part(key, pi, sc, j):
    pr = find_prob(key, pi)
    parts = pr["parts"] if sc == "o" else (pr.get("tw") or {}).get("parts") if sc == "t" else None
    if not parts or not (isinstance(j, int) and 0 <= j < len(parts)):
        raise ValueError("punct necunoscut")
    return parts[j]

def log_event(con, kind, key=None, pi=None, sc=None, j=None, u=None, val=None, ok=None, parent=False):
    con.execute("INSERT INTO events (ts, kind, key, pi, sc, j, u, val, ok, parent) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (int(time.time()), kind, key, pi, sc, j, u, None if val is None else str(val)[:200], ok, 1 if parent else 0))

def record_check(key, pi, sc, j, val, ok, parent=False):
    now = int(time.time())
    with LOCK, db() as con:
        con.execute("INSERT INTO checks (key, pi, sc, j, ok, tries, val, ts) VALUES (?,?,?,?,?,1,?,?) "
                    "ON CONFLICT(key, pi, sc, j) DO UPDATE SET ok = MAX(ok, excluded.ok), tries = tries + 1, val = excluded.val, ts = excluded.ts",
                    (key, pi, sc, j, 1 if ok else 0, str(val)[:200], now))
        log_event(con, "check", key, pi, sc, j, val=val, ok=1 if ok else 0, parent=parent)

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
            for sj, st in (p.get("parts") or {}).items():
                if isinstance(st, dict) and sj.isdigit():
                    st["ok"] = bool(ver.get((key, int(spi), "o", int(sj)), (0,))[0])
            tw = p.get("tw")
            if isinstance(tw, dict):
                for sj, st in (tw.get("parts") or {}).items():
                    if isinstance(st, dict) and sj.isdigit():
                        st["ok"] = bool(ver.get((key, int(spi), "t", int(sj)), (0,))[0])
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
        for k, v in (extra or {}).items():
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
            return self.send(200, {"setup": bool(auth), "hasName": bool(settings.get("name")), "settings": settings,
                                   "progress": progress, "updatedAt": upd, "robo": bool(API_KEY), "cv": CONTENT_VERSION},
                             extra={"Cache-Control": "no-store"})
        if p == "/api/export":
            if not self.need_parent():
                return
            settings, _ = kv_get("settings", {}); progress, upd = kv_get("progress", {"m": {}})
            return self.send(200, {"exported": time.strftime("%Y-%m-%d %H:%M"), "settings": settings, "progress": progress},
                             extra={"Content-Disposition": 'attachment; filename="expeditia-olimp-backup.json"'})
        if p == "/healthz":
            return self.send(200, {"ok": True})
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
                return self.send(400, {"error": "acest punct nu se verifică automat"})
            val = str(b.get("val", ""))[:500]
            ok, msg = check_part(part, val)
            record_check(key, pi, sc, j, val, ok, parent=valid_session(self.token()))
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
            pub = [{k: x[k] for k in ("t", "q", "u", "o", "k", "p") if k in x} for x in tw["parts"]]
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
        if p == "/api/reset-mission":
            if not self.need_parent():
                return
            key = str(b.get("key", ""))
            with LOCK, db() as con:
                con.execute("DELETE FROM checks WHERE key=?", (key,))
                log_event(con, "reset_mission", key, parent=True)
            return self.send(200, {"ok": True})
        if p == "/api/robo":
            if not API_KEY:
                return self.send(404, {"error": "Robo nu este activat pe server."})
            if not robo_allowed():
                return self.send(429, {"error": "Robo are nevoie de o pauză. Încearcă mai târziu."})
            try:
                text = robo_answer(str(b.get("key", "")), int(b.get("pi", -1)), int(b.get("h", 0)), str(b.get("q", "")))
                return self.send(200, {"text": text})
            except urllib.error.HTTPError as e:
                print("robo http error", e.code, e.read()[:300], flush=True)
                return self.send(502, {"error": "Robo nu poate răspunde acum."})
            except Exception as e:
                print("robo error", e, flush=True)
                return self.send(502, {"error": "Robo nu poate răspunde acum."})
        return self.send(404, {"error": "nu există"})

    def do_PUT(self):
        p = self.path.split("?")[0]
        try:
            b = self.body()
        except Exception:
            return self.send(400, {"error": "cerere invalidă"})
        if p == "/api/progress":
            prog = b.get("progress")
            if not isinstance(prog, dict) or not isinstance(prog.get("m", {}), dict):
                return self.send(400, {"error": "format greșit"})
            return self.send(200, {"updatedAt": kv_set("progress", sanitize_progress({"m": prog.get("m", {})}))})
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
                log_event(con, "reset_all", parent=True)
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
        else:
            print("Comenzi: reset-password, backup")
        return
    load_robo()
    load_answers()
    migrate_v2()
    threading.Thread(target=backup_loop, daemon=True).start()
    print(f"Expediția Olimp pornește pe portul {PORT} · Robo: {'activ (' + ROBO_MODEL + ')' if API_KEY else 'dezactivat'}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
