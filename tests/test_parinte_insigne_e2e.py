"""Zona Părinte după reîmprospătarea de la 20 s (cardurile nu rămân pe „Se încarcă…”, ce scrie părintele nu se pierde);
insignele la vedere, mesajul pentru următoarea insignă, felicitarea lui Robert în joc.   bash tests/run_e2e_pi.sh test_parinte_insigne_e2e.py"""
import asyncio, json, os, sys, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
fails = []
def ok(c, what):
    print(('OK   ' if c else 'FAIL ') + what, flush=True)
    if not c: fails.append(what)
def api(m, p, b=None, tok=None):
    h = {'Content-Type': 'application/json'}
    if tok: h['Authorization'] = 'Bearer ' + tok
    try:
        with urllib.request.urlopen(urllib.request.Request(URL + p.lstrip('/'), data=json.dumps(b).encode() if b is not None else None, method=m, headers=h)) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e: return e.code, {}

async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pp = await (await b.new_context(viewport={'width': 400, 'height': 900})).new_page(); pp.on('pageerror', lambda e: errs.append(str(e)))
        await pp.goto(URL); await pp.wait_for_timeout(700); await pp.click('#btnParent'); await pp.fill('#pw', 'luna2027'); await pp.click('#pwOk'); await pp.wait_for_timeout(2200)
        await pp.locator('[data-parent-tab=more]').click()
        await pp.get_by_text("Cristale, insigne și recompense",exact=True).click()
        t = await pp.text_content('#cryPar')
        ok('Insignele lui Robert' in t and await pp.locator('#cryPar .badges .badge').count() >= 8, 'cardul Cristale arată insignele la vedere')
        ok(await pp.locator('#nbMsg').count() == 1 and '25 de cristale' in t, 'câmpul pentru mesajul următoarei insigne (25 de cristale) e la vedere')
        await pp.fill('#nbMsg', 'Bravo, Robert! Prima insignă!'); await pp.click('#nbSave'); await pp.wait_for_timeout(1200)
        _, c = api('GET', '/api/crystals', tok=tok); ok((c.get('badgeMsgs') or {}).get('c25') == 'Bravo, Robert! Prima insignă!', 'mesajul s-a salvat pentru insigna de 25')
        # reîmprospătarea: progresul se schimbă, cardurile trebuie să rămână încărcate, iar ce scrie părintele să nu se piardă
        await pp.locator('#tOk').click()
        await pp.fill('#spR', 'test nesalvat')
        await pp.locator('#spR').evaluate("(el)=>el.blur()")
        api('PUT', '/api/progress', {'patch': [[[key], value] for key, value in ({'f1': {'p': {}, 'done': False, 't': 7, 'stars': 0}}).items()]})
        await pp.wait_for_timeout(23000)
        await pp.locator('[data-parent-tab=progress]').click()
        await pp.locator('#repPar details').first.wait_for()
        await pp.locator('#weekPar details').wait_for()
        stuck = [i for i in ('dailyPar', 'roboPar', 'weekPar', 'repPar') if 'Se încarcă' in (await pp.text_content('#' + i))]
        ok(not stuck, f'după reîmprospătare (20 s) niciun card nu rămâne pe „Se încarcă…” {stuck}')
        ok(await pp.input_value('#spR') == 'test nesalvat', 'textul nesalvat din cardul Cristale nu s-a pierdut la reîmprospătare')
        # Robert ajunge la 25 de cristale → insigna + felicitarea din joc, cu mesajul părintelui
        api('POST', '/api/crystals/settings', {'rules': {'ok': 25}}, tok)
        api('POST', '/api/check', {'key': 'f1', 'pi': 0, 'sc': 'o', 'j': 0, 'val': '4'})
        await asyncio.sleep(1.5)
        ch = await (await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)).new_page(); ch.on('pageerror', lambda e: errs.append(str(e)))
        await ch.goto(URL); await ch.wait_for_timeout(1800)
        ok(await ch.locator('#who[data-new-badge]').count()==1, 'insigna nouă este semnalată discret pe avatar')
        ok(not await ch.locator('#modalRoot .modal').count(), 'harta nu este întreruptă de un mesaj')
        await ch.click('#who'); await ch.click('#profileBadges summary')
        await ch.wait_for_function("document.querySelector('#profileBadgeBody')?.textContent.includes('Bravo, Robert!')")
        t=await ch.text_content('#profileBadgeBody')
        ok('25 de cristale' in t and 'Bravo, Robert! Prima insignă!' in t, 'mesajul părintelui rămâne vizibil în profil')
        ok(await ch.locator('#modalRoot .badge:not(.off)').count()==1, 'prima insignă apare în colecție')
        await ch.reload(); await ch.wait_for_timeout(1800)
        ok(await ch.locator('#who[data-new-badge]').count()==0, 'semnalul dispare după ce vezi insigna')
        ok(not errs, 'fără erori JavaScript ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE'); sys.exit(1 if fails else 0)
asyncio.run(main())
