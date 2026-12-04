"""Robo: modelul ieftin fără „gândire”, plafonul lunar, limita din Console, doar la matematică — cu un API Anthropic FALS
(nu se cheltuie nimic), pe o bază de date temporară:  python3 tests/test_robo.py"""
import json, os, sys, tempfile, threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
FAKE = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)   # portul se alege singur; handlerul e pus mai jos
os.environ.update(DATA_DIR=tempfile.mkdtemp(prefix="olimp-robo-"), ANTHROPIC_API_KEY="cheie-de-test", ROBO_API_URL=f"http://127.0.0.1:{FAKE.server_port}",
                  NTFY_URL="http://127.0.0.1:9", NTFY_TOKEN="test", APP_URL="https://joc.test/")
for k in ("ROBO_MODEL", "ROBO_MONTHLY_USD", "ROBO_PRICE_IN", "ROBO_PRICE_OUT"):
    os.environ.pop(k, None)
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
        CALLS.append({"path": self.path, "key": self.headers.get("x-api-key"), "body": json.loads(self.rfile.read(n))})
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
ask = lambda key="f1", q="nu știu cum să încep": api("POST", "/api/robo", {"key": key, "pi": 0, "h": 0, "q": q})
GOOD = (200, {"content": [{"type": "text", "text": "Ce observi la ultima cifră?"}], "stop_reason": "end_turn", "usage": {"input_tokens": 3000, "output_tokens": 200}})

_, r = api("POST", "/api/setup", {"password": "luna2027", "name": "Robert"}); tok = r["token"]
ok(api("GET", "/api/state")[1]["robo"] is True, "cu cheie și fără cheltuieli: Robo apare în joc")
ok(S.ROBO_MODEL == "claude-haiku-5-5" and S.ROBO_BUDGET == 0.80, f"implicit: Claude Haiku 5.5, plafon 0,80 $ pe lună ({S.ROBO_MODEL}, {S.ROBO_BUDGET})")

# 1. un răspuns normal
REPLY["v"] = GOOD
st, r = ask()
c = CALLS[-1]["body"] if CALLS else {}
ok(st == 200 and r.get("text") == "Ce observi la ultima cifră?", "Robo răspunde la matematică")
ok(c.get("model") == "claude-haiku-5-5" and c.get("thinking") == {"type": "disabled"} and c.get("max_tokens") == 400 and CALLS[-1]["key"] == "cheie-de-test",
   f"cererea: Haiku 5.5, fără „gândire”, cel mult 400 de tokeni ({ {k: c.get(k) for k in ('model', 'thinking', 'max_tokens')} })")
u = S.robo_usage()
ok(u["n"] == 1 and abs(u["usd"] - 0.0004) < 1e-9, f"costul se adună din tokeni: 3000 intrare + 200 ieșire = 0,0004 $ ({u['usd']})")
ok(robo_events() == 1, "un răspuns primit = un ajutor notat (stele argintii)")

# 2. engleza: Robo nu are material → refuzat fără nicio cerere plătită
n0 = len(CALLS); st, r = ask("e1")
ok(st == 400 and "matematică" in r.get("error", "") and len(CALLS) == n0, f"la engleză: refuzat pe server, fără cerere la Anthropic ({st} {r.get('error')})")
html = open(os.path.join(ROOT, "server", "static", "index.html"), encoding="utf-8").read()
ok("if(ROBO&&!n.en)" in html, "în joc, butonul lui Robo nu apare la engleză")

# 3. refuz al modelului / răspuns gol → mesaj clar, fără penalizare
REPLY["v"] = (200, {"content": [], "stop_reason": "refusal", "usage": {"input_tokens": 3000, "output_tokens": 5}})
st, r = ask()
ok(st == 502 and "Folosește indiciile" in r.get("error", "") and robo_events() == 1, f"refuz al modelului → mesaj, fără stele pierdute ({st} {r.get('error')})")
ok(S.robo_usage()["n"] == 2, "și cererea refuzată intră la cost (Anthropic o facturează)")

# 4. plafonul lunar al jocului
u, _ = S.kv_get("robo_usage", {}); u["months"][S.robo_month()]["usd"] = 0.80; S.kv_set("robo_usage", u)
n0 = len(CALLS); REPLY["v"] = GOOD; st, r = ask()
ok(st == 429 and "odihnit" in r.get("error", "") and len(CALLS) == n0, f"la plafon (0,80 $): refuzat fără cerere plătită ({st} {r.get('error')})")
ok(api("GET", "/api/state")[1]["robo"] is False, "la plafon: butonul lui Robo dispare din joc")
u["months"] = {"2000-01": {"usd": 5.0, "n": 9, "in": 0, "out": 0}}; S.kv_set("robo_usage", u)
ok(api("GET", "/api/state")[1]["robo"] is True and ask()[0] == 200, "luna nouă: Robo revine (cheltuielile lunilor trecute nu contează)")

# 5. limita din Console atinsă (Anthropic răspunde 400) → oprit până luna viitoare + notificare
REPLY["v"] = (400, {"type": "error", "error": {"type": "invalid_request_error", "message": "You have reached your specified API usage limits. You will regain access on 2027-01-01 at 00:00 UTC."}})
st, r = ask()
ok(st == 502 and S.robo_usage()["blocked"] and api("GET", "/api/state")[1]["robo"] is False, "limita din Console → Robo oprit în joc până luna viitoare")
ok(any(t == S.NTFY_PARENT and "Robo s-a oprit" in title for t, title, _ in SENT), "părintele primește notificarea „Robo s-a oprit luna aceasta”")
n0 = len(CALLS); ask(); ok(len(CALLS) == n0, "după limita din Console nu se mai trimit cereri")
u, _ = S.kv_get("robo_usage", {}); u["blocked"]["month"] = "2000-01"; S.kv_set("robo_usage", u)
ok(not S.robo_over(), "blocarea din luna trecută nu mai contează")
REPLY["v"] = (400, {"type": "error", "error": {"type": "invalid_request_error", "message": "Your credit balance is too low to access the Anthropic API."}})
ask(); ok("creditul" in (S.robo_usage()["blocked"] or {}).get("reason", ""), "credit terminat → oprit, cu motivul pentru părinte")

# 6. zona Părinte
ok(api("GET", "/api/robo")[0] == 401, "costul lui Robo cere parola de părinte")
st, r = api("GET", "/api/robo", tok=tok)
ok(st == 200 and r["model"] == "claude-haiku-5-5" and r["budget"] == 0.80 and r["active"] and r["over"] and "n" in r and "usd" in r, f"zona Părinte: model, întrebări, cost, plafon ({ {k: r.get(k) for k in ('n', 'usd', 'budget', 'over')} })")

# 7. alte modele: fără „gândire” unde se poate, altfel efort mic
ok(S.robo_request_extra("claude-sonnet-5-5") == ({"thinking": {"type": "between_tools"}}, 400), "Sonnet 5.5: gândirea oprită cu between_tools")
ok(S.robo_request_extra("claude-opus-5-5") == ({"output_config": {"effort": "low"}}, 2000), "Opus 5.5 (gândirea nu se poate opri): efort mic, loc pentru răspuns")
ok(S.ROBO_PRICES.get("model-necunoscut", (10.0, 50.0)) == (10.0, 50.0), "model necunoscut: socotit la preț mare, ca plafonul să protejeze")

print("REZULTAT:", "TOATE TRECUTE" if not fails else f"{len(fails)} EȘUATE"); sys.exit(1 if fails else 0)
