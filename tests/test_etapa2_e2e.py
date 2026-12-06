"""Etapa 2 — test cap-coadă pe o instanță de TEST (DATA_DIR gol!), cu Playwright.
  OLIMP_URL=http://127.0.0.1:8099/ python3 tests/test_etapa2_e2e.py
Verifică: răspunsurile nu ajung în telefon; corect/greșit vine de la server cu aceleași mesaje; telefonul nu poate
pretinde „corect”; soluția se deschide pe puncte; geamăna se dă doar pentru punctul deschis; offline răspunsul se păstrează
și se verifică la revenirea legăturii; grila dă rezultatul după fiecare întrebare și nu permite schimbarea răspunsului."""
import asyncio, json, os, sys, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANS = json.load(open(os.path.join(ROOT, 'server', 'answers.json'), encoding='utf-8'))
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
async def fb(pg, sel): return ((await pg.text_content(sel)) or '').strip()
async def main():
    pub = urllib.request.urlopen(URL + 'content.json').read().decode()
    ok(all(x not in pub for x in ('"v":', '"why":', '"sols":', '"alt":')), 'content.json nu conține răspunsuri, explicații sau soluții')
    st, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r.get('token')
    ok(st == 200 and tok, 'prima pornire (setup) pe instanța de test')
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        async def click_ok():
            if await pg.locator('#cOk').count(): await pg.click('#cOk')
        async def close_toast():
            if await pg.locator('#tOk').count(): await pg.click('#tOk')
        await pg.goto(URL + '#f1/proba/1'); await pg.wait_for_timeout(900)
        # 1) verificare pe server, aceleași mesaje
        await pg.fill('#in_p0o_0', '5'); await pg.click('[data-chk="0:o:0"]'); await pg.wait_for_timeout(500)
        ok(await fb(pg, '#fb_p0o_0') == 'Nu încă. Mai verifică o dată calculul.', 'răspuns greșit → mesajul vechi')
        await pg.fill('#in_p0o_0', '4'); await pg.click('[data-chk="0:o:0"]'); await pg.wait_for_timeout(700)
        ok('Corect!' in (await pg.text_content('#p0o_0')), 'răspuns corect → „Corect!” (din 2 încercări)')
        await pg.wait_for_timeout(1500)
        # 2) telefonul nu poate pretinde „corect”
        _, s = api('GET', '/api/state'); m = s['progress']['m']
        m['f1']['p']['0']['parts']['1'] = {'ok': True, 'tries': 1, 'gave': False, 'self': None, 'val': '100'}
        api('PUT', '/api/progress', {'patch': [[[key], value] for key, value in (m).items()]})
        _, s2 = api('GET', '/api/state')
        ok(s2['progress']['m']['f1']['p']['0']['parts']['1']['ok'] is False, 'un „ok” trimis fără verificare e respins de server')
        ok(s2['progress']['m']['f1']['p']['0']['parts']['0']['ok'] is True, 'răspunsul verificat rămâne corect pe server')
        await pg.reload(); await pg.wait_for_timeout(1000)
        # 3) soluția pe puncte: b) fără penalizare (e demonstrație), a) cu penalizare + geamănă doar pentru a)
        labels = [x.strip() for x in await pg.locator('#pr0 [data-sol]').all_text_contents()]
        ok(any('Soluția a)' in x for x in labels) and any('Soluția c)' in x for x in labels), 'butoane de soluție separate pe puncte: ' + ', '.join(labels))
        # (etapa 3: soluția unei demonstrații deschisă înainte de pasul de control aduce geamăna — testat în test_etapa3_e2e.py)
        await pg.click('#pr0 .tools [data-sol="0:a"]'); await pg.wait_for_timeout(400)
        ok(await pg.locator('#cOk').count() == 1, 'confirmare înainte de soluția a) cu y nerezolvat'); await click_ok(); await pg.wait_for_timeout(1500)
        sols = await pg.locator('#pr0 .sol').all_text_contents()
        ok(len(sols) == 1 and '2500' in sols[0] and '400' not in sols[0], 'se vede doar soluția punctului a)')
        ok('Răspunsul corect: 100' in (await pg.text_content('#p0o_1')), 'după soluția a) apare răspunsul corect pentru y')
        twin_inputs = await pg.locator('#pr0 .twin input').count()
        ok(twin_inputs == 2, f'geamăna cere doar punctul a) (2 câmpuri, nu 4): {twin_inputs}')
        await pg.fill('#in_p0t_0', '9'); await pg.click('[data-chk="0:t:0"]'); await pg.wait_for_timeout(600)
        await pg.fill('#in_p0t_1', '10'); await pg.click('[data-chk="0:t:1"]'); await pg.wait_for_timeout(900)
        ok('Ai rezolvat-o singur' in (await pg.text_content('#pr0 .twin')), 'geamăna rezolvată → stelele se recuperează')
        # 4) offline: răspunsul se păstrează și se verifică singur la revenire
        await pg.locator('#islandProbe [data-math-section="2"],#mathProbe [data-math-section="2"]').click()
        await pg.locator("#pr1").wait_for()
        await ctx.set_offline(True)
        await pg.fill('#in_p1o_0', '1584'); await pg.click('[data-chk="1:o:0"]'); await pg.wait_for_timeout(700)
        ok('păstrat' in (await pg.text_content('#p1o_0')), 'offline: răspunsul e păstrat, cu mesaj')
        await ctx.set_offline(False); await pg.evaluate("dispatchEvent(new Event('online'))"); await pg.wait_for_timeout(1500)
        t = await pg.text_content('#modalRoot'); await close_toast(); await pg.wait_for_timeout(300)
        ok('Am verificat' in (t or '') and 'Corect!' in (await pg.text_content('#p1o_0')), 'la revenirea legăturii răspunsul păstrat e verificat: corect')
        # 5) grila: rezultat după fiecare întrebare, fără schimbare după verificare
        api('PUT', '/api/settings', {'unlockAll': True}, tok)
        await pg.goto(URL + '#harta'); await pg.reload(); await pg.wait_for_timeout(900)
        await pg.evaluate("location.hash='f20'"); await pg.wait_for_timeout(700)
        G = ANS['f20']['grid']; good = G[0]['a']; bad = (G[1]['a'] + 1) % 5
        await pg.click(f'[data-g="0:{good}"]'); await pg.click('[data-gc="0"]'); await pg.wait_for_timeout(700)
        card0 = pg.locator('section.card').nth(0)
        ok('✓' in (await card0.text_content()) and await card0.locator('.sol').count() == 1, 'grilă: răspuns corect → ✓ și explicația imediat')
        await pg.click(f'[data-g="1:{bad}"]'); await pg.click('[data-gc="1"]'); await pg.wait_for_timeout(700)
        ok('✗' in (await pg.locator('section.card').nth(1).text_content()), 'grilă: răspuns greșit → ✗')
        st, r = api('POST', '/api/grid', {'key': 'f20', 'i': 1, 'k': G[1]['a']})
        ok(r.get('ok') is False and r.get('k') == bad, 'grilă: răspunsul nu se mai poate schimba după verificare (nici prin API)')
        for i in range(2, 12):
            await pg.click(f'[data-g="{i}:{G[i]["a"]}"]'); await pg.click(f'[data-gc="{i}"]'); await pg.wait_for_timeout(350)
        await pg.wait_for_timeout(500)
        ok('Misiune îndeplinită' in ((await pg.text_content('#modalRoot')) or ''), 'grilă completă → misiune îndeplinită')
        await pg.click('#cel'); await pg.wait_for_timeout(2500)
        _, s3 = api('GET', '/api/state'); g = s3['progress']['m']['f20']['g']
        ok(g['sub'] and g['correct'] == 11, f'grilă pe server: predată, 11 din 12 corecte ({g["correct"]})')
        # 6) resetarea grilei de către părinte golește și evidența de pe server
        st, _ = api('POST', '/api/reset-mission', {'key': 'f20'})
        ok(st == 401, 'resetarea unei misiuni cere parola de părinte')
        api('POST', '/api/reset-mission', {'key': 'f20'}, tok)
        st, r = api('POST', '/api/grid', {'key': 'f20', 'i': 1, 'k': G[1]['a']})
        ok(r.get('ok') is True, 'după resetare grila se poate relua')
        ok(not errs, 'fără erori JavaScript: ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE')
    sys.exit(1 if fails else 0)
asyncio.run(main())
