"""Efectos y camas de La Mosquitia e Islas. uso: efectos_mos.py [id ...]"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
import efectos as E; from comun import *; import concurrent.futures as cf
F={
"mos_noche_loop":("Tropical rainforest river at night, soft crickets and a few small frogs, gentle water, calm and safe, steady, no big animals",15,11,.34,0,1),
"mos_laguna_loop":("Calm lagoon water lapping softly against wooden dock piles, very quiet, steady, no birds",15,11,.34,0,1),
"mos_mar_loop":("Calm sea against a wooden boat hull, soft slow swell, gentle wood creaks, no wind, no storm, steady",15,11,.36,1,1),
"mos_boca":("Comic mouth raspberry, lips blowing air, short wet silly fart-like lip trill, close dry recording",1.2,1.0,.6,0,0),
"isl_tambor_golpe":("One single warm hand drum hit, deep wooden drum with skin head, round tone, short natural decay, dry",1.4,1.2,.7,2,0),
"isl_burbuja_loop":("Underwater inside a protective air bubble, muffled soft low hush with a few tiny bubbles, calm, steady",12,9,.34,1,1),
"isl_boya_enciende":("Small buoy lighting up at sea, soft water plop then a warm glassy chime",1.4,1.2,.55,0,0),
"isl_semillas":("Handful of tiny light pine seeds with wings shaken softly and carried off by a breeze, dry papery flutter",1.6,1.4,.5,0,0)}
E.F=F; E.N={"mos_noche_loop":-28,"mos_laguna_loop":-29,"mos_mar_loop":-27,"mos_boca":-19,"isl_tambor_golpe":-17,"isl_burbuja_loop":-28,"isl_boya_enciende":-20,"isl_semillas":-22}; E.U={"isl_tambor_golpe":-20,"mos_boca":-25}; E.ARM={"isl_tambor_golpe":.35}
if __name__=="__main__":
    with cf.ThreadPoolExecutor(3) as e:
        for r in e.map(E.hacer,sys.argv[1:] or list(F)): print(*r,flush=True)
