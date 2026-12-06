"""Mobile English pilot; uses the ordinary API and a fresh synthetic SQLite database."""
import asyncio, os
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8099/")
async def main():
    async with async_playwright() as p:
        browser=await getattr(p,os.environ.get('OLIMP_BROWSER','chromium')).launch()
        for width in (320,390):
            page=await browser.new_page(viewport={"width":width,"height":740},is_mobile=True,has_touch=True)
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            setup=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
            assert setup.status in (200,409)
            await page.goto(BASE+"#harta")
            await page.locator("[data-track=en]").click()
            assert await page.locator("#islandMap").count()==0
            c=lambda path: page.request.get(BASE+path)
            before=(await (await c("api/crystals")).json())["balance"]
            await page.locator("[data-islands=on]").click()
            await page.locator("#islandMap").wait_for()
            assert await page.locator(".atlas-region").count()==4
            assert await page.locator(".atlas-region[data-region-status=current]").count()==1
            assert "0 din 4" in (await page.locator(".atlas-hud").inner_text())
            assert await page.evaluate("document.documentElement.hasAttribute('data-atlas')")
            palette=await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
            assert palette=="#101a28"
            await page.emulate_media(reduced_motion="reduce")
            assert await page.locator(".atlas-scout").evaluate("(el) => getComputedStyle(el).animationName")=="none"
            await page.emulate_media(reduced_motion="no-preference")
            assert await page.locator(".atlas-scout").evaluate("(el) => getComputedStyle(el).animationName")=="atlas-scout"
            for screen in ("#islandMap",):
                assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"{width}px {screen}"
            assert "11 secțiuni" in await page.locator("#islandMap .i-card").first.inner_text()
            assert await page.locator('#islandMap li [data-go=e2]').is_disabled()
            await page.locator("#islandMap [data-go=e1]").first.click()
            await page.locator("#islandTrail").wait_for()
            assert await page.locator("#islandTrail li").count()==11
            assert await page.locator('#app .card[id^="pr"]').count()==0
            await page.locator("#islandTrail li [data-island-section='1']").click()
            await page.wait_for_url("**/#e1/proba/1")
            await page.locator("#pr0").wait_for()
            assert await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")==palette
            assert await page.locator('#app .card[id^="pr"]').count()==1
            assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"{width}px section"
            await page.wait_for_timeout(1750)
            await page.reload()
            await page.locator("#pr0").wait_for()
            await page.locator('#islandProbe [data-island-section="2"]').click()
            await page.locator("#pr1").wait_for()
            assert await page.locator("#pr0").count()==0
            await page.go_back()
            await page.locator("#pr0").wait_for()
            await page.locator("#olimpBack").click()
            await page.locator("#islandTrail").wait_for()
            en=(await (await c("english.json")).json())["missions"][0]
            wi,wj=next((x,y) for x,q in enumerate(en["probs"]) for y,t in enumerate(q["parts"]) if t["t"]=="write")
            await page.locator(f"#islandTrail li [data-island-section='{wi+1}']").click()
            field=page.locator(f'[data-wdraft="{wi}:o:{wj}"]')
            await field.fill("This draft must survive navigation.")
            await page.reload()
            assert await field.input_value()=="This draft must survive navigation."
            await page.locator("#olimpBack").click()
            await page.locator(f"#islandTrail li [data-island-section='{wi+1}']").click()
            assert await field.input_value()=="This draft must survive navigation."
            await page.locator("#olimpHome").click()
            await page.locator("#islandMap").wait_for()
            await page.locator("[data-islands=off]").click()
            await page.wait_for_selector("[data-islands=on]")
            assert await page.locator("#islandMap").count()==0
            assert not await page.evaluate("document.documentElement.hasAttribute('data-atlas')")
            assert (await (await c("api/crystals")).json())["balance"]==before
            assert not errors, errors[:4]
            await page.close()
        await browser.close()
    print("REZULTAT: 320 and 390 px, English map → route → one exercise, deep link, Back, locked mission and score unchanged")
asyncio.run(main())
