import sys,glob
from PIL import Image,ImageDraw
d=sys.argv[1];n=int(sys.argv[2]) if len(sys.argv)>2 else 8
fs=sorted(glob.glob(f'cap/{d}/*.jpg'));idx=[int(i*(len(fs)-1)/(n-1)) for i in range(n)]
w=260;h=int(w*664/390);o=Image.new('RGB',(w*n,h+20),'white');dr=ImageDraw.Draw(o)
for k,i in enumerate(idx):
  o.paste(Image.open(fs[i]).resize((w,h)),(k*w,20));dr.text((k*w+4,4),f'{i} ({i/30:.1f}s)',fill='black')
o.save(f'chk/sh_{d}.jpg',quality=80);print(len(fs))
