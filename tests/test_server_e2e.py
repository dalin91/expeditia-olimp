import asyncio,json,os,urllib.request
from playwright.async_api import async_playwright
URL=os.environ.get('OLIMP_URL','http://localhost:8099/')  # DOAR o instanță de test, cu DATA_DIR gol!
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); os.makedirs(OUT,exist_ok=True)
CHROME=os.environ.get('CHROME')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}),args=['--no-sandbox'])
        errs=[]
        def mk(ctx):
            async def f():
                pg=await ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); return pg
            return f()
        # 1) parent first setup (laptop)
        lap=await b.new_context(viewport={'width':1100,'height':800})
        pg=await mk(lap); await pg.goto(URL); await pg.wait_for_timeout(800)
        await pg.screenshot(path=OUT+'/s_setup.png')
        await pg.locator('#sp1').wait_for()
        if await pg.locator('#sn').count(): await pg.fill('#sn','Robert')
        await pg.fill('#sp1','luna2027'); await pg.fill('#sp2','luna2027'); await pg.click('#sGo'); await pg.wait_for_timeout(800)
        print('after setup name:', await pg.text_content('#whoName'))
        # 2) child phone plays mission 1 partially
        ph=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True)
        cp=await mk(ph); await cp.goto(URL); await cp.wait_for_timeout(800)
        await cp.evaluate("location.hash='f1/proba/1'"); await cp.wait_for_timeout(400)
        await cp.fill('#in_p0o_0','4'); await cp.evaluate("document.querySelector('[data-chk=\"0:o:0\"]').click()"); await cp.wait_for_timeout(1800)
        await cp.screenshot(path=OUT+'/s_child.png')
        await ph.close()
        # 3) child "closes browser": brand new context -> progress must come from server
        ph2=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True)
        cp2=await mk(ph2); await cp2.goto(URL+'#f1/proba/1'); await cp2.wait_for_timeout(900)
        ok_text=await cp2.evaluate("(document.querySelector('#p0o_0 .fb.ok')||{}).textContent||''")
        assert "Corect!" in ok_text,ok_text
        print('progress after reopen on new browser:', repr(ok_text.strip()))
        # 4) parent login on laptop (new context), see report
        lap2=await b.new_context(viewport={'width':1100,'height':900}); pp=await mk(lap2); await pp.goto(URL); await pp.wait_for_timeout(700)
        await pp.click('#btnParent'); await pp.fill('#pw','gresit'); await pp.click('#pwOk'); await pp.wait_for_timeout(400)
        print('wrong pw msg:', await pp.text_content('#pwE'))
        await pp.fill('#pw','luna2027'); await pp.click('#pwOk'); await pp.wait_for_timeout(900)
        await pp.screenshot(path=OUT+'/s_parent.png')
        row=await pp.evaluate("document.querySelector('table.rep tr:nth-child(2)').innerText")
        print('report row1:', row.replace('\n',' | '))
        # unlock all via settings
        await pp.locator('[data-parent-tab=more]').click()
        await pp.get_by_text("Setări, parolă și date",exact=True).click()
        await pp.click('#ua'); await pp.wait_for_timeout(500)
        st=json.loads(urllib.request.urlopen(URL+'api/state').read()); print('settings:',st['settings'],'robo:',st['robo'])
        # child cannot change settings without token
        req=urllib.request.Request(URL+'api/settings',data=b'{"unlockAll":false}',method='PUT',headers={'Content-Type':'application/json'})
        try: urllib.request.urlopen(req); print('SECURITY FAIL')
        except urllib.error.HTTPError as e: print('settings without pw ->',e.code)
        req=urllib.request.Request(URL+'api/progress',method='DELETE')
        try: urllib.request.urlopen(req); print('SECURITY FAIL')
        except urllib.error.HTTPError as e: print('reset without pw ->',e.code)
        print('setup again ->', end=' ')
        try: urllib.request.urlopen(urllib.request.Request(URL+'api/setup',data=b'{"password":"xxxx"}',method='POST',headers={'Content-Type':'application/json'})); print('FAIL')
        except urllib.error.HTTPError as e: print(e.code)
        # manifest & icons
        for path in ['manifest.webmanifest','icons/apple-touch-icon.png','sw.js','fonts/fonts.css','content.json']:
            r=urllib.request.urlopen(URL+path); print(path, r.status, r.headers.get('Content-Type'))
        print('errors:',errs)
        await b.close()
asyncio.run(main())
