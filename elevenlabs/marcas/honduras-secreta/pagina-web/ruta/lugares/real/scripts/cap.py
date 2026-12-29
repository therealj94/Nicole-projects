# uso: cap.py prefijo url_extra t_final guardar_cada [w h]
import sys,asyncio,threading,http.server,functools,base64,os
from playwright.async_api import async_playwright
B='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=B));threading.Thread(target=S.serve_forever,daemon=True).start()
pre,ex,tf,cada=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);w,h=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (540,960)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page(viewport={'width':w,'height':h});g.on('console',lambda m:print('C',m.text[:300]) if m.type in('error','warning') else 0);g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
        await g.goto(f'http://127.0.0.1:{S.server_address[1]}/ruta-real.html?paso&auto&mudo&w={w}&h={h}&{ex}')
        await g.wait_for_function('window.LISTO',timeout=40000);await g.evaluate('PRUEBA.empieza()')
        dt=1/24;n=int(tf/dt)
        for i in range(n):
            await g.evaluate('([t,d])=>PRUEBA.ir(t,d)',[i*dt+.001,dt])
            if i%cada==0:
                d=await g.evaluate("document.querySelector('canvas').toDataURL('image/jpeg',.93)");open(f'{pre}{i:04d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        print('estado',await g.evaluate('PRUEBA.est+" "+JSON.stringify({c:document.getElementById("n").textContent,p:PRUEBA.p,M:{...MED,salto:0,ms:0}})'));await b.close()
asyncio.run(main())
