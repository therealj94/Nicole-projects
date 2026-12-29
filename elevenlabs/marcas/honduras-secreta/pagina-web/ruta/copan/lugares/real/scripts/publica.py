# publica.py carpeta id nombre [sigue]  : codifica a/b, copia datos y rehace indice_copan.json
import sys,subprocess,os,json,shutil
c,i,n=sys.argv[1:4];sg=sys.argv[4] if len(sys.argv)>4 else '';A=os.path.dirname(os.path.abspath(__file__));B=os.path.abspath(A+'/../../../../../borrador');os.makedirs(B+'/data/ruta_real',exist_ok=True)
os.chdir(c);ps=[subprocess.Popen(['python3',A+'/video.py',f'{B}/vid/ruta_real/{i}_{q}.mp4',w,k]) for q,w,k in(('a','864','3900'),('b','540','1400'))];assert all(p.wait()==0 for p in ps)
D=json.load(open('datos.json'));D['fin']=round((D['n']-1)/24-.1-json.load(open('cfg.json')).get('corta',0),3);D['sigue']=[{'id':sg}] if sg else [];json.dump(D,open(f'{B}/data/ruta_real/{i}.json','w'),ensure_ascii=False,separators=(',',':'))
f=B+'/data/ruta_real/indice_copan.json';J=json.load(open(f)) if os.path.exists(f) else {'lugar':'copan','tramos':[]}
O=['cop_calle','cop_parque','cop_girasoles','cop_cafetal','cop_termales','cop_vado','cop_vuelo','cop_tunel','cop_plaza','cop_regreso']
v={q:f'vid/ruta_real/{i}_{q}.mp4' for q in 'ab'};J['tramos']=sorted([t for t in J['tramos'] if t['id']!=i]+[dict(id=i,nombre=n,json=f'data/ruta_real/{i}.json',video=v,peso={q:os.path.getsize(B+'/'+v[q]) for q in v},sigue=D['sigue'])],key=lambda t:O.index(t['id']))
json.dump(J,open(f,'w'),ensure_ascii=False,indent=1);print(J['tramos'])
