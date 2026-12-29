import json,asyncio,re,sys
from playwright.async_api import async_playwright
JS="""()=>{const all=[];const walk=r=>{for(const e of r.querySelectorAll('*')){if(e.shadowRoot){all.push(e.shadowRoot);walk(e.shadowRoot)}}};walk(document);
let t=all.map(r=>[...r.children].map(c=>c.innerText||'').join(' ')).join(' ');let price=null;
for(const r of all){for(const e of r.querySelectorAll('*')){const s=(e.innerText||'').trim();if(/^от\\s*\\d[\\d\\s]+₽$/.test(s)&&e.getClientRects().length){price=parseInt(s.replace(/\\D/g,''));break}}if(price)break}
return {searching:/Ищем/.test(t),found:(t.match(/Найдено\\s*([\\d\\s]+)тур/)||[])[1]||null,price,tail:t.replace(/\\s+/g,' ').slice(0,300)}}"""
async def one(ctx,key,m,u,res,sem):
    async with sem:
        for attempt in range(2):
            p=await ctx.new_page(); ok=0; r={}
            try:
                await p.goto(u,timeout=90000,wait_until='domcontentloaded')
                for i in range(20):
                    await asyncio.sleep(8)
                    if i%2==0: await p.mouse.wheel(0,500)
                    r=await p.evaluate(JS)
                    ok=ok+1 if (r['found'] and not r['searching'] and r['price']) else 0
                    if ok>=2: break
            except Exception as e: r={'err':str(e)[:100]}
            await p.close()
            if ok>=2: break
        res.setdefault(key,{})[m]={'price':r.get('price') if ok>=2 else None,'r':r}
        print(key,m,res[key][m]['price'],r.get('found'),'' if ok>=2 else r,flush=True)
        json.dump(res,open('col.json','w'),ensure_ascii=False)
async def main():
    d=json.load(open('dest.json')); keys=sys.argv[1:]
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); ctx=await b.new_context(viewport={'width':1280,'height':900},locale='ru-RU',timezone_id='Asia/Yekaterinburg')
        import os
        res=json.load(open('col.json')) if os.path.exists('col.json') else {}
        res={k:{int(m):v for m,v in x.items()} for k,x in res.items()}; sem=asyncio.Semaphore(4)
        await asyncio.gather(*[one(ctx,k,int(m),u,res,sem) for k in keys for m,u in d[k]['months'].items() if not res.get(k,{}).get(int(m),{}).get('price')])
        await b.close()
asyncio.run(main())
