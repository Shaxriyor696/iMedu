import numpy as np,json,re
from scipy import ndimage as N;from scipy.spatial import ConvexHull,Delaunay,cKDTree;from skimage.measure import marching_cubes
m=json.load(open('raw/tana.json'))
def mesh(s,rx):
    P=np.fromfile(f'raw/{s}.p','f4').reshape(-1,3);I=np.fromfile(f'raw/{s}.i','u4').reshape(-1,3);d=np.fromfile(f'raw/{s}.d','u4');ids=[i for i,p in enumerate(m['sys'][s]['parts']) if re.search(rx,p[0],re.I)];T=P[I[np.isin(d[I[:,0]],ids)]]
    r=np.random.default_rng(1).random((len(T),6,2));r=np.where(r.sum(-1,keepdims=True)>1,1-r,r);Q=T[:,None,0]+r[...,:1]*(T[:,None,1]-T[:,None,0])+r[...,1:]*(T[:,None,2]-T[:,None,0]);return np.concatenate([P[np.isin(d,ids)],Q.reshape(-1,3)])
h=.002;lo=np.array([-.15,1.07,-.12]);hi=np.array([.15,1.48,.12]);S=np.ceil((hi-lo)/h).astype(int);ax=[lo[k]+h*np.arange(S[k]) for k in range(3)]
wall=np.concatenate([mesh('suyak',r' rib$|costal cart|manubrium|sternum|thoracic vertebra'),mesh('muskul','intercostal')]);V=np.zeros(S,bool)
X,Z=np.meshgrid(ax[0],ax[2],indexing='ij');q=np.stack([X.ravel(),Z.ravel()],1)
for j,y in enumerate(ax[1]):
    w=wall[np.abs(wall[:,1]-y)<.016]
    if len(w)<30: continue
    V[:,j]=(Delaunay(w[:,[0,2]][ConvexHull(w[:,[0,2]]).vertices]).find_simplex(q)>=0).reshape(X.shape)
V=N.gaussian_filter(V.astype(float),3)>.5
def near(P,r):
    g=np.ones(S,bool);i=((P-lo)/h).round().astype(int);ok=((i>=0)&(i<S)).all(1);i=i[ok];g[tuple(i.T)]=False;return N.distance_transform_edt(g)*h<r
V=(N.distance_transform_edt(V)*h>.0035)&~near(wall,.0045)
D=mesh('muskul','diaphragm');t=cKDTree(D[:,[0,2]]);dd,ii=t.query(q,k=40,distance_upper_bound=.012);top=np.where(np.isfinite(dd),np.append(D[:,1],-9)[ii],-9).max(1).reshape(X.shape)
V&=ax[1][None,:,None]>np.where(top>0,top+.003,1.13)[:,None,:]
med=near(np.concatenate([mesh('yurak','wall'),mesh('arteriya',r'aorta|pulmonary trunk|brachiocephalic'),mesh('vena',r'vena cava|brachiocephalic vein|azygos'),mesh('azo',r'^trachea|esophagus')]),.0035);med=N.binary_closing(med,iterations=4)
V&=~med;V&=~near(mesh('suyak','thoracic vertebra'),.006);V&=(np.abs(ax[0]-.004)>.010)[:,None,None]
E=N.distance_transform_edt
def opn(v,r): e=E(v)>r;return E(~e)<=r
def cls(v,r): return E(E(~v)<=r)>r
V=opn(V,4.5);V=cls(np.pad(V,12),7)[12:-12,12:-12,12:-12]&(np.abs(ax[0]-.004)>.010)[:,None,None]&~N.binary_erosion(med,iterations=2);V=opn(V,5.5);V=N.binary_fill_holes(V);L,n=N.label(V);sz=N.sum(V,L,range(1,n+1));big=np.argsort(sz)[::-1][:2]+1;print('litr',sorted(sz*h**3*1000)[-3:])
Y=ax[1][None,:,None];Zz=ax[2][None,None,:];Xx=ax[0][:,None,None];low=Y<1.375-(Zz+.07)*1.45+.006*np.sin(Xx*55)+.004*np.sin(Zz*60+1);parts=[]
for b in big:
    v=L==b;cx=(v.any((1,2))*ax[0]).sum();right=cx<0;v=N.gaussian_filter(v.astype(float),3.2)>.5;mid=Y>1.316+.10*(Zz-.03)+.005*np.sin(Xx*60)
    lob={'Inferior lobe of %s lung':v&low}
    if right: lob['Superior lobe of %s lung']=v&~low&mid;lob['Middle lobe of %s lung']=v&~low&~mid
    else: lob['Superior lobe of %s lung']=v&~low
    for k,w in lob.items(): parts.append((k%('right' if right else 'left'),w))
ALL=np.any([w for _,w in parts],0);ALL=E(ALL)*h>.0025
P=np.fromfile('raw/azo.p','f4').reshape(-1,3);n0=np.fromfile('raw/azo.n','f4').reshape(-1,3);I=np.fromfile('raw/azo.i','u4').reshape(-1,3);d=np.fromfile('raw/azo.d','u4');m['sys']['azo']['parts']=[p for p in m['sys']['azo']['parts'] if 'lobe of left lung' not in p[0] and 'lobe of right lung' not in p[0]];k0=len(m['sys']['azo']['parts']);keep=d<k0;nk=keep.sum();P,n0,d=P[keep],n0[keep],d[keep];I=I[(I<nk).all(1)]
br=np.array([bool(re.search('bronch',p[0],re.I)) for p in m['sys']['azo']['parts']]);g=np.clip(((P-lo)/h).round().astype(int),0,np.array(S)-1);out=br[d]&~ALL[tuple(g.T)]&(np.abs(P[:,0])>.024);th=np.array(['thymus' in p[0] for p in m['sys']['azo']['parts']]);I=I[~(out[I].any(1)|th[d[I[:,0]]])];print('bronx çeti olindi',out.sum())
for k,w in parts:
    f=N.gaussian_filter(np.pad(w.astype('f4'),3),1.5)[::1,::1,::1];v,i,_,_=marching_cubes(f,.5,step_size=2);v=(v-3)*h+lo
    e=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);c=np.bincount(e[:,0],minlength=len(v)).clip(1)
    for it in range(14):
        a=np.stack([np.bincount(e[:,0],v[e[:,1],q],len(v)) for q in range(3)],1)/c[:,None];v=v+(.5 if it%2==0 else -.52)*(a-v)
    fn=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]])
    if (fn*(v[i].mean(1)-v.mean(0))).sum()<0: i=i[:,::-1];fn=-fn
    nn=np.zeros_like(v);[np.add.at(nn,i[:,q],fn) for q in range(3)];nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
    I=np.concatenate([I,i.astype('u4')+len(P)]);P=np.concatenate([P,v.astype('f4')]);n0=np.concatenate([n0,nn.astype('f4')]);d=np.concatenate([d,np.full(len(v),len(m['sys']['azo']['parts']),'u4')])
    m['sys']['azo']['parts'].append([k,*[round(float(z),3) for z in (v.min(0)+v.max(0))/2],round(float(np.linalg.norm(np.ptp(v,axis=0))/2),3),0]);print(k,len(i),v.min(0).round(3),v.max(0).round(3))
P.tofile('raw/azo.p');n0.astype('f4').tofile('raw/azo.n');I.astype('u4').tofile('raw/azo.i');d.astype('u4').tofile('raw/azo.d');json.dump(m,open('raw/tana.json','w'))
