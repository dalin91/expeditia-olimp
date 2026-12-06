"""Etapa 4 — cristale: calculate pe server din jurnal, cu reguli modificabile; recompense; obiectiv. DOAR pe o instanță de TEST.
  bash tests/run_e2e_pi.sh test_etapa4_e2e.py"""
import asyncio, json, os, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANS = json.load(open(os.path.join(ROOT, 'server', 'answers.json'), encoding='utf-8'))
SENT = []
class Ntfy(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); SENT.append(json.loads(self.rfile.read(n)))
        self.send_response(200); self.end_headers(); self.wfile.write(b'{}')
    def log_message(self, *a): pass
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', 8097), Ntfy).serve_forever, daemon=True).start()
fails = []
def ok(cond, what):
    print(('OK   ' if cond else 'FAIL ') + what, flush=True)
    if not cond: fails.append(what)
def api(method, path, body=None, tok=None):
    h = {'Content-Type': 'application/json'}
    if tok: h['Authorization'] = 'Bearer ' + tok
    req = urllib.request.Request(URL + path.lstrip('/'), data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b'{}')
bal = lambda: api('GET', '/api/crystals')[1]['balance']
def chk(key, pi, sc, j, val): return api('POST', '/api/check', {'key': key, 'pi': pi, 'sc': sc, 'j': j, 'val': val})[1]['ok']
async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    api('PUT', '/api/settings', {'unlockAll': True}, tok)
    ok(bal() == 0, 'la început: 0 cristale')
    ok(chk('f1', 0, 'o', 0, '4') and bal() == 1, 'răspuns corect fără ajutor → +1')
    ok(chk('f1', 0, 'o', 0, '4') and bal() == 1, 'același răspuns din nou nu mai aduce cristale')
    api('POST', '/api/solution', {'key': 'f1', 'pi': 0, 'sc': 'o', 'u': 'a'})
    ok(chk('f1', 0, 'o', 1, '100') and bal() == 1, 'după ce a văzut soluția → 0')
    chk('f1', 0, 't', 0, '9'); chk('f1', 0, 't', 1, '10')
    ok(bal() == 2, 'două puncte din geamănă → +0,5 fiecare')
    api('POST', '/api/hint', {'key': 'f1', 'pi': 1, 'n': 1, 'u': 'a'})
    chk('f1', 1, 'o', 0, '1584'); chk('f1', 1, 'o', 1, '62')
    ok(bal() == 3.5, 'indiciu doar la a): a) +0,5, b) fără ajutor +1 (ajutorul contează doar la punctul lui)')
    api('POST', '/api/hint', {'key': 'f2', 'pi': 1, 'n': 1, 'u': 'b'}); api('POST', '/api/hint', {'key': 'f2', 'pi': 1, 'n': 2, 'u': 'b'})
    chk('f2', 1, 'o', 1, '<')
    ok(bal() == 3.75, 'două indicii la b) → +0,25')
    G = ANS['f20']['grid']
    api('POST', '/api/grid', {'key': 'f20', 'i': 0, 'k': G[0]['a']})
    api('POST', '/api/hint', {'key': 'f20', 'pi': 1, 'grid': True})
    api('POST', '/api/grid', {'key': 'f20', 'i': 1, 'k': G[1]['a']})
    api('POST', '/api/grid', {'key': 'f20', 'i': 2, 'k': (G[2]['a'] + 1) % 5})
    ok(bal() == 5, 'grilă: +1 fără indiciu, +0,25 cu indiciu, 0 greșit')
    chk('f1', 0, 'oc', 2, '400')
    api('POST', '/api/proof', {'key': 'f1', 'pi': 0, 'sc': 'o', 'j': 2, 'self': 3, 'photo': None})
    ok(bal() == 5, 'demonstrație trimisă, încă nevalidată → 0')
    api('POST', '/api/grade', {'key': 'f1', 'pi': 0, 'sc': 'o', 'j': 2, 'grade': 3, 'miss': False}, tok)
    ok(bal() == 6, 'demonstrație validată complet → +1')
    api('POST', '/api/check', {'key': 'f2', 'pi': 0, 'sc': 'o', 'j': 0, 'val': '<'}, tok)
    ok(bal() == 6, 'răspunsurile date de părinte nu aduc cristale')
    # recompensă, reguli, anulare
    st, _ = api('POST', '/api/crystals/spend', {'amount': 2, 'reason': 'test'}); ok(st == 401, 'recompensa cere parola de părinte')
    _, c = api('POST', '/api/crystals/spend', {'amount': 2, 'reason': '30 min tabletă'}, tok)
    ok(c['balance'] == 4 and c['spent'] == 2, 'recompensă: −2 cristale')
    import time; time.sleep(0.5)
    ok(any(m['topic'] == 'olimp-robert' and 'Recompensă' in m['title'] for m in SENT), 'ntfy: Robert află de recompensă')
    _, c = api('POST', '/api/crystals/settings', {'rules': {'ok': 2}}, tok)
    ok(c['earned'] == 8 and c['balance'] == 6, 'regula schimbată (corect = 2) → totul se recalculează')
    sid = next(x['id'] for x in c['journal'] if x.get('id'))
    _, c = api('POST', '/api/crystals/undo', {'id': sid}, tok); ok(c['balance'] == 8, 'anularea recompensei')
    api('POST', '/api/crystals/settings', {'rules': {'ok': 1}}, tok)
    # testul de engleză terminat → +5
    _, a = api('POST', '/api/placement/start', {'about': {}, 'voice': False}); pid = a['id']
    _, r = api('POST', '/api/placement/block', {'id': pid, 'level': a['expect'], 'answers': {}, 'skipped': [], 'secs': 60})
    _, r = api('POST', '/api/placement/writing', {'id': pid, 'text': 'My name is Robert.', 'secs': 60})
    c = api('GET', '/api/crystals')[1]
    ok(c['balance'] == 11 and c['bySubject'].get('engleza') == 5, 'testul de engleză terminat → +5 (materia engleză)')
    time.sleep(0.5)
    ok(any(m['topic'] == 'olimp-parinte' and 'engleză' in m['title'] for m in SENT), 'ntfy: părintele află că testul de engleză e gata')
    ok(c['goal']['crystals'] == 200 and '100 RON' in c['goal']['label'], 'obiectivul implicit: 200 de cristale = 100 RON credit jocuri PC')
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL + '#harta'); await pg.wait_for_timeout(1200)
        ok((await pg.text_content('#cryTot')).strip() == '11', 'Robert vede soldul sus: 11')
        await pg.click('#cryBtn'); await pg.wait_for_timeout(800)
        t = await pg.text_content('#modalRoot')
        ok('100 RON' in t and 'mai ai nevoie de 189' in t.replace('\u00a0',' ') and 'răspuns corect fără ajutor' in t, 'ecranul cristalelor: obiectivul, cât mai trebuie, jurnalul')
        await pg.screenshot(path='/tmp/cristale.png')
        await pg.click('#cOkc')
        # indiciu cerut din aplicație → notat pe server
        await pg.evaluate("location.hash='f2'"); await pg.wait_for_timeout(700)
        ok(await pg.locator('#pr0 [data-hint]').count() == 3 and await pg.locator('[data-hint="0:a"]').count() == 1, 'fiecare punct (a, b, c) are butonul lui de indiciu')
        await pg.click('[data-hint="0:a"]'); await pg.click('#cOk'); await pg.wait_for_timeout(800)
        ok('Indiciul 1 a)' in (await pg.text_content('#pr0')) and 'Indiciu b) 1/2' in (await pg.text_content('#pr0')), 'indiciul apare la a); la b) indiciile sunt neatinse')
        await pg.click('[data-pick="0:o:0"][data-v="<"]'); await pg.wait_for_timeout(1200)
        ok(bal() == 11.5, 'indiciul cerut în aplicație ajunge pe server: a) corect cu un indiciu → +0,5')
        lap = await b.new_context(viewport={'width': 1000, 'height': 900}); pp = await lap.new_page(); pp.on('pageerror', lambda e: errs.append(str(e)))
        await pp.goto(URL); await pp.wait_for_timeout(700); await pp.click('#btnParent'); await pp.fill('#pw', 'luna2027'); await pp.click('#pwOk'); await pp.wait_for_timeout(1800)
        t = await pp.text_content('#cryPar')
        ok('11,5' in t and 'Acordă o recompensă' in t, 'zona Părinte: soldul și recompensa')
        await pp.locator('[data-parent-tab=progress]').click()
        await pp.locator('#weekPar details summary').click()
        w = await pp.text_content('#weekPar')
        ok('Săptămâna asta' in w and 'Sâmbătă, ora' in w and 'Pauză' in w, 'zona Părinte: săptămâna, orele mementourilor, pauza')
        await pp.screenshot(path='/tmp/cristale_parinte.png', full_page=False)
        ok(not errs, 'fără erori JavaScript: ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE')
    sys.exit(1 if fails else 0)
asyncio.run(main())
