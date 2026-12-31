"""Colmillín enseña el derrape. tomas | ver | hacer. Voz y modelo de siempre (v4, la del tráiler)."""
from voces_carrera import *
A=TMP/"carrera/der"; A.mkdir(exist_ok=True); COL=VZ["col"][0]
TX={"derrape_salta":("¡Saltá!","Jump!"),"derrape_gira":("¡Mantené y girá!","Hold and turn!"),"derrape_solta":("¡Soltá!","Let go!")}
DIR=("excited coach","energetic, cheerful","shouting happily")
def pide(a):
    i,l,k=a; o=A/f"{i}_{l}_{k}.mp3"
    if not o.exists():
        b=dict(text=f"[{DIR[k%3]}] {TX[i][l=='en']}",model_id="eleven_v4",voice_settings=dict(stability=.5),language_code=l,seed=300+k)
        for z in range(6):
            r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{COL}?output_format=mp3_44100_128",headers={"xi-api-key":K},json=b,timeout=120)
            if r.ok: break
            time.sleep(3*(z+1))
        r.raise_for_status(); o.write_bytes(r.content)
    t=Path(f"{o}.txt"); t.exists() or el("stt",o,"-o",t,"--lang",l)
txt=lambda o:" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]|^\d+$","",Path(f"{o}.txt").read_text(),flags=re.M).split())
def refer(): v=[hu.huella(leer(PAG/f"trailer/fuente/juego/snd/{n}_b.mp3")) for n in("tr_col_color","tr_col_sorteo","tr_col_titulo","tr_col_olvido")]; return [(lambda z:z/np.linalg.norm(z))(np.mean([q[e] for q in v],0)) for e in(0,1)]
if __name__=="__main__":
    if sys.argv[1]=="tomas":
        with cf.ThreadPoolExecutor(6) as ex: list(ex.map(pide,[(i,l,k) for i in TX for l,n in(("es",12),("en",4)) for k in range(n)]))
    if sys.argv[1]=="ver":
        AC=json.loads((A/"acento.json").read_text()); R=refer()
        for o in sorted(A.glob("*.mp3")): x=recorta(leer(o)); a=AC.get(o.stem); print(f"{o.stem:22s} voz {hu.pareja(hu.huella(x),R):.2f} {len(x)/SR:.2f}s {'RIO %.2f ES %.2f MX %.2f'%(a[4],a[0],a[1]) if a else ''} tono {hu.tono(x):.0f} | {txt(o)}")
ESC=dict(derrape_salta=(8,1),derrape_gira=(11,3),derrape_solta=(8,2))      # la última sílaba es la más larga y la más aguda: suena "saltá", no "salta"
if __name__=="__main__" and sys.argv[1]=="hacer":
    J=json.loads((SAL/"voces.json").read_text())
    for i,ks in ESC.items():
        J[i]=dict(q="colmillin",uso="v2")
        for l,k in zip(("es","en"),ks):
            x=recorta(leer(A/f"{i}_{l}_{k}.mp3"),-34,.012,.07); x=x-x.mean(); m=1.6 if "gira" in i else .95; x=rub(x,1,len(x)/SR/m) if len(x)/SR>m else x; f=SAL/f"{i}_{l}.mp3"; escribir(nivela(fundido(x),-15.5,.85),f,48); J[i].update({l:f.name,"t_"+l:TX[i][l=="en"],"dur_"+l:dur(f)}); y=np.abs(leer(f)); el("stt",f,"-o",A/"fin.txt","--lang",l); print(i,l,dur(f),round(lufs(leer(f)),1),"voz a %.0f ms"%(np.nonzero(y>y.max()*.05)[0][0]/SR*1000),(A/"fin.txt").read_text().split("\n")[-2:])
    (SAL/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
