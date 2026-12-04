"""Etapa 4 — săptămâna și mementourile (fără browser). Rulează pe o bază de date temporară:
  python3 tests/test_week.py"""
import datetime, json, os, sys, tempfile, time
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="olimp-week-")
os.environ["NTFY_URL"], os.environ["NTFY_TOKEN"] = "http://127.0.0.1:9", "test"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server"))
import server as S
S.init_db(); S.load_answers(); S.load_public(); S.load_placement()
EN_PUBLIC = S.PUBLIC_EN; S.PUBLIC_EN = {}   # întâi: fără traseul de engleză (doar testul de plasare)
SENT = []
S.ntfy = lambda topic, title, msg, **kw: SENT.append((topic, title, msg))
fails = []
def ok(c, what):
    print(("OK   " if c else "FAIL ") + what); (None if c else fails.append(what))
D = lambda s: datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")
def ev(kind, key, ts, ok_=None, sc=None, pi=None, j=None, val=None):
    with S.db() as con:
        con.execute("INSERT INTO events (ts, kind, key, pi, sc, j, u, val, ok, parent) VALUES (?,?,?,?,?,?,?,?,?,0)", (int(ts.timestamp()), kind, key, pi, sc, j, None, val, ok_))

mon = D("2026-12-07 18:31")   # luni
st = S.week_status(mon)
ok(st["start"] == "2026-12-07" and st["mate"] == {"done": 0, "target": 2, "missions": []}, "luni: săptămâna începe luni, 0 din 2 la matematică")
ok(st["engleza"]["target"] == 1 and not st["engleza"]["ready"], "fără traseu de engleză: ținta la engleză e testul de plasare")
ok(st["goal"]["crystals"] == 200, "obiectivul implicit: 200 de cristale (decizia din 4 dec 2026)")
t, b = S.reminder_text(0, st)
ok("Săptămână nouă" in t and "2 misiuni de matematică și testul de engleză" in b and "0 din 200" in b and "pe săptămână" in b, "mementoul de luni: ținta, obiectivul, ritmul — " + b)
# joi: o misiune terminată, câteva cristale
ev("check", "f1", D("2026-12-08 17:10"), ok_=1, sc="o", pi=0, j=0)
ev("mission_done", "f1", D("2026-12-08 17:40"))
ev("mission_done", "f1", D("2026-12-01 17:40"))   # săptămâna trecută: nu se numără
thu = D("2026-12-10 18:31")
st = S.week_status(thu)
ok(st["mate"]["done"] == 1 and st["crystalsWeek"] == 1, "joi: 1 misiune și 1 cristal săptămâna asta (cea de săptămâna trecută nu contează)")
t, b = S.reminder_text(3, st)
ok("1 din 2 la matematică" in b and "testul de engleză: încă nu" in b and "1 misiune de matematică" in b and "4 zile" in b and "15,3" in b, "mementoul de joi: ce a făcut, ce mai are, câte zile — " + b)
# sâmbătă cu tot făcut
ev("mission_done", "f2", D("2026-12-11 17:00"))
with S.db() as con:
    con.execute("INSERT INTO placement (id, created, updated, data) VALUES (?,?,?,?)", ("x", 0, 0, json.dumps({"id": "x", "finished": True, "finishedAt": int(D("2026-12-11 18:00").timestamp())})))
sat = D("2026-12-12 10:01")
st = S.week_status(sat)
t, b = S.reminder_text(5, st)
ok(st["mate"]["done"] == 2 and st["engleza"]["done"] == 1 and "reușită" in t, "sâmbătă, totul făcut: felicitări — " + t)
# săptămâna următoare: testul de engleză e deja dat → nu mai e cerut
st = S.week_status(D("2026-12-14 18:31"))
ok(st["engleza"]["target"] == 0, "după test, engleza nu mai e cerută până există traseul")
t, b = S.reminder_text(0, st)
ok("engleză" not in b and "2 misiuni de matematică" in b, "luni următoare: doar matematica — " + b)
# cu traseul de engleză: ținta e 2 misiuni de engleză, iar o misiune de engleză terminată se numără la engleză
S.PUBLIC_EN = EN_PUBLIC
ev("mission_done", "e1", D("2026-12-15 17:00"))
st = S.week_status(D("2026-12-17 18:31"))
ok(st["engleza"]["ready"] and st["engleza"]["target"] == 2 and st["engleza"]["done"] == 1 and st["mate"]["done"] == 0, "cu traseul de engleză: 1 din 2 misiuni de engleză, matematica separat")
t, b = S.reminder_text(3, st)
ok("1 din 2 la engleză" in b and "1 misiune de engleză" in b, "mementoul de joi numără misiunile de engleză — " + b)
# bucla: trimite o singură dată pe slot, alertă pentru părinte sâmbătă dacă nu e atinsă ținta
real_now = datetime.datetime
class FakeDT(datetime.datetime):
    NOW = D("2026-12-19 10:05")   # sâmbătă, 0 misiuni în săptămâna 14–20
    @classmethod
    def now(cls, tz=None): return cls.NOW
S.datetime.datetime = FakeDT
calls = {"n": 0}
def fake_sleep(_):
    calls["n"] += 1
    if calls["n"] >= 3: raise SystemExit
S.time.sleep = fake_sleep
try: S.week_loop()
except SystemExit: pass
S.datetime.datetime = real_now
kid = [x for x in SENT if x[0] == S.NTFY_CHILD]; par = [x for x in SENT if x[0] == S.NTFY_PARENT]
ok(len(kid) == 1 and "weekendul" in kid[0][1], "bucla: un singur memento sâmbătă (deși a rulat de 3 ori) — " + (kid[0][1] if kid else "-"))
ok(len(par) == 1 and "nu e atinsă" in par[0][1], "sâmbătă: alertă pentru părinte, ținta nu e atinsă")
# pauză
st_, _ = S.kv_get("settings", {}); st_["week"] = dict(S.DEFAULT_WEEK, pause=True); S.kv_set("settings", st_)
SENT.clear(); FakeDT.NOW = D("2026-12-21 18:40"); S.datetime.datetime = FakeDT; calls["n"] = 0
try: S.week_loop()
except SystemExit: pass
S.datetime.datetime = real_now
ok(not SENT, "mod pauză: niciun memento")
print("\nREZULTAT:", "TOATE TRECUTE" if not fails else f"{len(fails)} EȘUATE"); sys.exit(1 if fails else 0)
