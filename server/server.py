#!/usr/bin/env python3
"""Expediția Olimp — server mic, fără dependențe externe (doar Python standard).

Salvează progresul copilului în SQLite (/data/olimp.db), servește jocul și,
opțional, îl lasă pe Robo să răspundă prin API-ul Anthropic.

Comenzi utile (din directorul cu docker-compose.yml):
  docker compose exec olimp python server.py reset-password   # uiți parola de părinte
  docker compose exec olimp python server.py backup           # backup manual acum
"""
import gzip, hashlib, hmac, json, os, re, secrets, sqlite3, sys, threading, time, urllib.parse, urllib.request, urllib.error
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
        con.execute("CREATE TABLE IF NOT EXISTS placement (id TEXT PRIMARY KEY, created INTEGER NOT NULL, updated INTEGER NOT NULL, data TEXT NOT NULL)")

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
            return self.send(200, {"setup": bool(auth), "hasName": bool(settings.get("name")), "settings": settings,
                                   "progress": progress, "updatedAt": upd, "robo": bool(API_KEY)},
                             extra={"Cache-Control": "no-store"})
        if p == "/api/export":
            if not self.need_parent():
                return
            settings, _ = kv_get("settings", {}); progress, upd = kv_get("progress", {"m": {}})
            return self.send(200, {"exported": time.strftime("%Y-%m-%d %H:%M"), "settings": settings, "progress": progress},
                             extra={"Content-Disposition": 'attachment; filename="expeditia-olimp-backup.json"'})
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
            pl_put(att)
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
            prog = b.get("progress")
            if not isinstance(prog, dict) or not isinstance(prog.get("m", {}), dict):
                return self.send(400, {"error": "format greșit"})
            return self.send(200, {"updatedAt": kv_set("progress", {"m": prog.get("m", {})})})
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
        else:
            print("Comenzi: reset-password, backup")
        return
    load_robo()
    load_placement()
    threading.Thread(target=backup_loop, daemon=True).start()
    print(f"Expediția Olimp pornește pe portul {PORT} · Robo: {'activ (' + ROBO_MODEL + ')' if API_KEY else 'dezactivat'}"
          f" · test engleză: {'da' if PLACEMENT else 'nu'}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()


if __name__ == "__main__":
    main()
