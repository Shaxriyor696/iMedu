import numpy as np
from numba import njit, prange

def bvh(T):
    n=len(T);lo=T.min(1);hi=T.max(1);c=(lo+hi)/2;order=np.arange(n);nodes=[]
    st=[(0,n,-1,0)];NL=[];NH=[];NA=[];NB=[]
    while st:
        a,b,par,side=st.pop();k=len(NA);o=order[a:b];NL.append(lo[o].min(0));NH.append(hi[o].max(0));NA.append(a);NB.append(b-a)
        if par>=0 and side==1: NB[par]=-k
        if b-a>6:
            ext=c[o].max(0)-c[o].min(0);ax=int(ext.argmax());m=(b-a)//2;order[a:b]=o[np.argpartition(c[o,ax],m)]
            st.append((a+m,b,k,1));st.append((a,a+m,k,0))
    return np.array(NL,'f4'),np.array(NH,'f4'),np.array(NA,'i4'),np.array(NB,'i4'),T[order].astype('f4')
@njit(fastmath=True)
def hit(ox,oy,oz,dx,dy,dz,tm,NL,NH,NA,NB,T):
    ix=1/(dx if abs(dx)>1e-9 else 1e-9);iy=1/(dy if abs(dy)>1e-9 else 1e-9);iz=1/(dz if abs(dz)>1e-9 else 1e-9)
    st=np.empty(64,np.int32);sp=1;st[0]=0;best=tm
    while sp:
        sp-=1;k=st[sp]
        a=(NL[k,0]-ox)*ix;b=(NH[k,0]-ox)*ix;t0=min(a,b);t1=max(a,b)
        a=(NL[k,1]-oy)*iy;b=(NH[k,1]-oy)*iy;t0=max(t0,min(a,b));t1=min(t1,max(a,b))
        a=(NL[k,2]-oz)*iz;b=(NH[k,2]-oz)*iz;t0=max(t0,min(a,b));t1=min(t1,max(a,b))
        if t1<max(t0,0) or t0>best: continue
        if NB[k]<0: st[sp]=k+1;st[sp+1]=-NB[k];sp+=2;continue
        for q in range(NA[k],NA[k]+NB[k]):
            v=T[q];e1x=v[1,0]-v[0,0];e1y=v[1,1]-v[0,1];e1z=v[1,2]-v[0,2];e2x=v[2,0]-v[0,0];e2y=v[2,1]-v[0,1];e2z=v[2,2]-v[0,2]
            px=dy*e2z-dz*e2y;py=dz*e2x-dx*e2z;pz=dx*e2y-dy*e2x;det=e1x*px+e1y*py+e1z*pz
            if abs(det)<1e-14: continue
            f=1/det;sx=ox-v[0,0];sy=oy-v[0,1];sz=oz-v[0,2];u=f*(sx*px+sy*py+sz*pz)
            if u<0 or u>1: continue
            qx=sy*e1z-sz*e1y;qy=sz*e1x-sx*e1z;qz=sx*e1y-sy*e1x;w=f*(dx*qx+dy*qy+dz*qz)
            if w<0 or u+w>1: continue
            t=f*(e2x*qx+e2y*qy+e2z*qz)
            if t>1e-5 and t<best: best=t
    return best
@njit(parallel=True,fastmath=True)
def ao(P,N,D,tm,NL,NH,NA,NB,T):
    n=len(P);o=np.empty(n,np.float32);m=len(D)
    for i in prange(n):
        nx,ny,nz=N[i,0],N[i,1],N[i,2];s=0.;w=0.;e=.0006
        for j in range(m):
            dx,dy,dz=D[j,0]+nx*1.02,D[j,1]+ny*1.02,D[j,2]+nz*1.02;l=(dx*dx+dy*dy+dz*dz)**.5
            if l<1e-4: continue
            t=hit(P[i,0]+nx*e,P[i,1]+ny*e,P[i,2]+nz*e,dx/l,dy/l,dz/l,tm,NL,NH,NA,NB,T);s+=min(1,(t/tm))**.6;w+=1
        o[i]=s/w
    return o
