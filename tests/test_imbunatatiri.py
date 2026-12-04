"""Îmbunătățirile din 4 dec 2026, fără browser, pe o bază de date temporară:  python3 tests/test_imbunatatiri.py"""
import datetime, json, os, sys, tempfile
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="olimp-imb-")
os.environ["NTFY_URL"], os.environ["NTFY_TOKEN"], os.environ["APP_URL"] = "http://127.0.0.1:9", "test", "https://joc.test/"
os.environ.setdefault("WHISPER_URL", "http://127.0.0.1:8178")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import server as S
S.init_db(); S.load_answers(); S.load_public(); S.load_placement()
SENT = []
S.ntfy = lambda topic, title, msg, **kw: SENT.append((topic, title, msg, kw))
fails = []
def ok(c, what):
    print(("OK   " if c else "FAIL ") + what); (None if c else fails.append(what))
def chk(key, pi, sc, j, val):
    part = S.find_part(key, pi, sc, j); good, _ = S.check_part(part, val); S.record_check(key, pi, sc, j, val, good); return good
def earned_for(key, pi, sc, j):
    lbl = S.part_label(key, pi, sc, j)[0]
    return [x for x in S.crystals()["journal"] if lbl in x["reason"] and S.mission_label(key) in x["reason"]]

# ---- 1. ghicitul la variante
A = S.ANSWERS
# Fișa 2, proba 1: a) cmp (<), c) mc — găsim câte un punct cmp și unul mc
f2 = A["f2"]["probs"][0]["parts"]
cmp_j = next(j for j, p in enumerate(f2) if p["t"] == "cmp"); mc_j = next(j for j, p in enumerate(f2) if p["t"] == "mc")
wrong_cmp = next(x for x in ("<", "=", ">") if x != f2[cmp_j]["v"])
chk("f2", 0, "o", cmp_j, f2[cmp_j]["v"])
ok(earned_for("f2", 0, "o", cmp_j)[0]["delta"] == 1.0, "variantă nimerită din prima → 1 cristal")
chk("f2", 0, "o", mc_j, "x"); chk("f2", 0, "o", mc_j, f2[mc_j]["v"])
e = earned_for("f2", 0, "o", mc_j)
ok(e and e[0]["delta"] == 0.5 and "a doua încercare" in e[0]["reason"], f"variantă nimerită din a doua → 0,5 ({e and e[0]['reason']})")
# un punct yn oriunde
yn = next((k, pi, j) for k, a in A.items() if k.startswith("f") for pi, pr in enumerate(a.get("probs", [])) for j, p in enumerate(pr["parts"]) if p["t"] == "yn")
v = A[yn[0]]["probs"][yn[1]]["parts"][yn[2]]["v"]
chk(yn[0], yn[1], "o", yn[2], "nu" if v == "da" else "da"); chk(yn[0], yn[1], "o", yn[2], v)
ok(not earned_for(yn[0], yn[1], "o", yn[2]), "da/nu nimerit din a doua → 0 cristale")
# trei încercări la o variantă cu 3 opțiuni (engleză, citire partea 1)
EP = [p["kind"] for p in S.PUBLIC_EN["missions"][0]["probs"]]; R1 = EP.index("R1")
part = A["e1"]["probs"][R1]["parts"][1]; wrongs = [o for o in S.PUBLIC_EN["missions"][0]["probs"][R1]["parts"][1]["o"] if o != part["v"]]
chk("e1", R1, "o", 1, wrongs[0]); chk("e1", R1, "o", 1, part["v"])
e = earned_for("e1", R1, "o", 1); ok(e and abs(e[0]["delta"] - 0.075) < 1e-9, f"engleză, variantă din a doua → 0,15 × 0,5 ({e and e[0]['delta']})")
before = S.crystals()["earned"]
w2 = [o for o in S.PUBLIC_EN["missions"][0]["probs"][R1]["parts"][2]["o"] if o != A["e1"]["probs"][R1]["parts"][2]["v"]]
chk("e1", R1, "o", 2, w2[0]); chk("e1", R1, "o", 2, w2[1]); chk("e1", R1, "o", 2, A["e1"]["probs"][R1]["parts"][2]["v"])
ok(S.crystals()["earned"] == before, "variantă nimerită abia la a treia încercare → 0")
# răspunsurile numerice nu sunt afectate de încercări
f1 = A["f1"]["probs"][0]["parts"]
chk("f1", 0, "o", 0, "5"); chk("f1", 0, "o", 0, "7"); chk("f1", 0, "o", 0, str(f1[0]["v"]))
ok(earned_for("f1", 0, "o", 0)[0]["delta"] == 1.0, "răspuns numeric găsit după 2 greșeli → tot 1 cristal (nu se poate ghici)")
# regula se poate schimba din setări
st, _ = S.kv_get("settings", {}); st["rules"] = {"try2": 0.25}; S.kv_set("settings", st)
ok(earned_for("f2", 0, "o", mc_j)[0]["delta"] == 0.25, "regula „a doua încercare” se poate schimba din zona Părinte")
st["rules"] = {}; S.kv_set("settings", st)

# ---- 3. citit cu voce tare (Whisper pe 127.0.0.1:8178)
from pathlib import Path
PR = [p["kind"] for p in S.PUBLIC_EN["missions"][0]["probs"]].index("pron")
rp = S.PUBLIC_EN["missions"][0]["probs"][PR]["parts"]
target = S.ANSWERS["e1"]["probs"][PR]["parts"][0]["v"][0]
audio = lambda k: Path(ROOT) / "server" / "static" / rp[k]["demo"]
heard, secs = S.whisper_text(audio(0))
words, score = S.compare_read(target, heard)
ok(score >= S.READ_PASS and all(w["ok"] for w in words), f"citire corectă (modelul Piper) → trece: „{heard}” ({score:.2f})")
heard2, _ = S.whisper_text(audio(1))   # altă propoziție citită în locul celei cerute
words2, score2 = S.compare_read(target, heard2)
ok(score2 < S.READ_PASS and any(not w["ok"] for w in words2), f"altă propoziție → nu trece ({score2:.2f}), cuvinte marcate: {[w['w'] for w in words2 if not w['ok']][:5]}")
w3, s3 = S.compare_read("We were six and I've known her since.", "we were 6 and ive known her since")
ok(s3 == 1.0, "comparația ignoră majusculele, apostroful și cifrele (6 = six)")
w4, s4 = S.compare_read("I thought the library would be quiet.", "I taught the library would be quite")
ok([w["w"] for w in w4 if not w["ok"]] == ["thought", "quiet."], f"cuvintele pronunțate greșit sunt marcate: {[w['w'] for w in w4 if not w['ok']]}")

# ---- 4. progresul pe teme, estimarea Cambridge, raportul de vineri
S.record_check("e1", PR, "o", 0, heard, True)   # o citire reușită, ca prin /api/read
r = S.progress_report()
pl = next((k for k in r["math"] if k.startswith("Puteris")), None)
ok(pl and r["math"][pl]["done"] >= 1, f"matematică pe planete: {pl} → {pl and r['math'][pl]}")
c2 = next((k for k in r["math"] if k.startswith("Cifronia") or k.startswith("Puteris")), None)
ok("Citire" in r["english"] and r["english"]["Citire"]["done"] >= 2 and r["english"]["Citire"]["wrong"] >= 3, f"engleză pe abilități: Citire → {r['english'].get('Citire')}")
ok("Pronunție" in r["english"], "pronunția apare ca abilitate separată")
ok([S.cambridge_scale(x) for x in (0.45, 0.70, 0.85, 0.90, 1.0)] == [120, 140, 153, 160, 170] and S.cambridge_band(141) == "Pass (nivel B1)", "scala Cambridge: 70% → 140 (Pass), 85% → 153 (Merit), 90% → 160 (Distinction)")
ok(r["cambridge"] is None, "fără destule date la toate cele 4 probe → nicio estimare Cambridge")
title, body = S.weekly_report_text()
ok(title == "Raportul săptămânii" and "Matematică:" in body and "💎" in body, "raportul de vineri: " + body.replace(chr(10), " | "))
SENT.clear()
class FakeDT(datetime.datetime):
    NOW = datetime.datetime(2026, 12, 11, 19, 5)   # vineri
    @classmethod
    def now(cls, tz=None): return cls.NOW
real = S.datetime.datetime; S.datetime.datetime = FakeDT
n = {"k": 0}
def fake_sleep(_):
    n["k"] += 1
    if n["k"] >= 2: raise SystemExit
real_sleep = S.time.sleep; S.time.sleep = fake_sleep
try: S.week_loop()
except SystemExit: pass
S.datetime.datetime = real; S.time.sleep = real_sleep
ok(len([x for x in SENT if x[1] == "Raportul săptămânii"]) == 1, "vineri la 19:00: raportul pleacă o singură dată către părinte")

# ---- 5. notarea direct din notificare
SENT.clear()
S.record_check("f1", 0, "oc", 2, "400", True)
import base64
S.H.__init__ = lambda *a, **k: None
with S.LOCK, S.db() as con:
    con.execute("INSERT INTO proofs (key, pi, sc, j, photo, self, grade, miss, submitted) VALUES ('f1',0,'o',2,NULL,3,NULL,0,?)", (int(datetime.datetime.now().timestamp()),))
acts = S.grade_actions("f1", 0, "o", 2)
ok(acts and len(acts) == 3 and [a["label"] for a in acts][0].startswith("Complet") and acts[0]["url"] == "https://joc.test/api/grade-link", "3 butoane în notificare, către adresa jocului")
tok = json.loads(acts[1]["body"])["t"]
class Req:   # apel direct al rutei, fără server HTTP
    def __init__(self, body): self.body_ = body; self.out = None
def call(path, body):
    h = S.H.__new__(S.H); h.path = path; h.headers = {"Content-Length": "0"}; h.command = "POST"
    h.body = lambda: body; h.token = lambda: ""; res = {}
    h.send = lambda code, obj=None, **k: res.update(code=code, obj=obj)
    h.do_POST(); return res
r1 = call("/api/grade-link", {"t": tok, "g": 2})
with S.db() as con: g = con.execute("SELECT grade FROM proofs WHERE key='f1' AND pi=0 AND sc='o' AND j=2").fetchone()[0]
ok(r1["code"] == 200 and g == 2, "butonul „Jumătate” notează demonstrația fără parolă")
ok(any(x[0] == S.NTFY_CHILD and "jumătate" in x[2] for x in SENT), "Robert primește nota, ca la notarea din aplicație")
ok(call("/api/grade-link", {"t": tok, "g": 3})["code"] == 409, "al doilea buton apăsat → „Deja notat” (codul e de unică folosință)")
ok(call("/api/grade-link", {"t": "inventat", "g": 3})["code"] == 403, "cod inventat → refuzat")
acts2 = S.grade_actions("f1", 0, "o", 2); S.do_grade("f1", 0, "o", 2, 3)
ok(call("/api/grade-link", {"t": json.loads(acts2[0]["body"])["t"], "g": 0})["code"] == 409, "după notarea din aplicație, butoanele vechi nu mai schimbă nota")

# ---- 6. insigne și seria de săptămâni
import time as _t; _t.sleep(0.5)
SENT.clear()
st_, _ = S.kv_get("settings", {}); st_["badgeMsgs"] = {"c25": "Sunt mândru de tine! Sâmbătă mergem la film."}; S.kv_set("settings", st_)
S.kv_set("badges", {})
earned = S.crystals()["earned"]
ok(S.award_badges() == [] and earned < 25, f"sub 25 de cristale ({earned}) → nicio insignă")
with S.LOCK, S.db() as con:
    con.execute("INSERT INTO crystal_spend (ts, amount, reason) VALUES (?,?,?)", (int(_t.time()), -30, "corecție de test"))
new = S.award_badges()
ok([b["id"] for b in new] == [] , "corecțiile părintelui nu dau insigne (contează doar cristalele câștigate)")
# 25 de răspunsuri corecte la matematică → 25 de cristale câștigate
done = 0
for key in sorted(k for k in A if k.startswith("f") and "probs" in A[k]):
    for pi, pr in enumerate(A[key]["probs"]):
        for j, p in enumerate(pr["parts"]):
            if p["t"] == "num" and done < 30:
                S.record_check(key, pi, "o", j, str(p["v"]), True); done += 1
_t.sleep(1.5)
got, _ = S.kv_get("badges", {})
ok("c25" in got and "c50" not in got, f"insigna de 25 de cristale ({S.crystals()['earned']} câștigate): {sorted(got)}")
m = [x for x in SENT if x[0] == S.NTFY_CHILD and "Insignă nouă" in x[1]]
ok(len(m) == 1 and "mândru de tine" in m[0][2], "Robert primește insigna o singură dată, cu mesajul părintelui")
ok(any(x[0] == S.NTFY_PARENT and "insigna" in x[1] for x in SENT), "părintele află de insignă")
# seria: 4 săptămâni la rând (una în pauză nu o rupe)
S.kv_set("weeks", {"2026-11-09": {"met": True}, "2026-11-16": {"met": True}, "2026-11-23": {"pause": True, "met": False},
                   "2026-11-30": {"met": True}, "2026-12-07": {"met": True}, "2026-11-02": {"met": False}})
ok(S.streak() == 4, f"seria: 4 săptămâni la rând, pauza nu o rupe ({S.streak()})")
S.award_badges()
ok("s4" in S.kv_get("badges", {})[0] and "s8" not in S.kv_get("badges", {})[0], "insigna „4 săptămâni la rând”")
bl = [b["id"] for b in S.badge_list()]
ok(bl[:6] == ["c25", "c50", "c75", "c100", "c125", "c150"] and bl[-5:] == ["s4", "s8", "d7", "d14", "d30"], f"insignele (cristale până la obiectiv, săptămâni, „10 pe zi”): {bl}")

# ---- 7. export pentru backup-ul de noapte + starea serviciilor
import sqlite3 as _sq
S.EXPORT_DIR = tempfile.mkdtemp(prefix="olimp-export-")
(S.DATA / "photos").mkdir(exist_ok=True); (S.DATA / "rec").mkdir(exist_ok=True)
(S.DATA / "photos" / "a.jpg").write_bytes(b"\xff\xd8foto"); (S.DATA / "rec" / "b.m4a").write_bytes(b"audio")
n = S.export_now(); E = Path(S.EXPORT_DIR)
c = _sq.connect(E / "olimp.db").execute("SELECT COUNT(*) FROM events").fetchone()[0]
ok(n == 2 and (E / "photos" / "a.jpg").exists() and (E / "rec" / "b.m4a").exists() and c > 10, f"exportul: baza de date ({c} evenimente), pozele și înregistrările")
(S.DATA / "photos" / "a.jpg").unlink(); n = S.export_now()
ok(n == 0 and not (E / "photos" / "a.jpg").exists() and (E / "rec" / "b.m4a").exists(), "ce s-a șters în joc (după 60 de zile) dispare și din copie; restul rămâne")
res = {}
h = S.H.__new__(S.H); h.path = "/healthz/deps"; h.headers = {}; h.command = "GET"; h.token = lambda: ""
h.send = lambda code, obj=None, **k: res.update(code=code, obj=obj); h.do_GET()
ok(res["obj"]["whisper"] is True and res["obj"]["ntfy"] is False and res["obj"]["ok"] is False, f"/healthz/deps arată ce merge și ce nu: {res['obj']}")

if "--" in sys.argv: pass
print("\nREZULTAT:", "TOATE TRECUTE" if not fails else f"{len(fails)} EȘUATE"); sys.exit(1 if fails else 0)
