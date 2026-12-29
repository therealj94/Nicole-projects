"""Colmillín de siempre (misma malla y texturas de ruta/m3d/colmillin.py, sin tocarlo) con las animaciones de Copán."""
from base import *
import runpy, io, contextlib, ast, colmillin_anim
import manejo_anim as MA
orig = colmillin_anim.clips
def nuevas(rig): colmillin_anim.clips = orig; r = MA.clips_moto(rig); colmillin_anim.clips = nuevas; return r
colmillin_anim.clips = nuevas; b = io.StringIO()
with contextlib.redirect_stdout(b): runpy.run_path(K+'/colmillin.py', run_name='__main__')
d = ast.literal_eval(b.getvalue().strip().splitlines()[-1]); envuelve(OUT, 'colmillin_copan', MA.ESC); d['size'] = [round(x*MA.ESC, 2) for x in d['size']]
d['nota'] = 'Colgar del hueso asiento de cop_mototaxi en (0,0,0); ya trae escala .85, no escalar. En bucle: manejar 3.0, curva_izq/der 1.0, derrape_izq/der 1.0 (llevan el manubrio al mismo giro que el clip del mismo nombre del mototaxi: usar el mismo peso en los dos). Una vez y vuelven a manejar: espejo 2.2, bocina 1.0, festeja 1.8, susto 1.5, choque 1.1, salto 1.2, sombrero 2.0. despega 1.9: sale por el lado izquierdo y termina en fly(0) corrido %s m respecto del asiento: al terminar, sumar ese corrimiento a la posicion y poner fly. Vuelo e idle son los de siempre.' % (MA.DESPEGA,)
print(d)
