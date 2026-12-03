import asyncio
import os
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); TMP=os.path.join(HERE,'tmp'); os.makedirs(TMP,exist_ok=True)
ICONS=os.path.join(HERE,'..','server','static','icons')+'/'
CHROME=os.environ.get('CHROME')
def svg(scale):
    # scale <1 keeps content inside the maskable safe zone
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
<defs><radialGradient id="bg" cx=".72" cy=".2" r="1"><stop offset="0" stop-color="#4a3bb5"/><stop offset=".55" stop-color="#1e1a5c"/><stop offset="1" stop-color="#120f33"/></radialGradient>
<radialGradient id="sh" cx=".35" cy=".3" r=".8"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#120f33" stop-opacity=".55"/></radialGradient></defs>
<rect width="1024" height="1024" fill="url(#bg)"/>
<g fill="#fff">{''.join(f'<circle cx="{(i*397)%1024}" cy="{(i*251)%1024}" r="{4 if i%5 else 8}" opacity="{.35+(i%4)*.15}"/>' for i in range(34))}</g>
<g transform="translate(512 512) scale({scale}) translate(-512 -512)">
<circle cx="600" cy="420" r="250" fill="#ff9f6e"/><circle cx="600" cy="420" r="250" fill="url(#sh)"/>
<path d="M480 330a120 40 0 0 1 220 0" stroke="#e0713f" stroke-width="26" fill="none" opacity=".6"/>
<ellipse cx="600" cy="440" rx="390" ry="62" fill="none" stroke="#ffd166" stroke-width="26" opacity=".85" transform="rotate(-14 600 440)"/>
<g transform="translate(330 740) rotate(-38) scale(3.4)"><path d="M0-34c10 10 13 26 10 44H-10c-3-18 0-34 10-44z" fill="#f3f1ff"/><circle cy="-8" r="5" fill="#7ad3ff"/>
<path d="M-10 6l-9 12h9zM10 6l9 12h-9z" fill="#ff6b4a"/><path d="M-6 12q6 22 12 0" fill="#ffd166"/></g></g></svg>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}),args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1024,'height':1024})
        for name,sc in [('full',1.0),('mask',0.78)]:
            await pg.set_content(f'<html><body style="margin:0">{svg(sc)}</body></html>')
            await pg.screenshot(path=fTMP+'/icon_{name}.png',omit_background=False)
        await b.close()
asyncio.run(main())
from PIL import Image
full=Image.open(TMP+'/icon_full.png').convert('RGB'); mask=Image.open(TMP+'/icon_mask.png').convert('RGB')
d=ICONS
for s,n in [(180,'apple-touch-icon.png'),(192,'icon-192.png'),(512,'icon-512.png'),(32,'favicon-32.png')]: full.resize((s,s),Image.LANCZOS).save(d+n)
mask.resize((512,512),Image.LANCZOS).save(d+'icon-maskable-512.png')
full.resize((256,256),Image.LANCZOS).save(TMP+'/icon_preview.png')
