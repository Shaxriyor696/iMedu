import numpy as np
from lib import *
from skimage.measure import marching_cubes,label
from scipy.ndimage import gaussian_filter as G,zoom,binary_dilation,binary_closing,binary_opening
def comp(P,F):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    n,l=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(P),)*2));k=np.bincount(l[F[:,0]]).argmax();F=F[l[F[:,0]]==k];u,v=np.unique(F,return_inverse=True);return P[u],v.reshape(-1,3).astype('i4')
def taubin(P,F,it,a=.5,b=-.53):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);c=np.bincount(e[:,0],minlength=len(P)).clip(1)[:,None];P=P.astype(float)
    for _ in range(it):
        for w in(a,b):P=P+w*(np.stack([np.bincount(e[:,0],P[e[:,1],k],len(P)) for k in range(3)],1)/c-P)
    return P.astype('f4')
class Vol:
    def __init__(s,src):
        s.A,h=mgz(src+'/aparc+aseg.mgz');s.T=mgz(src+'/T1.mgz')[0].astype('f4');s.M=h[3:12].reshape(3,3).T
    def box(s,m,p=6):
        w=np.argwhere(m);a=(w.min(0)-p).clip(0);b=w.max(0)+p+1;return a,tuple(slice(i,j) for i,j in zip(a,b))
    def iso(s,f,a,up,lv=.5):
        v,F,_,_=marching_cubes(f,lv);v=v/up+a;P=(v-128)@s.M.T
        n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);vol=(P[F[:,0]]*n).sum()
        if vol<0:F=F[:,::-1]
        return comp(P.astype('f4'),F.astype('i4'))
    def up(s,x,u):return zoom(x,u,order=1,grid_mode=False) if u!=1 else x
    def nuc(s,l,sg=.9,it=6):
        m=np.isin(s.A,l);a,b=s.box(m);P,F=s.iso(G(m[b].astype('f4'),sg),a,1,.45);return taubin(P,F,it),F
    def stem(s,bot=-47):
        m=binary_opening(s.A==16,iterations=2);w=np.argwhere(m);i=np.indices(s.A.shape);x,r,y=i;S=-(r-128)  # S: yuqoriga
        low=w[(128-w[:,1])<-32];yc=low[:,2].mean()
        cord=(S<=-30)&(S>=bot-6)&(abs(x-128)<10)&(abs(y-yc+ (S+38)*.12)<10)
        m2=binary_dilation(m,iterations=2)|cord;cb=np.isin(s.A,[7,8,46,47]);m2&=~cb
        a,b=s.box(m2);t=np.clip((s.T[b]-48)/42,0,1)*G(m2[b].astype('f4'),.6);U=2;n=[ (k-1)*U+1 for k in t.shape]
        f=G(zoom(t,[p/q for p,q in zip(n,t.shape)],order=1),1.9);P,F=s.iso(f,a,U,.5);return taubin(P,F,12),F
    def cereb(s):
        m=np.isin(s.A,[7,8,46,47]);m=binary_closing(m,iterations=2);a,b=s.box(m);U=2;n=[(k-1)*U+1 for k in m[b].shape];z=lambda q:zoom(q.astype('f4'),[p/k for p,k in zip(n,q.shape)],order=1)
        t=np.clip(G(s.T[b],.55)/62,0,1);f=G(z(m[b]),2.6)-.30*z(1-t)
        g=[np.linspace(a[k],a[k]+m[b].shape[k]-1,n[k]) for k in range(3)];R=np.stack(np.meshgrid(*g,indexing='ij'),-1)-128;R=R@s.M.T;d,_=folia(R);f=f-.16*d
        P,F=s.iso(f,a,U,.45);return taubin(P,F,3),F
def folia(R):
    """yirik egatlar (0..1) va burçak: varaqlar miyaça öqidan yelpiğiçdek tarqaladi"""
    x=np.abs(R[...,0]);y=R[...,1]+36-.3*x;z=R[...,2]+9+.1*x;th=np.arctan2(z,-y);r=np.hypot(y,z)
    w=th*7.5+.5*np.sin(x*.09+th*2)+.35*np.sin(x*.21-th*3.1);return np.clip(1-np.abs((w%1)-.5)*2/.22,0,1)**.8*np.clip((r-8)/8,0,1),th
