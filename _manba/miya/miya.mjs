// miya.py natijasini soddalaştirib, miya.bin va miya.l.bin ga qadoqlaydi: node miya.mjs <ish papka> <assets/tana>
import fs from 'node:fs';import {MeshoptSimplifier as Sm,MeshoptEncoder as En} from 'meshoptimizer';await Sm.ready;await En.ready;
const [,,W,dir]=process.argv,R=W+'/d/',rd=(f,T)=>{const b=fs.readFileSync(R+f);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const J=JSON.parse(fs.readFileSync(dir+'/tana.json')),my=J.sys.miya,Q=JSON.parse(fs.readFileSync(R+'meshes.json')),gone=new Set(Q.gone);
const oct=(x,y,z)=>{const l=Math.abs(x)+Math.abs(y)+Math.abs(z)||1;let a=x/l,b=y/l;if(z<0){const c=(1-Math.abs(b))*(a<0?-1:1);b=(1-Math.abs(a))*(b<0?-1:1);a=c}return [Math.round(a*32767)&~63,Math.round(b*32767)&~63]};
// uç böğimi har xil qismda bölsa, köpçilik; çegarada nuqta ikkilanadi, oraliq oçilmaydi
const maj=(L,a,b,c)=>L[b]===L[c]?L[b]:L[a];
const mk=lite=>{const A=[],B=[],I=[],I2=[];let n=0;const key=new Map();
 const put=(q,v,l,off)=>{const k=q.name+off+'_'+v+'_'+l;let r=key.get(k);if(r!==undefined)return r;r=n++;key.set(k,r);const s=off?-.00015:0,f=off===2?-1:1;
  for(let i=0;i<3;i++)A.push(Math.max(0,Math.min(65535,Math.round((q.P[v*3+i]+q.N[v*3+i]*(off===1?s:0)-J.min[i])/J.ext*65535))));A.push(l);const o=oct(f*q.N[v*3],f*q.N[v*3+1],f*q.N[v*3+2]);B.push(o[0],o[1],(q.X[v*4]&~3)|((q.X[v*4+1]&~3)<<8),q.X[v*4+2]&~7);return r};
 for(const m of Q.m){const q={...m,P:rd(m.name+'.p',Float32Array),N:rd(m.name+'.n',Float32Array),L:rd(m.name+'.d',Int32Array),X:rd(m.name+'.x',Uint8Array)};const F=rd(m.name+'.i',Uint32Array);
  const sim=(f,t,e)=>t*3<f.length?Sm.simplify(f,q.P,3,t*3,e,[])[0]:f;const x=sim(F,m.t[lite?1:0],.02),sets=[[x,I]];if(lite)sets.push([sim(x,m.t[2],.05),I2]);
  for(const [f,O] of sets)for(let i=0;i<f.length;i+=3){const [a,b,c]=[f[i],f[i+1],f[i+2]],l=maj(q.L,a,b,c);
   if(m.kind==='oq'){O.push(put(q,a,m.wi,1),put(q,b,m.wi,1),put(q,c,m.wi,1));if(l!==m.wi&&!lite)O.push(put(q,a,l,2),put(q,c,l,2),put(q,b,l,2))} // kul rang qobiqning içki yuzi teskari qaraydi
   else if(l>=0)O.push(put(q,a,l,0),put(q,b,l,0),put(q,c,l,0))}
  console.log(lite?'l':' ',m.name,x.length/3)}
 // almaştirilmagan qismlar: köz, nervlar, mayda yadrolar
 const p=lite?'l':'',a=rd(p+'a2',Uint16Array),b=rd(p+'b',Int16Array),mp=new Map();const cp=(f,O)=>{for(let i=0;i<f.length;i+=3)if(!gone.has(a[f[i]*4+3]))for(let k=0;k<3;k++){const v=f[i+k];let r=mp.get(v);if(r===undefined){mp.set(v,r=n++);for(let j=0;j<4;j++){A.push(a[v*4+j]);B.push(b[v*4+j])}}O.push(r)}};cp(rd(p+'i',Uint32Array),I);if(lite)cp(rd('li2',Uint32Array),I2);
 const AA=new Uint8Array(Uint16Array.from(A).buffer),BB=new Uint8Array(Int16Array.from(B).buffer),X=Uint32Array.from(I),[rm,u0]=En.reorderMesh(X,true,true);let u=u0;if(lite)for(let i=0;i<I2.length;i++)if(rm[I2[i]]===0xffffffff)rm[I2[i]]=u++;
 const re=S=>{const r=new Uint8Array(u*8);for(let i=0;i<rm.length;i++)if(rm[i]!==0xffffffff)r.set(S.subarray(i*8,i*8+8),rm[i]*8);return r},ra=re(AA),e=[En.encodeVertexBufferLevel(ra,u,8,3,0),En.encodeVertexBufferLevel(re(BB),u,8,3,0),En.encodeIndexBuffer(new Uint8Array(X.buffer),X.length,4)];
 const h={v:u,i:X.length,b:e.map(x=>x.length)};if(lite){const Y=Uint32Array.from(I2,v=>rm[v]),z=En.encodeIndexBuffer(new Uint8Array(Y.buffer),Y.length,4);e.push(z);h.i2=Y.length;h.b2=z.length}
 fs.writeFileSync(`${dir}/miya${lite?'.l':''}.bin`,Buffer.concat(e));console.log(lite?'telefon':'töliq','uçburçak',h.i/3,'KB',e.reduce((s,x)=>s+x.length,0)>>10);
 if(!lite){const g=new Uint16Array(ra.buffer),lo={},hi={};for(let i=0;i<u;i++){const d=g[i*4+3];lo[d]??=[9,9,9];hi[d]??=[-9,-9,-9];for(let k=0;k<3;k++){const c=g[i*4+k]/65535*J.ext+J.min[k];lo[d][k]=Math.min(lo[d][k],c);hi[d][k]=Math.max(hi[d][k],c)}}
  my.parts.forEach((p,i)=>{if(!lo[i]){console.log('BÖŞ',i,p[0]);return}for(let k=0;k<3;k++)p[1+k]=+((lo[i][k]+hi[i][k])/2).toFixed(4);p[4]=+(Math.hypot(...[0,1,2].map(k=>hi[i][k]-lo[i][k]))/2).toFixed(4)})}
 return h};
const f=mk(false),l=mk(true);Object.assign(my,f);my.l=l;
// material: [rang, rang2, ğadirlik, tola(-2 pöstloq, -1 miyaça), tomir, doğ, namlik, kesim, sss]
J.mat.length=33;J.mat.push(['cb9483','ac7265',.33,-2,0,.45,.95,0,1],['be8672','9a604f',.36,-1,0,.35,.85,0,.9],['ceb593','b39270',.38,.22,.04,.3,.8,0,.8],['b98f82','94685e',.36,0,.1,.4,.8,0,.9],['c9b29c','ab8d78',.43,0,.04,.4,.6,0,.8],['a9695c','86463c',.43,0,.2,.4,.7,0,.9],['ded0b8','c7b294',.4,-3,0,.3,.7,0,.8]);
// ğadirligi .43 lar (miyaça pardasi, köz yoşi yöllari) yolğiz miya sahnasida körinmaydi: tana.js dagi gone()
my.parts.forEach(p=>{if(/^Tentorium/.test(p[0]))p[6]=37;else if(p[6]===5)p[6]=38});const gy=/gyrus$|occipital lobe$|parietal lobule$|insula$/;my.parts.forEach((p,i)=>{const n=p[0];if(!gone.has(i))return;if(gy.test(n))p[6]=33;else if(n==='Cerebellum')p[6]=34;else if(/Midbrain|Pons|Medulla|Peduncle|colliculus/.test(n)){p[6]=35;p[7]=n==='Pons'?[1,0,0]:[0,.95,.31]}else p[6]=/White/.test(n)?39:36});
fs.writeFileSync(dir+'/tana.json',JSON.stringify(J));
