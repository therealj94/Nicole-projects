# pone `sigue` donde el siguiente tramo ya existe y empalma; rapidos > piedras no: es un corte con cinematica
import json,os,sys
B='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/data/ruta_real/'
O=['cop_calle','cop_parque','cop_girasoles','cop_cafetal','cop_termales','cop_vado','cop_vuelo','cop_tunel','cop_plaza']
I='indice_copan.json'
if 'mos' in sys.argv:I='indice_mosquitia.json';O=['mos_rio','mos_garganta','mos_rapidos','mos_petroglifos','mos_copas','mos_noche','mos_sabana','mos_barra','mos_laguna','mos_casa']
import fcntl;_k=open('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/ruta/copan/lugares/real/scripts/publica.py');fcntl.flock(_k,2)  # un equipo a la vez
J=json.load(open(B+I));T={t['id']:t for t in J['tramos']}
for a,b in zip(O,O[1:]):
    if a in T:
        s=[{'id':b}] if b in T and a!='mos_rapidos' else [];T[a]['sigue']=s;D=json.load(open(B+a+'.json'));D['sigue']=s;json.dump(D,open(B+a+'.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(J,open(B+I,'w'),ensure_ascii=False,indent=1);print({k:t['sigue'] for k,t in T.items()})
