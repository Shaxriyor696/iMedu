import numpy as np
from PIL import Image
from scipy import ndimage as N
im=np.asarray(Image.open('toq-variant/bosh-odam.webp').convert('RGB')).astype(float)
H,W,_=im.shape;r,g,b=im[...,0],im[...,1],im[...,2]
teal=np.minimum(g,b)-r                      # fon: yaşil-kök, qizili kam
sure=(teal>24)&(np.abs(g-b)<22)&(g<85)
L,n=N.label(sure);edge=set(np.unique(np.r_[L[0],L[:,0],L[:,-1]]))-{0};con=np.isin(L,list(edge));sz=N.sum(sure,L,range(n+1));yy,xx=np.mgrid[:H,:W]
pock=(sz[L]>14)&sure&~con&((yy<520)|(xx>860));bgm=N.binary_erosion(con,iterations=2)|N.binary_erosion(pock,iterations=1)
# fon rangini butun kadrga silliq yoyiş
w=bgm.astype(float);s=28;B=np.stack([N.gaussian_filter(im[...,k]*w,s)/(N.gaussian_filter(w,s)+1e-6) for k in range(3)],-1)
ii=N.distance_transform_edt(N.gaussian_filter(w,s)<.02,return_distances=False,return_indices=True);B=B[tuple(ii)]
Bt=np.minimum(B[...,1],B[...,2])-B[...,0]
a=1-np.clip(teal/np.maximum(Bt,8),0,1)      # teal ulişi = fon ulişi
hair=(yy<640)&(xx<560);a=np.where(hair,np.clip((a-.16)/.74,0,1),np.clip((a-.38)/.55,0,1))
# içki qism: fonga ulanmagan joy töliq
near=N.binary_dilation(bgm,iterations=16);a=np.where(near,a,1.);a[bgm]=0
fg=(a>.5);L,n=N.label(fg);sz=N.sum(fg,L,range(1,n+1));main=L==(np.argmax(sz)+1);a=np.where(N.binary_dilation(main,iterations=5),a,0)
F=(im-(1-a[...,None])*B)/np.maximum(a[...,None],.12);F=np.clip(F,0,255)
# chetdagi yaşil soyani oliş
sp=np.clip(np.minimum(F[...,1],F[...,2])-F[...,0],0,None)*near;F[...,1]-=sp;F[...,2]-=sp*.9
out=np.dstack([np.clip(F,0,255),a*255]).round().astype('u1');Image.fromarray(out,'RGBA').save('odam.png')
bg=Image.new('RGBA',(W,H),'#e3eef0');bg.alpha_composite(Image.fromarray(out,'RGBA'));bg=bg.convert('RGB')
s=Image.new('RGB',(1024*2,1100));s.paste(bg.resize((733,1100)),(0,0));s.paste(bg.crop((190,0,640,470)).resize((900,940)),(733,0));s.paste(bg.crop((680,180,1024,1100)).resize((411,1100)),(1637,0));s.save('kes.png')
