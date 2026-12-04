"""Traseul de engleză (format B1 Preliminary) — test cap-coadă pe o instanță de TEST, cu microfon simulat.
Whisper trebuie să ruleze pe 127.0.0.1:8178 (docker compose up -d whisper);  bash tests/run_e2e_pi.sh test_engleza_e2e.py"""
import asyncio, base64, json, os, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EA = json.load(open(os.path.join(ROOT, 'server', 'english_answers.json'), encoding='utf-8'))
EP = json.load(open(os.path.join(ROOT, 'server', 'static', 'english.json'), encoding='utf-8'))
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
        with urllib.request.urlopen(req) as r: d = r.read(); return r.status, (d, r.headers.get('Content-Type')) if raw else json.loads(d or b'{}')
    except urllib.error.HTTPError as e: return e.code, {}
sec = lambda kind: next(i for i, p in enumerate(EP['missions'][0]['probs']) if p['kind'] == kind)
async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    pub = json.dumps(EP)
    ok('"v":' not in pub and '"why"' not in pub and '"check"' not in pub and 'climbing centre' not in pub, 'english.json nu conține răspunsuri, criterii sau modele')
    kinds = {p['kind'] for m in EP['missions'] for p in m['probs']}
    ok(all(k in kinds for k in ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'L1', 'L2', 'L3', 'L4', 'W1', 'W2', 'speaking']), 'toate părțile examenului B1 apar în cele 4 misiuni')
    a_url = EP['missions'][0]['probs'][sec('L3')]['audio']
    st, (data, ctype) = api('GET', a_url, raw=True)
    ok(st == 200 and ctype == 'audio/mpeg' and len(data) > 20000, f'ascultarea (Piper) e un MP3 servit de joc: {a_url}')
    R, L1, L3, ACC, SPK, W = sec('R1'), sec('L1'), sec('L3'), sec('accuracy'), sec('speaking'), sec('W1')
    c = lambda pi, j, v: api('POST', '/api/check', {'key': 'e1', 'pi': pi, 'sc': 'o', 'j': j, 'val': v})[1]
    ok(c(L3, 0, 'Twenty-first')['ok'] and c(L3, 1, 'rock climbing.')['ok'], 'notițele de la ascultare acceptă variante (21 / twenty-first)')
    r = c(ACC, 0, 'I think english is easier than maths.'); ok(not r['ok'] and 'literele mari' in r['msg'], 'corectează propoziția: literă mică → „Verifică literele mari”')
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required'])
        errs = []
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, permissions=['microphone'])
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1000)
        await pg.click('[data-track="en"]'); await pg.wait_for_timeout(300)
        await pg.click('.mis[data-go="e1"]'); await pg.wait_for_timeout(900)
        ok('Citire · Partea 1' in (await pg.text_content('#app')) and 'Vorbire' in (await pg.text_content('#app')), 'misiunea are părți de examen (citire, ascultare, vorbire, scriere)')
        ok(await pg.locator(f'#pr{L1} [data-iplay]').count() == 7, 'ascultare partea 1: fiecare din cele 7 întrebări are înregistrarea ei')
        await pg.click(f'[data-iplay="{L1}:o:0"]'); await pg.wait_for_timeout(14000)
        t = await pg.text_content(f'[data-iplay="{L1}:o:0"]')
        ok('1 dată rămasă' in t, 'după o ascultare: „1 dată rămasă” — ' + t.strip())
        await pg.click(f'[data-pick="{R}:o:0"][data-v="Young children need an adult with them."]'); await pg.wait_for_timeout(600)
        ok('Corect!' in (await pg.text_content(f'#p{R}o_0')), 'citire partea 1: răspuns corect')
        # pronunție (într-o pagină separată: Chromium-ul de test cade la a doua folosire a microfonului simulat în aceeași pagină)
        PR = sec('pron'); pp0 = await ctx.new_page(); pp0.on('pageerror', lambda e: errs.append(str(e)))
        await pp0.goto(URL + '#e1'); await pp0.wait_for_timeout(1200)
        ok(await pp0.locator(f'#pr{PR} [data-model]').count() == 5 and await pp0.locator(f'#pr{PR} [data-sol]').count() == 0, 'pronunție: 5 propoziții cu model audio, fără „Răspunsurile”')
        await pp0.click(f'[data-read="{PR}:o:0"]'); await pp0.wait_for_timeout(3000); await pp0.click(f'[data-read="{PR}:o:0"]'); await pp0.wait_for_timeout(8000)
        t = await pp0.text_content(f'#p{PR}o_0')
        ok('Încă nu' in t and 'Mai încearcă' in t, 'citire neînțeleasă (doar un ton) → „Încă nu…”, poate încerca din nou')
        await pp0.close()
        await pg.close(); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); await pg.goto(URL + '#e1'); await pg.wait_for_timeout(1200)
        # vorbire: înregistrare cu microfonul simulat
        ok(await pg.locator(f'#pr{SPK} img.simg').count() == 1 and 'CC BY' in (await pg.text_content(f'#pr{SPK}')), 'partea 2 de vorbire: fotografia, cu autor și licență')
        ok(await pg.locator(f'#pr{SPK} [data-sol]').count() == 0, 'la vorbire nu există buton de „Răspunsuri”')
        await pg.click(f'[data-rec="{SPK}:o:0"]'); await pg.wait_for_timeout(5000)
        ok('●' in (await pg.text_content(f'#pr{SPK}')), 'înregistrarea pornește (se vede timpul)')
        await pg.click(f'[data-rec="{SPK}:o:0"]'); await pg.wait_for_timeout(1200)
        ok(await pg.locator(f'#p{SPK}o_0 audio').count() == 1, 'după oprire: se poate asculta înainte de trimitere')
        await pg.click(f'[data-recsend="{SPK}:o:0"]'); await pg.wait_for_timeout(1500)
        if await pg.locator('#tOk').count(): await pg.click('#tOk')
        ok('așteaptă nota' in (await pg.text_content(f'#p{SPK}o_0')), 'înregistrarea trimisă: așteaptă nota')
        await pg.wait_for_timeout(1500)
        ok(any(m['topic'] == 'olimp-parinte' and 'Înregistrare de ascultat' in m['title'] for m in SENT), 'ntfy: părintele primește „Înregistrare de ascultat”')
        x = None
        for _ in range(40):   # transcrierea rulează în fundal
            _, pr = api('GET', '/api/proofs', tok=tok); x = next((y for y in pr['proofs'] if y['kind'] == 'speak'), None)
            if x and x.get('asr'): break
            time.sleep(2)
        ok(x and x['audio'] and x['asr'] and x['asr'].get('secs', 0) >= 3, f'Whisper a procesat înregistrarea: {x and x.get("asr")}')
        st, (data, ctype) = api('GET', f'/api/recording?key=e1&pi={SPK}&sc=o&j=0', tok=tok, raw=True)
        ok(st == 200 and ctype.startswith('audio/') and len(data) > 1000, f'părintele poate asculta înregistrarea ({ctype})')
        ok(api('GET', f'/api/recording?key=e1&pi={SPK}&sc=o&j=0')[0] == 401, 'înregistrarea cere parola de părinte')
        api('POST', '/api/grade', {'key': 'e1', 'pi': SPK, 'sc': 'o', 'j': 0, 'grade': 3, 'miss': False, 'note': 'Bravo, ai vorbit clar!'}, tok)
        # Chromium-ul de test cade la reîncărcări după microfonul simulat: restul testului merge într-un browser fără microfon
        await b.close(); b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL + '#e1'); await pg.wait_for_timeout(1500)
        t = await pg.text_content(f'#p{SPK}o_0')
        ok('Notat de părinte: Foarte bun' in t and 'Bravo, ai vorbit clar!' in t, 'Robert vede nota și mesajul părintelui')
        ok(any(m['topic'] == 'olimp-robert' and 'Bravo, ai vorbit clar!' in m['message'] for m in SENT), 'ntfy: mesajul părintelui ajunge la Robert')
        # compunere: „De refăcut” → se poate trimite din nou
        txt = 'Hi Sam, ' + ' '.join(['That is great news and I think you should visit the old town because it is beautiful.'] * 5)
        await pg.fill(f'[data-wdraft="{W}:o:0"]', txt); await pg.click(f'[data-wsend="{W}:o:0"]'); await pg.click('#cOk'); await pg.wait_for_timeout(1200)
        if await pg.locator('#tOk').count(): await pg.click('#tOk')
        api('POST', '/api/grade', {'key': 'e1', 'pi': W, 'sc': 'o', 'j': 0, 'grade': 0, 'miss': True, 'note': 'Folosește toate cele 4 notițe.'}, tok)
        await pg.reload(); await pg.wait_for_timeout(1200)
        t = await pg.text_content(f'#p{W}o_0')
        ok('să o scrii din nou' in t and 'toate cele 4 notițe' in t and await pg.locator(f'[data-wsend="{W}:o:0"]').count() == 1, '„De refăcut”: Robert vede mesajul și poate trimite din nou')
        await pg.click(f'[data-wsend="{W}:o:0"]'); await pg.click('#cOk'); await pg.wait_for_timeout(1200)
        if await pg.locator('#tOk').count(): await pg.click('#tOk')
        ok('așteaptă nota' in (await pg.text_content(f'#p{W}o_0')), 'compunerea refăcută a fost trimisă din nou')
        api('POST', '/api/grade', {'key': 'e1', 'pi': W, 'sc': 'o', 'j': 0, 'grade': 3, 'miss': False}, tok)
        # restul misiunii prin API, ultima întrebare din pagină → misiune îndeplinită
        fake = 'data:audio/webm;base64,' + base64.b64encode(b'\x1aE\xdf\xa3' + b'\x00' * 3000).decode()
        A = EA['e1']['probs']; last = (sec('school'), 1)
        for pi, prob in enumerate(A):
            for j, part in enumerate(prob['parts']):
                if part['t'] in ('mc', 'txt', 'fix') and (pi, j) != last:
                    api('POST', '/api/check', {'key': 'e1', 'pi': pi, 'sc': 'o', 'j': j, 'val': part['v'] if part['t'] == 'mc' else part['v'][0]})
                elif part['t'] == 'read':   # citește „modelul” Piper → Whisper îl înțelege
                    demo = os.path.join(ROOT, 'server', 'static', EP['missions'][0]['probs'][pi]['parts'][j]['demo'])
                    r = api('POST', '/api/read', {'key': 'e1', 'pi': pi, 'sc': 'o', 'j': j, 'audio': 'data:audio/mpeg;base64,' + base64.b64encode(open(demo, 'rb').read()).decode()})[1]
                    if not r.get('ok'): print('citire nereușită în test:', r)
                elif part['t'] == 'speak' and j > 0:
                    api('POST', '/api/proof', {'key': 'e1', 'pi': pi, 'sc': 'o', 'j': j, 'self': None, 'audio': fake})
        await pg.close(); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))   # (reîncărcarea după o pauză lungă cade doar în Chromium-ul de test)
        await pg.goto(URL + '#e1'); await pg.wait_for_timeout(1500)
        await pg.click(f'[data-pick="{last[0]}:o:{last[1]}"][data-v="Does"]'); await pg.wait_for_timeout(2500)
        ok('Misiune îndeplinită' in ((await pg.text_content('#modalRoot')) or ''), 'misiunea de engleză se termină (înregistrările așteaptă nota)')
        await pg.wait_for_timeout(1500)
        w = api('GET', '/api/week')[1]; cr = api('GET', '/api/crystals')[1]
        ok(w['engleza']['done'] == 1, f'săptămâna: engleză {w["engleza"]["done"]}/{w["engleza"]["target"]}')
        ok(any('răspuns vorbit foarte bun' in x['reason'] for x in cr['journal']) and cr['bySubject'].get('engleza', 0) > 3, f'cristale engleză (cu vorbirea): {cr["bySubject"].get("engleza")}')
        await pg.screenshot(path='/tmp/engleza.png', full_page=False)
        ok(not errs, 'fără erori JavaScript: ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE')
    sys.exit(1 if fails else 0)
asyncio.run(main())
