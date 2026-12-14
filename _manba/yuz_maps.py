import sys,re,json,numpy as np
sys.path.insert(0,'t')
src=open('t/bake.py').read().split("m=72;k=")[0].split("A={s:ld(s)")[0]
exec(src); exec("def bvh"+open('t/bake.py').read().split("def bvh",1)[1].split("m=72;k=")[0])
O=np.array([0,1.60,-.005])
@njit(parallel=True)
def cast(D,NL,NH,NA,NB,T,o):
    n=len(D);r=np.zeros(n)
    for i in prange(n):
        # taşqaridan içkariga: birinçi urilgan yuza
        a=.25;t=hit(o[0]+D[i,0]*a,o[1]+D[i,1]*a,o[2]+D[i,2]*a,-D[i,0],-D[i,1],-D[i,2],a,NL,NH,NA,NB,T);r[i]=a-t if t<a-1e-6 else 0
    return r
NA_,NE=1441,721
az=np.linspace(-np.pi,np.pi,NA_);el=np.linspace(-np.pi/2,np.pi/2,NE)
AZ,EL=np.meshgrid(az,el);D=np.stack([np.sin(AZ)*np.cos(EL),np.sin(EL),np.cos(AZ)*np.cos(EL)],-1).reshape(-1,3).astype('f4')
def sub(s,rx,ymin=1.45):
    P,N,I,d=ld(s);pt=meta['sys'][s]['parts'];ok=np.array([bool(re.search(rx,p[0],re.I)) and p[2]+p[4]>ymin for p in pt]);T=I[ok[d[I[:,0]]]];T=P[T];return T[T[:,:,1].max(1)>ymin]
def rmap(T): return cast(D,*bvh(T.astype('f4')),O).reshape(NE,NA_)
if __name__=='__main__':
    sk=sub('suyak',r'^(?!.*(atlas|axis|vertebra|hyoid|gingiva|incisor|molar|canine|cartilage|clav|rib|stern))');ca=np.concatenate([sub('suyak','alar cartilage'),sub('azo','nasal cartilage')]);te=sub('suyak','gingiva|incisor|molar|canine');ey=sub('miya','sclera|cornea|tarsal|tarsus|lacrimal gland');sn=sub('teri','.',1.40)
    ti=sub('muskul','.',1.45)
    np.savez('yuz/maps.npz',skull=rmap(sk),cart=rmap(ca),teeth=rmap(te),eye=rmap(ey),skin=rmap(sn),mus=rmap(ti))
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    M=np.load('yuz/maps.npz');f,a=plt.subplots(2,3,figsize=(22,15))
    for x,k in zip(a.flat,M.files):
        r=M[k].copy();r[r==0]=np.nan;g=np.gradient(r);s=np.clip(.5-(g[1]*.8+g[0]*.8)*600,0,1);s[np.isnan(r)]=1;x.imshow(s[150:650,420:1021],origin='lower',cmap='gray',extent=[-75,75,-52.5,72.5]);x.set_title(k);x.grid(alpha=.3);x.set_xticks(range(-70,71,10));x.set_yticks(range(-50,71,10))
    plt.tight_layout();plt.savefig('yuz/maps.png',dpi=60)
    for nm,x,y in [('peshona',0,1.66),('chakka',.07,1.62),('yonoq',.05,1.58),('lunj',.045,1.55),('iyak',0,1.51),('toj',0,1.74)]: pass
    r=M['skin']-M['skull'];r[(M['skull']==0)|(M['skin']==0)]=np.nan
    for e_ in [60,40,25,10,0,-10,-20,-30,-40]: print(e_,[None if np.isnan(v) else round(v*1000,1) for v in r[int((e_+90)*4),[int((a_+180)*4) for a_ in [0,8,15,25,40,55,70,90]]]])
