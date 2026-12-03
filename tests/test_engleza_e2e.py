"""Traseul de engleză (etapa 7) — test cap-coadă pe o instanță de TEST.   bash tests/run_e2e_pi.sh test_engleza_e2e.py"""
import asyncio, json, os, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EA = json.load(open(os.path.join(ROOT, 'server', 'english_answers.json'), encoding='utf-8'))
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
async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    pub = urllib.request.urlopen(URL + 'english.json').read().decode()
    ok('"v":' not in pub and '"why"' not in pub and 'climbing centre' not in pub, 'english.json nu conține răspunsuri, explicații sau modele')
    # verificarea pe server: txt fără majuscule / punct; fix exact
    c = lambda pi, j, v: api('POST', '/api/check', {'key': 'e1', 'pi': pi, 'sc': 'o', 'j': j, 'val': v})[1]
    ok(c(0, 5, 'it was SUCH a hot day that we went swimming.')['ok'], 'txt: acceptat fără să conteze majusculele și punctul final')
    r = c(4, 0, 'I think english is easier than maths.'); ok(not r['ok'] and 'literele mari' in r['msg'], 'fix: o literă mică greșită → „Verifică literele mari”')
    r = c(4, 0, 'I think English is easier than maths'); ok(not r['ok'] and 'punctuația' in r['msg'], 'fix: fără punct → „Verifică apostroful și punctuația”')
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1000)
        ok(await pg.locator('[data-track="en"]').count() == 1, 'harta are fila „Engleză”')
        await pg.click('[data-track="en"]'); await pg.wait_for_timeout(400)
        ok('Insula Engleză' in (await pg.text_content('#app')) and await pg.locator('.mis[data-go="e1"]').count() == 1, 'fila Engleză: traseul și misiunea 1')
        ok(await pg.locator('[data-go="f1"]').count() == 0, 'fila Engleză nu arată matematica')
        await pg.click('.mis[data-go="e1"]'); await pg.wait_for_timeout(800)
        ok('Gramatică: so … that' in (await pg.text_content('#pr0')) and await pg.locator('#pr0 .rule').count() == 1, 'misiunea are secțiuni cu regula explicată')
        ok(await pg.locator('#pr0 [data-hint]').count() == 0, 'fără butoane de indiciu la engleză')
        await pg.click('[data-pick="0:o:0"][data-v="so"]'); await pg.wait_for_timeout(700)
        ok('Corect!' in (await pg.text_content('#p0o_0')), 'variantă corectă → Corect!')
        v0 = await pg.input_value('#in_p4o_0')
        ok(v0 == 'i think english is easier than maths.', 'la „corectează propoziția” câmpul pornește cu propoziția greșită')
        await pg.fill('#in_p4o_0', 'I think English is easier than maths.'); await pg.click('[data-chk="4:o:0"]'); await pg.wait_for_timeout(700)
        ok('Corect!' in (await pg.text_content('#p4o_0')), 'propoziția corectată exact → Corect!')
        # ascultare: de cel mult două ori
        await pg.click('[data-play="3"]'); await pg.wait_for_timeout(1500)
        await pg.evaluate("speechSynthesis.cancel()"); await pg.wait_for_timeout(600)
        t = await pg.text_content('[data-play="3"]')
        ok('1 dată rămasă' in t or 'Ascultă cu atenție' in t, 'ascultarea scade numărul de redări rămase: ' + t.strip())
        # răspunsurile unei secțiuni nerezolvate
        await pg.click('#pr1 [data-sol="1:*"]'); await pg.wait_for_timeout(400)
        ok(await pg.locator('#cOk').count() == 1, '„Răspunsurile” înainte de a termina cer confirmare'); await pg.click('#cOk'); await pg.wait_for_timeout(1200)
        ok('Răspunsul corect: do' in (await pg.text_content('#p1o_0')) and 'colocație fixă' in (await pg.text_content('#pr1 .sol')), 'apar răspunsurile cu explicații')
        # compunerea
        ok(await pg.locator('#pr6 [data-sol]').count() == 0, 'modelul compunerii nu se vede înainte de trimitere')
        txt = 'Hi Sam, ' + ' '.join(['I think you should try chess because it is such a fun game that you will love it.'] * 5)
        await pg.fill('[data-wdraft="6:o:0"]', txt); await pg.wait_for_timeout(300)
        ok('cuvinte · cerut 80–100' in (await pg.text_content('#wc_6_o_0')), 'contor de cuvinte')
        await pg.click('[data-wsend="6:o:0"]'); await pg.click('#cOk'); await pg.wait_for_timeout(1200)
        if await pg.locator('#tOk').count(): await pg.click('#tOk')
        ok('așteaptă nota' in (await pg.text_content('#pr6')) and await pg.locator('#pr6 [data-sol]').count() == 1, 'trimisă: așteaptă nota, iar modelul se poate deschide')
        await pg.wait_for_timeout(1500)
        ok(any(m['topic'] == 'olimp-parinte' and 'Compunere de notat' in m['title'] for m in SENT), 'ntfy: părintele primește „Compunere de notat”')
        # părintele notează
        _, pr = api('GET', '/api/proofs', tok=tok); x = pr['proofs'][0]
        ok(x['kind'] == 'write' and x['words'] > 80 and x['check'], 'zona Părinte: textul, numărul de cuvinte și lista de verificare')
        api('POST', '/api/grade', {'key': 'e1', 'pi': 6, 'sc': 'o', 'j': 0, 'grade': 3, 'miss': True}, tok)
        await pg.wait_for_timeout(500)
        ok(any(m['topic'] == 'olimp-robert' and 'greșeli de scriere' in m['message'] for m in SENT), 'ntfy: Robert primește nota și mesajul despre scris')
        cr = api('GET', '/api/crystals')[1]
        ok(cr['bySubject'].get('engleza') == 0.25 * 3 + 1, f'cristale engleză: 3 răspunsuri × 0,25 + compunere 1 = {cr["bySubject"].get("engleza")}')
        # terminarea misiunii → ședință de engleză în săptămână
        A = EA['e1']['probs']
        for pi, prob in enumerate(A):
            for j, part in enumerate(prob['parts']):
                if part['t'] in ('mc', 'txt', 'fix') and not (pi == 2 and j == 3):
                    api('POST', '/api/check', {'key': 'e1', 'pi': pi, 'sc': 'o', 'j': j, 'val': part['v'] if part['t'] == 'mc' else part['v'][0]})
        await pg.reload(); await pg.wait_for_timeout(1200)
        await pg.click(f'[data-pick="2:o:3"][data-v="{A[2]["parts"][3]["v"]}"]'); await pg.wait_for_timeout(2500)
        ok('Misiune îndeplinită' in ((await pg.text_content('#modalRoot')) or ''), 'misiunea de engleză se termină (21 de stele posibile)')
        await pg.wait_for_timeout(1500)
        w = api('GET', '/api/week')[1]
        ok(w['engleza']['ready'] and w['engleza']['done'] == 1 and w['engleza']['target'] == 2, f'săptămâna: engleză {w["engleza"]["done"]}/{w["engleza"]["target"]}')
        await pg.screenshot(path='/tmp/engleza.png')
        ok(not errs, 'fără erori JavaScript: ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE')
    sys.exit(1 if fails else 0)
asyncio.run(main())
