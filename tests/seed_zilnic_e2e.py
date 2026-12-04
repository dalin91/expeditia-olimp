"""Pregătește baza pentru test_zilnic_e2e.py: răspunsuri de ieri (două greșeli, restul corecte), ca „10 pe zi” să aibă ce arăta.
Rulat de run_e2e_pi.sh cu DATA_DIR-ul instanței de test, înainte să pornească serverul."""
import os, sys, datetime, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server"))
import server as S
S.init_db(); S.load_answers(); S.load_public()
y = int((datetime.datetime.now() - datetime.timedelta(days=1)).timestamp())
EP = S.PUBLIC_EN["missions"][0]["probs"]; G = [p["kind"] for p in EP].index("grammar"); V = [p["kind"] for p in EP].index("vocab")
A = S.ANSWERS
def good(k, pi, j):
    p = A[k]["probs"][pi]["parts"][j]; return p["v"][0] if p["t"] in ("txt", "fix") else S.answer_text(p)
rows = [("f2",0,0,0,">"),("f2",0,0,1,"<"),("f2",0,1,1,"<"),("f2",0,2,1,"a < c < b"),("f2",1,0,1,"<"),("f2",1,1,1,"<"),("e1",G,0,0,"nope")]
rows += [("e1",G,j,1,good("e1",G,j)) for j in range(1,4)] + [("e1",V,j,1,good("e1",V,j)) for j in range(3)]
with S.db() as con:
    for k,pi,j,ok,v in rows:
        con.execute("INSERT INTO events (ts, kind, key, pi, sc, j, u, val, ok, parent) VALUES (?,?,?,?,?,?,?,?,?,0)", (y,"check",k,pi,"o",j,None,v,ok))
print('seed ok')
