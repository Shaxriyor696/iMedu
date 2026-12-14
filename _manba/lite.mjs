// Telefon uçun yengil model: har qism alohida soddalaştiriladi
import fs from 'node:fs';import {MeshoptDecoder as De,MeshoptEncoder as En,MeshoptSimplifier as Sm} from 'meshoptimizer';await De.ready;await En.ready;await Sm.ready;
const dir=process.argv[2],J=JSON.parse(fs.readFileSync(dir+'/tana.json'));const K={teri:.4,suyak:.28,yurak:.45,azo:.28,arteriya:.36,vena:.36,miya:.24,muskul:.24};let tot=0,tri=0;
for(const s in J.sys){const m=J.sys[s],f=fs.readFileSync(`${dir}/${s}.bin`);let o=0;const dec=(k,n,z)=>{const r=new Uint8Array(n*z);(k==2?De.decodeIndexBuffer:De.decodeVertexBuffer)(r,n,z,f.subarray(o,o+=m.b[k]));return r};
 const A=dec(0,m.v,8),B=dec(1,m.v,8),I=new Uint32Array(dec(2,m.i,4).buffer),Q=m.b[3]?dec(3,m.v,8):null,a=new Uint16Array(A.buffer),P=new Float32Array(m.v*3);for(let i=0;i<m.v;i++)for(let k=0;k<3;k++)P[i*3+k]=a[i*4+k]/65535*J.ext;
 const g=new Map();for(let i=0;i<I.length;i+=3){const d=a[I[i]*4+3];let l=g.get(d);if(!l)g.set(d,l=[]);l.push(I[i],I[i+1],I[i+2])}
 const simp=(g,P,kk,mn,e0)=>{const out=[];for(const l of g.values()){const x=new Uint32Array(l),t=Math.max(Math.min(x.length,mn),Math.floor(l.length/3*kk)*3);if(t>=x.length){for(const v of x)out.push(v);continue}
  // faqat şu qism nuqtalari beriladi: qöşni qismning ustma-ust nuqtasiga ulanib ketmasin
  const id=[...new Set(x)],mp=new Map(id.map((v,i)=>[v,i])),p=new Float32Array(id.length*3);id.forEach((v,i)=>{for(let k=0;k<3;k++)p[i*3+k]=P[v*3+k]});const y=Uint32Array.from(x,v=>mp.get(v));
  const ln=q=>{let m=0;for(let i=0;i<q.length;i+=3)for(let e=0;e<3;e++){const A=q[i+e]*3,B=q[i+(e+1)%3]*3;m=Math.max(m,Math.hypot(p[A]-p[B],p[A+1]-p[B+1],p[A+2]-p[B+2]))}return m};const L0=Math.max(.02,ln(y)*1.6);
  let r=y,er=e0;for(let k=0;k<5;k++,er/=2.5){const q=Sm.simplify(y,p,3,t,er,['ErrorAbsolute'])[0];if(ln(q)<=L0){r=q;break}}
  for(const v of r)out.push(id[v])}return out};const out=simp(g,P,K[s],240,.0016);
 const X=new Uint32Array(out),[rm,u]=En.reorderMesh(X,true,true),re=(S)=>{const r=new Uint8Array(u*8);for(let i=0;i<rm.length;i++)if(rm[i]!=0xffffffff)r.set(S.subarray(i*8,i*8+8),rm[i]*8);return r};
 const e=[En.encodeVertexBuffer(re(A),u,8),En.encodeVertexBuffer(re(B),u,8),En.encodeIndexBuffer(new Uint8Array(X.buffer),X.length,4)];if(Q)e.push(En.encodeVertexBuffer(re(Q),u,8));
 const a2=new Uint16Array(re(A).buffer),P2=new Float32Array(u*3);for(let i=0;i<u;i++)for(let k=0;k<3;k++)P2[i*3+k]=a2[i*4+k]/65535*J.ext;const g2=new Map();for(let i=0;i<X.length;i+=3){const d=a2[X[i]*4+3];let l=g2.get(d);if(!l)g2.set(d,l=[]);l.push(X[i],X[i+1],X[i+2])}const X2=new Uint32Array(simp(g2,P2,.36,90,.004)),b2=En.encodeIndexBuffer(new Uint8Array(X2.buffer),X2.length,4);e.push(b2);console.log('  harakat',X2.length/3);
 fs.writeFileSync(`${dir}/${s}.l.bin`,Buffer.concat(e));m.l={v:u,i:X.length,b:e.slice(0,Q?4:3).map(x=>x.length),i2:X2.length,b2:b2.length};tot+=e.reduce((q,x)=>q+x.length,0);tri+=X.length/3;console.log(s,m.i/3,'->',X.length/3)}
fs.writeFileSync(dir+'/tana.json',JSON.stringify(J));console.log('KB',tot>>10,'uçburçak',tri)
