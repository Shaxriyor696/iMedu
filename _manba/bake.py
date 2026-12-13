import numpy as np, json, time, re
from numba import njit, prange
R='raw/';meta=json.load(open(R+'tana.json'))
def ld(s): return (np.fromfile(R+s+'.p','f4').reshape(-1,3),np.fromfile(R+s+'.n','f4').reshape(-1,3),np.fromfile(R+s+'.i','u4').reshape(-1,3),np.fromfile(R+s+'.d','u4'))
A={s:ld(s) for s in meta['sys']}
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
m=72;k=np.arange(m)+.5;ph=np.arccos(1-2*k/m);th=np.pi*(1+5**.5)*k;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype('f4')
occ={'muskul':['muskul','suyak'],'suyak':['suyak'],'azo':['azo'],'yurak':['yurak'],'arteriya':['arteriya','vena','yurak'],'vena':['arteriya','vena','yurak'],'miya':['miya'],'teri':['teri']}
dist={'muskul':.05,'suyak':.06,'azo':.05,'yurak':.035,'arteriya':.03,'vena':.03,'miya':.02,'teri':.08}
over=[(r'external oblique',(.55,-.75,.0)),(r'gluteus maximus',(.75,-.6,0)),(r'gluteus medius',(.35,-.9,0)),(r'transverse part of trapezius',(1,.1,0)),(r'descending part of trapezius',(.75,-.6,0)),(r'ascending part of trapezius',(.5,.85,0)),(r'rhomboid',(.8,-.6,0)),(r'sternocostal part of pect',(.97,.2,0)),(r'abdominal part of pect',(.75,.65,0)),(r'clavicular part of pect',(.85,-.5,0)),(r'external intercostal',(-.5,-.85,0)),(r'internal intercostal|innermost',(.5,-.85,0)),(r'serratus anterior',(.8,.25,.5))]
for s,(P,N,I,d) in A.items():
    fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);gn=np.stack([sum(np.bincount(I[:,j],fn[:,q],len(P)) for j in range(3)) for q in range(3)],1);gn/=np.linalg.norm(gn,axis=1)[:,None]+1e-15
    if (gn*N).sum(1).mean()<0: gn=-gn
    bd=((gn*N).sum(1)<.75)&(np.linalg.norm(gn,axis=1)>.5);N=np.where(bd[:,None],gn,N).astype('f4');N.tofile(R+s+'.n');print(s,'normal tuzatildi',bd.sum())
    t=time.time();Tt=np.concatenate([A[q][0][A[q][2]] for q in occ[s]]);B=bvh(Tt);o=ao(P,N,D,dist[s],*B)
    # cavity: botiqlik
    e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);cnt=np.bincount(e[:,0],minlength=len(P)).clip(1)
    av=np.stack([np.bincount(e[:,0],P[e[:,1],a],len(P)) for a in range(3)],1)/cnt[:,None];L=av-P;el=np.bincount(e[:,0],np.linalg.norm(P[e[:,1]]-P[e[:,0]],axis=1),len(P))/cnt
    cv=(L*N).sum(1)/(el+1e-7)
    for _ in range(2):
        cv=.5*cv+.5*np.bincount(e[:,0],cv[e[:,1]],len(P))/cnt
        o=.6*o+.4*np.bincount(e[:,0],o[e[:,1]],len(P))/cnt
    ten=np.zeros(len(P));dirs=[]
    for q,p in enumerate(meta['sys'][s]['parts']):
        ix=np.nonzero(d==q)[0];X=P[ix];c=X.mean(0);w,V=np.linalg.eigh(np.cov((X-c).T)+np.eye(3)*1e-12);ax=V[:,2]
        if ax[1]<0: ax=-ax
        if s=='muskul':
            u=(X-c)@ax;b=np.clip(((u-u.min())/(np.ptp(u)+1e-9)*20).astype(int),0,19);r=np.zeros(20)
            for g in range(20):
                Y=X[b==g]
                r[g]=np.linalg.norm(Y-Y.mean(0),axis=1).mean() if len(Y)>3 else np.nan
            ok=~np.isnan(r)
            if ok.sum()>4:
                r=np.interp(np.arange(20),np.nonzero(ok)[0],r[ok]);r=np.convolve(np.pad(r,1,'edge'),[.25,.5,.25],'valid');x=np.interp((u-u.min())/(np.ptp(u)+1e-9)*20-.5,np.arange(20),r/r.max())
                slim=np.clip((np.sqrt(w[2]/max(w[1],1e-12))-2.2)/2,0,1);ends=np.abs((u-u.min())/(np.ptp(u)+1e-9)*2-1)
                ten[ix]=np.clip((.5-x)/.22,0,1)*slim*np.clip((ends-.3)/.3,0,1)
            for rx,v in over:
                if re.search(rx,p[0],re.I): ax=np.array(v,float);ax[0]*=(1 if c[0]>0 else -1);ax/=np.linalg.norm(ax)
        dirs.append([round(float(z),3) for z in ax])
    meta['sys'][s]['dir']=dirs
    np.stack([np.clip(o,0,1),np.clip(.5+cv*1.6,0,1),ten,np.zeros(len(P))],1).__mul__(255).astype('u1').tofile(R+s+'.x');print(s,len(P),len(Tt),round(time.time()-t,1),'ao',np.percentile(o,[5,50,95]).round(2),'cv',np.percentile(cv,[5,50,95]).round(3))
json.dump(meta,open(R+'baked.json','w'))
