"""Robo prin OpenRouter cu model gratuit — cu un OpenRouter FALS (nu se trimite nimic în afară), pe o bază de date temporară:
python3 tests/test_robo_openrouter.py"""
import json, os, sys, tempfile, threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
FAKE = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
for k in ("ANTHROPIC_API_KEY", "ROBO_PROVIDER", "ROBO_MODEL", "ROBO_FALLBACK_MODELS", "ROBO_MONTHLY_USD", "ROBO_PRICE_IN", "ROBO_PRICE_OUT"):
    os.environ.pop(k, None)
os.environ.update(DATA_DIR=tempfile.mkdtemp(prefix="olimp-robo-or-"), OPENROUTER_API_KEY="cheie-or-test", ROBO_API_URL=f"http://127.0.0.1:{FAKE.server_port}",
                  NTFY_URL="http://127.0.0.1:9", NTFY_TOKEN="test", APP_URL="https://joc.test/")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import server as S
S.init_db(); S.load_robo(); S.load_answers(); S.load_public(); S.load_placement()
SENT = []
S.ntfy = lambda topic, title, msg, **kw: SENT.append((topic, title, msg))

CALLS, REPLY = [], {}
class Fake(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        CALLS.append({"path": self.path, "auth": self.headers.get("Authorization"), "hdr": dict(self.headers), "body": json.loads(self.rfile.read(n))})
        code, body = REPLY["v"]
        d = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(d))); self.end_headers(); self.wfile.write(d)
    def log_message(self, *a): pass
FAKE.RequestHandlerClass = Fake
threading.Thread(target=FAKE.serve_forever, daemon=True).start()
APP = ThreadingHTTPServer(("127.0.0.1", 0), S.H)
threading.Thread(target=APP.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{APP.server_port}"

fails = []
def ok(c, what):
    print(("OK   " if c else "FAIL ") + what); (None if c else fails.append(what))
def api(method, path, body=None, tok=None):
    h = {"Content-Type": "application/json"}
    if tok: h["Authorization"] = "Bearer " + tok
    req = urllib.request.Request(URL + path, data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")
def robo_events():
    with S.db() as con: return con.execute("SELECT COUNT(*) FROM events WHERE kind='robo'").fetchone()[0]
def err(code, message):
    return (code, {"error": {"code": code, "message": message}})
def unblock_day():
    u, _ = S.kv_get("robo_usage", {}); u.pop("blocked_day", None); u.pop("blocked", None); S.kv_set("robo_usage", u)
ask = lambda key="f1": api("POST", "/api/robo", {"key": key, "pi": 0, "h": 1, "q": "nu stiu de unde sa incep la a)"})
GOOD = (200, {"model": "baidu/ernie-5.5-flash-preview:free", "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "Uită-te la puterile lui 2: care e cea mai mică?"}}],
              "usage": {"prompt_tokens": 700, "completion_tokens": 300, "cost": 0}})

_, r = api("POST", "/api/setup", {"password": "luna2027", "name": "Robert"}); tok = r["token"]
ok(S.ROBO_PROVIDER == "openrouter" and S.API_KEY == "cheie-or-test", "doar cu OPENROUTER_API_KEY: furnizorul e OpenRouter")
ok(S.ROBO_MODEL == "baidu/ernie-5.5-flash-preview:free" and S.ROBO_FALLBACK_MODELS == ["nvidia/nemotron-3-ultra-550b-a55b:free"] and S.ROBO_PRICE == (0.0, 0.0),
   f"implicit: ERNIE 5.5 Flash gratuit, rezervă Nemotron 3 Ultra gratuit, preț 0 ({S.ROBO_MODEL}, {S.ROBO_FALLBACK_MODELS})")
ok(api("GET", "/api/state")[1]["robo"] is True, "Robo apare în joc")

REPLY["v"] = GOOD
st, r = ask(); c = CALLS[-1] if CALLS else {"body": {}, "hdr": {}}
b = c["body"]
ok(st == 200 and r.get("text", "").startswith("Uită-te la puterile lui 2"), "Robo răspunde (format OpenRouter)")
ok(c.get("path") == "/v1/chat/completions" and c.get("auth") == "Bearer cheie-or-test", f"cererea merge la /v1/chat/completions cu cheia OpenRouter ({c.get('path')})")
ok(b.get("models") == ["baidu/ernie-5.5-flash-preview:free", "nvidia/nemotron-3-ultra-550b-a55b:free"] and "model" not in b, f"modelul + rezerva, în ordine ({b.get('models')})")
ok(b.get("provider") == {"data_collection": "allow"}, "implicit: și furnizori care păstrează datele (decizia părintelui; altfel NVIDIA nu merge)")
ok(b.get("reasoning") == {"effort": "low", "exclude": True} and b.get("max_tokens") == 2000, f"gândire scurtă, nearătată; loc pentru răspuns ({b.get('reasoning')}, {b.get('max_tokens')})")
ok([m["role"] for m in b.get("messages", [])] == ["system", "user"] and "SOLUȚIA" in b["messages"][1]["content"], "instrucțiunile lui Robo + problema cu soluția (pentru model)")
ok(not any(h.lower() in ("http-referer", "x-title") for h in c["hdr"]), "fără antete care identifică aplicația")
S.ROBO_DATA_COLLECTION = "deny"; ask(); ok(CALLS[-1]["body"].get("provider") == {"data_collection": "deny"}, "cu ROBO_DATA_COLLECTION=deny: doar furnizori care nu păstrează nimic")
S.ROBO_DATA_COLLECTION = "allow"
with S.db() as con: con.execute("DELETE FROM events WHERE kind='robo' AND rowid=(SELECT MAX(rowid) FROM events WHERE kind='robo')")
u, _ = S.kv_get("robo_usage", {}); m = u["months"][S.robo_month()]; m["n"] -= 1; m["in"] -= 700; m["out"] -= 300; S.kv_set("robo_usage", u)
REPLY["v"] = (200, {"choices": [{"finish_reason": "stop", "message": {"content": "Bine! Ai $7 \\cdot 2^{29}$ sus și **$1+3+\\dots+99$** jos."}}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}})
st, r = ask(); ok(r.get("text") == "Bine! Ai 7 · 2^29 sus și 1+3+…+99 jos.", f"formulele LaTeX și markdown devin text simplu ({r.get('text')!r})")
with S.db() as con: con.execute("DELETE FROM events WHERE kind='robo' AND rowid=(SELECT MAX(rowid) FROM events WHERE kind='robo')")
u, _ = S.kv_get("robo_usage", {}); m = u["months"][S.robo_month()]; m["n"] -= 1; m["in"] -= 1; m["out"] -= 1; S.kv_set("robo_usage", u)
REPLY["v"] = GOOD
u = S.robo_usage()
ok(u["n"] == 1 and u["usd"] == 0 and u["in"] == 700 and u["out"] == 300, f"contorul: 1 întrebare, 0 $, tokenii numărați ({u['n']}, {u['usd']}, {u['in']}, {u['out']})")
ok(robo_events() == 1, "răspuns primit = ajutor notat")

REPLY["v"] = (200, {"choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": ""}}], "usage": {"prompt_tokens": 700, "completion_tokens": 2000}})
st, r = ask()
ok(st == 502 and "Folosește indiciile" in r.get("error", "") and robo_events() == 1, "răspuns gol (gândirea a consumat tot) → mesaj, fără penalizare")

REPLY["v"] = err(429, "Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day")
st, r = ask()
ok(st == 502 and S.robo_usage()["blocked_day"] and api("GET", "/api/state")[1]["robo"] is False, "limita zilnică a modelelor gratuite → Robo dispare până mâine")
n0 = len(CALLS); ask(); ok(len(CALLS) == n0, "după limita zilnică nu se mai trimit cereri (și încercările eșuate se numără la OpenRouter)")
u, _ = S.kv_get("robo_usage", {}); u["blocked_day"]["day"] = "2000-01-01"; S.kv_set("robo_usage", u)
ok(api("GET", "/api/state")[1]["robo"] is True, "a doua zi Robo revine")

REPLY["v"] = err(404, "No endpoints found matching your data policy (Free model training). Configure: https://openrouter.ai/settings/privacy")
SENT.clear(); ask()
ok(S.robo_usage()["blocked_day"] and any("Robo s-a oprit azi" in t for _, t, _ in SENT), "niciun furnizor fără păstrarea datelor → oprit azi + notificare pentru părinte")
unblock_day()
REPLY["v"] = err(401, "User not found."); SENT.clear(); ask()
ok("cheia" in (S.robo_usage()["blocked_day"] or {}).get("reason", "") and SENT, "cheie greșită → oprit azi, părintele află")
unblock_day()
REPLY["v"] = err(402, "This request requires more credits"); ask()
ok("nu e gratuit" in (S.robo_usage()["blocked"] or {}).get("reason", ""), "s-ar cere bani (model plătit) → oprit, cu motivul")
unblock_day()

st, r = api("GET", "/api/robo", tok=tok)
ok(st == 200 and r["provider"] == "openrouter" and r["model"].endswith(":free") and r["fallbacks"] == ["nvidia/nemotron-3-ultra-550b-a55b:free"], "zona Părinte: furnizor, model gratuit, rezervă")
html = open(os.path.join(ROOT, "server", "static", "index.html"), encoding="utf-8").read()
ok("model gratuit" in html and "OPENROUTER_API_KEY" in html, "cardul „Robo” știe de OpenRouter")
print("REZULTAT:", "TOATE TRECUTE" if not fails else f"{len(fails)} EȘUATE"); sys.exit(1 if fails else 0)
