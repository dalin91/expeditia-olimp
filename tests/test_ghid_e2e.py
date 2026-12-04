"""Ghidul exploratorului (/ghid/): 8 opriri, mini-jocurile, progresul, linkul din joc.   bash tests/run_e2e_pi.sh test_ghid_e2e.py"""
import asyncio, json, os, sys, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
fails = []
def ok(c, what):
    print(('OK   ' if c else 'FAIL ') + what, flush=True)
    if not c: fails.append(what)
async def main():
    urllib.request.urlopen(urllib.request.Request(URL + 'api/setup', data=json.dumps({'password': 'luna2027', 'name': 'Robert'}).encode(), method='POST', headers={'Content-Type': 'application/json'}))
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL + 'ghid/'); await pg.wait_for_timeout(800)
        ok(await pg.locator('.stop').count() == 8 and '0 din 8' in (await pg.text_content('#ptxt')), 'harta ghidului: 8 opriri, 0 citite')
        ok('Cele 5 reguli de aur' in (await pg.text_content('body')), 'regulile de aur sunt pe hartă')
        await pg.click('.stop >> nth=0'); await pg.wait_for_timeout(500)
        ok('Harta' in (await pg.text_content('#stopview')), 'oprirea 1: harta jocului')
        await pg.click('[data-nav="mate"]'); await pg.wait_for_timeout(500)
        ok('Misiunea de matematică' in (await pg.text_content('#stopview')) and await pg.locator('.art svg').count() == 1, 'oprirea 2: desen + reguli')
        await pg.click('[data-c="2"]'); await pg.wait_for_timeout(200)
        ok('jumătate' in (await pg.text_content('#chOut')), 'mini-jocul cu variante: după o greșeală, a doua încercare valorează jumătate')
        await pg.click('[data-c="3"]'); await pg.wait_for_timeout(200)
        ok('Corect' in (await pg.text_content('#chOut')) and '0,5' in (await pg.text_content('#chOut')), 'corect din a doua → 0,5 💎')
        await pg.click('[data-nav="stele"]'); await pg.wait_for_timeout(500)
        await pg.click('[data-a="hint"]'); await pg.wait_for_timeout(200)
        ok((await pg.text_content('#sb .s')) == '★★' and (await pg.text_content('#sb .g')) == '' and '0,5' in (await pg.text_content('#sbc')), 'mini-jocul cu stele: un indiciu la b) → 2 stele argintii, 0,5 💎')
        ok('a) rămâne cu 3 stele aurii' in (await pg.text_content('#sOut')), '… iar a) rămâne cu 3 stele aurii')
        await pg.click('[data-a="sol"]'); await pg.wait_for_timeout(200)
        ok('0 stele' in (await pg.text_content('#sOut')) and 'geamăn' in (await pg.text_content('#sbc')), 'soluția înainte → 0 stele și geamăna')
        for s in ['geaman', 'demo', 'engleza', 'zilnic', 'cristale']:
            await pg.evaluate(f"location.hash='{s}'"); await pg.wait_for_timeout(350)
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            if sw > 392: ok(False, f'oprirea {s} depășește lățimea ({sw}px)')
        await pg.fill('#wk', '13'); await pg.dispatch_event('#wk', 'input'); await pg.wait_for_timeout(200)
        ok('200' in (await pg.text_content('#jOut')) and '100 RON' in (await pg.text_content('#jOut')), 'borcanul cu cristale: 13 săptămâni → 200 💎 = 100 RON')
        await pg.click('[data-nav="map"]'); await pg.wait_for_timeout(400)
        ok('8 din 8' in (await pg.text_content('#ptxt')) and await pg.locator('.stop.seen').count() == 8, 'toate opririle bifate: 8 din 8')
        await pg.reload(); await pg.wait_for_timeout(600)
        ok('8 din 8' in (await pg.text_content('#ptxt')), 'progresul ghidului rămâne după reîncărcare')
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await pg.click('a.guide'); await pg.wait_for_timeout(700)
        ok(pg.url.rstrip('/').endswith('/ghid'), 'din joc: linkul „Ghidul exploratorului” deschide ghidul')
        await pg.click('.top a'); await pg.wait_for_timeout(900)
        ok('#harta' in pg.url, '„Înapoi la joc” duce la hartă')
        ok(not errs, 'fără erori JavaScript ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE'); sys.exit(1 if fails else 0)
asyncio.run(main())
