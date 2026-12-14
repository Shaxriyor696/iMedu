# Haqiqiy MRT miyasi (studyforrest sub-16, PDDL) -> qismlar. python miya.py <src> <ish papka> <tana.json>
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vol import *;from rays import bvh,ao;import json
SRC,W,TJ=sys.argv[1:4];J=json.load(open(TJ));pp=J['sys']['miya']['parts'];pt=[p[0] for p in pp];mn=np.array(J['min'])
H={s:(pial(f'{SRC}/{s}h.pial'),pial(f'{SRC}/{s}h.white'),annot(f'{SRC}/{s}h.aparc.annot')) for s in 'lr'}
tm=lambda X:X[:,[0,2,1]]*[-1,1,1]
C0=tm(np.concatenate([H[s][0][0] for s in 'lr'])).mean(0);SC=.975;T=np.array([0,1604,-14.])  # kalla suyagi içiga moslandi (fit.py)
M=lambda X:(((tm(X)-C0)*SC+C0+T)/1000).astype('f4');print('teskari: ras=(-X,Z,Y), X=(p*1000-T-C0)/%.3f+C0'%SC,C0)
ix=lambda n,sd=None:[i for i,q in enumerate(pt) if q==n and (sd is None or (pp[i][1]>0)==(sd=='l'))][0]
S2={'l':'Left','r':'Right'}
mp={'superiorfrontal':'{} superior frontal gyrus','frontalpole':'{} superior frontal gyrus','rostralmiddlefrontal':'{} middle frontal gyrus','caudalmiddlefrontal':'{} middle frontal gyrus','parsopercularis':'{} inferior frontal gyrus','parstriangularis':'{} inferior frontal gyrus','parsorbitalis':'{} inferior frontal gyrus','lateralorbitofrontal':'Orbital gyrus','medialorbitofrontal':'Orbital gyrus','precentral':'{} precentral gyrus','paracentral':'{} precentral gyrus','postcentral':'{} postcentral gyrus','superiorparietal':'{} superior parietal lobule','precuneus':'{} superior parietal lobule','inferiorparietal':'{} angular gyrus','supramarginal':'{} supramarginal gyrus','middletemporal':'{} middle temporal gyrus','inferiortemporal':'{} inferior temporal gyrus','fusiform':'{} fusiform gyrus','entorhinal':'{} parahippocampal gyrus','parahippocampal':'{} parahippocampal gyrus','lateraloccipital':'{} occipital lobe','cuneus':'{} occipital lobe','lingual':'{} occipital lobe','pericalcarine':'{} occipital lobe','insula':'{} insula'}
for c in('caudalanteriorcingulate','rostralanteriorcingulate','posteriorcingulate','isthmuscingulate'):mp[c]='{} cingulate gyrus'
meshes=[]
def add(name,P,F,L,full,lite,fast,kind='',cav=None):meshes.append(dict(name=name,P=P.astype('f4'),F=F.astype('i4'),L=np.asarray(L,'i4'),t=[full,lite,fast],kind=kind,cav=cav))
gone=set()
for s in 'lr':
    (P,F,_),(Wt,_,_),A=H[s];P=taubin(P,F,3);L=np.full(len(P),-1)
    for q in set(A):
        k=A==q
        if q in mp:L[k]=ix(mp[q].format(S2[s]),s)
        elif q in('superiortemporal','transversetemporal','bankssts','temporalpole'):
            a='Anterior part of {} superior temporal gyrus'.format(S2[s].lower());b='Posterior part of {} superior temporal gyrus'.format(S2[s].lower());L[k]=np.where(P[k,1]>-12,ix(a),ix(b))
    print(s,len(P),'belgisiz',(L<0).sum());gone|=set(L[L>=0])
    # pial yuza sal siqilgan joylar (egat tubi) tartibda: çuqurlik = sulc
    b=open(f'{SRC}/{s}h.sulc','rb').read();su=np.frombuffer(b[15:],'>f4');assert len(su)==len(P)
    cv=np.clip((su-np.percentile(su,30))/(np.percentile(su,90)-np.percentile(su,30)),0,1)
    add(s+'p',M(P),F,L,95000,25000,9000,'pial',cv);wi=ix(f'White matter of {S2[s].lower()} cerebral hemisphere');gone.add(wi)
    add(s+'w',M(taubin(Wt,F,4)),F,np.where(L<0,wi,L),30000,7000,2500,'oq');meshes[-1]['wi']=wi
v=Vol(SRC)
P,F=v.stem();x,y,z=P.T;sd=lambda n:np.where(x<0,ix(n,'l'),ix(n,'r'));mb=z>6+(y+28.5)*.12;L=np.where(mb,sd('Midbrain'),np.where(z<-16,sd('Medulla oblongata'),sd('Pons')))
L=np.where(mb&(y>-9),sd('Peduncle of midbrain'),L);d=(y<-19)&(abs(x)<10)&(z>7)
L=np.where(d&(z>15),np.where(x<0,ix('Left superior colliculus'),ix('Right superior colliculus')),np.where(d,np.where(x<0,ix('Left inferior colliculus'),ix('Right inferior colliculus')),L));gone|=set(L);print('özan',np.bincount(L)[np.unique(L)])
add('ozan',M(P),F,L,16000,5000,1800)
P,F=v.cereb();L=np.where(P[:,0]<0,ix('Cerebellum','l'),ix('Cerebellum','r'));gone|=set(L);add('cer',M(P),F,L,70000,16000,6000,'cer')
Q0=[];Q1=[]
for n,(a,b) in {'thalamus':(10,49),'caudate nucleus':(11,50),'putamen':(12,51),'globus pallidus':(13,52),'hippocampus':(17,53),'amygdala':(18,54)}.items():
    for s,l in(('l',a),('r',b)):
        P,F=v.nuc([l],1.35,10);i=ix(f'{S2[s]} {n}');gone.add(i);P=M(P);add(n[:4]+s,P,F,np.full(len(P),i),2500,900,300)
        if n!='caudate nucleus':Q0.append(pp[i][1:4]);Q1.append((P.min(0)+P.max(0))/2)
Q0=np.array(Q0);Q1=np.array(Q1);c=Q0.mean(0);B=np.linalg.solve((Q0-c).T@(Q0-c)+np.eye(3)*2e-4,(Q0-c).T@(Q1-Q0));b0=(Q1-Q0).mean(0);print('siljiş mm',(b0*1e3).round(1),'qoldiq',(np.abs(Q1-Q0-b0-(Q0-c)@B).max(0)*1e3).round(1))
# qolgan mayda qismlar yangi yadrolarga ergaşadi, köz kosasi va gipofiz joyida qoladi
stay={ix('Pituitary gland'),ix('Tentorium cerebelli'),ix('External ear')}
for l in('','l'):
    a=np.fromfile(f'{W}/d/{l}a','u2').reshape(-1,4).copy();p=a[:,:3]/65535*J['ext']+mn;k=~np.isin(a[:,3],list(stay))&(p[:,1]>1.555)
    t=np.clip((p[:,2]-.008)/.026,0,1);w=(1-t*t*(3-2*t))*k;p=p+(b0+(p-c)@B)*w[:,None];a[:,:3]=np.round((p-mn)/J['ext']*65535);a.tofile(f'{W}/d/{l}a2')
m=72;k=np.arange(m)+.5;ph=np.arccos(1-2*k/m);th=np.pi*(1+5**.5)*k;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype('f4')
occ=bvh(np.concatenate([q['P'][q['F']] for q in meshes if q['kind'] in('pial','cer') or q['name']=='ozan']))
out=[]
for q in meshes:
    P,F=q['P'],q['F'];N=nrm(P,F);g=q['P'][F];vol=np.einsum('ij,ij->i',g[:,0]-P.mean(0),np.cross(g[:,1]-P.mean(0),g[:,2]-P.mean(0))).sum();assert vol>0,q['name']
    o=ao(P,N,D,.014,*occ) if q['kind'] in('pial','cer') or q['name']=='ozan' else np.full(len(P),.8,'f4')
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);n=np.bincount(e[:,0],minlength=len(P)).clip(1)
    for _ in range(2):o=.5*o+.5*np.bincount(e[:,0],o[e[:,1]],len(P))/n
    cv=q['cav'] if q['cav'] is not None else np.zeros(len(P))
    X=np.stack([np.clip(o,0,1),.5+.5*cv,np.zeros(len(P)),np.zeros(len(P))],1)
    for e,a in(('p',P),('n',N),('i',F.astype('u4')),('d',q['L']),('x',(X*255).astype('u1'))):a.tofile(f"{W}/d/{q['name']}.{e}")
    out.append(dict(name=q['name'],t=q['t'],kind=q['kind'],wi=q.get('wi',-1)));print(q['name'],len(P),len(F),'ao',np.percentile(o,[5,50,95]).round(2))
json.dump(dict(m=out,gone=[int(i) for i in gone]),open(W+'/d/meshes.json','w'))
