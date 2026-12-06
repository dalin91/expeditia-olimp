"""Etapa 3 — demonstrații: pas de control + poză + validarea părintelui + notificări ntfy. DOAR pe o instanță de TEST.
Instanța de test trebuie pornită cu NTFY_URL=http://127.0.0.1:8097 NTFY_TOKEN=test (testul ascultă el pe 8097):
  cd server && DATA_DIR=<gol> PORT=8099 NTFY_URL=http://127.0.0.1:8097 NTFY_TOKEN=test APP_URL=http://x/ python3 server.py
  OLIMP_URL=http://127.0.0.1:8099/ python3 tests/test_etapa3_e2e.py"""
import asyncio, json, os, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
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
def api(method, path, body=None, tok=None, raw=False):
    h = {'Content-Type': 'application/json'}
    if tok: h['Authorization'] = 'Bearer ' + tok
    req = urllib.request.Request(URL + path.lstrip('/'), data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req) as r: d = r.read(); return r.status, (d if raw else json.loads(d or b'{}'))
    except urllib.error.HTTPError as e: return e.code, {}
async def main():
    st, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r.get('token')
    api('PUT', '/api/settings', {'unlockAll': True}, tok)
    pub = urllib.request.urlopen(URL + 'content.json').read().decode()
    ok('"Pasul de control: cât este x·y?"' in pub and '"v":' not in pub, 'pasul de control e în conținut, fără răspuns')
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        async def close_toast():
            if await pg.locator('#tOk').count(): await pg.click('#tOk')
        await pg.goto(URL + '#f1/proba/1'); await pg.wait_for_timeout(900)
        txt = await pg.text_content('#p0o_2')
        ok('cu toți pașii' in txt and 'Pasul de control' in txt, 'demonstrația cere pașii pe foaie și pasul de control')
        ok('Ca la concurs' in (await pg.text_content('#app')), 'mesajul despre pași apare la începutul misiunii')
        # 1) pasul de control
        await pg.fill('#in_p0oc_2', '401'); await pg.click('[data-chk="0:oc:2"]'); await pg.wait_for_timeout(500)
        ok((await pg.text_content('#fb_p0oc_2')).strip() == 'Nu încă. Mai verifică o dată calculul.', 'pas de control greșit → mesajul obișnuit')
        await pg.fill('#in_p0oc_2', '400'); await pg.click('[data-chk="0:oc:2"]'); await pg.wait_for_timeout(700)
        ok('Pasul de control e corect' in (await pg.text_content('#p0o_2')), 'pas de control corect → ★')
        # 2) poza (JPEG generat în pagină)
        jpg = await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=900;c.height=1200;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,900,1200);x.fillStyle='#000';x.font='60px sans-serif';x.fillText('x·y = 400 = 20²',60,200);return c.toDataURL('image/jpeg',0.9)}""")
        import base64
        await pg.set_input_files('[data-photo="0:o:2"]', files=[{'name': 'foaia.jpg', 'mimeType': 'image/jpeg', 'buffer': base64.b64decode(jpg.split(',')[1])}])
        await pg.wait_for_timeout(900)
        ok(await pg.locator('#p0o_2 img.thumb').count() == 1, 'poza apare în pagină')
        await pg.click('#p0o_2 [data-sol="0:b"]'); await pg.wait_for_timeout(900)
        ok(await pg.locator('#cOk').count() == 0, 'soluția după pasul de control și poză: fără penalizare, fără confirmare')
        ok(await pg.locator('#pr0 .twin').count() == 0, '… și fără geamănă')
        await pg.click('[data-pself="0:o:2:3"]'); await pg.wait_for_timeout(1200); await close_toast()
        ok('așteaptă confirmarea' in (await pg.text_content('#p0o_2')), 'demonstrația trimisă: așteaptă confirmarea părintelui')
        await pg.wait_for_timeout(1800)
        ok(any(m['topic'] == 'olimp-parinte' and 'Demonstrație de validat' in m['title'] for m in SENT), 'ntfy: părintele primește „Demonstrație de validat”')
        # 3) trișare: grade și pas de control inventate de telefon
        _, s = api('GET', '/api/state'); m = s['progress']['m']
        st2 = m['f1']['p']['0']['parts']['2']; ok(st2.get('sub') and st2.get('grade') is None and st2['c']['ok'], 'pe server: trimisă, nevalidată, pas de control corect')
        st2['grade'] = 3; m['f1']['p']['0']['parts']['3'] = {'c': {'ok': True}, 'sub': True, 'grade': 3}
        api('PUT', '/api/progress', {'patch': [[[key], value] for key, value in (m).items()]})
        _, s = api('GET', '/api/state'); m = s['progress']['m']['f1']['p']['0']['parts']
        ok(m['2']['grade'] is None and m['3']['grade'] is None and m['3']['c']['ok'] is False and m['3']['sub'] is False, 'nota și pasul de control nu pot fi inventate de telefon')
        # 4) părintele: lista, poza, nota
        st, r = api('GET', '/api/proofs'); ok(st == 401, 'lista de validat cere parola de părinte')
        st, r = api('GET', '/api/proofs', tok=tok); pr = r['proofs']
        ok(len(pr) == 1 and pr[0]['ctlOk'] and pr[0]['self'] == 3 and pr[0]['photo'] and '400' in (pr[0]['sol'] or ''), 'lista de validat: pas corect, propunerea lui Robert, poză, barem')
        st, _ = api('GET', '/api/photo?key=f1&pi=0&sc=o&j=2'); ok(st == 401, 'poza cere parola de părinte')
        st, raw = api('GET', '/api/photo?key=f1&pi=0&sc=o&j=2', tok=tok, raw=True); ok(st == 200 and raw[:2] == b'\xff\xd8', 'poza se descarcă (JPEG) pentru părinte')
        # părintele în browser
        lap = await b.new_context(viewport={'width': 1000, 'height': 900}); pp = await lap.new_page(); pp.on('pageerror', lambda e: errs.append(str(e)))
        await pp.goto(URL); await pp.wait_for_timeout(700); await pp.click('#btnParent'); await pp.fill('#pw', 'luna2027'); await pp.click('#pwOk'); await pp.wait_for_timeout(1500)
        ok(await pp.locator('#proofsList img').count() == 1, 'zona Părinte: poza demonstrației se vede')
        await pp.check('#pf0miss'); await pp.click('[data-grade="0:2"]'); await pp.wait_for_timeout(1500)
        await pp.screenshot(path='/tmp/parinte.png', full_page=True)
        await lap.close()
        await pg.wait_for_timeout(500)
        ok(any(m['topic'] == 'olimp-robert' and 'lipsesc pași' in m['message'] for m in SENT), 'ntfy: Robert primește nota și mesajul despre pași')
        await pg.reload(); await pg.wait_for_timeout(1200)
        t = await pg.text_content('#p0o_2')
        ok('Verificată de părinte: Jumătate' in t and 'lipsesc pași' in t, 'Robert vede nota (Jumătate) și mesajul despre pași')
        # 5) soluția deschisă înaintea pasului de control → geamăna pentru acel punct, cu pas de control
        await pg.click('#pr0 .tools [data-sol="0:c"]'); await pg.wait_for_timeout(400)
        ok(await pg.locator('#cOk').count() == 1, 'soluția c) înainte de pasul de control cere confirmare'); await pg.click('#cOk'); await pg.wait_for_timeout(1500)
        ok('Răspunsul pasului de control: 40' in (await pg.text_content('#p0o_3')), 'apare răspunsul pasului de control')
        ok(await pg.locator('#pr0 .twin input[id^="in_p0tc_"]').count() == 1, 'geamăna punctului c) are propriul pas de control')
        # 6) misiune terminată → notificare părinte
        api('PUT', '/api/progress', {'patch': [[[key], value] for key, value in (dict(api('GET', '/api/state')[1]['progress']['m'], f2={'p': {}, 'done': True, 'gold': 7, 'silver': 2, 't': 2400, 'stars': 9})).items()]})
        await pg.wait_for_timeout(1500)
        ok(any(m['topic'] == 'olimp-parinte' and 'Misiune îndeplinită' in m['title'] for m in SENT), 'ntfy: misiune îndeplinită → părintele')
        ok(not errs, 'fără erori JavaScript: ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE')
    sys.exit(1 if fails else 0)
asyncio.run(main())
