import json,sys
P='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/data/ruta_real/'
for i in sys.argv[1:]:
    d=json.load(open(P+i+'.json'));l=[a+b for a,b in d['libre']]
    print(i,'n',d['n'],'fin',d['fin'],'sigue',d.get('sigue'),'angosto',[round(j/8,1) for j,x in enumerate(d['estrecho']) if x],'min',round(min(l),1),'vel',[round(d['pz'][k+24]-d['pz'][k],1) for k in range(0,d['n']-25,24)])
