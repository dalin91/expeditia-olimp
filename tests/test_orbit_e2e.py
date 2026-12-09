"""Math Observatory mobile integration: isolated database, no live data."""
import asyncio, json, os
from pathlib import Path
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8098/")
FILE=Path(__file__).resolve().parents[1]
ANS=json.loads((FILE/"server/answers.json").read_text())
async def main():
    async with async_playwright() as pw:
        browser=await getattr(pw,os.environ.get("OLIMP_BROWSER","chromium")).launch()
        token=None
        for width in (320,390):
            page=await browser.new_page(viewport={"width":width,"height":740},is_mobile=True,has_touch=True)
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            setup=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
            assert setup.status in (200,409)
            if setup.ok:
                token=(await setup.json())["token"]
            await page.goto(BASE+"#harta")
            await page.locator("[data-track=mate]").first.click()
            assert await page.locator("#orbitMap").count()==1
            before=(await (await page.request.get(BASE+"api/crystals")).json())["balance"]
            await page.locator("#orbitMap").wait_for()
            get_theme=lambda: page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
            assert await get_theme()=="#221622"
            assert await page.locator("#orbitMap .campaign-pin").count()==4
            assert await page.locator("#orbitMap [data-atlas-zone='0']").get_attribute("aria-pressed")=="true"
            assert await page.locator("#orbitMap .campaign-avatar-space").count()==1
            assert await page.locator(".campaign-route").evaluate("(el)=>getComputedStyle(el).animationName")=="campaign-current"
            await page.emulate_media(reduced_motion="reduce")
            assert await page.locator(".campaign-route").evaluate("(el)=>getComputedStyle(el).animationName")=="none"
            avatar=await page.locator("#orbitMap .campaign-avatar").get_attribute("style")
            await page.locator("#orbitMap [data-atlas-zone='3']").tap()
            await page.locator("#orbitMap .campaign-sector:visible").get_by_text("Termină misiunea anterioară",exact=False).wait_for()
            assert await page.locator("#orbitMap .campaign-avatar").get_attribute("style")!=avatar
            assert await page.locator("#orbitMap .campaign-avatar").get_attribute("style")==await page.locator("#orbitMap [data-atlas-zone='3']").get_attribute("style")
            assert await page.locator("#orbitMap [data-atlas-zone='3']").get_attribute("data-region-status")=="locked"
            assert not await page.locator("#orbitMap .campaign-sector:visible [data-map-focus]").count()
            assert await page.locator("#orbitMap .campaign-orbital-card:visible").is_disabled()
            await page.locator("#orbitMap [data-atlas-zone='0']").tap()
            await page.locator("#orbitMap .campaign-sector:visible summary").tap()
            assert await page.locator("#orbitMap .campaign-sector:visible [data-go='f2']").is_disabled()
            assert await page.locator("#orbitMap .campaign-sector:visible li").count()==8
            # Every pin can be tapped at its own center on a narrow phone.
            assert await page.locator('#orbitMap .campaign-pin').evaluate_all("""pins=>{
              const rects=pins.map(p=>p.getBoundingClientRect());
              return rects.every((a,i)=>rects.every((b,j)=>i===j||!((a.x+a.width/2)>b.left&&(a.x+a.width/2)<b.right&&(a.y+a.height/2)>b.top&&(a.y+a.height/2)<b.bottom)));
            }""")
            assert not await page.locator("#orbitMap").get_by_text("10 pe zi").count()
            assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
            if os.environ.get("OLIMP_SHOTS") and width==390:
                await page.evaluate("document.activeElement?.blur();window.scrollTo(0,0)")
                await page.screenshot(path=os.environ["OLIMP_SHOTS"]+"/observator-harta.png",animations="disabled")
            await page.evaluate("location.hash='f2/proba/1'")
            await page.wait_for_url("**/#harta")
            await page.locator('#orbitMap .campaign-sector:visible [data-map-focus]').tap()
            await page.locator('#mathTrail [data-math-section="1"]').first.tap()
            await page.wait_for_url("**/#f1/proba/1")
            await page.locator("#pr0").wait_for()
            assert await get_theme()=="#221622"
            assert await page.locator('[id^="pr"].card').count()==1
            assert await page.locator(".math-rules").count()==1
            assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
            if os.environ.get("OLIMP_SHOTS") and width==390:
                await page.evaluate("document.activeElement?.blur();window.scrollTo(0,0)")
                await page.screenshot(path=os.environ["OLIMP_SHOTS"]+"/observator-proba.png",animations="disabled")
            await page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)")
            await page.locator("#olimpTop").wait_for()
            assert (await page.locator("#olimpBack").bounding_box())["y"]<150
            await page.locator("#olimpTop").tap()
            await page.wait_for_function("window.scrollY===0")
            await page.locator('#mathProbe [data-math-section="2"]').tap()
            await page.locator("#pr1").wait_for()
            assert await page.locator("#pr0").count()==0
            await page.go_back()
            await page.locator("#pr0").wait_for()
            await page.locator("#olimpBack").tap()
            await page.locator("#mathTrail").wait_for()
            await page.locator("#olimpHome").tap()
            await page.locator("#orbitMap").wait_for()
            await page.locator("[data-track=en]").tap()
            await page.locator("#islandMap").wait_for()
            assert await get_theme()=="#101a28"
            await page.locator("#islandMap [data-track=mate]").tap()
            await page.locator("#orbitMap").wait_for()
            assert await get_theme()=="#221622"
            await page.locator("#who").tap()
            await page.locator("[data-profile-route=caiet]").tap()
            await page.wait_for_url("**/#caiet")
            await page.get_by_role("heading",name="📒 Caietul de greșeli").wait_for()
            await page.locator("#olimpBack").tap()
            await page.locator("#orbitMap").wait_for()
            await page.locator("#who").tap()
            assert await page.locator("#profileView").count()==0
            await page.locator("#profileClose").tap()
            await page.locator("#orbitMap [data-atlas-zone='0']").tap()
            assert await page.locator("#orbitMap .campaign-sector:visible li").count()==8
            assert await page.locator('[id^="pr"].card').count()==0
            assert (await (await page.request.get(BASE+"api/crystals")).json())["balance"]==before
            assert not errors,errors[:4]
            await page.close()
        page=await browser.new_page(viewport={"width":390,"height":740},is_mobile=True,has_touch=True)
        await page.goto(BASE+"#f1/proba/1")
        await page.locator("#pr0").wait_for()
        await page.locator("#in_p0o_0").fill("4")
        await page.locator('[data-chk="0:o:0"]').click()
        await page.locator("#p0o_0 .fb.ok").wait_for()
        await page.locator('#pr0 [data-sol="0:a"]').first.click()
        await page.locator("#cOk").click()
        await page.locator("#pr0 .twin input").first.wait_for()
        for j,value in enumerate(("9","10")):
            await page.locator(f"#in_p0t_{j}").fill(value)
            await page.locator(f'[data-chk="0:t:{j}"]').click()
            await page.locator(f"#p0t_{j} .fb.ok").wait_for()
        assert "recuperat" in await page.locator("#pr0 .twin").inner_text()
        assert token
        r=await page.request.put(BASE+"api/settings",headers={"Authorization":"Bearer "+token},data={"unlockAll":True})
        assert r.ok
        await page.goto(BASE)
        await page.reload()
        await page.locator("#orbitMap [data-atlas-zone='2']").tap()
        assert await page.locator('#orbitMap .campaign-orbital-card:visible[data-orbital=grid]').count()==2
        await page.locator('#orbitMap .campaign-orbital-card:visible[data-go="f20"]').tap()
        await page.locator('[data-gc="0"]').wait_for()
        assert await page.locator('[data-gc]').count()==12
        assert await page.locator("#mathTrail").count()==0
        correct=ANS["f20"]["grid"][0]["a"]
        await page.locator(f'[data-g="0:{correct}"]').click()
        await page.locator('[data-gc="0"]').click()
        await page.locator('section.card').first.locator(".sol").wait_for()
        content=await (await page.request.get(BASE+"content.json")).json()
        await page.locator("#olimpHome").tap()
        station="s-"+content["bosses"][0]["id"]
        await page.locator("#orbitMap [data-atlas-zone='1']").tap()
        await page.locator(f'#orbitMap .campaign-orbital-card:visible[data-orbital=boss][data-go="{station}"]').tap()
        await page.get_by_text("Cum se joacă stația",exact=True).wait_for()
        assert await page.locator("#mathTrail").count()==0
        assert "3 ore" in await page.locator(".tbar").inner_text()
        await browser.close()
    print("REZULTAT: Observator la 320/390 px; culori separate; misiuni blocate; probă, geamănă, grilă, stație funcționale")
asyncio.run(main())
