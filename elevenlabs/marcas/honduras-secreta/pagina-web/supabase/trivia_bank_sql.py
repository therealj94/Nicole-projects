# Genera 13_trivia_banco.sql a partir de trivia_bank_a/b/c/d.py (fuente: G/M/E o una URL) (python3 trivia_bank_sql.py)
import importlib.util as u, json, os
here=os.path.dirname(os.path.abspath(__file__))
SRC={'G':'colmillin-ia/datos_generales.md','M':'colmillin-ia/mas_destinos_fiestas_historia.md','E':'colmillin-ia/conocimiento_episodios.md'}
rows=[]
for f in 'abcd':
    s=u.spec_from_file_location('m',os.path.join(here,f'trivia_bank_{f}.py'));m=u.module_from_spec(s);s.loader.exec_module(m);rows+=m.Q
qs=lambda v:"'"+str(v).replace("'","''")+"'"
seen=set();out=['-- Banco de trivia verificado (generado por trivia_bank_sql.py). Respuesta correcta = primer elemento de o_es/o_en; nunca se expone tal cual.',
 'truncate public.game_trivia restart identity cascade;','insert into public.game_trivia (cat, diff, q_es, q_en, o_es, o_en, exp_es, exp_en, src) values']
vals=[]
for c,d,src,qe,qn,oe,on,ee,en in rows:
    assert qe not in seen,qe;seen.add(qe)
    vals.append(f"({qs(c)},{d},{qs(qe)},{qs(qn)},{qs(json.dumps(oe,ensure_ascii=False))}::jsonb,{qs(json.dumps(on or oe,ensure_ascii=False))}::jsonb,{qs(ee)},{qs(en)},{qs(SRC.get(src,src))})")
out.append(',\n'.join(vals)+';')
open(os.path.join(here,'13_trivia_banco.sql'),'w').write('\n'.join(out)+'\n')
from collections import Counter
print(len(rows),Counter(r[0] for r in rows),Counter(r[1] for r in rows))
