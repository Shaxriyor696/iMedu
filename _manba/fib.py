# Har muskul uçun tola yöli: garmonik maydon (boşi→oxiri), söng har nuqta öz tolasining örta kesimdagi örniga boğlanadi
import numpy as np,json,re,time
import sys;DBG=len(sys.argv)>1
import scipy.sparse.csgraph
import scipy.sparse as sp,scipy.sparse.linalg as sl
R='raw/';m=json.load(open(R+'baked.json'))['sys']['muskul'];P=np.fromfile(R+'muskul.p','f4').reshape(-1,3).astype(float);I=np.fromfile(R+'muskul.i','u4').reshape(-1,3).astype(int);d=np.fromfile(R+'muskul.d','u4')
Q=P.copy();U=np.zeros(len(P));t0=time.time();bad=0;tot=los=0;slim_n=0
const=re.compile(r'oblique|intercostal|innermost|transversus abd|diaphragm|platysma|membrane|fascia|ligament|retinac|mylohyoid',re.I)
td=d[I[:,0]]
YZ=np.load('yuz/q.npz');K0=int(YZ['K0']);v0=int(YZ['v0'])
for k,p in enumerate(m['parts'][:K0]):
    ix=np.nonzero(d==k)[0];
    if len(ix)<8: continue
    T=I[td==k];inv=np.full(len(P),-1);inv[ix]=np.arange(len(ix));T=inv[T];X=P[ix];n0=len(X)
    w_,V_=np.linalg.eigh(np.cov((X-X.mean(0)).T)+np.eye(3)*1e-12)
    if np.sqrt(w_[2]/w_[1])>2.3 and not const.search(p[0]) and not re.search('pector|trapez|latiss|glut|deltoid|serrat',p[0],re.I):
        # uzun muskul: örta çiziq + köndalang kesim koordinatasi
        ax=V_[:,2]
        A3=X[T];ar=np.linalg.norm(np.cross(A3[:,1]-A3[:,0],A3[:,2]-A3[:,0]),axis=1);rg=np.random.default_rng(3);pk=rg.choice(len(T),6000,p=ar/ar.sum());b=rg.random((6000,2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);S=A3[pk,0]+b[:,:1]*(A3[pk,1]-A3[pk,0])+b[:,1:]*(A3[pk,2]-A3[pk,0])
        tt_=S@ax;lo,hi=(X@ax).min(),(X@ax).max();nb_=24;gr=np.linspace(lo,hi,nb_);sg=(hi-lo)/nb_*1.1
        wt=np.exp(-((tt_[:,None]-gr[None])/sg)**2)+1e-9;C=(wt.T@S)/wt.sum(0)[:,None]
        tg=np.gradient(C,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
        for _ in range(3):  # tekislikni egri çiziqqa moslaş
            j=np.argmin(((S[:,None]-C[None])**2).sum(-1)+1e-9,1)
            sc_=np.cumsum(np.r_[0,np.linalg.norm(np.diff(C,axis=0),axis=1)]);pr=sc_[j]+((S-C[j])*tg[j]).sum(1);gg=np.linspace(pr.min(),pr.max(),nb_);sg=(gg[-1]-gg[0])/nb_*1.1;wt=np.exp(-((pr[:,None]-gg[None])/sg)**2)+1e-9;C=(wt.T@S)/wt.sum(0)[:,None];tg=np.gradient(C,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
        sc_=np.cumsum(np.r_[0,np.linalg.norm(np.diff(C,axis=0),axis=1)])
        rad=np.sqrt((wt.T@(((S[:,None]-C[None])**2).sum(-1)*np.eye(nb_)[np.argmax(wt,1)]).sum(1)[:,None]).ravel()/wt.sum(0)) if 0 else np.array([np.sqrt((wt[:,k_]*(((S-C[k_])-((S-C[k_])@tg[k_])[:,None]*tg[k_])**2).sum(1)).sum()/wt[:,k_].sum()) for k_ in range(nb_)])
        F=np.zeros((nb_,3));f0=V_[:,1];f0=f0-tg[0]*(f0@tg[0]);F[0]=f0/np.linalg.norm(f0)
        for k_ in range(1,nb_): v=F[k_-1]-tg[k_]*(F[k_-1]@tg[k_]);F[k_]=v/np.linalg.norm(v)
        B=np.cross(tg,F);j=np.argmin(((X[:,None]-C[None])**2).sum(-1),1);pr=np.clip(sc_[j]+((X-C[j])*tg[j]).sum(1),0,sc_[-1])
        it=lambda M:np.stack([np.interp(pr,sc_,M[:,q_]) for q_ in range(3)],1)
        c_i,f_i,b_i=it(C),it(F),it(B);ra=np.clip(np.interp(pr,sc_,rad),rad.max()*.22,None);k1=((X-c_i)*f_i).sum(1)/ra*rad.max()*.8;k2=((X-c_i)*b_i).sum(1)/ra*rad.max()*.8
        Q[ix]=X.mean(0)+np.outer(k1,F[nb_//2])+np.outer(k2,B[nb_//2])+np.outer(pr-sc_[-1]/2,tg[nb_//2])*.03;U[ix]=pr/sc_[-1];slim_n+=1;continue
    while len(X)<3000 and len(T): # siyrak muskul maydalanadi
        e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);ue,ie=np.unique(e,axis=0,return_inverse=True);ie=ie.reshape(3,-1)+len(X);X=np.concatenate([X,(X[ue[:,0]]+X[ue[:,1]])/2]);a,b,c_=ie;T=np.concatenate([np.stack([T[:,0],a,c_],1),np.stack([a,T[:,1],b],1),np.stack([c_,b,T[:,2]],1),np.stack([a,b,c_],1)])
    n=len(X);ax=np.array(m['dir'][k]);ax/=np.linalg.norm(ax);s=X@ax;s=(s-s.min())/(np.ptp(s)+1e-9)
    c=X.mean(0);flat=X-np.outer((X-c)@ax,ax)
    cst=bool(const.search(p[0]))
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);ln=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1)+1e-6
    W=sp.csr_matrix((1/ln,(e[:,0],e[:,1])),shape=(n,n));L=sp.diags(np.asarray(W.sum(1)).ravel())-W
    fx=(s<.07)|(s>.93);g=np.where(s>.5,1.,0.);fr=~fx
    A=(L+1e-6*sp.eye(n)).tocsr()
    if fr.sum()<5: Q[ix]=flat[:n0];continue
    u=g.copy()
    try: u[fr]=sl.spsolve(A[fr][:,fr].tocsc(),-A[fr][:,fx]@g[fx]+1e-6*s[fr])
    except Exception: u=s;bad+=1
    u=.75*u+.25*s
    # uçburçak gradienti → nuqta yönalişi
    a,b,cc=X[T[:,0]],X[T[:,1]],X[T[:,2]];N=np.cross(b-a,cc-a);A2=(N**2).sum(1)+1e-18
    G=(u[T[:,0],None]*np.cross(N,cc-b)+u[T[:,1],None]*np.cross(N,a-cc)+u[T[:,2],None]*np.cross(N,b-a))/A2[:,None]
    D=np.zeros((n,3));ar=np.sqrt(A2)
    for j in range(3): 
        for q in range(3): D[:,q]+=np.bincount(T[:,j],G[:,q]*ar,n)
    for _ in range(3): D=.5*D+.5*(W@D)/np.asarray(W.sum(1)).ravel()[:,None]
    D/=np.linalg.norm(D,axis=1)[:,None]+1e-12
    gm=np.linalg.norm(G,axis=1);gm=sum(np.bincount(T[:,j],gm*ar,n) for j in range(3))/np.maximum(sum(np.bincount(T[:,j],ar,n) for j in range(3)),1e-18)
    if cst:
        FN=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);VN=np.stack([sum(np.bincount(T[:,j],FN[:,q],n) for j in range(3)) for q in range(3)],1);VN/=np.linalg.norm(VN,axis=1)[:,None]+1e-12
        for _ in range(4): VN=.4*VN+.6*(W@VN)/np.asarray(W.sum(1)).ravel()[:,None];VN/=np.linalg.norm(VN,axis=1)[:,None]+1e-12
        u=s.copy();D=ax-VN*(VN@ax)[:,None];gm=np.linalg.norm(D,axis=1)/(np.ptp(X@ax)+1e-9);D/=np.linalg.norm(D,axis=1)[:,None]+1e-12
    mid=np.median(u[np.abs(s-.5)<.06]) if (np.abs(s-.5)<.06).any() else np.median(u);D*=np.where(u>mid,-1,1)[:,None]  # örtaga qarab
    # halqadagi qaysi qirrani kesib ötadi
    hit=np.zeros(n)-1e9;ia=np.arange(n);ib=np.arange(n);tt=np.zeros(n)
    for j in range(3):
        v,v1,v2=T[:,j],T[:,(j+1)%3],T[:,(j+2)%3];e1=X[v1]-X[v];e2=X[v2]-X[v];dv=D[v]
        g11=(e1*e1).sum(1);g12=(e1*e2).sum(1);g22=(e2*e2).sum(1);r1=(dv*e1).sum(1);r2=(dv*e2).sum(1);dt=g11*g22-g12**2+1e-20
        x=(r1*g22-r2*g12)/dt;y=(r2*g11-r1*g12)/dt;sc=np.where(x+y>0,np.minimum(x,y)/(np.abs(x)+np.abs(y)+1e-12),-9.)
        o=np.argsort(sc);v=v[o];val=sc[o];better=np.zeros(n)-1e9;better[v]=val;w=better>hit
        idx=np.full(n,-1);idx[v]=o;q=np.nonzero(w&(idx>=0))[0];f=idx[q];hit[q]=better[q];ia[q]=T[f,(j+1)%3];ib[q]=T[f,(j+2)%3];xx=np.clip(x[f],0,None);yy=np.clip(y[f],0,None);tt[q]=yy/(xx+yy+1e-12)
    band=np.abs(u-mid)<.035+1e-9
    if band.sum()<4: band=np.abs(u-mid)<=np.sort(np.abs(u-mid))[min(n-1,6)]
    stuck=hit<-.2
    own=X.copy();own[band]+=(D*np.clip(np.abs(u-mid)/(gm+1e-6),0,.025)[:,None])[band];f=own.copy();ok=(band|stuck).astype(float)
    for _ in range(700):
        nf=(1-tt)[:,None]*f[ia]+tt[:,None]*f[ib];nf[band]=own[band];nf[stuck]=own[stuck]
        if np.abs(nf-f).max()<2e-5: f=nf;break
        f=nf
    for _ in range(700): ok=np.maximum((band|stuck),((1-tt)*ok[ia]+tt*ok[ib]))
    if DBG and re.search('sartorius',p[0],re.I):
        nc,lb=sp.csgraph.connected_components(W);print(p[0],'n',n,'bolak',nc,np.bincount(lb)[:6],'band',band.sum(),'stuck',stuck.sum(),'ok<.9',(ok<.9).sum(),'ax',ax.round(2),'mid',mid.round(2),'u',np.percentile(u,[5,25,50,75,95]).round(2))
    tot+=n;los+=(ok<.9).sum();f=np.where((ok<.9)[:,None],flat,f);Q[ix]=f[:n0];U[ix]=u[:n0]
mn=np.array(json.load(open(R+'tana.json'))['min']);ext=json.load(open(R+'tana.json'))['ext'];Q[v0:]=YZ['q']+mn
q=np.clip((Q-mn)/ext*65535,0,65535).round().astype('<u2');out=np.zeros((len(P),4),'<u2');out[:,:3]=q;out.tofile(R+'muskul.q');x=np.fromfile(R+'muskul.x','u1').reshape(-1,4)
for k,p in enumerate(m['parts']):
    if re.search('external oblique',p[0],re.I):
        ix=np.nonzero(d==k)[0];X=P[ix];edge=.078-.03*np.clip((.98-X[:,1])/.1,-1.5,1)*0-.02*np.clip((X[:,1]-1.1)/.12,0,1);t=np.clip((edge+.012-np.abs(X[:,0]))/.024,0,1)*(X[:,2]>0);x[ix,2]=(t*215).astype('u1')
    if re.search('platysma',p[0],re.I): x[d==k,2]=0
x[v0:,2]=(YZ['t']*255).astype('u1');x.tofile(R+'muskul.x');print('uzun',slim_n,'ok',bad,'yetmagan %',round(los/tot*100,1),round(time.time()-t0),'s')
