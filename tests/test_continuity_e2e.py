"""Regression: the parent can play an entire sample through recurrent refreshes."""
import asyncio, io, os, wave
from playwright.async_api import async_playwright

BASE=os.environ.get("OLIMP_URL","http://127.0.0.1:8099/")
def audio():
    b=io.BytesIO()
    with wave.open(b,"wb") as w:
        w.setparams((1,2,8000,0,"NONE","not compressed"))
        w.writeframes(b"\0" * (60*8000*2))
    return b.getvalue()

async def main():
    async with async_playwright() as p:
        browser=await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        page=await browser.new_page()
        setup=await page.request.post(BASE+"api/setup",data={"password":"fixture-password","name":"Fixture"})
        assert setup.ok
        token=(await setup.json())["token"]
        await page.add_init_script(f"""sessionStorage.setItem('olimp-parent-token', '{token}');
            const old=window.setInterval.bind(window);
            window.setInterval=(cb,ms,...a)=>old(cb,ms===20000?250:ms,...a);""")
        counter=0
        async def proofs(route):
            nonlocal counter
            counter+=1
            await route.fulfill(json={"proofs":[{"key":"e1","pi":0,"sc":"o","j":0,"submitted":1,
                "kind":"speak","mission":"Synthetic sample","q":"Test","transcript":"Variant "+str(counter)}]})
        await page.route("**/api/proofs",proofs)
        blob=audio()
        await page.route("**/api/recording?*",lambda r:r.fulfill(body=blob,content_type="audio/wav"))
        await page.goto(BASE+"#parinte")
        await page.locator("#proofsList audio").wait_for()
        await page.evaluate("""async () => {
            const a=document.querySelector('#proofsList audio'); window.sample=a;
            a.playbackRate=8; await a.play();
        }""")
        await page.wait_for_function("window.sample.currentTime > 55",timeout=17000)
        assert await page.evaluate("window.sample === document.querySelector('#proofsList audio')")
        assert await page.evaluate("window.sample.duration === 60")
        await page.wait_for_function("window.sample.ended",timeout=6000)
        await page.wait_for_function("window.sample !== document.querySelector('#proofsList audio')",timeout=5000)
        print("REZULTAT: 60 sec audio; same player during refresh; refresh resumed after end")
        await browser.close()

asyncio.run(main())
