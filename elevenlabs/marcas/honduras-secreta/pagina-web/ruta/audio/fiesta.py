"""Fuegos artificiales lejanos de Año Nuevo, sintetizados (sin grabaciones ajenas): fuegos_1.mp3 y fuegos_final.mp3."""
from comun import *
from scipy.signal import butter,sosfilt,fftconvolve
R=np.random.default_rng(2027); SAL=PAG/"borrador/snd/fiesta"; SAL.mkdir(parents=True,exist_ok=True)
fil=lambda x,f,t: sosfilt(butter(2,f,t,fs=SR,output="sos"),x)
def silbido(d):
    n=int(d*SR); u=np.arange(n)/n; f=620+520*u**.7+12*np.sin(2*np.pi*7*u*d); return (np.sin(2*np.pi*np.cumsum(f)/SR)*.6+fil(R.normal(size=n),[700,1500],"band")*.35)*np.sin(np.pi*u**1.3)**2
def pum(t=1.):
    n=int(.7*SR); s=np.arange(n)/SR; a=np.minimum(1,s/.03); w=np.sin(2*np.pi*np.cumsum(95*t+70*np.exp(-s/.06))/SR)*np.exp(-s/.1)+.45*np.sin(2*np.pi*230*t*s)*np.exp(-s/.09)
    r=fil(R.normal(size=n),[120,750],"band"); return a*(w+1.5*r*np.exp(-s/.13))
def chispas(d,k):
    n=int(d*SR); x=np.zeros(n+4000)
    for _ in range(k):
        i=int(min(.98,R.beta(1.3,2.6))*n); m=int(R.uniform(.006,.022)*SR); s=np.arange(m)/m; x[i:i+m]+=np.sin(2*np.pi*R.uniform(1500,4200)*np.arange(m)/SR+R.uniform(0,6))*np.sin(np.pi*np.sqrt(s))**2*R.uniform(.3,1)*(1-i/n)
    b=fil(R.normal(size=n),[1500,4500],"band")*np.exp(-np.arange(n)/SR/(d*.35))*np.minimum(1,np.arange(n)/(.08*SR)); x[:n]+=.16*b; return x[:n]
def lejos(x,s=.9):
    n=int(s*SR); h=fil(R.normal(size=n),2600,"low")*np.exp(-np.arange(n)/SR/.16); h/=np.sqrt((h**2).sum()); return fil(np.r_[x,np.zeros(n)]+.45*fftconvolve(np.r_[x,np.zeros(n)],h)[:len(x)+n],5200,"low")
def pon(X,x,t,g): i=int(t*SR); m=min(len(x),len(X)-i); X[i:i+m]+=g*x[:m]
def cierra(x,d,c): x=x[:int(d*SR)].copy(); k=int(c*SR); x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2; return x
def lento(x,obj,th):   # empareja el volumen sin golpes
    e=np.sqrt(fftconvolve(x**2,np.ones(int(.12*SR))/(.12*SR),"same")+1e-9); g=np.minimum(1,(th/e)**.35); return x*g
X=np.zeros(int(3*SR)); pon(X,silbido(.62),0,.16); pon(X,pum(),.66,.6); pon(X,chispas(1.3,70),.78,.42); u=cierra(lejos(X),2.3,.7)
Y=np.zeros(int(9*SR)); t=0.
while t<5.6:
    g=R.uniform(.6,1)*(1 if t<4 else 1-(t-4)/2.4); pon(Y,pum(R.uniform(.8,1.5)),t+.05,.5*g); pon(Y,chispas(R.uniform(1.1,1.7),65),t+.16,.42*g)
    if R.random()<.35: pon(Y,silbido(.5),t+.1,.08*g)
    t+=R.uniform(.34,.72)*(1 if t<4 else 1.6)
v=cierra(lejos(Y),7.6,2.2)
for x,n in ((u,"fuegos_1"),(v,"fuegos_final")):
    x=lento(x/np.abs(x).max(),0,.12); x=nivela(fundido(x,.01,.05),-23,.5); f=SAL/f"{n}.mp3"; escribir(x,f,64); y=leer(f); h=int(.25*SR); print(f.name,f.stat().st_size,dur(f),"LUFS %.1f pico %.2f"%(lufs(y),np.abs(y).max())," ".join("%.0f"%(20*np.log10(1e-5+np.sqrt(np.mean(y[i:i+h]**2)))) for i in range(0,len(y)-h,h)))
