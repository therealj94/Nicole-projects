import json,re,subprocess
V=json.load(open("borrador/snd/ruta/voces.json")); HAB={"remolino","tronco","red","boya","aleta","corriente","charco","carreta","rafaga","barril"}
out=[]
for m in ("ruta3-oakridge","ruta4-copan"):
    M=json.loads(subprocess.run(["node","--input-type=module","-e",f"import('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/js/{m}.js').then(x=>console.log(JSON.stringify(x.default)))"],capture_output=True,text=True,check=True).stdout)
    for tr,S in M["segs"].items():
        J=json.load(open(f"borrador/data/ruta_real/{tr}.json" if tr!="manglar" else "borrador/data/ruta_real.json")); D=J["n"]/J["fps"]; v=abs(J["pz"][-1]-J["pz"][0])/D
        av=sorted(q["t"]-27/v for q in M["peligros"].get(tr,[]) if q["lv"]<=1 and q["k"] in HAB)
        L=[]
        for s in S:
            if s.get("voz"): L.append((s["t"]+.3,s["voz"]))
            L+=[(d[0],d[1]) for d in s.get("dice",[])]
            if s.get("dato") and M.get("datoVoz"): L.append((s["dato"][0],M["datoVoz"]+str(s["dato"][1]+1)))
        L.sort()
        for k,(t,i) in enumerate(L):
            if i not in V: continue
            nx=min([a for a in av if a>t]+[x[0] for x in L[k+1:]]+[D]); h=nx-t; d=max(V[i]["dur_es"],V[i]["dur_en"]); c=V.get(i+"_c")
            if d>h: out.append((tr,i,round(t,1),V[i]["dur_es"],V[i]["dur_en"],round(h,1),f"{i}_c {c['dur_es']}/{c['dur_en']}" if c else "—"))
print("| Tramo | Frase | Empieza | Dura ES/EN | Hueco | Versión corta |\n|---|---|---|---|---|---|")
for o in out: print(f"| {o[0]} | {o[1]} | {o[2]} s | {o[3]}/{o[4]} | {o[5]} s | {o[6]} |")
