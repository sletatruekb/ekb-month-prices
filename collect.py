# Собирает цены по месяцам из модуля Слетать.ру и обновляет prices.json. Мальдивы не сохраняются, если модуль отдаёт одну и ту же цену на все месяцы.
import json, os, statistics, subprocess, sys, time
ids = {'th':647,'tr':528,'vn':684,'eg':754,'lk':747,'ae':1195,'ab':1203,'goa':3061,'hn':739,'so':1105,'mv':732,'tn':1150}
keys = sys.argv[1:] or list(ids)
if os.path.exists('col.json'): os.remove('col.json')
subprocess.run(['python3', 'col.py', *keys], check=True)
d = json.load(open('col.json'))
out = json.load(open('prices.json')) if os.path.exists('prices.json') else {}
got = 0
for k in keys:
    v = {int(m): x.get('price') for m, x in d.get(k, {}).items() if x.get('price')}
    if not v: print(k, 'нет цен'); continue
    med = statistics.median(v.values())
    p = {str(m): a for m, a in sorted(v.items()) if a <= 2.5 * med}
    if k=='mv' and len(p)>2 and len(set(p.values()))<3: print(k,'модуль отдаёт одну цену, не сохраняем',p); continue
    out[str(ids[k])] = {'at': int(time.time()), 'p': p}; got += len(p)
    print(k, len(p), 'цен')
json.dump(out, open('prices.json', 'w'))
print('всего', got)
sys.exit(0 if got else 1)
