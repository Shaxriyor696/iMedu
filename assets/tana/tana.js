// iMedu 3D tana. Modellar: BodyParts3D (CC BY 4.0), öpka şu model kökrak qafasidan tiklangan. Miya: studyforrest MRT (PDDL).
import { MeshoptDecoder as Dec } from './meshopt_decoder.module.js';
const COMMON = `#version 300 es
precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DShadow;
`;
// Tirik harakat: nafas va yurak urişi (barça tizimlar bir xil maydonda siljiydi)
const VS = COMMON + `
layout(location=0) in uvec4 aP;layout(location=1) in vec2 aO;layout(location=2) in vec4 aX;layout(location=3) in vec3 aQ;
uniform sampler2D uT;uniform vec3 uMin;uniform float uExt,uEx,uBreath;uniform vec2 uBeat;uniform mat4 uVP,uSM;uniform int uSys;
invariant gl_Position;out vec3 vP,vN,vW,vQ;out vec3 vX;flat out int vId;flat out float vSt;
vec3 live(vec3 p){
 float m=smoothstep(1.02,1.2,p.y)*(1.-smoothstep(1.34,1.5,p.y))*(1.-smoothstep(.125,.17,abs(p.x)));
 p.z+=uBreath*m*.0065*smoothstep(-.06,.09,p.z);p.x+=uBreath*m*.028*p.x;
 float d=smoothstep(1.02,1.12,p.y)*(1.-smoothstep(1.2,1.28,p.y))*(1.-smoothstep(.1,.14,abs(p.x)))*smoothstep(-.085,-.03,p.z);
 if(uSys!=1)p.y-=uBreath*d*.007;
 vec3 h=p-vec3(.028,1.29,.03);float r=length(h);float w=1.-smoothstep(.052,.078,r);
 if(uSys==2||uSys==4||uSys==5){float low=smoothstep(.02,-.035,h.y);p-=h*w*(uBeat.y*.085*low+uBeat.x*.05*(1.-low));}
 return p;}
void main(){vId=int(aP.w);vec4 c=texelFetch(uT,ivec2(vId,0),0);vSt=c.a;vP=uMin+vec3(aP.xyz)/65535.*uExt;vQ=uMin+aQ*uExt;bool hd=c.y>1.42;
 vec3 o=(c.xyz-vec3(0.,hd?1.63:1.12,0.))*(hd?vec3(1.1,1.,1.1):vec3(1.3,.55,1.8))*uEx;vW=live(vP)+o;
 vec2 e=aO;vec3 n=vec3(e,1.-abs(e.x)-abs(e.y));if(n.z<0.)n.xy=(1.-abs(n.yx))*vec2(n.x<0.?-1.:1.,n.y<0.?-1.:1.);vN=n;vX=aX.xyz;gl_Position=uVP*vec4(vW,1.);}`;
const CLIP = `in vec3 vP,vN,vW,vQ;in vec3 vX;flat in int vId;flat in float vSt;
uniform float uVis,uLo,uHi,uCut;uniform sampler3D uN;uniform sampler2D uT;uniform int uSys;
// boş kesimdan keyinroq qoladi: avval tana oçiladi, yuz butun turadi
float cutZ(){return uCut+(vP.y>1.475?.085:0.);}
bool gone(){if(uSys==3&&uLo>-8.5&&vP.y>1.478)return true;if(uSys==6&&uLo>-8.5&&abs(texelFetch(uT,ivec2(vId,1),0).a-.445)<.02)return true;if(vP.x<uLo||vP.x>uHi||vW.z>cutZ())return true;return uVis<.999&&texture(uN,vP*5.).r*.8+texture(uN,vP*21.).g*.2>uVis;}
`;
const FD = COMMON + CLIP + `void main(){if(gone())discard;}`;
const FP = COMMON + CLIP + `uniform int uPick;out vec4 o;void main(){if(gone())discard;o=vec4(float(uPick)/255.,float(vId&255)/255.,float(vId>>8)/255.,1.);}`;
const FS = COMMON + CLIP + `
uniform sampler2DShadow uS;uniform sampler3D uG;uniform mat4 uSM;uniform mat3 uR;uniform vec3 uEye,uKey;uniform float uShell,uShOn,uTime,uFlow;uniform int uOnly;out vec4 o;
vec3 G3(vec3 p,float f){
#ifdef TEZ
 return vec3(0.);
#endif
 return (texture(uG,p*f).xyz-.5)*80.*f;}
float N3(vec3 p){return texture(uN,p).r;}
// tolalar tutami: x — balandlik, y — tutamlar orasidagi parda
vec2 fas(vec3 q){float a=texture(uN,q*27.).b,b=texture(uN,q*62.+.37).b,c=texture(uN,q*34.).g;return vec2(smoothstep(0.,.5,a)*.62+smoothstep(0.,.45,b)*.26+c*.12,(1.-smoothstep(.02,.13,a))*.75+(1.-smoothstep(.02,.12,b))*.3);}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float box(vec3 r,vec3 d,vec2 s,float g){vec3 t=normalize(cross(vec3(0,1,0),d)),b=cross(d,t);float z=dot(r,d);if(z<=0.)return 0.;vec2 q=abs(vec2(dot(r,t),dot(r,b))/z)-s;float e=.04+g*1.3;return (1.-smoothstep(-e,e,q.x))*(1.-smoothstep(-e,e,q.y));}
vec3 env(vec3 r,float g){ // studiya: ikki softboks, orqa yoruğlik, qorong‘i pol
 float up=r.y*.5+.5;vec3 c=mix(vec3(.035,.032,.03),vec3(.2,.215,.23),smoothstep(.1,.95,up));
 c+=vec3(1.,.96,.9)*3.4*box(r,normalize(vec3(-.6,.62,.55)),vec2(.36,.5),g)/(1.+g*3.);
 c+=vec3(.75,.88,1.)*1.7*box(r,normalize(vec3(.92,.22,.1)),vec2(.2,.85),g)/(1.+g*3.);
 c+=vec3(.8,.9,1.)*2.2*box(r,normalize(vec3(-.75,.3,-.62)),vec2(.22,.9),g)/(1.+g*3.);return c;}
float ggx(float nh,float a){float d=nh*nh*(a*a-1.)+1.;return a*a/(3.1416*d*d);}
void main(){
 if(uOnly>0){if(vSt<.5||vSt>1.5)discard;vec3 n=normalize(uR*vN);float q=.1+.5*pow(1.-abs(n.z),2.);o=vec4(vec3(1.,.82,.45)*q,q);return;}
 if(gone())discard;
 vec3 N=normalize(vN),V=normalize(uEye-vW);
 if(uShell>0.){float f=pow(1.-abs(dot(N,V)),3.2)*uShell;f*=1.5;o=vec4(vec3(.10,.36,.40)*f,f);return;}
 vec4 a1=texelFetch(uT,ivec2(vId,1),0),a2=texelFetch(uT,ivec2(vId,2),0),a3=texelFetch(uT,ivec2(vId,3),0),a4=texelFetch(uT,ivec2(vId,4),0);vec3 ce=texelFetch(uT,ivec2(vId,0),0).xyz;
 vec3 c1=lin(a1.rgb),c2=lin(a3.rgb);float ro=a1.a,fib=a2.a,ves=a3.a,mot=a4.x,wet=a4.y,kind=a4.z,sss=a4.w;
 float bx=0.,by=0.;float ao=vX.x,cav=(vX.y-.5)*2.,ten=vX.z;vec3 p=vP;bool cap=false;
 if(!gl_FrontFacing){N=-N;
  if(kind!=1.&&uSys!=0){ // kesilgan yuza: içi töla
   vec3 ray=-V;vec3 pn=uCut<5.&&abs(ray.z)>.02?vec3(0,0,1):vec3(1,0,0);float pl=uCut<5.?uCut:(uLo>-5.?uLo:uHi);float t=uCut<5.?(cutZ()-uEye.z)/ray.z:(pl-uEye.x)/(abs(ray.x)<.02?.02:ray.x);
   p=uEye+ray*t-(vW-vP);N=uCut<5.?vec3(0,0,1):vec3(uLo>-5.?-1.:1.,0,0);cap=true;ao=.82;cav=0.;ten*=.5;}
  else ao*=.55;}
 {vec3 ng=cross(dFdx(vW),dFdy(vW));ng=normalize(ng+1e-20);if(dot(ng,V)<0.)ng=-ng;if(!cap)N=normalize(mix(ng,N,smoothstep(-.1,.35,dot(N,ng))*smoothstep(-.05,.12,dot(N,V))));}
 // --- töqima ---
 float big=N3(p*4.3+ce*3.),mid=texture(uN,p*17.).r,fin=texture(uN,p*61.).g,mic=texture(uN,p*170.).g;float H=0.;vec3 c=mix(c1,c2,(uSys==2&&kind==0.?smoothstep(.5,.9,big*.42+mid*.38+N3(p*8.5+.4)*.2+max(cav,0.)*.5+(p.y-1.3)*1.6):smoothstep(.36,.68,big*.55+mid*.45))*mot);
 c*=.86+.28*fin;vec3 G=G3(p,61.)*.00012+G3(p,170.)*.00004;bool eye=uSys==6&&p.z>.02&&(ro<.13||(p.z>.058&&ro<.4&&length(vec2(abs(p.x)-.0303,p.y-1.5962))<.0085));bool skin=uSys==0||(uSys==6&&ro>.45);
 if(fib>0.){vec3 d=a2.xyz,q=p-ce;q-=d*dot(q,d)*.955;q+=(N3(p*9.)-.5)*.0016;float f1=texture(uN,q*13.+ce*7.).g,f2=texture(uN,q*105.+ce*3.).g,f3=texture(uN,q*250.).g;
  if(cap){vec4 w=texture(uN,p*46.);float fa=smoothstep(.02,.2,w.b);c=c1*(.62+.5*mid)*mix(.6,1.,fa)+vec3(.24,.16,.11)*(1.-fa)*.55;H=w.b*.0005;}
  else if(uSys==7){ // haqiqiy tola yöli
   vec3 qx=dFdx(vQ),qy=dFdy(vQ);vec2 f=fas(vQ);float lon=texture(uN,p*31.).g;
#ifndef TEZ
 bx=(fas(vQ+qx).x-f.x)*.0015;by=(fas(vQ+qy).x-f.x)*.0015;
#endif
 float sr=max(length(qx)/(length(dFdx(vW))+1e-7),length(qy)/(length(dFdy(vW))+1e-7));sr=smoothstep(2.6,1.5,sr);bx*=sr;by*=sr;f=mix(vec2(.62,.12),f,.35+.65*sr);
   c=c1*(.50+.72*f.x)*(.9+.2*lon)*(.93+.14*big);c=mix(c,lin(vec3(.80,.50,.45)),clamp(f.y,0.,1.)*.3*smoothstep(.05,.5,lon));c*=1.-.25*(1.-f.x)*(1.-f.y);
   float tt=smoothstep(.1,.8,ten+(f.x-.55)*.7*step(.02,ten));vec3 tc=lin(vec3(.90,.84,.74))*(.70+.42*f.x);c=mix(c,tc,tt);ro=mix(ro,.3,tt);ten=tt;bx*=1.-tt*.6;by*=1.-tt*.6;}
  else{float st=smoothstep(.25,.78,f1)*.6+f2*.4;c*=mix(1.,.42+1.12*st,fib);c=mix(c,c*vec3(1.2,1.5,1.5)+.015,smoothstep(.6,.9,f3)*.3*fib);vec3 gg=G3(q+ce*7./13.,13.)*.0011+G3(q+ce*3./105.,105.)*.00017+G3(q,250.)*.00004;G+=(gg-d*dot(gg,d)*.955)*fib;
   float film=smoothstep(.5,.78,N3(p*6.1+3.))*smoothstep(.3,.7,f2+.15);c=mix(c,vec3(.50,.36,.30),film*.07*fib*(1.-ten));
   vec3 tc=lin(vec3(.86,.80,.69))*(.66+.5*f2);ten=smoothstep(.12,.85,ten+(f1-.5)*.55*step(.02,ten));c=mix(c,tc,ten);ro=mix(ro,.34,ten);}}
 else if(cap&&kind==2.){vec4 w=texture(uN,p*70.);float tr=smoothstep(.05,.3,w.b);c=mix(lin(vec3(.80,.66,.50)),lin(vec3(.42,.17,.12)),tr*.85);H=-tr*.0012;ro=.5;}
 else if(cap){c*=.8+.3*mid;vec4 w=texture(uN,p*30.);c=mix(c,c2,.35*smoothstep(.5,.8,w.r));}
 if(kind==2.&&!cap){float po=smoothstep(.6,.86,texture(uN,p*135.).g);c*=1.-po*.16;G+=G3(p,24.)*.0002;c=mix(c,lin(vec3(.50,.31,.19)),smoothstep(.05,.55,cav)*.6+smoothstep(.45,.1,ao)*.3);c=mix(c,lin(vec3(.93,.87,.74)),smoothstep(.12,.5,-cav)*.5);}
 if(fib<-.5){ // miya: pöstloq (-2) va miyaça (-1)
  vec3 q=vec3(abs(p.x)/.000975,(p.z*1000.+31.91)/.975+18.09,(p.y*1000.-1641.6)/.975+46.6);q.y-=.3*q.x;q.z+=.1*q.x;float th=atan(q.z,-q.y),rq=length(q.yz),w=th*7.5+.5*sin(q.x*.09+th*2.)+.35*sin(q.x*.21-th*3.1);
  if(fib>-1.5){if(cap){float b=abs(fract(w)-.5)*2.,b2=abs(fract(w*3.)-.5)*2.;c=mix(lin(vec3(.66,.50,.46)),lin(vec3(.90,.85,.77)),max(smoothstep(13.,10.,rq),max(smoothstep(.72,.9,b)*smoothstep(34.,26.,rq),smoothstep(.8,.95,b2)*smoothstep(8.,14.,rq)*smoothstep(30.,18.,rq)*.5)));}
   else{float f=(w+(mid-.5)*.3+(big-.5)*.5)*3.,g=abs(fract(f)-.5)*2.,k=smoothstep(.45,.12,fwidth(w)*3.);g=smoothstep(.0,.55,g);H+=(g-1.)*.00036*k;c*=mix(.86,mix(.6+.25*fin,1.04,g),k);c=mix(c,c*vec3(1.05,.82,.78),(1.-g)*k*.6);}}
  else if(fib<-2.5){if(cap){c=lin(vec3(.90,.85,.77))*(.94+.1*mid);ro=.45;}}
  else if(cap){c=lin(vec3(.66,.50,.46))*(.92+.16*mid);ro=.45;}
  else{float d=smoothstep(.12,.85,max(cav,0.));c=mix(c,lin(vec3(.62,.34,.30)),d*.5);c*=mix(1.06,.8,d);
   #ifndef TEZ
   float w1=N3(p*9.)*.5,a=1.-abs(2.*texture(uN,p*23.+w1).r-1.),b=1.-abs(2.*texture(uN,p*52.+w1*1.7+.3).r-1.),k=smoothstep(.0007,.00015,length(dFdx(vW)));
   c=mix(c,lin(vec3(.66,.22,.20)),(smoothstep(.955,.995,a)*.34+smoothstep(.95,.995,b)*.2)*k*smoothstep(.35,.6,big+d*.3));
   #endif
  }}
 #ifndef TEZ
 if(ves>0.&&!cap){float w=N3(p*3.)*.35;float r1=1.-abs(2.*texture(uN,p*7.5+w).r-1.),r2=1.-abs(2.*texture(uN,p*19.+w*2.+.3).r-1.);
  float k1=smoothstep(.93,.985,r1),k2=smoothstep(.9,.985,r2)*.6;vec3 vc=mix(lin(vec3(.50,.07,.07)),lin(vec3(.24,.15,.27)),step(.5,N3(p*2.1+.7)));c=mix(c,vc,clamp(k1+k2,0.,1.)*ves*.72);H+=(k1*.0007+k2*.0002)*ves;}
 #endif
 if(eye){float s=p.x>0.?1.:-1.;float d=length(vec2(p.x-s*.0303,p.y-1.5962));G*=0.;H=0.;c=mix(lin(vec3(.86,.83,.79)),lin(vec3(.72,.45,.40)),smoothstep(.35,.8,mid)*.35);if(p.z>.058){float a=atan(p.y-1.5962,p.x-s*.0303);float st=texture(uN,vec3(a*1.6,d*40.,.3)).g;vec3 ir=mix(lin(vec3(.36,.20,.09)),lin(vec3(.17,.08,.04)),st);ir*=1.-smoothstep(.0044,.0059,d)*.8;c=mix(ir,c,smoothstep(.0056,.0063,d));c=mix(vec3(.004),c,smoothstep(.0021,.0026,d));}}
 if(skin&&!cap){ // teri: ğovakçalar, qizarişlar, lab, qoş, kalta soç
  float f=smoothstep(.02,.06,p.z);G+=G3(p,120.)*.00007;c*=mix(vec3(1.),vec3(1.1,.88,.84),smoothstep(.45,.75,mid)*.3);
  if(uSys==0&&p.y>1.46){float ax=abs(p.x);vec3 hc=lin(vec3(.13,.095,.08));
   c*=mix(vec3(1.),vec3(1.12,.78,.74),f*(exp(-pow(length((vec2(ax-.042,p.y-1.562))/.02),2.))*.55+exp(-pow(length(vec2(p.x,p.y-1.566)/.016),2.))*.5));
   float my=p.y-1.5335-.0022*cos(ax*130.);float lp=(1.-smoothstep(.016,.0265,ax))*(1.-smoothstep(.0055,.0085,abs(my)))*f;c=mix(c,lin(vec3(.60,.33,.29)),lp*.75);
   float hs=texture(uN,vec3(p.x*60.+p.y*45.,p.y*150.,p.z*60.)).g;float bx=(ax-.031)/.021,by=p.y-(1.6165+.0035*(1.-bx*bx)-.002*bx);float br=(1.-smoothstep(.75,1.1,abs(bx)))*(1.-smoothstep(.0018,.0046,abs(by)))*f;c=mix(c,hc,br*smoothstep(.2,.6,hs)*.85);
   float fr=mix(1.575,1.672,smoothstep(-.03,.075,p.z))-smoothstep(.035,.07,ax)*.012*f;float ear=1.-smoothstep(.07,.076,ax)*(1.-smoothstep(1.618,1.63,p.y));float hr=smoothstep(-.006,.012,p.y-fr+(fin-.5)*.012)*ear*step(1.5,p.y);c=mix(c,hc,hr*(.72+.24*smoothstep(.3,.6,texture(uN,p*140.).g)));ro=mix(ro,.7,hr);
   float bd=smoothstep(1.49,1.515,p.y)*(1.-smoothstep(1.545,1.565,p.y+(.07-ax)*.12))*smoothstep(-.02,.02,p.z)*(1.-lp);c=mix(c,c*vec3(.72,.74,.78),bd*.4*smoothstep(.3,.6,fin));}}
 if(uSys==6&&skin&&p.z>.03)c=lin(vec3(.60,.27,.22))*(.75+.5*texture(uN,vec3(p.x*20.,p.y*190.,p.z*20.)).g);
 if(!cap&&!eye)c*=mix(vec3(1.),vec3(.52,.40,.37),smoothstep(.03,.6,cav)*.75);
 if(uFlow>0.){float t=length(vP-vec3(.02,1.3,.02));c*=1.+pow(max(0.,sin(t*15.-uTime*5.2)),8.)*.6*uFlow;}
 // relyef (Mikkelsen): tekstura balandligidan normal
 vec3 sx=dFdx(vW),sy=dFdy(vW);if(cap){sx=dFdx(p);sy=dFdy(p);}float fw=length(sx);H*=1.-smoothstep(.0004,.0022,fw)*.75;
 vec3 R1=cross(sy,N),R2=cross(N,sx);float det=dot(sx,R1);vec3 gr=sign(det)*((dFdx(H)+bx)*R1+(dFdy(H)+by)*R2);vec3 n=normalize(abs(det)*N-gr*1.15+1e-14*N);G*=1.-smoothstep(.0003,.0018,fw)*.8;n=normalize(n-(G-N*dot(G,N))*1.1);
 float nv=max(dot(n,V),.02);
 // --- yoruğlik ---
 vec3 L=uKey;float nl=dot(n,L),sh=1.;
 if(uShOn>0.){vec4 s=uSM*vec4((cap?p+(vW-vP):vW)+N*.0022,1.);vec3 q=s.xyz*.5+.5;float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5)*6.283;sh=0.;for(int i=0;i<TAP;i++){float f=(float(i)+.5)/float(TAP),g=a+float(i)*2.4;sh+=texture(uS,vec3(q.xy+vec2(cos(g),sin(g))*sqrt(f)*.0052,q.z-.0011));}sh/=float(TAP);}
 vec3 w=vec3(.42,.16,.1)*sss;vec3 df=clamp((nl+w)/((1.+w)*(1.+w)),0.,1.)*mix(vec3(sh),vec3(1.),vec3(.16,.04,.02)*sss);
 vec3 bn=normalize(mix(n,N,.35));vec3 vn=uR*bn;float up=bn.y*.5+.5;
 vec3 amb=mix(vec3(.15,.125,.115),vec3(.36,.39,.43),up)+vec3(.34,.42,.48)*pow(max(dot(vn,normalize(vec3(.9,.15,.25))),0.),1.4)*.55+vec3(.3)*max(vn.z,0.)*.5;
 vec3 aoc=pow(vec3(clamp(ao*1.08,0.,1.)),mix(vec3(1.15),vec3(.8,1.2,1.25),sss));
 vec3 r=c*(df*vec3(3.1,2.92,2.7)*mix(vec3(1.),aoc,.45)+amb*aoc*1.05);
 // nam yuza: asosiy + yupqa suyuqlik qatlami
 vec3 hv=normalize(L+V);float nh=max(dot(n,hv),0.),vh=max(dot(V,hv),0.);float rr=clamp(ro+(mid-.5)*.22,.12,.9),al=rr*rr;float fr=.04+.96*pow(1.-vh,5.);float so=clamp(ao*1.3-.12,0.,1.);
 float sp=ggx(nh,al)*fr/(4.*max(nv*.6+.4*max(nl,0.),.12))*max(nl,0.)*sh;r+=vec3(sp)*2.1*(.3+.7*wet);
 vec3 rv=uR*reflect(-V,n);float fe=.035+(1.-rr)*.5*pow(1.-nv,5.);r+=env(rv,rr)*fe*so*(.35+.65*wet);
 #ifndef TEZ
 vec3 n2=normalize(mix(n,N,.55));vec3 rc=uR*reflect(-V,n2);float cg=.1+fin*.14,fc=(.04+.7*pow(1.-max(dot(n2,V),.0),5.))*wet;float pat=smoothstep(.3,.62,mid*.6+big*.4);r=mix(r,r*.94,fc)+env(rc,cg)*fc*so*mix(.3,1.,pat)*(cap?.45:1.)*.95;
 float fn=max(dot(n2,hv),0.);r+=ggx(fn,.035+fin*.03)*.04*max(nl,0.)*sh*wet*pat*.45;
 #endif
 if(vSt>.5&&vSt<1.5)r=mix(r,r*vec3(1.75,1.42,.8)+vec3(.10,.06,.01),.85)+vec3(1.,.72,.25)*pow(1.-nv,3.)*.5;
 if(vSt>2.5)r*=.32;
 r=aces(r*.80);float lu=dot(r,vec3(.3,.59,.11));r=mix(vec3(lu),r,.82);o=vec4(pow(r,vec3(1./2.2)),1.);}`;

const mul=(a,b)=>{const r=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)r[j*4+i]+=a[k*4+i]*b[j*4+k];return r};
// Takrorlanuvçi 3D şovqin: R — yirik, G — mayda, B — katakça (tola tutamlari)
function noise(n) {
  const out = new Uint8Array(n * n * n * 4); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const lat = (f) => { const g = new Float32Array(f * f * f).map(rnd); return (x, y, z) => { const a = x * f / n, b = y * f / n, c = z * f / n, i = a | 0, j = b | 0, k = c | 0; let u = a - i, v = b - j, w = c - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w);
    const q = (p, r, s) => g[((s % f) * f + r % f) * f + p % f], l = (p, r, t) => p + (r - p) * t; return l(l(l(q(i, j, k), q(i + 1, j, k), u), l(q(i, j + 1, k), q(i + 1, j + 1, k), u), v), l(l(q(i, j, k + 1), q(i + 1, j, k + 1), u), l(q(i, j + 1, k + 1), q(i + 1, j + 1, k + 1), u), v), w); }; };
  const A = [4, 8, 16].map(lat), B = [16, 32].map(lat), f = 8, pt = Array.from({ length: f * f * f }, () => [rnd(), rnd(), rnd()]);
  for (let z = 0, o = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, o += 4) {
    const s = (v) => Math.max(0, Math.min(255, v * 255)); const a = A[0](x, y, z) * .5 + A[1](x, y, z) * .31 + A[2](x, y, z) * .19, b = B[0](x, y, z) * .6 + B[1](x, y, z) * .4;
    let d1 = 9, d2 = 9; const X = x * f / n, Y = y * f / n, W = z * f / n, i = X | 0, j = Y | 0, k = W | 0;
    for (let c = -1; c < 2; c++) for (let e = -1; e < 2; e++) for (let g = -1; g < 2; g++) { const p = pt[(((k + c + f) % f) * f + (j + e + f) % f) * f + (i + g + f) % f], u = i + g + p[0] - X, v = j + e + p[1] - Y, w = k + c + p[2] - W, d = Math.sqrt(u * u + v * v + w * w); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
    out[o] = s((a - .5) * 1.9 + .5); out[o + 1] = s((b - .5) * 1.6 + .5); out[o + 2] = s(d2 - d1); out[o + 3] = 255; }
  const gr = new Uint8Array(n * n * n * 4), at = (x, y, z) => out[(((z + n) % n * n + (y + n) % n) * n + (x + n) % n) * 4 + 1] / 255;
  for (let z = 0, o = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, o += 4) { const q = (a, b) => Math.max(0, Math.min(255, ((a - b) * n / 2 / 80 + .5) * 255)); gr[o] = q(at(x + 1, y, z), at(x - 1, y, z)); gr[o + 1] = q(at(x, y + 1, z), at(x, y - 1, z)); gr[o + 2] = q(at(x, y, z + 1), at(x, y, z - 1)); gr[o + 3] = 255; }
  return [out, gr];
}
// şovqin alohida oqimda hisoblanadi
const bgNoise = (n) => new Promise((ok) => { try { const w = new Worker(URL.createObjectURL(new Blob([`onmessage=e=>postMessage((${noise})(e.data))`], { type: 'text/javascript' }))); w.onmessage = (e) => { w.terminate(); ok(e.data); }; w.onerror = () => ok(noise(n)); w.postMessage(n); } catch { ok(noise(n)); } });

export async function tana(cv, { base, lite = false, onProgress = () => {} }) {
  const gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: 'high-performance' });
  if (!gl) throw new Error('webgl2');
  await Dec.ready;
  // şeyderlar parallel yiğiladi, sahifa shu payt qotmaydi
  const px = gl.getExtension('KHR_parallel_shader_compile'), mk = (vs, fs) => { const pr = gl.createProgram(); pr.sh = [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].map(([t, s]) => { const h = gl.createShader(t); gl.shaderSource(h, s.replace('precision highp float;', `precision highp float;\n#define TAP ${lite ? 6 : 10}\n`)); gl.compileShader(h); gl.attachShader(pr, h); return h; }); gl.linkProgram(pr); return pr; };
  const prog = async (pr) => { while (px && !gl.isContextLost() && !gl.getProgramParameter(pr, px.COMPLETION_STATUS_KHR)) await new Promise((r) => setTimeout(r, 16));
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr) + pr.sh.map((h) => gl.getShaderInfoLog(h)).join()); const u = {}, n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const q = gl.getActiveUniform(pr, i).name; u[q] = gl.getUniformLocation(pr, q); } return { pr, u }; };
  const [PM, PD, PK, PF] = await Promise.all([mk(VS, FS), mk(VS, FD), mk(VS, FP), ...(lite ? [mk(VS, FS.replace('precision highp float;', 'precision highp float;\n#define TEZ 1\n'))] : [])].map(prog));
  const meta = await (await fetch(base + 'tana.json?v=6')).json();
  if (lite) for (const s in meta.sys) Object.assign(meta.sys[s], meta.sys[s].l);
  const [tn, tg] = (await bgNoise(64)).map((d) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_3D, t); gl.texImage3D(gl.TEXTURE_3D, 0, gl.RGBA8, 64, 64, 64, 0, gl.RGBA, gl.UNSIGNED_BYTE, d); gl.generateMipmap(gl.TEXTURE_3D); gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); return t; });
  const SZ = lite ? 1024 : 2048, ts = gl.createTexture(), fs = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, ts); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, SZ, SZ, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
  for (const [a, b] of [[gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fs); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, ts, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
  const S = {}, order = ['teri', 'suyak', 'yurak', 'azo', 'arteriya', 'vena', 'miya', 'muskul'];
  const total = order.reduce((a, s) => a + meta.sys[s].b.reduce((x, y) => x + y) + (lite ? meta.sys[s].b2 : 0), 0); let got = 0;
  const api = { meta, S, order, parts: order.flatMap((s) => meta.sys[s].parts.map((p, i) => ({ s, i, en: p[0], c: p.slice(1, 4), r: p[4], l: p[5] }))) };
  const grp = (p) => { const m = meta.sys[p.s].parts[p.i][6], sd = p.c[0] < 0 ? 'o' : 'ç'; if (p.s === 'miya' && m >= 33 && m !== 37 && m !== 38) return m === 34 ? 'mc' : m === 35 ? 'mo' : 'my' + sd; return p.s === 'yurak' ? 'y' : p.s === 'miya' && p.c[2] > .035 ? 'kz' + sd : p.s !== 'azo' ? 0 : m === 12 || m === 13 ? 'j' : m === 18 || (m === 19 && Math.abs(p.c[0]) > .016) ? 'p' + sd : /testis|epididymis|deferent|seminal|penis|prostate|urethra|bladder$/i.test(p.en) ? 'r' : m === 15 ? 'i' : m === 16 ? 'k' : 0; };
  const G = {}; for (const p of api.parts) { const k = grp(p); if (k) { const g = G[k] ??= [0, 0, 0, 0], w = p.r ** 3; g[3] += w; p.c.forEach((x, i) => g[i] += x * w); } } for (const p of api.parts) { const g = G[grp(p)]; p.e = g ? g.slice(0, 3).map((x) => x / g[3]) : p.c; }
  for (const p of api.parts) if (p.s === 'azo' && p.c[1] > 1.4 && !/bronch|lung/i.test(p.en)) p.e = [0, 1.418, -.006]; // böyin a'zolari traxeya bilan birga
  const hx = (h) => [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const tex = (s) => { const P = meta.sys[s].parts, E = api.parts.filter((p) => p.s === s), w = P.length, d = new Float32Array(w * 20);
    P.forEach((p, i) => { const m = meta.mat[p[6]], j = 1 + (((i * 7919) % 13) / 13 - .5) * .14; // har qism biroz farq qiladi
      d.set([...E[i].e, 0], i * 4); d.set([...hx(m[0]).map((x) => x * j), m[2]], (w + i) * 4); d.set([...p[7], m[3]], (2 * w + i) * 4); d.set([...hx(m[1]), m[4]], (3 * w + i) * 4); d.set([m[5], m[6], m[7], m[8]], (4 * w + i) * 4); }); return d; };
  const up = (g) => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, g.n, 5, 0, gl.RGBA, gl.FLOAT, g.d); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); };
  const load = async (s) => {
    const m = meta.sys[s], rs = await fetch(base + s + (lite ? '.l.bin?v=6' : '.bin?v=5')); if (!rs.ok) throw new Error(s); const rd = rs.body.getReader(), ch = [];
    for (;;) { const { done, value } = await rd.read(); if (done) break; ch.push(value); got += value.length; onProgress(Math.min(1, got / total)); }
    const b = new Uint8Array(await new Blob(ch).arrayBuffer()); let o = 0;
    const v = new Uint8Array(m.v * 8), n = new Uint8Array(m.v * 8), x = new Uint8Array(m.i * 4);
    Dec.decodeVertexBuffer(v, m.v, 8, b.subarray(o, o += m.b[0])); Dec.decodeVertexBuffer(n, m.v, 8, b.subarray(o, o += m.b[1])); Dec.decodeIndexBuffer(x, m.i, 4, b.subarray(o, o += m.b[2]));
    const a = gl.createVertexArray(); gl.bindVertexArray(a);
    const B = (t, d) => { gl.bindBuffer(t, gl.createBuffer()); gl.bufferData(t, d, gl.STATIC_DRAW); };
    B(gl.ARRAY_BUFFER, v); gl.enableVertexAttribArray(0); gl.vertexAttribIPointer(0, 4, gl.UNSIGNED_SHORT, 8, 0);
    B(gl.ARRAY_BUFFER, n); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.SHORT, true, 8, 0); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 8, 4);
    if (m.b[3]) { const q = new Uint8Array(m.v * 8); Dec.decodeVertexBuffer(q, m.v, 8, b.subarray(o, o += m.b[3])); B(gl.ARRAY_BUFFER, q); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 3, gl.UNSIGNED_SHORT, true, 8, 0); }
    if (lite) { const y = new Uint8Array(m.i2 * 4), z = new Uint8Array(x.length + y.length); Dec.decodeIndexBuffer(y, m.i2, 4, b.subarray(o, o += m.b2)); z.set(x); z.set(y, x.length); B(gl.ELEMENT_ARRAY_BUFFER, z); } else B(gl.ELEMENT_ARRAY_BUFFER, x); gl.bindVertexArray(null);
    const g = { a, i: m.i, i2: m.i2, n: m.parts.length, d: tex(s), t: gl.createTexture() }; up(g); S[s] = g;
  };
  api.flag = (fn) => { for (const s of order) { const g = S[s]; if (!g) continue; for (let i = 0; i < g.n; i++) g.d[i * 4 + 3] = fn(s, i); up(g); } };
  const F = 22 * Math.PI / 180;
  const cam = (st, w, h) => { const d = st.h / 2 / Math.tan(F / 2), cy = Math.cos(st.yaw), sy = Math.sin(st.yaw), cp = Math.cos(st.pitch), sp = Math.sin(st.pitch);
    const V = new Float32Array([cy, sy * sp, sy * cp, 0, 0, cp, -sp, 0, -sy, cy * sp, cy * cp, 0, 0, -st.y * cp, st.y * sp - d, 1]);
    const f = 1 / Math.tan(F / 2), n = Math.max(.05, d - 1.2), z = d + 1.6, P = new Float32Array([f / (w / h), 0, 0, 0, 0, f, 0, 0, -st.sx * 2, -st.sy * 2, (z + n) / (n - z), -1, 0, 0, 2 * z * n / (n - z), 0]);
    const R = new Float32Array([V[0], V[1], V[2], V[4], V[5], V[6], V[8], V[9], V[10]]), wd = (x, y, q) => [R[0] * x + R[1] * y + R[2] * q, R[3] * x + R[4] * y + R[5] * q, R[6] * x + R[7] * y + R[8] * q];
    const e = wd(0, 0, d); e[1] += st.y; const kl = Math.hypot(-.5, .62, .68), key = wd(-.5 / kl, .62 / kl, .68 / kl);
    // soya kamerasi körinayotgan qismga moslanadi
    const r = Math.min(1.05, Math.max(.16, st.h * .62)), L = key, ux = [L[2], 0, -L[0]], ul = Math.hypot(...ux); ux[0] /= ul; ux[2] /= ul; const uy = [L[1] * ux[2], L[2] * ux[0] - L[0] * ux[2], -L[1] * ux[0]], c = [0, st.y, 0], dt = (a) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
    const SM = new Float32Array([ux[0] / r, uy[0] / r, -L[0] / 1.4, 0, ux[1] / r, uy[1] / r, -L[1] / 1.4, 0, ux[2] / r, uy[2] / r, -L[2] / 1.4, 0, -dt(ux) / r, -dt(uy) / r, dt(L) / 1.4, 1]);
    return { VP: mul(P, V), R, e, key, SM }; };
  const common = (P, st, VP, t) => { const u = P.u; gl.useProgram(P.pr); gl.uniform3fv(u.uMin, meta.min); gl.uniform1f(u.uExt, meta.ext); gl.uniform1f(u.uEx, st.ex); gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform1i(u.uT, 0); gl.uniform1i(u.uN, 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_3D, tn);
    const b = api.still ? 0 : .5 - .5 * Math.cos(t * 2 * Math.PI / 4.6), ph = api.still ? 0 : (t * 72 / 60) % 1, g = (x, c, w) => Math.exp(-(((x - c) / w) ** 2)); gl.uniform1f(u.uBreath, b); gl.uniform2f(u.uBeat, g(ph, .12, .07), g(ph, .34, .12)); };
  const set = (P, s, k, st) => { const g = S[s], v = st.vis[s] ?? 0, u = P.u, skin = s === 'teri'; 
    gl.uniform1f(u.uHi, (skin ? st.xs : s === 'muskul' ? st.xm : 9) ?? 9); gl.uniform1f(u.uLo, (s === 'miya' && (st.vis.muskul ?? 0) < .5) || (s === 'azo' && (st.vis.muskul ?? 0) < .5 && (st.vis.suyak ?? 0) < .5) ? -8 : -9); gl.uniform1f(u.uVis, skin ? 1 : v); gl.uniform1f(u.uCut, st.cut); gl.uniform1i(u.uSys, k); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g.t); gl.bindVertexArray(g.a); };
  const solid = (st, s) => S[s] && (st.vis[s] ?? 0) > (s === 'teri' ? .95 : .01), go = (s) => fast ? gl.drawElements(gl.TRIANGLES, S[s].i2, gl.UNSIGNED_INT, S[s].i * 4) : gl.drawElements(gl.TRIANGLES, S[s].i, gl.UNSIGNED_INT, 0);
  let fr = 0, fast = false;
  // tez: harakat paytida soya har uçinçi kadrda yangilanadi
  api.draw = (st, t, tez) => { fast = !!(tez && lite); const PM_ = fast ? PF : PM; const w = cv.width, h = cv.height, c = cam(st, w, h); api.VP = c.VP; gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true);
    if (!tez || !api.SM || fr++ % 3 === 0) { api.SM = c.SM; gl.bindFramebuffer(gl.FRAMEBUFFER, fs); gl.viewport(0, 0, SZ, SZ); gl.clear(gl.DEPTH_BUFFER_BIT); common(PD, st, c.SM, t); order.forEach((s, k) => { if (solid(st, s)) { set(PD, s, k, st); go(s); } }); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    // avval faqat çuqurlik: keyin har nuqta bir martagina böyaladi
    gl.colorMask(false, false, false, false); common(PD, st, c.VP, t); order.forEach((s, k) => { if (solid(st, s)) { set(PD, s, k, st); go(s); } }); gl.colorMask(true, true, true, true); gl.depthMask(false); gl.depthFunc(gl.LEQUAL);
    common(PM_, st, c.VP, t); const u = PM_.u;
    gl.uniformMatrix3fv(u.uR, false, c.R); gl.uniform3fv(u.uEye, c.e); gl.uniform3fv(u.uKey, c.key); gl.uniformMatrix4fv(u.uSM, false, api.SM); gl.uniform1i(u.uS, 2); gl.uniform1i(u.uG, 3); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_3D, tg); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, ts); gl.uniform1f(u.uShOn, 1); gl.uniform1f(u.uTime, t); gl.uniform1i(u.uOnly, 0); gl.uniform1f(u.uShell, 0);
    for (const s of ['muskul', 'teri', 'suyak', 'azo', 'yurak', 'arteriya', 'vena', 'miya']) if (solid(st, s)) { set(PM_, s, order.indexOf(s), st); gl.uniform1f(u.uFlow, s === 'arteriya' || s === 'vena' ? st.pulse : 0); go(s); }
    gl.depthFunc(gl.LESS); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    const v = st.vis.teri ?? 0; if (S.teri && v > .01 && v <= .95) { gl.enable(gl.CULL_FACE); set(PM_, 'teri', 0, { ...st, cut: 9, xs: 9 }); gl.uniform1f(u.uShell, Math.min(v, .45)); go('teri'); gl.uniform1f(u.uShell, 0); gl.disable(gl.CULL_FACE); }
    if (api.sel && solid(st, api.sel)) { gl.uniform1i(u.uOnly, 1); gl.depthFunc(gl.GREATER); set(PM_, api.sel, order.indexOf(api.sel), st); go(api.sel); gl.depthFunc(gl.LESS); }
    gl.depthMask(true); };
  const fb = gl.createFramebuffer(), ct = gl.createTexture(), dp = gl.createRenderbuffer();
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, ct); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 5, 5, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.bindRenderbuffer(gl.RENDERBUFFER, dp); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, 5, 5);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, ct, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, dp);
  // x,y: 0..1 ekran ulişida
  api.pick = (st, x, y, t = 0) => { fast = false; const w = cv.width, h = cv.height, c = cam(st, w, h), sx = w / 5, sy = h / 5, M = new Float32Array([sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, 1, 0, -(x * 2 - 1) * sx, -(1 - y * 2) * sy, 0, 1]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, 5, 5); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); common(PK, st, mul(M, c.VP), t); order.forEach((s, k) => { if (solid(st, s)) { set(PK, s, k, st); gl.uniform1i(PK.u.uPick, k + 1); go(s); } });
    const b = new Uint8Array(100); gl.readPixels(0, 0, 5, 5, gl.RGBA, gl.UNSIGNED_BYTE, b);
    for (const k of [12, 7, 11, 13, 17, 6, 8, 16, 18]) if (b[k * 4]) { const s = order[b[k * 4] - 1], i = b[k * 4 + 1] + b[k * 4 + 2] * 256; return api.parts.find((p) => p.s === s && p.i === i); } return null; };
  api.project = (p, ex) => { const [x, y, z] = p.c, [X, Y, Z] = p.e, hd = Y > 1.42, a = hd ? [1.1, 1, 1.1] : [1.3, .55, 1.8], q = [x + X * a[0] * ex, y + (Y - (hd ? 1.63 : 1.12)) * a[1] * ex, z + Z * a[2] * ex], m = api.VP, w = m[3] * q[0] + m[7] * q[1] + m[11] * q[2] + m[15];
    return [((m[0] * q[0] + m[4] * q[1] + m[8] * q[2] + m[12]) / w + 1) / 2, (1 - (m[1] * q[0] + m[5] * q[1] + m[9] * q[2] + m[13]) / w) / 2]; };
  api.ready = (async () => { await Promise.all(order.map(load)); })();
  return api;
}
