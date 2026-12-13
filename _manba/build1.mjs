import fs from 'node:fs';import zlib from 'node:zlib';
import {MeshoptSimplifier as Sm,MeshoptEncoder as En} from 'meshoptimizer';await Sm.ready;await En.ready;
const A='../atlas/',at=JSON.parse(fs.readFileSync(A+'atlas.json'));const ch=at.chunks.map((c,i)=>zlib.gunzipSync(fs.readFileSync(A+`body-${i}.bin.gz`)));
const M=/fibularis (brevis|longus|tertius)|iliotibial|tibialis (ant|post)|subscapularis|levator scapulae/i;
const drop=/pubic hair|eyebrow|hair of head|^lip$|cavity of|^(left|right) (lateral )?ventricle|third ventricle|fourth ventricle|lateral ventricle|interventricular foramen|central canal|aqueduct|chamber of eyeball|lacrimal lake/i;
export const sysOf=p=>{const n=p.name,s=p.system;
 if(drop.test(n)&&!/wall of/i.test(n))return null;
 if(s=='integumentary')return 'teri';if(/Hepatovenous segment/.test(n))return 'azo';
 if(s=='muscular')return /papillary/i.test(n)?'yurak':'muskul';if(s=='connective')return 'muskul';
 if(s=='skeletal')return M.test(n)?'muskul':/lacrimal bone/.test(n)?'suyak':'suyak';
 if(/lacrimal bone/.test(n))return 'suyak';if(/retinaculum/i.test(n))return 'muskul';
 if(s=='arterial')return 'arteriya';if(s=='venous')return 'vena';
 if(s=='nervous'||s=='sensory'||/pineal|pituitary/i.test(n))return 'miya';
 if(/pharyn|palato/i.test(n))return 'muskul';return s=='cardiac'||/^(left|right)? ?thymusx/.test(n)?'yurak':'azo'};
const budget={teri:[12e4,.0006],muskul:[43e4,.004],suyak:[21e4,.003],arteriya:[15e4,.006],vena:[12e4,.006],miya:[13e4,.004],azo:[14e4,.003],yurak:[5e4,.002]};
const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];const G={};
for(const p of at.parts){const s=sysOf(p);if(!s)continue;(G[s]??=[]).push(p);for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],p.bounds[0][k]);mx[k]=Math.max(mx[k],p.bounds[1][k])}}
const ext=Math.max(...mx.map((v,k)=>v-mn[k]));const out={min:mn,ext,sys:{}};const dir=process.argv[2];fs.mkdirSync(dir,{recursive:true});
let dict=null;try{dict=(await import('./lugat.mjs')).find}catch(e){if(e.code!='ERR_MODULE_NOT_FOUND')throw e}
let total=0;
for(const s in G){const tot=G[s].reduce((a,p)=>a+p.indexCount/3,0),ratio=Math.min(1,budget[s][0]/tot);const PF=[],D=[],N=[],I=[],parts=[];let base=0;
 G[s].forEach((p,id)=>{const b=ch[p.chunk];const cp=(o,n,T)=>new T(b.buffer.slice(b.byteOffset+o,b.byteOffset+o+n*T.BYTES_PER_ELEMENT));
  const pos=cp(p.positions,p.vertexCount*3,Float32Array),nor=cp(p.normals,p.vertexCount*3,Int16Array);
  if(0)for(let i=0;i<p.vertexCount;i++){const x=pos[i*3],y=pos[i*3+1],z=pos[i*3+2];if(Math.abs(x)<.06&&y>.70&&y<.93){const c=.052-Math.max(0,.86-y)*.55;if(z>c){pos[i*3+2]=c;nor[i*3]=0;nor[i*3+1]=-6000;nor[i*3+2]=32000}}}
  const big=(p.indices+p.indexCount*4<=b.length)&&cp(p.indices,p.indexCount,Uint32Array).every(v=>v<p.vertexCount);
  let idx=big?cp(p.indices,p.indexCount,Uint32Array):new Uint32Array(cp(p.indices,p.indexCount,Uint16Array));
  {const W=new Map(),rp=new Uint32Array(p.vertexCount),sum=new Float32Array(p.vertexCount*3);for(let i=0;i<p.vertexCount;i++){const k=Math.round(pos[i*3]*2e4)+'_'+Math.round(pos[i*3+1]*2e4)+'_'+Math.round(pos[i*3+2]*2e4);let q=W.get(k);if(q===undefined)W.set(k,q=i);rp[i]=q;for(let a=0;a<3;a++)sum[q*3+a]+=nor[i*3+a]}
   const t=[];for(let i=0;i<idx.length;i+=3){const a=rp[idx[i]],b=rp[idx[i+1]],c=rp[idx[i+2]];if(a!=b&&b!=c&&a!=c)t.push(a,b,c)}idx=new Uint32Array(t);for(let i=0;i<nor.length;i++)nor[i]=0;for(let i=0;i<p.vertexCount;i++){const l=Math.hypot(sum[i*3],sum[i*3+1],sum[i*3+2])||1;for(let a=0;a<3;a++)nor[i*3+a]=sum[i*3+a]/l*32000}}
  let tgt=Math.max(60,Math.floor(p.indexCount/3*ratio*1.0))*3;if(tgt<idx.length)idx=Sm.simplify(idx,pos,3,tgt,budget[s][1]*4,[])[0];
  const map=new Map();for(const v of idx){let q=map.get(v);if(q===undefined){q=base+map.size;map.set(v,q);for(let k=0;k<3;k++)PF.push(pos[v*3+k]);D.push(id);const l=Math.hypot(nor[v*3],nor[v*3+1],nor[v*3+2])||1;for(let k=0;k<3;k++)N.push(nor[v*3+k]/l)}I.push(q)}
  base+=map.size;const c=[0,1,2].map(k=>+((p.bounds[0][k]+p.bounds[1][k])/2).toFixed(3));const r=+(Math.hypot(...[0,1,2].map(k=>p.bounds[1][k]-p.bounds[0][k]))/2).toFixed(3);
  const d=dict?dict(p.name,s):-1;parts.push([p.name,...c,r,d])});
 const w=(n,a)=>fs.writeFileSync(`${dir}/${s}.${n}`,Buffer.from(a.buffer,a.byteOffset,a.byteLength));w('p',new Float32Array(PF));w('n',new Float32Array(N));w('i',new Uint32Array(I));w('d',new Uint32Array(D));out.sys[s]={parts};console.log(s,G[s].length,'tri',I.length/3,'v',base)}
if(process.argv[3])out.lugat=(await import('./lugat.mjs')).L;
fs.writeFileSync(`${dir}/tana.json`,JSON.stringify(out));console.log(mn,ext)
