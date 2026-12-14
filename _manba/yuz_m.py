# ---- muskullar (çap tomon koordinatalari; öngi özi hisoblanadi) ----
c_,s_=np.cos,np.sin
def blob(cx,cy,l,r,t,b,k=1.):
    def f(p):
        x,y=c_(p),s_(p);return np.array([cx+(r if x>0 else l)*np.sign(x)*abs(x)**k,cy+(t if y>0 else b)*np.sign(y)*abs(y)**k])
    return f
# Köz aylana muskuli
def lid(A,E,u,rt,rb):
    ey=samp(gaussian_filter(np.where(eye>0,eye,nsm(eye,6)),1.5),A,E);w=np.clip((.42-u)/.2,0,1)[:,None];ok=ey>.05;r0=ey+(2.3-1.0*np.clip(1-u/.07,0,1)[:,None]**2)*mm
    rt=np.where(ok,np.maximum(rt,ey+1.7*mm),rt);rt=rt*(1-w)+np.where(ok,np.maximum(r0,rt*0+r0),rt)*w;rb=np.where(ok&(u[:,None]<.42),ey+.25*mm,rb);return rt,np.minimum(rb,rt-.25*mm)
ring('orbicularis oculi',blob(24.6,-3.1,10.2,10.6,3.6,3.2,.92),blob(27,-1.5,20.5,23,19,19,.94),1.7,nu=30,nv=80,rin=lid)
# Labning qizil hoşiyasi va oğiz aylana muskuli
MY=-39.4
def lipo(p):
    x,y=c_(p),s_(p);a=15.8*np.sign(x)*abs(x)**.95
    if y>0: h=3.7*abs(y)**.85*(1-.2*np.exp(-(a/2.4)**2))
    else: h=-3.9*abs(y)**.85
    return np.array([a,MY+h])
lips=lambda a,e:samp(gaussian_filter(skf,1.2),a,e)
ring('red lip',lambda p:np.array([15.6*np.sign(c_(p))*abs(c_(p))**.95,MY+.12*s_(p)]),lipo,3.6,nu=16,nv=84,sides=(1,),lay=2.0,base=lips,fib=False,hp=lambda u:np.clip(1.08*np.sin(np.clip(u**.75,0,1)*np.pi),0,1)**.55)
ring('orbicularis oris',lambda p:(lipo(p)-[0,MY])*[.985,.97]+[0,MY],blob(0,MY,24.5,24.5,11.6,11.2,.92),2.2,nu=24,nv=96,sides=(1,),lay=.5,hp=lambda u:np.clip(u/.08,0,1)**.5*np.clip((1-u)/.75,0,1)**.6)
# Peşona va burun
fan('frontalis',[[(1.2,9),(1.8,23),(3.2,36),(5.5,49)],[(11,10),(12,25),(14,39),(17,51)],[(23,13),(25,28),(28,40),(32,50)],[(37,13),(40,25),(43.5,36),(48,45)]],T=1.9,lay=(1.5,.2),nu=40,nv=38,fray=(.01,.06),sharp=9,endth=(.5,.1))
fan('procerus',[[(.4,-2),(.4,7),(.8,18)],[(4.6,-4),(4.6,7),(8,17)]],T=1.4,lay=(-.2,1.3),nu=10,nv=20,ten=(.1,0))
fan('nasalis (transverse part)',[[(13.5,-23),(9.5,-14),(5,-6),(.5,-3)],[(14,-26),(11.5,-19),(7.5,-12.5),(.5,-11.5)]],T=1.2,lay=(1.2,-.5),nu=20,nv=26)
fan('nasalis (alar part)',[[(12.5,-29),(11.5,-23),(8,-17.5),(4.5,-15.5)],[(7,-30),(7.5,-26.5),(6,-23),(3.5,-20)]],T=1.1,lay=(1.2,-.4),nu=14,nv=22)
fan('levator labii superioris alaeque nasi',[[(6.5,2),(8.8,-9),(11.2,-20),(9.5,-33)],[(9,3),(12.5,-9),(16,-21),(14,-33)]],T=1.6,lay=(.1,1.2),nu=12,nv=34)
fan('levator labii superioris',[[(15,-15),(14.5,-24),(11.5,-33.5)],[(29,-15.5),(23,-25),(17,-34)]],T=1.8,lay=(1.6,1.3),nu=18,nv=30,ten=(.1,0))
fan('zygomaticus minor',[[(35.5,-17),(27,-26),(16.5,-34.5)],[(40,-18.5),(31,-27.5),(18.5,-36)]],T=1.7,lay=(1.2,1.1),nu=10,nv=32,ten=(.1,0))
fan('zygomaticus major',[[(45.5,-19),(34.5,-29),(21,-38)],[(52.5,-21.5),(39,-32),(21.5,-40.3)]],T=2.6,lay=(.9,.9),nu=14,nv=36,ten=(.1,0))
fan('levator anguli oris',[[(17.5,-24.5),(19.5,-31),(20.5,-38)],[(27,-25),(25.5,-32),(23,-39)]],T=2.,lay=(4.2,1.8),nu=12,nv=24)
fan('depressor labii inferioris',[[(4,-55.8),(3.2,-51),(2.4,-45.6)],[(22,-57),(16.5,-52),(11.5,-45.2)]],T=1.8,lay=(1.6,1.2),nu=18,nv=26)
fan('mentalis',[[(.9,-58.5),(1,-54),(1.4,-50)],[(9,-58.5),(7.5,-54),(5,-50)]],T=3.,lay=(.2,1.8),nu=14,nv=18)
fan('depressor anguli oris',[[(14,-59),(16.5,-52),(20,-41)],[(37,-61),(29,-52),(23.5,-41)]],T=2.,lay=(.8,.7),nu=20,nv=32,fray=(.05,.02))
fan('risorius',[[(56,-43),(40,-41.8),(21,-39.6)],[(58,-48.5),(41,-45.2),(21.5,-41.8)]],T=1.1,lay=(-.5,.9),nu=12,nv=34,fray=(.2,.03),endth=(.05,.5))
# Çuqur qatlam
deep=lambda a,e:np.minimum(samp(sk,a,e)-9.5*mm,samp(S,a,e)-2.5*mm)
tk=gaussian_filter(np.where(M['teeth']>0,M['teeth'],nsm(M['teeth'],8)),4)
def buc(a,e): return np.maximum(deep(a,e),np.where(np.abs(a)<40,samp(tk,a,e)+1.5*mm,0))
fan('buccinator',[[(58,-31),(42,-31.5),(30,-33.5),(21,-37.5)],[(59,-39),(42,-39.5),(30,-40),(21,-39.8)],[(57,-49),(42,-48.5),(30,-46.5),(21,-42)]],T=2.4,lay=(2.5,-5.0),nu=26,nv=36,base=buc,sharp=8)
man=gaussian_filter(np.where((M['skull']>.03)&(M['skull']<.12),M['skull'],nsm(np.where(M['skull']<.12,M['skull'],0),8)),5)
def mas(a,e):
    b=samp(sk,a,e)-5.6*mm;return np.minimum(b,samp(man,a,e)+14*mm)
fan('masseter',[[(41,-27.5),(47,-40),(55,-57)],[(52,-22),(60,-38),(68,-59.5)],[(66,-18),(73,-34),(79,-57)],[(82,-15.5),(84,-30),(84,-50)]],T=8.,lay=(.6,1.4),nu=36,nv=40,ten=(.13,0),base=mas,sharp=3.2,fray=(.005,.02),endth=(.12,.2))
arch=gaussian_filter(np.where(M['skull']>0,M['skull'],nsm(M['skull'],4)),2)
def tem(a,e):
    w=np.clip((-6.5-e)/5.,0,1);w=w*w*(3-2*w);top=np.maximum(samp(sk,a,e)-4.6*mm,np.where(e>-6,samp(arch,a,e)+2.4*mm,0));return top*(1-w)+np.minimum(top,samp(arch,a,np.minimum(e,-14))-9*mm)*w
fan('temporalis',[[(45.5,13),(47.5,5),(50,-8),(50,-25)],[(49,25),(50.5,12),(53.5,-8),(51.5,-25)],[(59,35),(57.5,17),(57,-8),(52.5,-25)],[(74,40.5),(68,20),(60.5,-7),(53.5,-25)],[(91,39.5),(80,19),(65,-6),(54.5,-25)],[(106,32),(91,13),(70,-5),(56,-25)],[(116,18),(101,6),(76,-5),(57.5,-25)],[(116,3),(103,-2),(82,-7),(59,-25)]],T=4.4,nu=56,nv=44,ten=(0,.33),base=tem,sharp=10,fray=(.012,.0),wob=.3,endth=(.15,.5))
# Boş payi (galea) va ensa muskuli: orqa-old yöy böyiça
def cap_(name,rows,T,tn,sides,nu,nv,lay=.4,sh=14):
    for sd,pre in sides:
        u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);L0,L1=rows(v);lam=np.radians(L0+(L1-L0)*u[:,None])*sd;ps=np.radians(np.broadcast_to(PS(name,v,u),lam.shape)+(n1(nu,nu/2.5,1.6)[:,None]*(1-2*v)*(name[0]=='o')))
        x=np.sin(lam);y=np.cos(lam)*np.sin(ps);z=np.cos(lam)*np.cos(ps);a=np.degrees(np.arctan2(x,z));e=np.degrees(np.arcsin(np.clip(y,-1,1)))
        b=samp(S,a,e);p=np.clip(1-np.abs(2*u-1)**sh,0,1)[:,None]**.5*np.interp(v,[0,.05,.95,1],[.2,1,1,.2]);rt=b-lay*mm-T*mm*.4+T*mm*p;rb=rt-T*mm*p-.3*mm
        q=np.zeros((nu,nv,3));q[...,0]=.05+u[:,None]*.16*(1.4 if len(sides)<2 else .5);q[...,1]=.05+v*.012;q[...,2]=.31
        t=np.ones((nu,nv)) *0 if 1 else np.clip((v-.78)/.22,0,1)*np.ones((nu,1));solid(pre+name,a,e,rt,rb,q,t)
def PS(n,v,u): return (43+(157-43)*v+np.abs(2*u[:,None]-1)**2*0) if n[0]=='e' else 183-(183-153)*v
cap_('epicranial aponeurosis',lambda v:(-np.interp(v,[0,.3,.7,1],[29,47,50,38])+n1(60,9,1.1),np.interp(v,[0,.3,.7,1],[29,47,50,38])+n1(60,9,1.1)),.9,1,((1,''),),44,60,lay=.9)
cap_('occipitalis',lambda v:(3+0*v,np.interp(v,[0,1],[31,37])),1.9,0,((1,'Left '),(-1,'Right ')),28,24,lay=.2)
