# pone `sigue` donde el siguiente tramo ya existe y empalma
import json,os,sys
B='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/data/ruta_real/'
O=['cop_calle','cop_parque','cop_girasoles','cop_cafetal','cop_termales','cop_vado','cop_vuelo','cop_tunel','cop_plaza']
J=json.load(open(B+'indice_copan.json'));T={t['id']:t for t in J['tramos']}
for a,b in zip(O,O[1:]):
    if a in T:
        s=[{'id':b}] if b in T else [];T[a]['sigue']=s;D=json.load(open(B+a+'.json'));D['sigue']=s;json.dump(D,open(B+a+'.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(J,open(B+'indice_copan.json','w'),ensure_ascii=False,indent=1);print({k:t['sigue'] for k,t in T.items()})
