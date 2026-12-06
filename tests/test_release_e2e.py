"""Release checks: normal private-access contract, keyboard dialog behavior and offline shell."""
import asyncio, os
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8098/")
async def main():
    async with async_playwright() as pw:
        engine=os.environ.get("OLIMP_BROWSER","chromium")
        browser=await getattr(pw,engine).launch()
        ctx=await browser.new_context(viewport={"width":1280,"height":800})
        page=await ctx.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        setup=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
        assert setup.ok
        token=(await setup.json())["token"]
        for path in ("export","report","proofs","recording","photo","daily/history","placement"):
            r=await page.request.get(BASE+"api/"+path)
            assert r.status==401,(path,r.status)
            assert r.headers.get("cache-control")=="no-store",path
        for path in ("state","daily","notebook","crystals","week"):
            r=await page.request.get(BASE+"api/"+path)
            assert r.ok and r.headers.get("cache-control")=="no-store",path
        backup=await page.request.get(BASE+"api/export",headers={"Authorization":"Bearer "+token})
        assert backup.ok and backup.headers.get("cache-control")=="no-store"
        assert "attachment" in backup.headers.get("content-disposition","")
        await page.goto(BASE+"#harta")
        await page.locator("#orbitMap").wait_for()
        assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        await page.locator("#who").focus()
        await page.keyboard.press("Enter")
        dialog=page.get_by_role("dialog",name="Fixture")
        await dialog.wait_for()
        assert await page.evaluate("document.querySelector('#app').inert")
        for _ in range(13):
            await page.keyboard.press("Tab")
            assert await dialog.evaluate("(el)=>el.contains(document.activeElement)")
        await page.keyboard.press("Escape")
        await dialog.wait_for(state="hidden")
        assert await page.evaluate("document.activeElement.id==='who' && !document.querySelector('#app').inert")
        await page.locator("[data-track=en]").click()
        await page.locator("#islandMap").wait_for()
        assert not await page.get_by_text("Vedere clasică",exact=True).count()
        if engine=="chromium":
            await page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller")
            assert await page.evaluate("""async ()=>{
              const names=await caches.keys();
              for(const key of names.filter(x=>x.startsWith('olimp-v'))){
                if((await (await caches.open(key)).keys()).some(r=>new URL(r.url).pathname.startsWith('/api/')))return false;
              }
              return true;
            }""")
            await ctx.set_offline(True)
            await page.reload()
            await page.get_by_text("Progresul salvat se încarcă de pe server",exact=False).wait_for()
            missing=await page.evaluate("""()=>fetch('/icons/not-cached-fixture.png')
              .then(r=>[r.status,r.headers.get('content-type')||''],()=>null)""")
            assert missing is None or (missing[0]>=400 and "text/html" not in missing[1]),missing
            await ctx.set_offline(False)
            await page.locator("#islandMap").wait_for()
        assert not errors,errors[:5]
        print(f"REZULTAT {engine}: acces părinte, no-store, desktop, tastatură, dialog și revenire; offline în Chromium")
        await browser.close()
asyncio.run(main())
