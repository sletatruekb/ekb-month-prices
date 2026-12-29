import json,asyncio,sys
from col import JS
from playwright.async_api import async_playwright
async def main():
    d=json.load(open('dest.json')); log=[]
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); cx=await b.new_context(viewport={'width':1280,'height':900},locale='ru-RU',timezone_id='Asia/Yekaterinburg'); p=await cx.new_page()
        p.on('request',lambda r: log.append(r.url[:600]+' '+(r.post_data or '')[:600]) if 'sletat' in r.url and r.resource_type in('fetch','xhr','script') and not r.url.endswith('.js') else None)
        await p.goto(d['eg']['months']['11'],timeout=90000,wait_until='domcontentloaded')
        for i in range(12):
            await asyncio.sleep(8); await p.mouse.wheel(0,300)
        r=await p.evaluate(JS); print('RESULT',r['found'],r['price'])
        print('SETTINGS',await p.evaluate("[...document.querySelectorAll('[data-sletat-module7]')].map(e=>e.getAttribute('data-settings')+' '+e.getAttribute('data-config-id'))"))
        for u in list(dict.fromkeys(log))[:25]: print('REQ',u)
        await b.close()
asyncio.run(main())
