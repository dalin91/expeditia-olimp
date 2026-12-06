"""Navigation remains correct while a slow grid check or a recording is in flight."""
import asyncio, os
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8098/")
async def main():
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"])
        ctx=await browser.new_context(viewport={"width":320,"height":740},is_mobile=True,
                                      has_touch=True,permissions=["microphone"],service_workers="block")
        page=await ctx.new_page()
        page.set_default_timeout(5000)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        token=(await (await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})).json())["token"]
        assert (await page.request.put(BASE+"api/settings",headers={"Authorization":"Bearer "+token},data={"unlockAll":True})).ok
        await page.goto(BASE+"#f20")
        await page.locator('[data-g="0:0"]').click()
        pending=asyncio.Event()
        release=asyncio.Event()
        async def hold(route):
            pending.set()
            await release.wait()
            await route.continue_()
        await page.route("**/api/grid",hold)
        await page.locator('[data-gc="0"]').click()
        await asyncio.wait_for(pending.wait(),3.0)
        await page.locator('#olimpHome').click()
        await page.locator('#orbitMap').wait_for()
        release.set()
        await page.wait_for_function("document.querySelector('#hudSync')?.textContent==='Salvat'")
        assert await page.locator('#orbitMap').is_visible(),"Delayed grid answer replaced the map."
        await page.goto(BASE+"#f20")
        await page.locator('.opts .r').first.wait_for()
        assert await page.locator('[data-g="0:0"]').is_disabled()
        print("Slow grid check persisted without changing the open screen.",flush=True)
        writing=(await (await page.request.get(BASE+"english.json")).json())["missions"][0]["probs"]
        pi,j=next((i,k) for i,p in enumerate(writing) for k,q in enumerate(p["parts"]) if q["t"]=="speak")
        # Access the later section with a synthetic already-started state.
        async def state(route):
            res=await route.fetch()
            d=await res.json()
            d["progress"]["m"].setdefault("e1",{}).setdefault("p",{}).setdefault(str(pi),{"parts":{}})["h"]=1
            await route.fulfill(response=res,json=d)
        await page.route("**/api/state",state)
        await page.goto(BASE+"#e1")
        await page.reload()
        await page.locator(f'[data-island-section="{pi+1}"]').last.click()
        await page.locator(f'[data-rec="{pi}:o:{j}"]').click()
        await page.get_by_role('button',name='⏹ Oprește',exact=True).wait_for()
        await page.wait_for_timeout(1750)
        await page.go_back()
        await page.locator('#islandTrail').wait_for()
        await page.locator(f'[data-island-section="{pi+1}"]').last.click()
        await page.locator(f'#p{pi}o_{j} audio').wait_for()
        assert await page.locator(f'[data-recsend="{pi}:o:{j}"]').is_visible()
        assert (await (await page.request.get(BASE+'api/proofs',headers={"Authorization":"Bearer "+token})).json())['proofs']==[]
        assert not errors,errors
        print("Native browser Back safely stops the microphone and preserves an unsent draft.",flush=True)
        await browser.close()
if __name__=="__main__":
    asyncio.run(main())
