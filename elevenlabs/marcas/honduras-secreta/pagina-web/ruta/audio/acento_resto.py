"""Arregla solo las líneas en español que salieron rioplatenses en la medida (acento_medidas.json): misma voz, eleven_multilingual_v2, misma duración.
Solo reemplaza si el acento baja de verdad, se entiende y la voz sigue pareciéndose. uso: tomas | elige (entre las dos se mide con el clasificador)"""
import sys
from acento_mos import *
import acento_mos as Q
from cap3_islas import ACENTO
sys.path.insert(0,str(Path(__file__).parents[1]/"copan/audio"))
D2=TM/"acres"; D2.mkdir(exist_ok=True)
V={"G":"Qhbp8SQ9mTHPRWTDOvBm","Dulce":"xYrwTY3IRh6VBodoZUNN","Doña Mina":"lAAMgdmSFDX9YjFySHvd","Beto":"zJtOCbdQjTZt7YZtkRDP","C":"5rpOswWClIYBLr0xKelj"}
IDS="mos_capitan_2 mos_piedras_1 cop_v2_voz_2 cop_prest_1 cop_v2_voz_1 cop_v2_voz_3 oak_pir_boca_2 burla_3 burla_1 isl_mesa_3 cop_color_7 oak_pir_lab_2_c cor_guaz_olla mos_capitan_1 cop_gz_6 isl_pg_cierra_4 cop_gz_2 burla_2 cor_guaz_copan cor_guaz_agua oak_golpe_2 m5_f3 oak_prov_6 oak_pir_cofre_2_c oak_manglar_1_c oak_pir_lab_2 cop_robo_2".split()
PRUEBA="prac_fin oak_manglar_2 perder_1 cop_dato_6 oak_bien_3 cop_alc_1".split()   # Colmillín: solo prueba, no se escribe
VOS={"Perdete":"Perdéte","Quitate":"Quitáte","Comé":"Comé"}
J=json.loads((SND/"voces.json").read_text())
CORTADAS=('cor_guaz_agua',)   # el montaje de oak_color la parte en dos: no se le mueven las pausas
def texto(i):
    t=J[i]["es"]
    for a,b in VOS.items(): t=t.replace(a,b)
    return t
def toma2(a):
    i,n,mod=a; q=J[i]["who"]; o=D2/f"{i}{'__v4' if mod=='eleven_v4' else ''}_{n}.mp3"
    if not o.exists():
        s,e=EST[n%4]; b={"text":texto(i),"model_id":mod,"seed":300+n,"voice_settings":{"stability":s,"similarity_boost":.9,"style":e,"use_speaker_boost":True}}
        if mod=="eleven_v4": b["voice_settings"]={"stability":.5}; b["language_code"]="es"
        for k in range(6):
            r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{V[q]}?output_format=mp3_44100_128",headers={"xi-api-key":K},json=b,timeout=120)
            if r.ok: o.write_bytes(r.content); break
            time.sleep(3*(k+1))
        else: return f"{o.name} {r.status_code} {r.text[:120]}"
    tr=Path(f"{o}.txt")
    if not tr.exists(): el("stt",o,"-o",tr,"--lang","es")
def elige2():
    A=json.loads((D2/"acento.json").read_text()); VIE=json.loads((Path(__file__).parent/"acento_medidas.json").read_text())["antes"]; H={}
    for q in set(V)-{"C"}: 
        h=[hu.huella(leer(SND/f"{i}_es.mp3")) for i,v in J.items() if v["who"]==q and v["dur_es"]>1.8 and i not in IDS][:14]; H[q]=[(lambda x:x/np.linalg.norm(x))(np.mean([z[e] for z in h],0)) for e in(0,1)]
    B=D2/"antes"; B.mkdir(exist_ok=True); hecho=[]
    for i in IDS:
        q=J[i]["who"]; mx=J[i]["dur_es"]; p0=B/f"{i}.mp3"
        if not p0.exists(): p0.write_bytes((SND/f"{i}_es.mp3").read_bytes())
        v=leer(p0); f0=hu.tono(v); hv=hu.pareja(hu.huella(v),H[q]); R=[]
        for o in sorted(D2.glob(f"{i}_[0-9]*.mp3")):
            x=recorta(leer(o)); f=hu.tono(x); d=len(x)/SR; r=difflib.SequenceMatcher(None,norm(Path(f"{o}.txt").read_text()),norm(J[i]["es"])).ratio(); w=f0/f if f and f0 else 1; h=hu.pareja(hu.huella(x),H[q]); a=A[o.stem]
            R.append(dict(o=o.stem,x=x,s=r,d=d,w=w,p=float(np.clip(w,.88,1.12)),h=h,a=a,m=mov(x),nota=h+min(mov(x),8)/8*.3-1.2*a-3*max(0,.95-r)-1.5*max(0,d/mx-1.18)-.5*max(0,mx/d-1.4)))
        m=max(R,key=lambda z:z["nota"]); ok=i not in CORTADAS and m["a"]<=min(.3,VIE[i]-.12) and m["s"]>=.94 and m["h"]>=max(.55,hv-.08) and .78<=m["d"]/mx<=1.2 and .85<=m["w"]<=1.17
        if ok:
            k=float(np.clip(m["d"]/mx,.88,1.2)); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=pitch={m['p']:.4f}:tempo={k:.4f}","-f","f32le","-"],input=m["x"].astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
            from comun import lufs
            x=nivela(fundido(recorta(x)-x.mean()),max(-22,min(-15.5,lufs(v))),.82); n=round(mx*SR); x=fundido(x[:n]) if len(x)>=n else np.concatenate([x,np.zeros(n-len(x))]); escribir(x,SND/f"{i}_es.mp3",64); hecho.append(i)
        else: (SND/f"{i}_es.mp3").write_bytes(p0.read_bytes())
        print(f"{'CAMBIA' if ok else 'queda '} {i:18s} {q:9s} rio {VIE[i]:.2f}->{m['a']:.2f} voz {hv:.2f}->{m['h']:.2f} stt {m['s']:.2f} {m['d']:.2f}/{mx} tono x{m['p']:.2f} | {J[i]['es'][:40]}",flush=True)
    N=json.loads((SND/"voces.json").read_text())
    for i in IDS:
        N[i].pop("modelo_es",None)
        if i in hecho: N[i]["modelo_es"]="eleven_multilingual_v2"
    (SND/"voces.json").write_text(json.dumps(N,ensure_ascii=False,indent=1))
if __name__=="__main__":
    if sys.argv[1]=="tomas":
        L2=[(i,n,"eleven_multilingual_v2") for i in IDS for n in range(6)]+[(i,n,m) for i in PRUEBA for m in("eleven_multilingual_v2","eleven_v4") for n in range(3)]
        with cf.ThreadPoolExecutor(4) as ex: print([z for z in ex.map(toma2,L2) if z])
    else: elige2()
