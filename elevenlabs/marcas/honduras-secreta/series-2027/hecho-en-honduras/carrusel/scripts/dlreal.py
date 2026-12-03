# descarga fotos reales elegidas: python3 dlreal.py key idx name
import json,sys,urllib.request,time
UA={'User-Agent':'CarouselResearch/1.0 (educational project)'}
d=json.load(open('wm.json')); meta=json.load(open('real/meta.json')) if __import__('os').path.exists('real/meta.json') else {}
for a in sys.argv[1:]:
    k,i,n=a.split(':'); r=d[k][int(i)]
    for t in range(6):
        try:
            b=urllib.request.urlopen(urllib.request.Request(r['thumb'],headers=UA),timeout=60).read(); open(f'real/{n}.jpg','wb').write(b); break
        except Exception as e: print('retry',n,e); time.sleep(15*(t+1))
    meta[n]=dict(title=r['title'],lic=r['lic'],artist=r['artist'],page=r['page']); print(n,len(b))
    time.sleep(5)
json.dump(meta,open('real/meta.json','w'),ensure_ascii=False,indent=1)
