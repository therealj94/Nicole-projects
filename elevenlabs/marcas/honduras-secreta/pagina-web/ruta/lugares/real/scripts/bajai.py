# uso: baja3.py nombre=genid ... ; saca la direccion del registro propio de estados
import re,subprocess,sys
t=open('/root/.claude/projects/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/subagents/agent-a379846a1549af9ff.jsonl').read()
for a in sys.argv[1:]:
    n,g=a.split('=');u=[x.replace('\\u0026','&') for x in re.findall(r'https://elevenlabsusercontent[^"\\ ]*?/'+g+r'/content\.\w+[^"\\ ]*',t)]
    print(n,subprocess.run(['curl','-sL','-o',f'im/{n}.jpg','-w','%{http_code} %{size_download}',u[-1]],capture_output=True,text=True).stdout if u else 'sin enlace')
