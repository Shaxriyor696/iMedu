import fs from 'node:fs';import {MeshoptEncoder as En} from 'meshoptimizer';import {find,L} from './lugat.mjs';await En.ready;
const R='../raw/',m=JSON.parse(fs.readFileSync(R+'baked.json')),dir=process.argv[2],rd=(f,T)=>{const b=fs.readFileSync(R+f);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
// material: rang, rang2, ğadirlik, tola, tomir, doğ, namlik, kesim(0 tölaqon,1 kovak,2 suyak), sss   (ranglar: sRGB hex)
const Z={
 muskul:['8e2f28','5c1a18',.42,1,.10,.5,.75,0,.9],pay:['d9cdb6','b9a583',.36,.8,.04,.35,.6,0,.5],
 suyak:['d9cba9','a98d62',.58,0,0,.75,.12,2,.35],tish:['ece4cf','cdb98d',.22,0,0,.4,.8,0,.5],toghay:['c3cfcc','9fb0ae',.3,0,.02,.3,.7,0,.8],milk:['b8665c','8e4038',.3,0,.2,.5,.9,0,.9],
 arteriya:['a3231c','6e1110',.3,0,0,.35,.85,1,.6],vena:['3d4568','262b48',.32,0,0,.35,.8,1,.6],opkaart:['4b4a78','2d2c50',.32,0,0,.35,.8,1,.6],opkaven:['9c2b26','6d1513',.32,0,0,.35,.8,1,.6],
 yurak:['8f2a22','c99a55',.32,.55,.55,.95,1,0,.8],klapan:['dccab0','b99a7c',.3,.2,.05,.3,.9,0,.8],
 jigar:['5e2018','3c100d',.26,0,.03,.6,1,0,.5],ot:['5d6b2c','3a451c',.24,0,.25,.5,1,1,.7],
 oshqozon:['c08a78','98574c',.3,.15,.75,.6,1,1,.9],ichak:['c48c79','a15f52',.28,.1,.85,.55,1,1,.9],yichak:['b98672','94584b',.3,.15,.7,.6,1,1,.9],charvi:['cfa75c','b07a3d',.34,0,.6,.7,.9,0,.9],
 opka:['c48f88','7d5a60',.4,0,.12,1,.75,0,.9],bronx:['cfc3b4','a98f80',.34,0,.2,.4,.8,1,.7],buyrak:['6f241c','4a1411',.27,0,.2,.5,1,0,.6],taloq:['4c1d2b','321019',.28,0,.08,.6,1,0,.5],bez:['c99868','a56f48',.36,0,.25,.9,.85,0,.9],qovuq:['c79a80','9c6452',.3,.2,.6,.5,.95,1,.9],
 miya:['c9a497','9b6b62',.34,0,.8,.5,.95,0,1],oq:['d8c8b0','b79c83',.4,.35,.1,.3,.7,0,.8],nerv:['d9c58e','b59a5c',.36,.6,.05,.3,.7,0,.7],koz:['dcd9d0','c4a79a',.12,0,.35,.25,1,0,.6],teri:['b98268','9a5d48',.5,0,.03,.6,.18,0,1]};
Z.moyak=['d8c2b2','b08d82',.3,0,.35,.4,.95,0,.9];Z.olat=['b3746a','8c4d48',.34,0,.4,.5,.85,0,.9];
Z.lab=['8f423c','6b2b28',.36,0,.04,.4,.45,0,.9];Z.galea=['bd9682','9a6a58',.42,0,.1,.6,.5,0,.9];
const pick=(s,n)=>{const u=L[find(n,s)][0];const t=r=>r.test(u),e=r=>r.test(n);
 if(s=='suyak')return t(/Tiş/)?'tish':t(/Milk/)?'milk':t(/toğay|Toğay|disk/)?'toghay':'suyak';
 if(s=='muskul')return e(/red lip/)?'lab':e(/aponeurosis$/)&&e(/epicranial/)?'galea':t(/pay|Pay|Oq çiziq|tasma/)?'pay':'muskul';
 if(s=='arteriya')return t(/Öpka/)?'opkaart':'arteriya';if(s=='vena')return t(/Öpka/)?'opkaven':'vena';
 if(s=='yurak')return e(/valve|cusp|leaflet/i)?'klapan':'yurak';
 if(s=='miya')return t(/Köz soqqasi/)?'koz':t(/nerv/)?'nerv':t(/Oq modda|Qadoqsimon/)?'oq':t(/Quloq/)?'teri':t(/yordamçi/)?'milk':'miya';
 if(s=='teri')return 'teri';
 if(e(/testis|epididymis|deferent/i))return 'moyak';if(e(/corpus (cavern|spong)|glans penis/i))return 'olat';
 return e(/lobe of (left|right) lung/i)?'opka':t(/Jigar/)?'jigar':t(/Öt/)?'ot':t(/^Oşqozon$|Qizil|Ön ikki/)?'oshqozon':t(/Ingiçka/)?'ichak':t(/Yöğon|Çuval/)?'yichak':t(/tutqiç/)?'charvi':t(/Trax|Bronx|toğay/)?'bronx':t(/^Buyrak$/)?'buyrak':t(/Taloq/)?'taloq':t(/qovuq|yöli/)?'qovuq':t(/^Til$/)?'milk':'bez'};
const mats=Object.keys(Z),out={min:m.min,ext:m.ext,lugat:L,mat:mats.map(k=>{const z=Z[k];return [z[0],z[1],...z.slice(2)]}),sys:{}};fs.mkdirSync(dir,{recursive:true});let total=0;
const oct=(x,y,z)=>{const l=Math.abs(x)+Math.abs(y)+Math.abs(z)||1;let a=x/l,b=y/l;if(z<0){const c=(1-Math.abs(b))*(a<0?-1:1);b=(1-Math.abs(a))*(b<0?-1:1);a=c}return [Math.round(a*32767),Math.round(b*32767)]};
for(const s in m.sys){const P=rd(s+'.p',Float32Array),N=rd(s+'.n',Float32Array),I=rd(s+'.i',Uint32Array),D=rd(s+'.d',Uint32Array),X=rd(s+'.x',Uint8Array),n=D.length;
 const [rm,u]=En.reorderMesh(I,true,true),a=new Uint16Array(u*4),b=new ArrayBuffer(u*8),bs=new Int16Array(b),bb=new Uint8Array(b);
 for(let i=0;i<n;i++){const q=rm[i];if(q==0xffffffff)continue;for(let k=0;k<3;k++)a[q*4+k]=Math.round((P[i*3+k]-m.min[k])/m.ext*65535);a[q*4+3]=D[i];const o=oct(N[i*3],N[i*3+1],N[i*3+2]);bs[q*4]=o[0]&~63;bs[q*4+1]=o[1]&~63;for(let k=0;k<3;k++)bb[q*8+4+k]=k<2?X[i*4+k]&~3:X[i*4+k]&~7}
 const U=x=>new Uint8Array(x.buffer||x,x.byteOffset||0,x.byteLength);const e=[En.encodeVertexBuffer(U(a),u,8),En.encodeVertexBuffer(new Uint8Array(b),u,8),En.encodeIndexBuffer(U(I),I.length,4)];
 if(s=='muskul'){const F=rd('muskul.q',Uint16Array),c=new Uint16Array(u*4);for(let i=0;i<n;i++){const q=rm[i];if(q!=0xffffffff)for(let k=0;k<3;k++)c[q*4+k]=F[i*4+k]&~1}e.push(En.encodeVertexBuffer(U(c),u,8))}
 const z=e.reduce((q,x)=>q+x.length,0);total+=z;fs.writeFileSync(`${dir}/${s}.bin`,Buffer.concat(e));
 out.sys[s]={v:u,i:I.length,b:e.map(x=>x.length),parts:m.sys[s].parts.map((p,i)=>[p[0],p[1],p[2],p[3],p[4],find(p[0],p[6]||s),mats.indexOf(pick(p[6]||s,p[0])),m.sys[s].dir[i]])};console.log(s,'tri',I.length/3,'KB',z>>10)}
fs.writeFileSync(dir+'/tana.json',JSON.stringify(out));console.log('total KB',total>>10)
