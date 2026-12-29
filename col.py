import json,asyncio,re,sys
from playwright.async_api import async_playwright
JS="""()=>{const all=[];const walk=r=>{for(const e of r.querySelectorAll('*')){if(e.shadowRoot){all.push(e.shadowRoot);walk(e.shadowRoot)}}};walk(document);
let t=all.map(r=>[...r.children].map(c=>c.innerText||'').join(' ')).join(' ');let price=null;
for(const r of all){for(const e of r.querySelectorAll('*')){const s=(e.innerText||'').trim();if(/^от\\s*\\d[\\d\\s]+₽$/.test(s)&&e.getClientRects().length){price=parseInt(s.replace(/\\D/g,''));break}}if(price)break}
return {searching:/Ищем/.test(t),found:(t.match(/Найдено\\s*([\\d\\s]+)тур/)||[])[1]||null,price,tail:t.replace(/\\s+/g,' ').slice(0,300)}}"""
async def one(b,key,m,u,res,sem):
    async with sem:
        for attempt in range(2):
            ctx=await b.new_context(viewport={'width':1280,'height':900},locale='ru-RU',timezone_id='Asia/Yekaterinburg')
            p=await ctx.new_page(); ok=0; r={}; q=[]; last=None
            def grab(x):
                if '/tours-searcher/search/create' in x.url:
                    try: q.append(json.loads(x.post_data)['searchParams'])
                    except Exception: pass
            p.on('request',grab)
            try:
                await p.goto(u,timeout=90000,wait_until='domcontentloaded')
                for i in range(30):
                    await asyncio.sleep(8)
                    if i%2==0: await p.mouse.wheel(0,500)
                    r=await p.evaluate(JS); cur=(r['found'],r['price'])
                    ok=ok+1 if (r['found'] and not r['searching'] and r['price'] and cur==last) else 0
                    last=cur
                    if ok>=4 and i>=7: break
            except Exception as e: r={'err':str(e)[:100]}
            await ctx.close()
            s=q[-1] if q else {}
            good=s.get('cityFromId')==1265 and int(str(s.get('checkIn',{}).get('min','0000-00'))[5:7] or 0)==m and s.get('adultsCount')==2
            if ok>=4 and good: break
        price=r.get('price') if (ok>=4 and good) else None
        res.setdefault(key,{})[m]={'price':price,'r':r,'q':{k:s.get(k) for k in ('cityFromId','checkIn','nights','adultsCount')}}
        print(key,m,price,str(r.get('found')).strip(),'' if price else (good,ok,s.get('checkIn')),flush=True)
        json.dump(res,open('col.json','w'),ensure_ascii=False)
async def main():
    d=json.load(open('dest.json')); keys=sys.argv[1:]
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        import os
        res=json.load(open('col.json')) if os.path.exists('col.json') else {}
        res={k:{int(m):v for m,v in x.items()} for k,x in res.items()}; sem=asyncio.Semaphore(3)
        await asyncio.gather(*[one(b,k,int(m),u,res,sem) for k in keys for m,u in d[k]['months'].items() if not res.get(k,{}).get(int(m),{}).get('price')])
        await b.close()
asyncio.run(main())
