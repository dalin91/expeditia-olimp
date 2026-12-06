"""Parent hub and per-probe scoring adjustments on a fresh synthetic instance."""
import asyncio, os
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8098/")
async def main():
    async with async_playwright() as pw:
        engine=os.environ.get("OLIMP_BROWSER","chromium")
        browser=await getattr(pw,engine).launch()
        ctx=await browser.new_context(viewport={"width":320,"height":740},is_mobile=True,has_touch=True)
        page=await ctx.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        setup=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
        assert setup.ok
        token=(await setup.json())["token"]
        auth={"Authorization":"Bearer "+token}
        assert (await page.request.get(BASE+"api/probe-awards")).status==401
        en=(await (await page.request.get(BASE+"english.json")).json())["missions"][0]
        pi,j=next((i,k) for i,p in enumerate(en["probs"]) for k,q in enumerate(p["parts"]) if q["t"]=="write")
        proof={"key":"e1","pi":pi,"sc":"o","j":j,"text":"I liked exploring the island and wrote a story about it. "*12}
        r=await page.request.post(BASE+"api/proof",data=proof);assert r.ok,await r.text()
        r=await page.request.post(BASE+"api/check",data={"key":"f1","pi":0,"sc":"o","j":0,"val":"4"})
        assert (await r.json())["ok"]
        await page.goto(BASE+"#harta")
        await page.locator("#btnParent").tap()
        await page.locator("#pw").fill("fixture-password")
        await page.locator("#pwOk").tap()
        await page.wait_for_url("**/#parinte")
        await page.locator("#proofsList .review-item[open] textarea").wait_for()
        assert await page.locator("#parentQueueCount").inner_text()=="1"
        assert not await page.locator("#awardForm").is_visible()
        assert not await page.locator("#repPar").is_visible()
        assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
        await page.locator(f"#pf0note").fill("Good structure. Revise your punctuation.")
        await page.locator('[data-grade="0:3"]').tap()
        await page.locator("#tOk").tap()
        await page.get_by_text("Nu ai nimic de evaluat acum.",exact=True).wait_for()
        proof_result=(await (await page.request.get(BASE+"api/proofs",headers=auth)).json())["proofs"][0]
        assert proof_result["grade"]==3 and proof_result["note"]=="Good structure. Revise your punctuation."
        await page.locator('[data-parent-tab="progress"]').tap()
        await page.get_by_role('heading',name="Progres și rapoarte").wait_for()
        await page.locator('#repPar details').first.wait_for()
        await page.locator('.report-numbers dd').first.wait_for()
        assert await page.locator('.report-numbers dd').count()==3
        assert not await page.locator('#misTab').is_visible()
        assert not await page.locator('#wSave').is_visible()
        assert await page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
        assert await page.locator('#repPar details[open]').count()==0
        await page.locator('#repPar details summary').first.tap()
        assert await page.locator('#repPar details[open]').count()==1
        await page.locator('#missionReport summary').tap()
        await page.locator('#misTab table').wait_for()
        assert await page.locator('#misTab tr').count()<10
        await page.locator('#weekPar details summary').tap()
        assert await page.locator('#wSave').is_visible()
        original=(await (await page.request.get(BASE+"api/week")).json())["settings"]["mate"]
        await page.locator('#wM').fill(str(original+1))
        async with page.expect_response(lambda r:r.url.endswith('/api/week/settings') and r.request.method=='POST') as info:
            await page.locator('#wSave').tap()
        assert (await info.value).ok
        await page.wait_for_function("(goal)=>document.querySelector('.report-numbers dd')?.textContent.endsWith('/'+goal)",arg=original+1)
        assert await page.locator('#wSave').is_visible()
        await page.locator('#tOk').tap()
        await page.locator('[data-parent-tab="awards"]').tap()
        await page.locator("#awardSave").wait_for()
        await page.select_option("#awardMission","f1")
        await page.select_option("#awardProbe","0")
        await page.wait_for_function("document.querySelector('#awardSave')?.disabled===false")
        baseline=(await (await page.request.get(BASE+"api/crystals")).json())["balance"]
        await page.locator("#awardStars").fill("3")
        await page.locator("#awardCrystal").fill("2,50")
        await page.locator("#awardSave").tap()
        await page.locator("#cOk").tap()
        await page.get_by_text("Punctaj salvat.",exact=True).wait_for()
        r=(await (await page.request.get(BASE+"api/state")).json())
        assert r["probeStars"]["f1:0"]==3
        assert r["progress"]["m"]["f1"]["p"]["0"]["parts"]["0"]["ok"] is True
        awards=(await (await page.request.get(BASE+"api/probe-awards",headers=auth)).json())
        assert awards["totals"]["f1:0"]==1,awards
        assert awards["overrides"]["f1:0"]["crystals"]==2.5
        after=(await (await page.request.get(BASE+"api/crystals")).json())["balance"]
        assert abs(after-baseline-1.5)<.001,(baseline,after)
        child=await browser.new_page(viewport={"width":390,"height":740},is_mobile=True,has_touch=True)
        await child.goto(BASE+f"#e1/proba/{pi+1}")
        await child.get_by_text("Good structure. Revise your punctuation.",exact=False).wait_for()
        await child.goto(BASE+"#f1/proba/1")
        await child.locator("#pr0 .sg").wait_for()
        assert await child.locator("#pr0 .sg").inner_text()=="★★★"
        assert await child.locator("#p0o_0 .fb.ok").is_visible()
        await child.close()
        await page.locator("#awardStars").fill("")
        await page.locator("#awardCrystal").fill("")
        await page.locator("#awardSave").tap()
        await page.locator("#cOk").tap()
        await page.wait_for_function("!document.querySelector('#awardSave')?.disabled")
        r=(await (await page.request.get(BASE+"api/state")).json())
        assert "f1:0" not in r["probeStars"]
        after=(await (await page.request.get(BASE+"api/crystals")).json())["balance"]
        assert abs(after-baseline)<.001,(baseline,after)
        assert not errors,errors[:5]
        print(f"REZULTAT {engine}: queue, feedback, corrected stars and crystals, undo to automatic, unchanged answers")
        await browser.close()
asyncio.run(main())
