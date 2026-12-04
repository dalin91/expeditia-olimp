"""Robo: Sonnet 5.5 cu efort mic și rezervă la refuz, plafonul lunar, limita din Console, doar la matematică (nu la engleză,
nu la stațiile de control) — cu un API Anthropic FALS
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
        CALLS.append({"path": self.path, "key": self.headers.get("x-api-key"), "beta": self.headers.get("anthropic-beta"), "body": json.loads(self.rfile.read(n))})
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
ok(S.ROBO_MODEL == "claude-sonnet-5-5" and S.ROBO_BUDGET == 0.80, f"implicit: Claude Sonnet 5.5, plafon 0,80 $ pe lună ({S.ROBO_MODEL}, {S.ROBO_BUDGET})")

# 1. un răspuns normal
REPLY["v"] = GOOD
st, r = ask()
c = CALLS[-1]["body"] if CALLS else {}
ok(st == 200 and r.get("text") == "Ce observi la ultima cifră?", "Robo răspunde la matematică")
ok(c.get("model") == "claude-sonnet-5-5" and c.get("thinking") == {"type": "adaptive"} and c.get("output_config") == {"effort": "low"} and c.get("max_tokens") == 1500
   and CALLS[-1]["key"] == "cheie-de-test", f"cererea: Sonnet 5.5, gândire adaptivă la efort mic, 1500 de tokeni ({ {k: c.get(k) for k in ('model', 'thinking', 'output_config', 'max_tokens')} })")
ok(c.get("fallbacks") == "default" and CALLS[-1]["beta"] == "server-side-fallback-2026-07-01", f"rezerva la refuz: fallbacks „default” + antetul beta ({c.get('fallbacks')}, {CALLS[-1]['beta']})")
u = S.robo_usage()
ok(u["n"] == 1 and abs(u["usd"] - 0.008) < 1e-9, f"costul se adună din tokeni: 3000 intrare + 200 ieșire = 0,008 $ ({u['usd']})")
ok(robo_events() == 1, "un răspuns primit = un ajutor notat (stele argintii)")

# 1b. Robo pe punct: promptul spune punctul, ajutorul contează doar la punctul lui (a) → 0,5 la a), b)/c) neatinse
st, r = api("POST", "/api/robo", {"key": "f1", "pi": 0, "u": "a", "h": 0, "q": "la a) nu stiu cum incep"})
um = CALLS[-1]["body"]["messages"][0]["content"] if CALLS else ""
ok(st == 200 and "PUNCTUL LA CARE ÎNTREABĂ: a)" in um, "Robo pe punct: promptul spune punctul a)")
with S.db() as con: ev = con.execute("SELECT u FROM events WHERE kind='robo' ORDER BY rowid DESC LIMIT 1").fetchone()
ok(ev and ev[0] == "a", f"evenimentul Robo ține minte punctul ({ev})")
api("POST", "/api/check", {"key": "f1", "pi": 0, "sc": "o", "j": 0, "val": "4"})
cr = api("GET", "/api/crystals")[1]
ok(any("0,5" in str(x["delta"]).replace(".", ",") or x["delta"] == 0.5 for x in cr["journal"] if "un ajutor" in x["reason"]), "a) corect după Robo la a) → 0,5 cristale")
st, r = api("POST", "/api/robo", {"key": "f1", "pi": 0, "u": "z", "h": 0, "q": "x"})
ok("PUNCTUL LA CARE" not in CALLS[-1]["body"]["messages"][0]["content"], "punct inexistent → ignorat")
with S.db() as con: con.execute("DELETE FROM events WHERE kind='robo' AND rowid IN (SELECT rowid FROM events WHERE kind='robo' ORDER BY rowid DESC LIMIT 2)")
u, _ = S.kv_get("robo_usage", {}); m = u["months"][S.robo_month()]; m["n"] -= 2; m["usd"] -= 0.016; m["in"] -= 6000; m["out"] -= 400; S.kv_set("robo_usage", u)

# 2. engleza: Robo nu are material → refuzat fără nicio cerere plătită
n0 = len(CALLS); st, r = ask("e1")
ok(st == 400 and "matematică" in r.get("error", "") and len(CALLS) == n0, f"la engleză: refuzat pe server, fără cerere la Anthropic ({st} {r.get('error')})")
n0 = len(CALLS); st, r = ask("s-buc")
ok(st == 400 and "fără Robo" in r.get("error", "") and len(CALLS) == n0, f"la stațiile de control: refuzat, fără cerere ({st} {r.get('error')})")
html = open(os.path.join(ROOT, "server", "static", "index.html"), encoding="utf-8").read()
ok("if(ROBO&&!n.en&&!boss)" in html, "în joc, butonul lui Robo nu apare la engleză și nici la stațiile de control")

# 2b. a răspuns modelul de rezervă: se plătesc ambele încercări (usage.iterations)
REPLY["v"] = (200, {"model": "claude-sonnet-5", "stop_reason": "end_turn",
                    "content": [{"type": "fallback", "from": {"model": "claude-sonnet-5-5"}, "to": {"model": "claude-sonnet-5"}}, {"type": "text", "text": "Încearcă întâi punctul a)."}],
                    "usage": {"input_tokens": 3000, "output_tokens": 150, "iterations": [{"type": "message", "input_tokens": 3000, "output_tokens": 0},
                                                                                         {"type": "fallback_message", "input_tokens": 3000, "output_tokens": 150}]}})
before = S.robo_usage()["usd"]; st, r = ask()
ok(st == 200 and r.get("text") == "Încearcă întâi punctul a).", "răspunsul modelului de rezervă ajunge la Robert (blocul „fallback” e ignorat)")
ok(abs(S.robo_usage()["usd"] - before - 0.0135) < 1e-9, f"costul: ambele încercări din usage.iterations (6000 intrare + 150 ieșire = 0,0135 $; {S.robo_usage()['usd'] - before:.4f})")
with S.db() as con: con.execute("DELETE FROM events WHERE kind='robo' AND rowid=(SELECT MAX(rowid) FROM events WHERE kind='robo')")

# 3. refuz al modelului / răspuns gol → mesaj clar, fără penalizare
REPLY["v"] = (200, {"content": [], "stop_reason": "refusal", "usage": {"input_tokens": 3000, "output_tokens": 5}})
st, r = ask()
ok(st == 502 and "Folosește indiciile" in r.get("error", "") and robo_events() == 1, f"refuz al modelului → mesaj, fără stele pierdute ({st} {r.get('error')})")
ok(S.robo_usage()["n"] == 3, "și cererea refuzată se socotește la cost (prudent: o parte din refuzuri se facturează)")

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
ok(st == 200 and r["model"] == "claude-sonnet-5-5" and r["budget"] == 0.80 and r["active"] and r["over"] and "n" in r and "usd" in r, f"zona Părinte: model, întrebări, cost, plafon ({ {k: r.get(k) for k in ('n', 'usd', 'budget', 'over')} })")

# 7. alte modele: fără „gândire” unde se poate, altfel efort mic
ok(S.robo_request_extra("claude-haiku-5-5") == ({"thinking": {"type": "disabled"}}, 400, []), "Haiku 5.5 (dacă îl alegi): fără gândire, fără rezervă (nu există pentru Haiku)")
ok(S.robo_request_extra("claude-opus-5-5")[0].get("fallbacks") == "default" and S.robo_request_extra("claude-opus-5-5")[0]["output_config"] == {"effort": "low"}, "Opus 5.5: efort mic, cu rezervă")
ok(S.ROBO_PRICES.get("model-necunoscut", (10.0, 50.0)) == (10.0, 50.0), "model necunoscut: socotit la preț mare, ca plafonul să protejeze")

print("REZULTAT:", "TOATE TRECUTE" if not fails else f"{len(fails)} EȘUATE"); sys.exit(1 if fails else 0)
