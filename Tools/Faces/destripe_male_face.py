"""Take Tarn's ochre cheek stripes out of his dot-face atlases to make the shared male face
(Assets/Art/Characters/Rulers/Faces/MaleFace_*.png). Stripes = big connected ochre shapes; small ochre specks
(mouth highlights) are kept. Run from the repo root: python Tools/Faces/destripe_male_face.py"""
import numpy as np, sys
from collections import deque
from PIL import Image, ImageFilter
src=sys.argv[1] if len(sys.argv)>1 else "Assets/Art/Characters/Rulers/Tarn/Tarn_Battle_Nose_"
def label(core):
    H,W=core.shape; lab=np.zeros(core.shape,np.int32); sizes=[0]; ys,xs=np.nonzero(core)
    for y0,x0 in zip(ys,xs):
        if lab[y0,x0]: continue
        i=len(sizes); lab[y0,x0]=i; q=deque([(y0,x0)]); c=0
        while q:
            y,x=q.popleft(); c+=1
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    yy,xx=y+dy,x+dx
                    if 0<=yy<H and 0<=xx<W and core[yy,xx] and not lab[yy,xx]: lab[yy,xx]=i; q.append((yy,xx))
        sizes.append(c)
    return lab,np.array(sizes)
for n in ['Faces','Eyes','Mouths','Mouths2']:
    a=np.array(Image.open(src+n+'.png')).astype(np.float32)/255
    rgb=a[...,:3]; mx=rgb.max(-1); mn=rgb.min(-1); s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    h=np.degrees(np.arctan2(np.sqrt(3)*(g-b),2*r-g-b))%360
    core=(h>33)&(h<65)&(s>0.4)&(mx>0.35)&(a[...,3]>0.05)
    lab,sizes=label(core)
    keep=np.isin(lab,np.nonzero(sizes>800)[0]) & (lab>0)
    grown=np.array(Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)))>0
    kill=grown&(((h>25)&(h<70)&(s>0.2))|(a[...,3]<0.6))
    out=a.copy(); out[kill,3]=0
    print(n,len(sizes)-1,(sizes>800).sum(),kill.sum())
    Image.fromarray((out*255+0.5).astype(np.uint8)).save(f'Assets/Art/Characters/Rulers/Faces/MaleFace_{n}.png')
