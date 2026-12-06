"""„10 pe zi” și caietul de greșeli în browser (planul B4–B5). Baza e pregătită de seed_zilnic_e2e.py (răspunsuri de ieri).
bash tests/run_e2e_pi.sh test_zilnic_e2e.py"""
import asyncio, json, os, sys, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(ROOT, 'server', 'answers.json'), encoding='utf-8'))
E = json.load(open(os.path.join(ROOT, 'server', 'english_answers.json'), encoding='utf-8'))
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
def good(k, pi, j):
    p = (E if k.startswith('e') else A)[k]['probs'][pi]['parts'][j]; v = p['v']
    if p['t'] in ('txt', 'fix', 'str'): return v[0]
    if p['t'] == 'set': return ', '.join(map(str, v))
    return str(v)

async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    _, D = api('GET', '/api/daily')
    ok(D['total'] == 10 and [x['src'] for x in D['items']].count('caiet') == 2, f"setul de azi: 10 întrebări, primele 2 din caiet ({[x['src'] for x in D['items']]})")
    ok(not any('v' in x or 'acc' in x or 'why' in x for x in D['items']), 'setul vine fără răspunsuri')
    ok(api('POST', '/api/daily/check', {'i': 0, 'val': '<'}, tok)[0] == 403, 'părintele nu poate răspunde în locul lui Robert')
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        await pg.click('#who')
        await pg.wait_for_function("document.querySelector('#profileDaily')?.textContent.includes('0/10')")
        t = (await pg.text_content('#profileDaily')).strip()
        ok('0/10 azi' in t and '2 întrebări' in (await pg.text_content('#profileNotebook')), f'în profil: „10 pe zi” ({t})')
        await pg.click('[data-daily]'); await pg.wait_for_timeout(1200)
        ok(await pg.locator('#app section.card').count() == 10 and 'Din caietul de greșeli' in (await pg.text_content('#dq0')), 'pagina: 10 întrebări, primele din caiet')
        wrong_done = False
        for it in D['items']:
            i = it['i']
            if not wrong_done and it['t'] in ('txt', 'fix', 'num'):
                await pg.fill(f'#d{i}', 'gresit'); await pg.click(f'[data-dchk="{i}"]'); await pg.wait_for_timeout(700)
                ok('Corect' not in (await pg.text_content(f'#dq{i}')) and await pg.locator(f'[data-dchk="{i}"]').is_enabled(), 'o greșeală: mesaj și încă o încercare')
                wrong_done = True
            v = good(it['key'], it['pi'], it['j'])
            if it['t'] in ('mc', 'yn', 'cmp'): await pg.click(f'[data-dpick="{i}"][data-v="{v}"]')
            else: await pg.fill(f'#d{i}', v); await pg.click(f'[data-dchk="{i}"]')
            await pg.wait_for_timeout(800)
        await pg.wait_for_timeout(800)
        t = await pg.text_content('#app')
        ok('Gata pe azi' in t and 'Azi: 10 din 10' in t, 'toate răspunse → „Gata pe azi”')
        ok('💡' in t, 'la engleză, explicația apare și aici după răspunsul corect')
        _, c = api('GET', '/api/crystals'); ok(c['bySubject'].get('zilnic') == 0.25, f"cristale: +0,25 pentru ziua terminată ({c['bySubject']})")
        await pg.goto(URL + '#caiet'); await pg.wait_for_timeout(1200)
        t = await pg.text_content('#app')
        ok('Caietul de greșeli' in t and '3 de recuperat' in t and 'repetarea 2 din 3' in t, 'caietul: greșeala nouă intră, cele repetate corect trec la a doua repetare')
        ok(await pg.locator('#app math').count() > 0, 'în caiet formulele rămân formule (MathML)')
        await pg.locator("#olimpHome").click()
        await pg.wait_for_url("**/#harta")
        await pg.click('#who')
        await pg.wait_for_function("document.querySelector('#profileDaily')?.textContent.includes('Gata azi')")
        ok('1 zi' in (await pg.text_content('#profileDaily')), 'în profil: „Gata azi” și seria de 1 zi')
        pp = await (await b.new_context(viewport={'width': 1000, 'height': 900})).new_page(); pp.on('pageerror', lambda e: errs.append(str(e)))
        await pp.goto(URL); await pp.wait_for_timeout(700); await pp.click('#btnParent'); await pp.fill('#pw', 'luna2027'); await pp.click('#pwOk'); await pp.wait_for_timeout(2000)
        t = await pp.text_content('#dailyPar')
        ok('Seria: 1' in t and '✅' in t and 'caiet: 3' in t, 'zona Părinte: seria, zilele, caietul')
        sw = await pg.evaluate('document.documentElement.scrollWidth'); ok(sw <= 392, f'pe telefon nu depășește lățimea ({sw}px)')
        ok(not errs, 'fără erori JavaScript ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE'); sys.exit(1 if fails else 0)
asyncio.run(main())
