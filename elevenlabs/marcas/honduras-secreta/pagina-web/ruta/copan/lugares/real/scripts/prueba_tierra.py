# prueba de tierra: pone el mototaxi y objetos clavados sobre el video. uso (en la carpeta del tramo): prueba_tierra.py datos.json salida.mp4 [cada]
import sys,asyncio,threading,http.server,functools,base64,os,cv2,numpy as np,subprocess,shutil
from playwright.async_api import async_playwright
A=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(A+'/../../../../..');js,sal=sys.argv[1:3];cada=int((sys.argv+['1'])[3])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def translate_path(s,p):
        p=p.split('?')[0];return os.path.abspath(js) if p=='/datos.json' else A+'/prueba_tierra.html' if p=='/p.html' else super().translate_path(p)
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=W));threading.Thread(target=S.serve_forever,daemon=True).start()
async def main():
    n=len([f for f in os.listdir('f') if f.endswith('.jpg')])
    v=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 540x960 -r {24/cada} -i - -c:v libx264 -crf 21 -pix_fmt yuv420p {sal}'.split(),stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
        await g.goto(f'http://127.0.0.1:{S.server_address[1]}/p.html?json=/datos.json');await g.wait_for_function('window.LISTO',timeout=60000)
        for i in range(0,n,cada):
            d=await g.evaluate('f=>ir(f)',i);q=cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),'u1'),-1).astype('f4');f=cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg'),(540,960),interpolation=cv2.INTER_AREA).astype('f4');a=q[...,3:]/255
            v.stdin.write((f*(1-a)+q[...,:3]*a).astype('u1').tobytes())
        await b.close()
    v.stdin.close();v.wait()
asyncio.run(main())
