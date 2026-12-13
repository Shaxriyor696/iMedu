# Yurakning katta va toj tomirlari yurak tizimiga ötkaziladi; uzun tomirlarning faqat yurakka yaqin qismi nusxalanadi
import numpy as np,json,re
m=json.load(open('raw/tana.json'));R='raw/'
ld=lambda s:[np.fromfile(R+s+'.p','f4').reshape(-1,3),np.fromfile(R+s+'.n','f4').reshape(-1,3),np.fromfile(R+s+'.i','u4').reshape(-1,3).astype(int),np.fromfile(R+s+'.d','u4').astype(int)]
H=ld('yurak');hp=m['sys']['yurak']['parts']
MV=re.compile(r'ascending aorta|arch of aorta$|^brachiocephalic artery|pulmonary trunk|^(left|right) pulmonary artery|superior vena cava|(left|right) (superior|inferior) pulmonary vein|coronary|conus artery|interventricular|cardiac vein|marginal vein|vein of (left|right) ventricle',re.I)
CP=[(r'^descending thoracic aorta|^descending aorta',1,1.335,9),(r'^left common carotid',1,0,1.425),(r'^left subclavian artery',1,0,1.425),(r'^inferior vena cava',1,1.235,9),(r'brachiocephalic vein$',1,0,1.425)]
for s in ['arteriya','vena']:
    P,N,I,d=ld(s);pt=m['sys'][s]['parts'];drop=np.zeros(len(pt),bool)
    for k,p in enumerate(pt):
        mv=bool(MV.search(p[0])) and not re.search('descending aorta|abdominal',p[0],re.I);c=next((c for c in CP if re.search(c[0],p[0],re.I)),None)
        if not mv and not c: continue
        T=I[d[I[:,0]]==k];X=P.copy()
        if c and not mv:
            lo,hi=c[2],c[3];y=P[T][:,:,1];T=T[((y>lo)&(y<hi)).any(1)&(np.abs(P[T][:,:,0])<.032).all(1)];X[:,1]=np.clip(X[:,1],lo,hi)
            if not len(T): continue
        else: drop[k]=True
        u,iv=np.unique(T,return_inverse=True);iv=iv.reshape(-1,3);q=X[u];b=len(H[0]);H[0]=np.concatenate([H[0],q]);H[1]=np.concatenate([H[1],N[u]]);H[2]=np.concatenate([H[2],iv+b]);H[3]=np.concatenate([H[3],np.full(len(u),len(hp))])
        hp.append([p[0],*[round(float(z),3) for z in (q.min(0)+q.max(0))/2],round(float(np.linalg.norm(np.ptp(q,axis=0))/2),3),p[5],s]);print(s,p[0],len(T))
    keep=~drop;nm=np.cumsum(keep)-1;vk=keep[d];rm=np.cumsum(vk)-1;I=rm[I[vk[I[:,0]]]];P,N,d=P[vk],N[vk],nm[d[vk]];m['sys'][s]['parts']=[p for p,k in zip(pt,keep) if k]
    for a,e,t in zip((P,N,I,d),'pnid',('f4','f4','u4','u4')): a.astype(t).tofile(R+s+'.'+e)
for a,e,t in zip(H,'pnid',('f4','f4','u4','u4')): a.astype(t).tofile(R+'yurak.'+e)
json.dump(m,open(R+'tana.json','w'))
