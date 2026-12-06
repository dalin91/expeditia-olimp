"""Mobile English pilot; uses the ordinary API and a fresh synthetic SQLite database."""
import asyncio, json, os
from pathlib import Path
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8099/")
async def main():
    async with async_playwright() as p:
        browser=await getattr(p,os.environ.get('OLIMP_BROWSER','chromium')).launch()
        for width in (320,390):
            ctx=await browser.new_context(viewport={"width":width,"height":740},is_mobile=True,has_touch=True)
            page=await ctx.new_page()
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
            avatar=page.locator(".campaign-avatar")
            starting=await avatar.get_attribute("style")
            await page.locator("[data-atlas-zone='1']").tap()
            assert await page.locator("#atlas-zone-1").is_visible()
            assert not await page.locator("#atlas-zone-0").is_visible()
            assert await page.locator("[data-atlas-zone='1']").get_attribute("aria-pressed")=="true"
            assert await avatar.get_attribute("style")!=starting
            assert await page.locator("#atlas-zone-1 ol [data-go]").first.is_disabled()
            await page.locator("[data-atlas-zone='0']").tap()
            assert await page.locator("#atlas-zone-0").is_visible()
            if os.environ.get("OLIMP_SHOTS") and width==390:
                await page.evaluate("document.activeElement?.blur();window.scrollTo(0,0)")
                await page.screenshot(path=os.environ["OLIMP_SHOTS"]+"/campanie-harta.png",animations="disabled")
            assert "11 secțiuni" in await page.locator("#islandMap .i-card").first.inner_text()
            assert not await page.locator("#atlas-zone-0 .map-other").evaluate("(el)=>el.open")
            assert not await page.locator("#islandMap").get_by_text("10 pe zi").count()
            await page.locator("#atlas-zone-0 .map-other summary").tap()
            await page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)")
            if await page.evaluate("scrollY>100"):
                await page.locator("#olimpMapTop").wait_for()
                up_box=await page.locator("#olimpMapTop").bounding_box()
                assert 0<up_box["y"]<740 and up_box["height"]>=44
                await page.locator("#olimpMapTop").tap()
                await page.wait_for_function("window.scrollY===0")
            assert not await page.locator("#olimpMapTop").is_visible()
            assert not await page.locator("#olimpBack").is_visible()
            assert await page.locator('#islandMap li [data-go=e2]').is_disabled()
            await page.locator("#islandMap [data-go=e1]").first.click()
            await page.locator("#islandTrail").wait_for()
            assert await page.locator("#islandTrail li").count()==11
            assert await page.locator("#islandTrail li button[disabled]").count()>=9
            assert await page.locator("#islandTrail li button[data-island-section='2']").is_disabled()
            await page.evaluate("location.hash='e1/proba/2'")
            await page.wait_for_url("**/#e1")
            assert await page.locator("#pr1").count()==0
            assert await page.get_by_role("progressbar",name="Secțiuni parcurse").get_attribute("aria-valuemax")=="11"
            assert await page.locator(".campaign-banner .campaign-lantern").evaluate("(el)=>getComputedStyle(el).animationName")=="camp-lantern"
            await page.emulate_media(reduced_motion="reduce")
            assert await page.locator(".campaign-banner .campaign-lantern").evaluate("(el)=>getComputedStyle(el).animationName")=="none"
            assert await page.locator('#app .card[id^="pr"]').count()==0
            await page.locator("#islandTrail li [data-island-section='1']").click()
            await page.wait_for_url("**/#e1/proba/1")
            await page.locator("#pr0").wait_for()
            assert await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")==palette
            assert await page.locator('#app .card[id^="pr"]').count()==1
            assert "Lucrează în ordine" not in await page.locator("#app").inner_text()
            assert await page.locator(".campaign-tip").count()==1
            await page.locator("#pr0 [data-sol]").first.click()
            assert "nu mai aduc cristale" in await page.locator("#cOk").evaluate("(el) => el.parentElement.parentElement.textContent")
            await page.locator("#cNo").click()
            assert not await page.locator(".campaign-clear").count()
            assert await page.locator(".probe-meter i").count()==11
            assert await page.locator(".probe-meter i[data-here]").count()==1
            await page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)")
            await page.locator("#olimpTop").wait_for()
            assert await page.evaluate("scrollY>100")
            for top_control in ("#olimpTop","#olimpBack"):
                box=await page.locator(top_control).bounding_box()
                assert 0<=box["y"]<=740-box["height"] and box["height"]>=44
            await page.locator("#olimpTop").tap()
            await page.wait_for_function("window.scrollY===0")
            await page.wait_for_url("**/#e1/proba/1")
            await page.locator("#pr0").wait_for()
            await page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)")
            await page.locator("#olimpTop").wait_for()
            await page.locator("#olimpBack").tap()
            await page.wait_for_url("**/#e1")
            await page.locator("#islandTrail li [data-island-section='1']").click()
            await page.locator("#pr0").wait_for()
            if os.environ.get("OLIMP_SHOTS") and width==390:
                await page.evaluate("document.activeElement?.blur();window.scrollTo(0,0)")
                await page.screenshot(path=os.environ["OLIMP_SHOTS"]+"/campanie-proba.png",animations="disabled")
            assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"{width}px section"
            await page.wait_for_timeout(1750)
            await page.reload()
            await page.locator("#pr0").wait_for()
            assert await page.locator('#islandProbe [data-island-section="2"]').is_disabled()
            await page.evaluate("location.hash='e1/proba/99'")
            await page.wait_for_url("**/#e1")
            await page.locator("#islandTrail").wait_for()
            await page.locator("#islandTrail li [data-island-section='1']").click()
            await page.locator("#pr0").wait_for()
            await page.locator("#olimpBack").click()
            await page.locator("#islandTrail").wait_for()
            en=(await (await c("english.json")).json())["missions"][0]
            wi,wj=next((x,y) for x,q in enumerate(en["probs"]) for y,t in enumerate(q["parts"]) if t["t"]=="write")
            if width==320:
                assert await page.locator(f"#islandTrail li [data-island-section='{wi+1}']").is_disabled()
            await page.evaluate("""([wi,wj])=>{
                pt(ps(ms('e1'),wi),wj).draft='Draft from the previous release.';
                touch();renderMission('e1');
            }""",[wi,wj])
            await page.locator(f"#islandTrail li [data-island-section='{wi+1}']").click()
            field=page.locator(f'[data-wdraft="{wi}:o:{wj}"]')
            assert not await page.locator(".campaign-tip").count()
            assert "Trimite părintelui" in await page.locator("[data-wsend]").inner_text()
            await field.fill("This draft must survive navigation.")
            await page.reload()
            assert await field.input_value()=="This draft must survive navigation."
            await page.locator("#olimpBack").click()
            await page.locator(f"#islandTrail li [data-island-section='{wi+1}']").click()
            assert await field.input_value()=="This draft must survive navigation."
            await page.locator("#olimpHome").click()
            await page.locator("#islandMap").wait_for()
            for extra in ("ghid/","placement/"):
                other=await page.context.new_page()
                await other.goto(BASE+extra)
                assert await other.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")==palette
                if extra=="ghid/":
                    await other.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)")
                    await other.locator("#guideUp").wait_for()
                    back_box=await other.get_by_role("link",name="Înapoi la joc").bounding_box()
                    assert 0<=back_box["y"]<740
                    await other.locator("#guideUp").tap()
                    await other.wait_for_function("window.scrollY===0")
                await other.close()
            await page.locator("#who").tap()
            assert await page.locator("#modalRoot [data-profile-route=zilnic]").is_visible()
            assert await page.locator("#modalRoot [data-profile-route=caiet]").is_visible()
            if os.environ.get("OLIMP_SHOTS") and width==390:
                await page.screenshot(path=os.environ["OLIMP_SHOTS"]+"/profil-explorator.png",animations="disabled")
            await page.locator("#profileView summary").tap()
            await page.locator("[data-islands=off]").click()
            await page.wait_for_selector("[data-islands=on]")
            assert await page.locator("#islandMap").count()==0
            assert not await page.evaluate("document.documentElement.hasAttribute('data-atlas')")
            assert not await page.locator("#starTot").is_visible()
            assert await page.locator("#who use").get_attribute("href")=="#olimp-explorer-portrait"
            assert "XP" not in await page.locator("#whoRank").inner_text()
            await page.get_by_role("button",name="Profilul exploratorului").tap()
            assert "stele" in await page.locator(".hud-statline").inner_text()
            await page.locator("#profileClose").tap()
            await page.get_by_role("button",name="Zona părintelui").tap()
            await page.locator("#pw").wait_for()
            await page.locator("#pwNo").tap()
            await page.locator(".mis[data-go=e1]").click()
            await page.locator("#pr0").wait_for()
            assert await page.locator("#pr1").count()==0
            assert await page.locator(".classic-lock").is_visible()
            await page.evaluate("location.hash='e1/proba/2'")
            await page.wait_for_url("**/#e1")
            assert await page.locator("#pr1").count()==0
            assert (await (await c("api/crystals")).json())["balance"]==before
            assert not errors, errors[:4]
            await ctx.close()
        page=await browser.new_page(viewport={"width":390,"height":740},is_mobile=True,has_touch=True)
        await page.goto(BASE+"#harta")
        await page.locator("[data-track=en]").click()
        await page.locator("[data-islands=on]").click()
        await page.locator("#atlas-zone-0 [data-map-focus][data-go=e1]").click()
        await page.locator("#islandTrail li [data-island-section='1']").click()
        answers=json.loads((Path(__file__).resolve().parents[1]/"server/english_answers.json").read_text())["e1"]["probs"][0]["parts"]
        for j,q in enumerate(answers):
            if q["t"]=="mc":
                await page.locator(f'[data-pick="0:o:{j}"][data-v={json.dumps(q["v"])}]').click()
            else:
                await page.locator(f"#in_p0o_{j}").fill(q["v"][0])
                await page.locator(f'[data-chk="0:o:{j}"]').click()
            await page.locator(f"#p0o_{j} .fb.ok").wait_for()
        await page.locator(".campaign-clear[data-new]").wait_for()
        assert await page.locator(".probe-meter i[data-here][data-cleared]").count()==1
        await page.locator('#islandProbe [data-island-section="2"]').click()
        await page.locator("#pr1").wait_for()
        assert await page.locator("#pr0").count()==0
        assert await page.locator('#islandProbe [data-island-section="3"]').is_disabled()
        await page.locator('#islandProbe [data-island-section="1"]').click()
        await page.locator(".campaign-clear").wait_for()
        await page.emulate_media(reduced_motion="reduce")
        assert await page.locator(".campaign-clear").evaluate("(el)=>getComputedStyle(el).animationName")=="none"
        await page.reload()
        await page.locator(".campaign-clear").wait_for()
        assert not await page.locator(".campaign-clear[data-new]").count()
        await page.evaluate("""() => {
            const region=atlasRegions(-1)[0];
            region.missions.forEach(({n})=>Object.assign(ms(n.key),{done:true,gold:3,silver:2}));
            campaignCelebrate(region.missions.at(-1).n);
        }""")
        await page.locator(".campaign-win").wait_for()
        assert "Ținut cucerit!" in await page.locator(".campaign-win").inner_text()
        assert "3 stele aurii · 2 argintii" in await page.locator(".campaign-win").inner_text()
        assert await page.locator(".campaign-win svg").evaluate("(el)=>getComputedStyle(el).animationName")=="none"
        if os.environ.get("OLIMP_SHOTS"):
            await page.screenshot(path=os.environ["OLIMP_SHOTS"]+"/campanie-steag.png",animations="disabled")
        await page.locator("#cel").click()
        await page.locator(".campaign-zone[data-state=done]").wait_for()
        assert "1 din 4" in await page.locator(".atlas-hud").inner_text()
        await page.close()
        await browser.close()
    print("REZULTAT: 320 and 390 px, English map → route → one exercise, deep link, Back, locked mission and score unchanged")
asyncio.run(main())
