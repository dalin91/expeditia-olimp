"""Walk every published probe and the key application screens on isolated data (no real progress)."""
import asyncio, json, os
from collections import Counter
from urllib.parse import urljoin, urlsplit
from playwright.async_api import async_playwright

BASE = os.environ.get("OLIMP_URL", "http://127.0.0.1:8096/")
WIDTHS = (320, 390, 1280)
LAYOUT = """() => {
  const page=document.documentElement;
  const w=page.clientWidth,app=document.querySelector('#app')||document.body;
  const problems=[];
  if(page.scrollWidth>w+1)problems.push('document width '+page.scrollWidth+'/'+w);
  for(const x of app.querySelectorAll('button:not([hidden]),input:not([type=hidden]):not([type=file]),textarea,select,iframe')){
    const r=x.getBoundingClientRect();
    if(r.width&&r.height&&x.checkVisibility?.({checkVisibilityCSS:true})!==false&&(r.right>w+2||r.left< -2)){
      problems.push((x.id||x.getAttribute('data-play')||x.textContent.trim().slice(0,32)||x.tagName)+':'+Math.round(r.left)+'..'+Math.round(r.right));
    }
  }
  return problems.slice(0,8);
}"""

async def main():
    async with async_playwright() as pw:
        engine=os.environ.get("OLIMP_BROWSER","chromium")
        browser=await getattr(pw,engine).launch()
        ctx=await browser.new_context(viewport={"width":320,"height":740},is_mobile=True,has_touch=True,reduced_motion="reduce",service_workers="block")
        page=await ctx.new_page()
        page.set_default_timeout(5000)
        failures=[]
        errors=[]
        page.on("pageerror",lambda e: errors.append((urlsplit(page.url).fragment,str(e))))
        await page.goto(BASE)
        await page.locator('#sGo').click()
        await page.locator('#sE').get_by_text('Scrie numele copilului.',exact=True).wait_for()
        await page.locator('#sn').fill('Explorator de test')
        await page.locator('#sp1').fill('fixture-password')
        await page.locator('#sp2').fill('fixture-password')
        await page.locator('#sGo').click()
        await page.locator('#orbitMap').wait_for()
        await page.locator('#tOk').click()
        # Real locks are checked before the synthetic unlock-all phase.
        await page.evaluate("location.hash='f2/proba/1'")
        await page.wait_for_url("**/#harta")
        await page.evaluate("location.hash='e1/proba/3'")
        await page.wait_for_url("**/#e1")
        await page.locator('#islandTrail [data-island-section="3"]:disabled').wait_for()
        auth=await page.request.post(BASE+"api/login",data={"password":"fixture-password"})
        token=(await auth.json())["token"]
        assert (await page.request.put(BASE+"api/settings",headers={"Authorization":"Bearer "+token},data={"unlockAll":True})).ok
        content=await (await page.request.get(BASE+'content.json')).json()
        english=await (await page.request.get(BASE+'english.json')).json()
        nodes=[]
        for pl in content['planets']:
            for nr in pl['fise']:
                f=content['fise'][str(nr)]
                nodes.append(dict(key=f'f{nr}',type='grid' if f.get('grid') else 'mis',en=False,parts=f.get('probs',[])))
                for b in content['bosses']:
                    if b['after']==nr:
                        nodes.append(dict(key='s-'+b['id'],type='boss',en=False,parts=b['probs']))
        nodes += [dict(key='e'+str(m['nr']),type='mis',en=True,parts=m['probs']) for m in english['missions']]
        # The real browser gate stays enabled. Only the fixture boot response is
        # seeded with "already started" English sections for this layout walk.
        async def state(route):
            res=await route.fetch()
            d=await res.json()
            d['settings']['unlockAll']=True
            for n in nodes:
                if n['en']:d['progress']['m'][n['key']]={'p':{str(i):{'h':1,'parts':{}} for i in range(len(n['parts']))}}
            await route.fulfill(response=res,json=d)
        await page.route('**/api/state',state)
        await page.goto(BASE+'#harta')
        await page.reload()
        await page.locator('#orbitMap,#islandMap').wait_for(timeout=15000)
        counts=Counter()
        media=set()

        async def layout(tag, widths=(320,)):
            for width in widths:
                if page.viewport_size["width"]!=width:
                    await page.set_viewport_size({"width":width,"height":740})
                bad=await page.evaluate(LAYOUT)
                if bad: failures.append((tag,width,bad))
            if page.viewport_size["width"]!=320:
                await page.set_viewport_size({"width":320,"height":740})

        async def go(route,selector):
            await page.evaluate("""h=>location.hash==='#'+h?null:new Promise(resolve=>{
              addEventListener('hashchange',()=>requestAnimationFrame(resolve),{once:true});location.hash=h;setTimeout(resolve,300)
            })""",route)
            try:
                await page.locator(selector).first.wait_for(timeout=9000)
            except Exception:
                print('ROUTE FAILURE',route,page.url,errors, (await page.locator('body').inner_text())[:440],flush=True)
                raise

        async def probe(key,pi,parts):
            card=page.locator(f'#pr{pi}')
            assert await card.locator(f'.part[id^="p{pi}o_"]').count()==len(parts),(key,pi)
            for j,part in enumerate(parts):
                x=card.locator(f'#p{pi}o_{j}')
                assert await x.locator('button,input,textarea,.read-text,.stmt').count() or part['t']=='read',(key,pi,j,part['t'])
                counts[part['t']]+=1
                for attr in ('audio','demo','img'):
                    src=part.get(attr)
                    if isinstance(src,str) and src.startswith(('audio/','img/','/audio/','/img/')):media.add(src)
            counts['english' if key.startswith('e') else 'math']+=1

        for idx,n in enumerate(nodes):
            key=n['key']
            if n['type']=='grid':
                await go(key,'[data-gc]')
                assert await page.locator('[data-gc]').count()==12
                await layout(key); counts['grid']+=1
                continue
            if n['type']=='boss':
                await go(key,'#pr0')
                for i,p in enumerate(n['parts']):
                    await probe(key,i,p['parts'])
                await layout(key); counts['simulations']+=1
                continue
            await go(key,'#islandTrail' if n['en'] else '#mathTrail')
            assert await page.locator('#islandTrail li' if n['en'] else '#mathTrail li').count()==len(n['parts'])
            await layout(key)
            for i,p in enumerate(n['parts']):
                await go(f'{key}/proba/{i+1}',f'#pr{i}')
                assert await page.locator('section.card[id^=pr]').count()==1
                await probe(key,i,p['parts'])
                if p.get('audio') and str(p['audio']).startswith(('audio/','/audio/')):media.add(p['audio'])
                await layout(f'{key}/proba/{i+1}')
            if idx%9==8:print(engine,"missions",idx+1,"/",len(nodes),flush=True)

        print(engine,'all missions:',json.dumps(counts),'layout findings so far:',failures,flush=True)
        await go('harta','#islandMap')
        await layout('english-map',WIDTHS)
        for screen,marker in (('harta','#islandMap'),('gramatica','#vq'),('zilnic','#app h2'),('caiet','#app h2')):
            await go(screen,marker)
            if screen=='gramatica':
                await page.locator('#vq').fill('go')
                assert await page.locator('.vtab tr[data-v]:visible').count()>0
            if screen in ('zilnic','caiet'):assert screen=='zilnic' and '10 pe zi' in await page.locator('#app h2').inner_text() or screen=='caiet' and 'Caietul' in await page.locator('#app h2').inner_text()
            await layout(screen,WIDTHS)
        await go('harta','#islandMap')
        await page.locator('[data-track=mate]').click()
        await layout('math-map',WIDTHS)
        await page.locator('#who').click()
        await page.locator('#profileClose').wait_for()
        await layout('profile')
        await page.locator('#profileClose').click()
        await page.locator('#cryBtn').click()
        await page.locator('#cOkc').wait_for()
        await layout('crystals')
        await page.locator('#cOkc').click()
        await page.locator('#btnParent').click()
        await page.locator('.parent-nav').wait_for()
        for panel in ('queue','awards','progress','more'):
            await page.locator(f'[data-parent-tab={panel}]').click()
            await page.locator(f'[data-parent-panel={panel}]').wait_for()
            if panel=='progress':
                await page.locator('.report-numbers').wait_for()
                for summary in await page.locator('.parent-report summary').all():
                    await summary.click()
            if panel=='more':
                for summary in await page.locator('[data-parent-panel=more] .parent-drawer>summary').all():
                    await summary.click()
            await layout('parent-'+panel,WIDTHS)
        await page.goto(BASE+'placement/')
        await page.locator('#go').wait_for()
        await layout('placement',WIDTHS)
        for src in sorted(media):
            res=await page.request.get(urljoin(BASE,src))
            if not res.ok or 'text/html' in res.headers.get('content-type',''):
                failures.append(('media',src,res.status))
        print(engine,"COUNTS",json.dumps(counts),"MEDIA",len(media),flush=True)
        for f in failures: print("LAYOUT",f,flush=True)
        print("PAGE ERRORS",errors,flush=True)
        assert not errors and not failures,f"{len(failures)} layout/media faults, {len(errors)} script errors"
        await browser.close()

if __name__=="__main__":
    asyncio.run(main())
