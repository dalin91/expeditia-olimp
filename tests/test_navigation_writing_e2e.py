"""Isolated UI regression: fixed navigation, writing feedback, and unchanged scoring."""
import asyncio, os
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8099/")
async def main():
    async with async_playwright() as p:
        browser=await p.chromium.launch()
        page=await browser.new_page(viewport={"width":390,"height":700},is_mobile=True,has_touch=True)
        setup=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
        assert setup.ok
        token=(await setup.json())["token"]
        settings=await page.request.put(BASE+"api/settings",headers={"Authorization":"Bearer "+token},data={"unlockAll":True})
        assert settings.ok
        english=await (await page.request.get(BASE+"english.json")).json()
        mission=next(m for m in english["missions"] if not m.get("test") and any(part.get("t")=="write" for prob in m["probs"] for part in prob["parts"]))
        mid=1+english["missions"].index(mission)
        write=next((str(pi)+":o:"+str(j),str(pi),str(j)) for pi,prob in enumerate(mission["probs"]) for j,part in enumerate(prob["parts"]) if part.get("t")=="write")
        draft="i dont like that. I visited london."
        seed=await page.request.put(BASE+"api/progress",data={"patch":[[["e"+str(mid),"p",write[1],"parts",write[2],"draft"],draft]]})
        assert seed.ok
        async def score():
            c=await (await page.request.get(BASE+"api/crystals")).json()
            return c.get("balance")
        before=await score()
        await page.goto(BASE+"#harta")
        assert await page.locator("#olimpNav").is_hidden()
        await page.locator("[data-track=en]").click()
        await page.locator(f"[data-map-focus][data-go=e{mid}]").first.click()
        await page.wait_for_url(f"**/#e{mid}")
        await page.locator(f"#islandTrail li [data-island-section='{int(write[1])+1}']").click()
        field=page.locator(f'[data-wdraft="{write[0]}"]')
        assert await field.input_value()==draft
        coach=field.locator("..").locator(".wcoach")
        await coach.locator("summary").click()
        assert "apostroful" in (await coach.inner_text())
        updated=draft+" This is my draft."
        await field.fill(updated)
        assert await coach.locator("li").count()<=3
        await page.wait_for_timeout(1750)
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        box=await page.locator("#olimpBack").bounding_box()
        assert box and 0<=box["y"]<150
        await page.locator("#olimpBack").click()
        await page.wait_for_url(f"**/#e{mid}")
        await page.locator(f"#islandTrail li [data-island-section='{int(write[1])+1}']").click()
        assert await field.input_value()==updated
        assert await score()==before
        await page.locator("#olimpHome").click()
        await page.wait_for_url("**/#harta")
        print("REZULTAT: sticky Back, writing advice, retained draft, unchanged crystal balance")
        await browser.close()

asyncio.run(main())
