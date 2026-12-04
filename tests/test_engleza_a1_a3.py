"""Planul din 4 dec 2026 (idei de la GrilePro), punctele A1–A3:
A1 explicația imediat după răspunsul corect la engleză; A2 vorbirea ca la examen (expresii utile, modul cu partener, cronometru cu ținta);
A3 pagina „Gramatica pe scurt” (timpuri, verbe neregulate, regulile din misiuni, printare).   bash tests/run_e2e_pi.sh test_engleza_a1_a3.py"""
import asyncio, json, os, sys, urllib.request
from playwright.async_api import async_playwright
URL = os.environ.get('OLIMP_URL', 'http://127.0.0.1:8099/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = json.load(open(os.path.join(ROOT, 'server', 'static', 'english.json'), encoding='utf-8'))
EA = json.load(open(os.path.join(ROOT, 'server', 'english_answers.json'), encoding='utf-8'))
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
sec = lambda nr, kind: next(i for i, p in enumerate(EP['missions'][nr - 1]['probs']) if p['kind'] == kind)

async def main():
    _, r = api('POST', '/api/setup', {'password': 'luna2027', 'name': 'Robert'}); tok = r['token']
    api('PUT', '/api/settings', {'unlockAll': True}, tok)
    ok('"why"' not in json.dumps(EP), 'english.json (public) nu conține explicațiile')
    # A1 pe server: explicația vine doar cu răspunsul corect
    G = sec(1, 'grammar'); good = EA['e1']['probs'][G]['parts'][0]['v']; bad = next(o for o in EP['missions'][0]['probs'][G]['parts'][0]['o'] if o != good)
    _, r1 = api('POST', '/api/check', {'key': 'e1', 'pi': G, 'sc': 'o', 'j': 1, 'val': next(o for o in EP['missions'][0]['probs'][G]['parts'][1]['o'] if o != EA['e1']['probs'][G]['parts'][1]['v'])})
    ok(r1.get('ok') is False and 'why' not in r1, 'răspuns greșit → fără explicație (nu dă răspunsul)')
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await (await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        # A1 în joc
        await pg.goto(URL + '#e1'); await pg.wait_for_timeout(1200)
        await pg.click(f'[data-pick="{G}:o:0"][data-v="{bad}"]'); await pg.wait_for_timeout(900)
        ok(await pg.locator(f'#p{G}o_0 .why').count() == 0, 'după un răspuns greșit nu apare explicația')
        await pg.click(f'[data-pick="{G}:o:0"][data-v="{good}"]'); await pg.wait_for_timeout(1200)
        t = await pg.text_content(f'#p{G}o_0')
        ok('Corect!' in t and '💡' in t and EA['e1']['probs'][G]['parts'][0]['why'][:20] in t, 'după răspunsul corect apare explicația (💡) — ' + t.strip()[-80:])
        await pg.goto(URL + '#harta'); await pg.wait_for_timeout(300); await pg.goto(URL + '#e1'); await pg.wait_for_timeout(1200)
        ok('💡' in (await pg.text_content(f'#p{G}o_0')), 'explicația rămâne și după reîncărcare')
        ok(await pg.locator('a[href="#gramatica"]').count() >= 2, 'secțiunile de gramatică au linkul „Toată gramatica pe scurt”')
        # A2: vorbirea
        S1 = sec(1, 'speaking')
        t = await pg.text_content(f'#pr{S1}')
        ok('Expresii utile (Partea 1)' in t and 'Expresii utile (Partea 2)' in t and 'Cu partener (părintele)' in t, 'vorbire: expresii utile pe parte și modul cu partener')
        await pg.check(f'[data-partner="{S1}:o:0"]'); await pg.wait_for_timeout(700)
        ok('Pentru părinte:' in (await pg.text_content(f'#pr{S1}')) and 'examinatorul' in (await pg.text_content(f'#pr{S1}')), 'modul cu partener: instrucțiunile pentru părinte (Partea 1: examinatorul)')
        await pg.goto(URL + '#e2'); await pg.wait_for_timeout(1200)
        S3 = sec(2, 'speaking')
        await pg.check(f'[data-partner="{S3}:o:0"]'); await pg.wait_for_timeout(700)
        t = await pg.text_content(f'#pr{S3}')
        ok('2–3 minute' in t and 'celălalt candidat' in t, 'Partea 3 cu partener: 2–3 minute, părintele e celălalt candidat')
        # A3: pagina de gramatică
        await pg.goto(URL + '#harta'); await pg.wait_for_timeout(500); await pg.click('[data-track="en"]'); await pg.wait_for_timeout(400)
        await pg.click('[data-go="gramatica"]'); await pg.wait_for_timeout(900)
        t = await pg.text_content('#app')
        ok('Gramatica pe scurt' in t and t.count('Cuvinte care îl trădează') == len(EP['ref']['tenses']) == 9, 'pagina: cele 9 timpuri, fiecare cu „cuvinte care îl trădează”')
        ok(await pg.locator('.vtab tr[data-v]').count() == len(EP['ref']['irregular']) and await pg.locator('.tl').count() == 9, 'tabelul cu verbele neregulate și axa timpului la fiecare timp')
        await pg.fill('#vq', 'went'); await pg.wait_for_timeout(200)
        vis = await pg.evaluate("[...document.querySelectorAll('.vtab tr[data-v]')].filter(r=>r.style.display!=='none').map(r=>r.dataset.v)")
        ok(len(vis) == 1 and vis[0].startswith('go '), f'căutarea „went” găsește „go” ({vis})')
        ok(await pg.locator('.refp details').count() == len(EP['ref']['rules']), 'regulile din misiuni sunt toate pe pagină')
        sw = await pg.evaluate('document.documentElement.scrollWidth'); ok(sw <= 392, f'pagina încape pe telefon ({sw}px)')
        await pg.emulate_media(media='print'); await pg.wait_for_timeout(200)
        ok(await pg.locator('#gPrint').is_hidden() and await pg.locator('.vtab').is_visible(), 'la printare: fără butoane, cu tabelul')
        await pg.emulate_media(media='screen')
        await pg.click('[data-back]'); await pg.wait_for_timeout(600)
        ok(await pg.locator('.mis[data-go="e1"]').count() == 1, '„← Harta” se întoarce la Insula Engleză')
        ok(not errs, 'fără erori JavaScript ' + '; '.join(errs[:3]))
        await b.close()
    print('\nREZULTAT:', 'TOATE TRECUTE' if not fails else f'{len(fails)} EȘUATE'); sys.exit(1 if fails else 0)
asyncio.run(main())
