# Yuz va boş muskullari: BodyParts3D da yöq, şuning uçun bosh suyagi va teri xaritasi asosida çizilgan.
# Yönalişlar darajada: (az, el) — O nuqtadan. Har muskul tola yöllari (guide) bilan beriladi.
import numpy as np,json,sys
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator as Pch
R='raw/';M=np.load('yuz/maps.npz');O=np.array([0,1.60,-.005]);mm=.001
NE,NA=M['skull'].shape;az=np.linspace(-180,180,NA);el=np.linspace(-90,90,NE);AZ,EL=np.meshgrid(az,el)
def nsm(r,s):
    w=(r>0)*1.;cs=np.clip(np.cos(np.radians(EL)),.2,1);a=gaussian_filter(r*w,s,mode=['nearest','wrap']);b=gaussian_filter(w,s,mode=['nearest','wrap']);return a/np.maximum(b,1e-4)
eye=M['eye'];skin=M['skin'].copy()
hole=(skin==0)&(np.abs(np.abs(AZ)-25)<13)&(np.abs(EL+3)<8);skin[hole]=eye[hole]+.0016*(eye[hole]>0)
sk=nsm(skin,5);skf=nsm(skin,3)
g=lambda a,e,sa,se:np.exp(-((np.abs(AZ)-a)/sa)**2-((EL-e)/se)**2)
up=1/(1+np.exp(-(EL-14)/4.))
d=6.2*(1-up)+3.0*up
for a,e,sa,se,v in [(25,-3,17,13,1.5),(0,-15,12,14,2.0),(0,4,9,8,5.6),(0,-39.5,24,8,1.8),(0,-55,22,6,4.),(45,-15,14,9,5.)]:
    w=np.clip(g(a,e,sa,se)*1.6,0,1);d=d*(1-w)+v*w
bone=np.maximum(M['skull'],np.maximum(M['cart'],M['teeth']))
S=gaussian_filter(sk,2)-d*mm
low=np.where(bone>0,bone+1.3*mm,0);inr=(bone>0)&(bone>S-.004);S=np.where(inr,np.maximum(S,low),S);S=gaussian_filter(S,2.6,mode=['nearest','wrap']);S=np.maximum(S,np.where(eye>0,eye+.5*mm,0))
S=np.where((skin>0),np.minimum(S,np.maximum(sk-.8*mm,0)),S);S=np.where((bone>0)&(bone>S-.004)&(EL<60),np.maximum(S,bone+.9*mm),S);S=gaussian_filter(S,1.2,mode=['nearest','wrap'])
samp=lambda m,a,e:map_coordinates(m,[(np.asarray(e)+90)/180*(NE-1),(np.asarray(a)+180)/360*(NA-1)],order=1,mode='nearest')
def pos(a,e,r):
    A,E=np.radians(a),np.radians(e);return O+np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1)*r[...,None]
rng=np.random.default_rng(5)
def n1(n,k,amp):  # silliq 1D şovqin
    x=np.linspace(0,k,n);p=rng.standard_normal(int(k)+3);return np.interp(x,np.arange(len(p)),p)*amp
OUT=[]
from scipy.ndimage import minimum_filter,binary_dilation
LIM=np.where(binary_dilation(hole,iterations=4)|(skin==0),9.,minimum_filter(np.where(skin>0,skin,9.),3)-.5*mm)
def solid(name,A,E,rt,rb,q,ten,ring=False):
    rt=np.minimum(rt,samp(LIM,A,E)+(2.4*mm if name in('red lip','orbicularis oris') else 0));rb=np.minimum(rb,rt-.3*mm)
    nu,nv=A.shape;P=np.concatenate([pos(A,E,rt).reshape(-1,3),pos(A,E,rb).reshape(-1,3)]);n=nu*nv;T=[]
    j=np.arange(nv if ring else nv-1);j2=(j+1)%nv;i=np.arange(nu-1)[:,None]
    a=(i*nv+j).ravel();b=((i+1)*nv+j).ravel();c=((i+1)*nv+j2).ravel();e=(i*nv+j2).ravel()
    T+=[np.stack([a,b,c],1),np.stack([a,c,e],1),np.stack([a+n,c+n,b+n],1),np.stack([a+n,e+n,c+n],1)]
    for i0,fl in((0,0),(nu-1,1)):
        a=i0*nv+j;b=i0*nv+j2;t=[np.stack([a,b,b+n],1),np.stack([a,b+n,a+n],1)];T+=[x[:,::-1] if fl else x for x in t]
    if not ring:
        i=np.arange(nu-1)
        for j0,fl in((0,1),(nv-1,0)):
            a=i*nv+j0;b=(i+1)*nv+j0;t=[np.stack([a,b,b+n],1),np.stack([a,b+n,a+n],1)];T+=[x[:,::-1] if fl else x for x in t]
    T=np.concatenate(T);c=P.mean(0)
    # çetlarda yumşoq normal uçun: ustki va ostki çet nuqtalari birlaştirilmaydi, normal hisobida qöşiladi
    fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    rd=P[T[:(len(a))]].mean(1)-O
    if (fn[:nu*nv//2]*(P[T[:nu*nv//2]].mean(1)-O)).sum()<0: T=T[:,::-1];fn=-fn
    N=np.stack([sum(np.bincount(T[:,k],fn[:,x],len(P)) for k in range(3)) for x in range(3)],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-15
    OUT.append((name,P,N,T,np.concatenate([q.reshape(-1,3),q.reshape(-1,3)+[0,0,.004]]),np.concatenate([ten.ravel(),ten.ravel()])))
prof=lambda u,p:np.clip(1-np.abs(2*u-1)**p,0,1)**.5
def length(A,E,r):
    p=pos(A,E,r);return np.linalg.norm(np.diff(p,axis=1),axis=2).sum(1).mean(),np.linalg.norm(np.diff(p,axis=0),axis=2).sum(0).mean()
def fan(name,G,T=2.,lay=(0,0),nu=26,nv=36,ten=(0,0),fray=(.02,.02),sharp=4,base=None,wob=.35,endth=(.5,.5)):
    """G: tolalar röyxati, har biri [(az,el),...] boşidan oxirigaça"""
    for sd,pre in((1,'Left '),(-1,'Right ')):
        v=np.linspace(0,1,nv);u=np.linspace(0,1,nu)
        C=[]
        for s in G:
            s=np.array(s,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s,axis=0),axis=1))];t/=t[-1];C.append(np.stack([Pch(t,s[:,0])(v),Pch(t,s[:,1])(v)],1) if len(s)>2 else np.stack([np.interp(v,t,s[:,k]) for k in (0,1)],1))
        C=np.array(C);gu=np.linspace(0,1,len(C));A=Pch(gu,C[:,:,0])(u) if len(C)>2 else np.array([np.interp(u,gu,C[:,k,0]) for k in range(nv)]).T;E=Pch(gu,C[:,:,1])(u) if len(C)>2 else np.array([np.interp(u,gu,C[:,k,1]) for k in range(nv)]).T
        # uçlari notekis: har tola özi uzunligida
        f0=np.abs(n1(nu,nu/2.2,fray[0]));f1=np.abs(n1(nu,nu/2.2,fray[1]));vv=f0[:,None]+(1-f0-f1)[:,None]*v
        A=np.array([np.interp(vv[i],v,A[i]) for i in range(nu)]);E=np.array([np.interp(vv[i],v,E[i]) for i in range(nu)])
        # yon çetlari ham sal töğqinli
        w=n1(nv,7,wob);A+=(np.abs(2*u-1)[:,None]**3)*w;a=A*sd
        b=(base or (lambda a,e:samp(S,a,e)))(a,E);L=np.interp(v,[0,1],lay)*mm;p=prof(u,sharp)[:,None]*(np.interp(v,[0,.12,.88,1],[endth[0],1,1,endth[1]]))
        bun=(n1(nu,nu/2.5,.10)[:,None]+n1(nu,nu/1.6,.06)[:,None])*mm*min(T,2.5)
        rt=b-L-T*mm*.45+T*mm*p+bun*p;rb=rt-T*mm*p-.35*mm
        ln,wd=length(a,E,rt);q=np.zeros((nu,nv,3));q[...,0]=.05+u[:,None]*wd*1.5;q[...,1]=.05+v*ln*.07;q[...,2]=.05+rng.random()*.4
        tn=np.zeros((nu,nv));
        if ten[0]: tn=np.maximum(tn,np.clip((ten[0]*(1+n1(nu,nu/2.2,.25))[:,None]-v)/ten[0]*1.5,0,1))
        if ten[1]: tn=np.maximum(tn,np.clip((ten[1]*(1+n1(nu,nu/2.2,.25))[:,None]-(1-v))/ten[1]*1.5,0,1))
        solid(pre+name,a,E,rt,rb,q,tn)
def ring(name,inner,outer,T,nu=22,nv=72,sides=(1,-1),lay=0,rin=None,base=None,fib=True,hp=None):
    for sd in sides:
        ph=np.linspace(0,2*np.pi,nv,endpoint=False);u=np.linspace(0,1,nu);I=np.array([inner(x) for x in ph]);Ou=np.array([outer(x) for x in ph]);Ou=Ou+np.stack([np.sin(ph*9+1)*.25+np.sin(ph*5),np.cos(ph*7)*.3],1)*.6*(fib)
        A=(I[:,0]+(Ou-I)[:,0]*u[:,None])*sd;E=I[:,1]+(Ou-I)[:,1]*u[:,None]
        b=(base or (lambda a,e:samp(S,a,e)))(A,E);p=(np.clip(1-np.abs(2*u-1)**5,0,1)**.5 if hp is None else hp(u))[:,None]
        bun=(n1(nu,nu/2,.12)[:,None]*mm*T*.6) if fib else 0
        rt=b-lay*mm-T*mm*.4+T*mm*p+bun*p;rb=rt-T*mm*p-.35*mm
        if rin: rt,rb=rin(A,E,u,rt,rb)
        P=pos(A,E,rt);wd=np.linalg.norm(np.diff(P,axis=0),axis=2).sum(0).mean();ln=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1).mean()
        q=np.zeros((nu,nv,3));q[...,0]=.05+u[:,None]*wd*1.5;q[...,1]=.06+.0016*np.cos(ph);q[...,2]=.1+.0016*np.sin(ph)+rng.random()*.3
        solid((('Left ' if sd>0 else 'Right ') if len(sides)>1 else '')+name,A,E,rt,rb,q,np.zeros((nu,nv)),ring=True)
exec(open('t/yuz_m.py').read())
if __name__=='__main__':
    m=json.load(open('raw/tana.json'));pt=m['sys']['muskul']['parts'];K0=next((i for i,p in enumerate(pt) if len(p)>6 and p[6]=='yuz'),len(pt)) if 0 else len(pt)
    ld=lambda e,t,c:np.fromfile(R+'muskul.'+e,t).reshape(-1,c) if c>1 else np.fromfile(R+'muskul.'+e,t)
    P,N,I,D=ld('p','f4',3),ld('n','f4',3),ld('i','u4',3),ld('d','u4',1);fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);sg=np.sign((fn*N[I[:,0]]).sum());print('burama',sg)
    Pn,Nn,In,Dn,Qn,Tn=[P],[N],[I],[D],[],[];b=len(P)
    for k,(nm,p,n,t,q,tn) in enumerate(OUT):
        Pn.append(p);Nn.append(n);In.append((t if sg>0 else t[:,::-1])+b);Dn.append(np.full(len(p),K0+k));Qn.append(q);Tn.append(tn);b+=len(p)
        pt.append([nm,*[round(float(z),3) for z in (p.min(0)+p.max(0))/2],round(float(np.linalg.norm(np.ptp(p,axis=0))/2),3),0])
    for a,e,t in zip((Pn,Nn,In,Dn),'pnid',('f4','f4','u4','u4')): np.concatenate(a).astype(t).tofile(R+'muskul.'+e)
    np.savez('yuz/q.npz',K0=K0,v0=len(P),q=np.concatenate(Qn),t=np.concatenate(Tn));json.dump(m,open('raw/tana.json','w'));print(len(OUT),'muskul, uçburçak',sum(len(o[3]) for o in OUT))
