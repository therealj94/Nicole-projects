import sys
from geo import *
for n in map(int,sys.argv[1:]):
    b=base(n); a=foto(n,'f2/g%02d.jpg'); d,f=desvio(b,a); print(n,'piso med %.2f p90 %.2f p99 %.2f | arriba med %.2f p90 %.2f | corr %.2f'%(np.median(d[700:]),np.percentile(d[700:],90),np.percentile(d[700:],99),np.median(d[200:700]),np.percentile(d[200:700],90),corr(b,a,np.ones((H,W),bool))))
