import numpy as np, gzip, struct
from numba import njit
def pial(f):
    b=open(f,'rb').read();assert b[:3]==b'\xff\xff\xfe';o=b.index(b'\n\n')+2;n,m=struct.unpack('>ii',b[o:o+8]);o+=8
    P=np.frombuffer(b,'>f4',n*3,o).reshape(-1,3).astype('f4');F=np.frombuffer(b,'>i4',m*3,o+n*12).reshape(-1,3).astype('i4');return P,F,b[o+n*12+m*12:]
def mgz(f):
    b=gzip.open(f).read();v,x,y,z,fr,t=struct.unpack('>6i',b[:24]);T={0:'u1',1:'>i4',3:'>f4',4:'>i2'}[t];good,=struct.unpack('>h',b[28:30]);h=np.frombuffer(b,'>f4',15,30).astype(float)
    return np.frombuffer(b,T,x*y*z,284).reshape(z,y,x).transpose(2,1,0),h  # [x,y,z]
def annot(f):
    b=open(f,'rb').read();n,=struct.unpack('>i',b[:4]);a=np.frombuffer(b,'>i4',2*n,4).reshape(-1,2);o=4+8*n
    tag,ver,k,l=struct.unpack('>4i',b[o:o+16]);o+=16;assert ver==-2;o+=l;k,=struct.unpack('>i',b[o:o+4]);o+=4;T={}
    for _ in range(k):
        i,l=struct.unpack('>2i',b[o:o+8]);o+=8;nm=b[o:o+l].split(b'\0')[0].decode();o+=l;r,g,bl,al=struct.unpack('>4i',b[o:o+16]);o+=16;T[r+g*256+bl*65536]=nm
    L=np.empty(n,object);L[:]='unknown';L[a[:,0]]=[T.get(int(v),'unknown') for v in a[:,1]];return L
def nrm(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.stack([sum(np.bincount(F[:,j],n[:,k],len(P)) for j in range(3)) for k in range(3)],1);return (N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)).astype('f4')
@njit
def rast(Q,F,C,W,H,bg):
    I=np.full((H,W,3),bg,np.float32);Z=np.full((H,W),-1e9,np.float32)
    for t in range(len(F)):
        a,b,c=F[t];x0,y0=Q[a,0],Q[a,1];x1,y1=Q[b,0],Q[b,1];x2,y2=Q[c,0],Q[c,1];d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-9: continue
        for y in range(max(0,int(min(y0,y1,y2))),min(H-1,int(max(y0,y1,y2))+1)+1):
            for x in range(max(0,int(min(x0,x1,x2))),min(W-1,int(max(x0,x1,x2))+1)+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/d;v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/d;w=1-u-v
                if u<0 or v<0 or w<0: continue
                z=u*Q[a,2]+v*Q[b,2]+w*Q[c,2]
                if z>Z[y,x]: Z[y,x]=z;I[y,x]=u*C[a]+v*C[b]+w*C[c]
    return I
def view(P,F,R,s,W,H,col=None,c=None):
    """R: qatorlar = ekran x, ekran y(yuqori), kamera tomon"""
    N=nrm(P,F);R=np.array(R,float);c=P.mean(0) if c is None else c;q=(P-c)@R.T;n=N@R.T;L=np.array([-.4,.6,.7]);L/=np.linalg.norm(L)
    sh=np.clip(n@L,0,1)*.8+.2;C=(sh[:,None]*(np.array([.95,.8,.74]) if col is None else col)).astype('f4')
    Q=np.stack([W/2+q[:,0]*s,H/2-q[:,1]*s,q[:,2]],1).astype('f4');return (np.clip(rast(Q,F,C,W,H,.93),0,1)*255).astype('u1')
