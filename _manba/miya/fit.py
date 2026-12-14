import sys;S=sys.argv[1];sys.path.insert(0,S+'/w')
from lib import *;import json,os;from scipy.optimize import minimize
J=json.load(open(os.path.expanduser('~/iMedu/assets/tana/tana.json')));pt=[p[0] for p in J['sys']['suyak']['parts']]
rx=[i for i,n in enumerate(pt) if any(w in n.lower() for w in('frontal bone','parietal bone','occipital bone','temporal bone','sphenoid'))];print([pt[i] for i in rx])
a=np.fromfile('d/suyak.a','u2').reshape(-1,4);P=(a[:,:3]/65535*J['ext']+np.array(J['min']))*1000;I=np.fromfile('d/suyak.i','u4').reshape(-1,3)
F=I[np.isin(a[I[:,0],3],rx)];r=np.random.default_rng(0)
A,B,C=P[F[:,0]],P[F[:,1]],P[F[:,2]];ar=np.linalg.norm(np.cross(B-A,C-A),axis=1);k=r.choice(len(F),600000,p=ar/ar.sum());u=r.random((2,len(k)));u[:,u.sum(0)>1]=1-u[:,u.sum(0)>1];Q=A[k]+(B-A)[k]*u[0][:,None]+(C-A)[k]*u[1][:,None]
c0=np.array([-.65,1640,-20.])
def bins(X):
    d=X-c0;R=np.linalg.norm(d,axis=1);th=((np.arctan2(d[:,0],d[:,2])+np.pi)/(2*np.pi)*90).astype(int)%90;ph=((d[:,1]/R+1)/2*45).astype(int).clip(0,44);return th*45+ph,R
b,R=bins(Q);inn=np.full(90*45,np.inf);np.minimum.at(inn,b,R)
X=np.concatenate([pial(S+f'/src/{s}h.pial')[0] for s in 'lr'])[:,[0,2,1]]*[-1,1,1]
def cl(t,s=1,rot=0):
    c,q=np.cos(rot),np.sin(rot);Y=(X-X.mean(0))*s;Y=np.stack([Y[:,0],Y[:,1]*c-Y[:,2]*q,Y[:,1]*q+Y[:,2]*c],1)+X.mean(0)+t
    bb,RR=bins(Y);o=np.zeros(90*45);np.maximum.at(o,bb,RR);k=(o>0)&np.isfinite(inn)&((np.arange(4050)%45)>18);return (inn-o)[k]
for s in(1,.985,.97):
  for rot in (-.12,-.06,0,.06,.12):
    f=lambda t:np.mean(np.clip(2-cl(np.array([-.65,1610,-11])+t*5,s,rot),0,None)**2)
    m=minimize(f,np.zeros(3),method='Nelder-Mead',options=dict(xatol=.02,fatol=1e-3,initial_simplex=np.vstack([np.zeros(3),np.eye(3)])));m.x=np.array([-.65,1610,-11])+m.x*5;g=cl(m.x,s,rot);print(s,rot,m.x.round(1),round(m.fun,2),np.percentile(g,[1,5,25,50,75]).round(1))
print('---')
for s in(.97,.98,.99,1):
  for y in(1602,1604,1606):
    for z in(-15,-13):
      g=cl(np.array([0,y,z]),s,0);print(s,y,z,np.percentile(g,[0,1,3,10,50,90]).round(1))
