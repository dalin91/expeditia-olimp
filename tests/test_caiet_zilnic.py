"""Caietul de greșeli și „10 pe zi” (planul B4–B5), fără browser, pe o bază de date temporară:  python3 tests/test_caiet_zilnic.py
Simulează zilele mutând ceasul serverului (datetime.date.today / time.time)."""
import datetime, json, os, sys, tempfile, time
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="olimp-caiet-")
for k in ("NTFY_URL", "NTFY_TOKEN", "ANTHROPIC_API_KEY", "OPENROUTER_API_KEY"):
    os.environ.pop(k, None)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import server as S
S.init_db(); S.load_answers(); S.load_public()
fails = []
def ok(c, what):
    print(("OK   " if c else "FAIL ") + what); (None if c else fails.append(what))

REAL_DATE = datetime.date
class FakeDate(datetime.date):
    cur = datetime.date(2026, 12, 7)
    @classmethod
    def today(cls): return cls.cur
    @classmethod
    def fromtimestamp(cls, ts): return REAL_DATE.fromtimestamp(ts)
S.datetime.date = FakeDate
def set_day(d):
    FakeDate.cur = d
def ts_of(d, h=17): return int(datetime.datetime(d.year, d.month, d.day, h).timestamp())
def ev(d, kind, key, pi, j, ok_, val="x", sc="o", u=None):
    with S.db() as con:
        con.execute("INSERT INTO events (ts, kind, key, pi, sc, j, u, val, ok, parent) VALUES (?,?,?,?,?,?,?,?,?,0)", (ts_of(d), kind, key, pi, sc, j, u, val, ok_))
A = S.ANSWERS
def good(key, pi, j):
    p = A[key]["probs"][pi]["parts"][j]; return S.answer_text(p) if p["t"] not in ("txt", "fix") else p["v"][0]

D0 = datetime.date(2026, 12, 7)
# ziua 0: Robert lucrează Misiunea 2 și Engleză 1 — două greșeli, restul corecte din prima
ev(D0, "check", "f2", 0, 0, 0, ">"); ev(D0, "check", "f2", 0, 0, 1, "<")       # f2 a): greșit, apoi corect → în caiet
ev(D0, "check", "f2", 0, 1, 1, "<"); ev(D0, "check", "f2", 0, 2, 1, "a < c < b"); ev(D0, "check", "f2", 1, 0, 1, "<"); ev(D0, "check", "f2", 1, 1, 1, "<")
EP = S.PUBLIC_EN["missions"][0]["probs"]; G = [p["kind"] for p in EP].index("grammar"); V = [p["kind"] for p in EP].index("vocab")
ev(D0, "check", "e1", G, 0, 0, "nope")                                             # e1 gramatică #1: greșit, nerezolvat → în caiet
for j in range(1, 4): ev(D0, "check", "e1", G, j, 1, good("e1", G, j))
for j in range(3): ev(D0, "check", "e1", V, j, 1, good("e1", V, j))
ev(D0, "solution", "f3", 0, None, None, sc="o", u="a")                            # soluția deschisă la f3 a) înainte de rezolvare → în caiet

set_day(D0)
st = S.daily_state(*S.daily_today()[::2])
ok(st["total"] == 0 and st["notebook"]["open"] >= 3, f"în ziua greșelilor: caietul le are ({st['notebook']}), setul zilnic nu e gata (prea puține rezolvate din zilele trecute)")
with S.db() as con: rows = con.execute("SELECT key, pi, j, box, due FROM review ORDER BY key").fetchall()
ok(("f2", 0, 0, 1, "2026-12-08") in rows and ("e1", G, 0, 1, "2026-12-08") in rows and any(r[0] == "f3" for r in rows), f"caietul: greșelile + soluția deschisă devreme, cu termen a doua zi ({rows})")

# ziua 1: „10 pe zi”
D1 = D0 + datetime.timedelta(days=1); set_day(D1)
today, d, day = S.daily_today(); st = S.daily_state(today, day)
srcs = [x["src"] for x in st["items"]]
ok(st["total"] >= S.DAILY_MIN and srcs[:sum(1 for s in srcs if s == "caiet")] == ["caiet"] * srcs.count("caiet") and srcs.count("caiet") >= 3,
   f"setul de azi: întâi caietul ({srcs.count('caiet')}), apoi recapitulări ({srcs.count('recap')}), {st['total']} în total")
ok(any(x["subj"] == "mate" for x in st["items"]) and any(x["subj"] == "engleza" for x in st["items"]), "setul amestecă matematica și engleza")
ok(all("v" not in x and "acc" not in x and x.get("q") for x in st["items"]), "întrebările vin fără răspunsuri")
ok(S.daily_today()[2]["items"] == day["items"], "setul zilei rămâne același la reîncărcare")
c0 = S.crystals()["earned"]
for x in st["items"]:
    i = x["i"]; key, pi, j = x["key"], x["pi"], x["j"]
    if (key, pi, j) == ("e1", G, 0):
        r1 = S.daily_check(i, "greșit tot"); r2 = S.daily_check(i, "iar greșit")
        ok(not r1["ok"] and not r1["st"]["done"] and r2["st"]["done"] and r2["st"].get("ans"), f"după 2 încercări greșite i se arată răspunsul ({r2['st'].get('ans')})")
    else:
        r = S.daily_check(i, good(key, pi, j)) if S.find_prob(key, pi)["parts"][j]["t"] != "arr" else None
        if key.startswith("e") and r: ok(r["st"].get("why"), f"engleză corect → explicația ({key})") if (key, pi, j) == ("e1", V, 0) else None
ok(r2 and S.daily_today()[2]["completed"], "toate răspunse → „10 pe zi” terminat")
c1 = S.crystals()
ok(round(c1["earned"] - c0, 2) == 0.25 and c1["bySubject"].get("zilnic") == 0.25, f"cristale: +0,25 pentru ziua terminată ({c1['bySubject']})")
again = S.daily_check(0, "orice"); ok(round(S.crystals()["earned"] - c0, 2) == 0.25, "a doua oară în aceeași zi nu mai aduce cristale")
with S.db() as con: rv = {(k, p, j): (b, dd, dn) for k, p, j, b, dd, dn in con.execute("SELECT key, pi, j, box, due, done FROM review")}
ok(rv[("f2", 0, 0)][:2] == (2, "2026-12-11"), f"corect din prima la repetare → cutia 2, revine peste 3 zile ({rv[('f2', 0, 0)]})")
ok(rv[("e1", G, 0)][:2] == (1, "2026-12-09"), f"greșit la repetare → de la capăt, mâine ({rv[('e1', G, 0)]})")
ok(S.daily_streak()[0] == 1, "seria: 1 zi")

# zilele 2–3 sărite, ziua 4 făcută → cele 2 zile libere ale lunii țin seria
for k in range(2, 5):
    Dk = D0 + datetime.timedelta(days=k); set_day(Dk)
    if k == 4:
        t, d, day = S.daily_today()
        for x in S.daily_state(t, day)["items"]:
            while not S.daily_check(x["i"], good(x["key"], x["pi"], x["j"]))["st"]["done"]: pass
ok(S.daily_streak() == (2, 0), f"ziua 4 făcută după 2 zile sărite: seria 2, zilele libere ale lunii folosite ({S.daily_streak()})")
set_day(D0 + datetime.timedelta(days=6))
ok(S.daily_streak()[0] == 0, "încă o zi sărită fără zile libere → seria se rupe")
# învățată după 3 repetări corecte
with S.db() as con:
    con.execute("UPDATE review SET box=3 WHERE key='f2' AND pi=0 AND j=0")
    S.review_move(con, "f2", 0, 0, True, "2026-12-13")
    ok(con.execute("SELECT done FROM review WHERE key='f2' AND pi=0 AND j=0").fetchone()[0] == 1, "corect din prima și la a treia repetare → învățată, iese din caiet")
nb = S.notebook_list()
ok(nb["counts"]["learned"] >= 1 and all({"mission", "label", "q", "due"} <= set(x) for x in nb["items"]), f"caietul (lista): {nb['counts']}")
ok(any(b["id"] == "d7" for b in S.badge_list()), "insignele seriei zilnice: 7, 14, 30 de zile")
S.datetime.date = REAL_DATE
print("REZULTAT:", "TOATE TRECUTE" if not fails else f"{len(fails)} EȘUATE"); sys.exit(1 if fails else 0)
