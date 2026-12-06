"""Autosave/recovery fixtures; no user's browser or data."""
import asyncio, json, os
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8098/")
OUTBOX="olimp-progress-outbox-v1"

async def main():
    async with async_playwright() as pw:
        engine=os.environ.get("OLIMP_BROWSER","chromium")
        browser=await getattr(pw,engine).launch()
        ctx=await browser.new_context(viewport={"width":320,"height":740},is_mobile=True,has_touch=True,
                                      service_workers="allow" if engine=="chromium" else "block")
        page=await ctx.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        r=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
        assert r.ok
        mark=lambda text: page.wait_for_function("(text)=>document.querySelector('#hudSync')?.textContent===text",arg=text)
        async def val(key): return await page.evaluate("(name)=>localStorage.getItem(name)",key)
        await page.goto(BASE+"#f1/proba/1")
        await page.locator("#in_p0o_0").wait_for()
        await mark("Salvat")
        await page.evaluate("""() => {
          localStorage.setItem('olimp-cache',JSON.stringify({dirty:false,m:{},base:{},set:{}}));
          localStorage.setItem('olimp-x',JSON.stringify({sol:{}}));
        }""")
        await page.reload()
        await page.locator("#in_p0o_0").wait_for()
        await mark("Salvat")
        assert await val("olimp-cache") is None
        assert await val("olimp-x") is None
        assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
        gate=asyncio.Event()
        called=asyncio.Event()
        async def delayed_put(route):
            called.set()
            await gate.wait()
            await route.continue_()
        await page.route("**/api/progress",delayed_put)
        await page.locator("#in_p0o_0").fill("4")
        await mark("Ciornă")
        await page.locator('[data-chk="0:o:0"]').click()
        await asyncio.wait_for(called.wait(),5.0)
        await mark("Se salvează")
        local=json.loads(await val(OUTBOX))
        assert isinstance(local,list) and any(entry[0][-1]=="val" and entry[1]=="4" for entry in local),local
        gate.set()
        await page.locator("#p0o_0 .fb.ok").wait_for()
        await mark("Salvat")
        assert await val(OUTBOX) is None
        assert await val("olimp-input:f1:in_p0o_0") is None
        await page.unroute("**/api/progress",delayed_put)
        await page.locator('#mathProbe [data-math-section="2"]').click()
        await page.locator("#in_p1o_0").wait_for()
        await ctx.set_offline(True)
        await mark("Offline")
        await page.locator("#in_p1o_0").fill("1584")
        await page.locator('[data-chk="1:o:0"]').click()
        await page.get_by_text("Răspunsul tău e păstrat",exact=False).wait_for()
        local=json.loads(await val(OUTBOX))
        assert any(p[-1]=="pend" and v=="1584" for p,v in local),local
        assert await val("olimp-cache") is None
        if engine=="chromium":
            # Make the new boot use the application shell but remain offline for the API.
            await page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller")
            await page.reload()
            await page.get_by_text("Progresul salvat se încarcă de pe server",exact=False).wait_for()
            await mark("Offline")
            assert await val(OUTBOX)
        await ctx.set_offline(False)
        await page.locator("#p1o_0 .fb.ok").wait_for(timeout=15000)
        if await page.locator("#tOk").count(): await page.locator("#tOk").click()
        await mark("Salvat")
        assert await val(OUTBOX) is None
        s=(await (await page.request.get(BASE+"api/state")).json())["progress"]["m"]["f1"]["p"]
        assert s["0"]["parts"]["0"]["ok"] and s["1"]["parts"]["0"]["ok"]
        assert s["1"]["parts"]["0"].get("pend") is None
        assert s["1"]["parts"]["0"].get("pendingId") is None
        await page.goto(BASE+"#f1/proba/1")
        await page.locator("#in_p0o_1").wait_for()
        attempts=[]
        async def lost_confirmation(route):
            payload=route.request.post_data_json
            if payload.get("pi")==0 and payload.get("j")==1:
                attempts.append(payload["attempt"])
                if len(attempts)==1:
                    committed=await route.fetch()
                    assert committed.ok
                    await route.abort()
                    return
            await route.continue_()
        await page.route("**/api/check",lost_confirmation)
        await page.locator("#in_p0o_1").fill("100")
        await page.locator('[data-chk="0:o:1"]').click()
        await page.locator("#p0o_1 .fb.ok").wait_for(timeout=20000)
        assert len(attempts)==2 and attempts[0]==attempts[1],attempts
        await mark("Salvat")
        assert await val(OUTBOX) is None
        assert not errors,errors[:5]
        print(f"REZULTAT {engine}: ACK determină indicatorul, coada dispare după salvare, răspunsul offline se recuperează")
        await browser.close()
asyncio.run(main())
