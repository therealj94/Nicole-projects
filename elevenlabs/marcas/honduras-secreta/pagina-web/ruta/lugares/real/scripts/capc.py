import asyncio,threading,http.server,functools,base64,math
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='pc'));threading.Thread(target=S.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=await b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0)
        await g.goto(f'http://127.0.0.1:{S.server_address[1]}/c.html');await g.wait_for_function('window.LISTO',timeout=60000)
        for i in range(120):
            t=i/24;lx=1.3*math.sin(t*1.5);ly=.9*max(0,math.sin((t-2.6)*1.6)) if t>2.6 else 0;gi=.12*math.sin(t*1.5+.9)
            await g.evaluate('a=>ir(...a)',[182+i*1.1,lx,ly,gi]);d=await g.evaluate("document.querySelector('canvas').toDataURL('image/jpeg',.93)");open(f'cc/c{i:04d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        await b.close()
asyncio.run(main())
