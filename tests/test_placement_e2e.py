"""Test e2e pentru testul de plasare la engleză (/placement/).

DOAR pe o instanță de test cu DATA_DIR gol (face setup cu parola de test):
  cd server && DATA_DIR=/tmp/olimp-test PORT=8099 python3 server.py
  OLIMP_URL=http://localhost:8099/ python3 tests/test_placement_e2e.py
Vocea telefonului este simulată (speechSynthesis înlocuit), ca testul să meargă și fără sunet.
"""
import asyncio, json, os, re, sys, urllib.request
from playwright.async_api import async_playwright

URL = os.environ.get('OLIMP_URL', 'http://localhost:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tests', 'out'); os.makedirs(OUT, exist_ok=True)
CHROME = os.environ.get('CHROME')
BANK = json.load(open(os.path.join(ROOT, 'server', 'placement_en.json'), encoding='utf-8'))
PW = 'luna2027'
FAIL = []

def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        FAIL.append(msg)

FAKE_TTS = """
window.__spoken=[];
class FakeU{constructor(t){this.text=t;this.lang='';this.rate=1;this.voice=null;this.onend=null;this.onerror=null}}
window.SpeechSynthesisUtterance=FakeU;
Object.defineProperty(window,'speechSynthesis',{value:{
  getVoices:()=>[{name:'Daniel',lang:'en-GB'}], onvoiceschanged:null,
  cancel(){}, speak(u){window.__spoken.push(u.text);setTimeout(()=>u.onend&&u.onend(),30)}}});
"""

def api(method, path, body=None, tok=None):
    req = urllib.request.Request(URL.rstrip('/') + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + tok} if tok else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')

async def overflow(pg, label):
    w = await pg.evaluate('document.documentElement.scrollWidth')
    check(w <= 360, f'{label}: fără depășire pe lățime la 360 px (scrollWidth={w})')

async def answer_level(pg, L, wrong=0, dont_know=0, skip_listening=False, shots=False):
    """Răspunde la o etapă: primele `wrong` itemi greșit, următorii `dont_know` cu „Nu știu”, restul corect."""
    k = 0
    for si, sc in enumerate(L['screens']):
        await pg.wait_for_selector('#cont')
        if sc['kind'] == 'listening':
            if skip_listening:
                await pg.click('#noSound'); await pg.click('#noSound'); await pg.wait_for_timeout(150)
            else:
                await pg.click('#play'); await pg.wait_for_timeout(250)
                await pg.click('#play'); await pg.wait_for_timeout(250)
                check(await pg.is_disabled('#play'), f"{L['id']}: după 2 ascultări butonul se dezactivează")
        for it in sc['items']:
            if sc['kind'] == 'listening' and skip_listening:
                continue
            item = pg.locator(f'.item[data-id="{it["id"]}"]')
            mode = 'wrong' if k < wrong else 'dk' if k < wrong + dont_know else 'ok'
            k += 1
            if mode == 'dk':
                await item.locator('[data-dk]').click()
            elif it['type'] == 'mc':
                i = it['answer'] if mode == 'ok' else (it['answer'] + 1) % len(it['options'])
                await item.locator(f'.opt[data-i="{i}"]').click()
            else:
                await item.locator('input').fill(it['answers'][0].upper() + '.' if mode == 'ok' else 'xyz')
        if shots:
            await overflow(pg, f"{L['id']} ecran {si + 1} ({sc['kind']})")
            await pg.screenshot(path=f"{OUT}/pl_{L['id']}_{si + 1}_{sc['kind']}.png", full_page=True)
        await pg.click('#cont'); await pg.wait_for_timeout(250)

async def main():
    st, j = api('GET', '/api/state')
    if not j.get('setup'):
        api('POST', '/api/setup', {'password': PW, 'name': 'Robert'})
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': CHROME} if CHROME else {}), args=['--no-sandbox'])
        errs = []
        async def phone():
            ctx = await b.new_context(viewport={'width': 360, 'height': 780}, device_scale_factor=2, is_mobile=True, has_touch=True)
            await ctx.add_init_script(FAKE_TTS)
            pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            return ctx, pg
        L = {l['id']: l for l in BANK['levels']}

        # ---------- A: trece Movers, Flyers, Key; se oprește la Preliminary (5 corecte din 10) ----------
        ctx, pg = await phone()
        r = await pg.goto(URL + 'placement'); await pg.wait_for_timeout(500)
        check(pg.url.endswith('/placement/'), '/placement redirecționează la /placement/')
        await overflow(pg, 'intro'); await pg.screenshot(path=f'{OUT}/pl_0_intro.png', full_page=True)
        check('Robert' in await pg.text_content('h1'), 'intro îl salută pe nume')
        await pg.click('#go'); await pg.wait_for_timeout(150)
        check('toate întrebările' in (await pg.text_content('#aE')), 'nu pornește fără întrebările despre el')
        for q in BANK['about']:
            await pg.click(f'.chips[data-k="{q["k"]}"] .chip >> nth=1')
        await pg.click('#go'); await pg.wait_for_timeout(400)
        # Movers: răspunde pe primul ecran, reîncarcă pagina la jumătate → trebuie să continue de unde a rămas
        mv = L['mv']
        first = mv['screens'][0]['items'][0]
        await pg.click(f'.item[data-id="{first["id"]}"] .opt[data-i="{first["answer"]}"]')
        await pg.reload(); await pg.wait_for_timeout(600)
        sel = await pg.evaluate(f"!!document.querySelector('.item[data-id=\"{first['id']}\"] .opt.sel')")
        check(sel, 'după reîncărcare, răspunsul dat rămâne bifat')
        await pg.click('#cont'); await pg.wait_for_timeout(150)
        check('Nu știu' in (await pg.text_content('#lE')), 'nu trece mai departe cu întrebări fără răspuns')
        await answer_level(pg, mv, shots=True)
        await overflow(pg, 'între etape'); await pg.screenshot(path=f'{OUT}/pl_between.png', full_page=True)
        await pg.click('#go'); await pg.wait_for_timeout(300)
        await answer_level(pg, L['fl'], wrong=2)           # 8/10 → trece
        await pg.click('#go'); await pg.wait_for_timeout(300)
        await answer_level(pg, L['ke'], wrong=3)           # 7/10 → trece (exact pragul)
        await pg.click('#go'); await pg.wait_for_timeout(300)
        await answer_level(pg, L['pe'], wrong=3, dont_know=2)  # 5/10 → se oprește
        txt = await pg.text_content('#app')
        check('scrii un text scurt' in txt, 'după etapa ratată urmează scrierea (fără mesaj de eșec)')
        await pg.click('#go'); await pg.wait_for_timeout(300)
        check('door' in await pg.text_content('#app'), 'sarcina de scriere este cea de B1 (povestea cu ușa)')
        await overflow(pg, 'scriere'); await pg.screenshot(path=f'{OUT}/pl_writing.png', full_page=True)
        await pg.fill('#wt', "When I opened the door, I couldn't believe my eyes. There was a big dog in our kitchen. It was eating my sandwich!")
        await pg.click('#send'); await pg.wait_for_timeout(200)
        check('Trimit așa' in await pg.text_content('#send'), 'sub numărul de cuvinte cere confirmare')
        await pg.click('#send'); await pg.wait_for_timeout(500)
        check('Bravo' in await pg.text_content('#app'), 'ecranul final apare')
        await overflow(pg, 'final'); await pg.screenshot(path=f'{OUT}/pl_done.png', full_page=True)
        spoken = await pg.evaluate('window.__spoken.length')
        check(spoken > 0, f'ascultarea a folosit vocea telefonului ({spoken} propoziții citite)')
        await ctx.close()

        # ---------- B: totul corect, la Key sare ascultarea → ajunge la B2 și scrie eseul ----------
        ctx, pg = await phone()
        await pg.goto(URL + 'placement/'); await pg.wait_for_timeout(400)
        for q in BANK['about']:
            await pg.click(f'.chips[data-k="{q["k"]}"] .chip >> nth=0')
        await pg.click('#go'); await pg.wait_for_timeout(300)
        for lid in ['mv', 'fl', 'ke', 'pe', 'fi']:
            await answer_level(pg, L[lid], skip_listening=(lid == 'ke'), shots=(lid == 'fi'))
            await pg.click('#go'); await pg.wait_for_timeout(300)
        check('opinion' in await pg.text_content('#app'), 'după B2 vine eseul de B2')
        essay = ' '.join(['I think learning English online is better because you can choose what you watch.'] * 9)
        await pg.fill('#wt', essay); await pg.click('#send'); await pg.wait_for_timeout(500)
        check('Bravo' in await pg.text_content('#app'), 'B: ecranul final apare')
        await ctx.close()

        # ---------- API: cheile nu ajung la copil; nivelul nu se poate reface ----------
        _, pub = api('GET', '/api/placement/test')
        s = json.dumps(pub)
        check('"answer"' not in s and '"answers"' not in s and '"focus"' not in s and '"expect"' not in s, 'itemii publici nu au răspunsuri')
        code, _ = api('GET', '/api/placement')
        check(code == 401, 'rezultatele cer parola de părinte (401)')
        _, tokj = api('POST', '/api/login', {'password': PW}); tok = tokj['token']
        _, res = api('GET', '/api/placement', tok=tok)
        A, Bt = sorted(res['attempts'], key=lambda a: a['created'])[-2:]
        print('A:', A['summary']['estimate'], '| țintă:', A['summary']['target'])
        print('B:', Bt['summary']['estimate'], '| țintă:', Bt['summary']['target'])
        check(A['summary']['estimate'] == 'A2 (Key), aproape de B1 (Preliminary)', 'A: estimare A2 (Key), aproape de B1')
        check(A['levels']['pe']['score'] == 5 and A['levels']['ke']['score'] == 7, 'A: scorurile pe etape sunt 7 (Key) și 5 (Preliminary)')
        check(A['levels']['mv']['items']['mv-o1']['ok'], 'răspunsul „ARE.” (majuscule, punct) este acceptat')
        check(Bt['summary']['estimate'] == 'B2 sau peste' and Bt['writingTask'] == 'w4', 'B: estimare B2 sau peste, eseu w4')
        check(Bt['levels']['ke']['counted'] == 8, 'B: ascultarea sărită nu se numără (8 itemi la Key)')
        code, rr = api('POST', '/api/placement/block', {'id': A['id'], 'level': 'pe', 'answers': {}})
        _, again = api('GET', '/api/placement', tok=tok)
        a2 = [a for a in again['attempts'] if a['id'] == A['id']][0]
        check(a2['levels']['pe']['score'] == 5, 'o etapă trimisă nu se mai poate reface')

        # ---------- părintele: vede rezultatele și evaluează scrierea ----------
        ctx = await b.new_context(viewport={'width': 1000, 'height': 900})
        pp = await ctx.new_page(); pp.on('pageerror', lambda e: errs.append(str(e)))
        await pp.goto(URL + 'placement/#parinte'); await pp.wait_for_timeout(500)
        await pp.fill('#pw', 'gresit'); await pp.click('#pwOk'); await pp.wait_for_timeout(300)
        check('greșit' in (await pp.text_content('#pwE')), 'parola greșită e refuzată')
        await pp.fill('#pw', PW); await pp.click('#pwOk'); await pp.wait_for_timeout(600)
        card = pp.locator(f'[data-a="{A["id"]}"]')
        check('aproape de B1' in await card.text_content(), 'părintele vede estimarea')
        for k, v in (('c', 4), ('o', 3), ('l', 4)):
            await card.locator(f'select[data-w="{k}"]').select_option(str(v))
        await card.locator('textarea[data-w="note"]').fill('Folosește bine trecutul simplu.')
        await card.locator('[data-savew]').click(); await pp.wait_for_timeout(600)
        check('11/15' in await pp.locator(f'[data-a="{A["id"]}"]').text_content(), 'evaluarea scrierii se salvează (11/15)')
        await pp.locator(f'[data-a="{A["id"]}"] details >> nth=1').evaluate('d=>d.open=true')
        await pp.screenshot(path=f'{OUT}/pl_parent.png', full_page=True)
        ph = await b.new_context(viewport={'width': 360, 'height': 780}, device_scale_factor=2, is_mobile=True)
        pm = await ph.new_page(); pm.on('pageerror', lambda e: errs.append(str(e)))
        await pm.goto(URL + 'placement/#parinte'); await pm.fill('#pw', PW); await pm.click('#pwOk'); await pm.wait_for_timeout(600)
        await overflow(pm, 'rezultate părinte pe telefon'); await pm.screenshot(path=f'{OUT}/pl_parent_phone.png', full_page=True)
        # zona părintelui din joc are legătura spre test
        await pm.goto(URL + '#parinte'); await pm.wait_for_timeout(900)
        await pm.locator('#pendingPlacement').wait_for()
        check('1 compunere' in (await pm.locator('[data-parent-panel=queue]').inner_text()), 'compunerea nenotată din test apare imediat în De evaluat')
        await pm.locator('#pendingPlacement').click()
        await pm.wait_for_url('**/placement/#parinte')
        await pm.goto(URL + '#parinte')
        await pm.locator('.parent-nav').wait_for()
        check(await pm.locator('#plRes').count() == 1, 'zona părintelui din joc are și intrarea spre toate rezultatele')
        await pm.locator('[data-parent-tab=more]').click()
        await pm.get_by_text("Activități și testul de nivel",exact=True).click()
        await pm.click('#plRes'); await pm.wait_for_timeout(700)
        check('/placement/#parinte' in pm.url and await pm.locator('[data-a]').count() >= 2, 'butonul duce la rezultate (sesiunea de părinte se păstrează)')
        # ștergere
        dl = pp.locator(f'[data-a="{Bt["id"]}"] [data-del]')
        await dl.click(); await dl.click(); await pp.wait_for_timeout(600)
        check(await pp.locator(f'[data-a="{Bt["id"]}"]').count() == 0, 'un test se poate șterge (cu confirmare)')
        await ctx.close(); await ph.close()
        check(not errs, f'fără erori JavaScript {errs[:3]}')
        await b.close()
    print('\nREZULTAT:', 'ALL OK' if not FAIL else f'{len(FAIL)} PROBLEME')
    sys.exit(1 if FAIL else 0)

asyncio.run(main())
