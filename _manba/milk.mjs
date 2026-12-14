// Skeletdan milkni (gingiva) olib taşlaydi: qism royxatda qoladi, uçburçaklari öçiriladi. node milk.mjs <assets/tana>; lite.mjs dan keyin işga tuşiriladi
import fs from 'node:fs';import {MeshoptDecoder as De,MeshoptEncoder as En} from 'meshoptimizer';await De.ready;await En.ready;
const dir=process.argv[2],J=JSON.parse(fs.readFileSync(dir+'/tana.json')),m=J.sys.suyak,gi=new Set(m.parts.flatMap((p,i)=>/gingiva/i.test(p[0])?[i]:[]));
const run=(file,h,lite)=>{const f=fs.readFileSync(`${dir}/${file}`),cut=[];let o=0;for(const n of [...h.b,...(lite?[h.b2]:[])])cut.push(f.subarray(o,o+=n));
 const A=new Uint8Array(h.v*8);De.decodeVertexBuffer(A,h.v,8,cut[0]);const a=new Uint16Array(A.buffer);
 const fl=(buf,n)=>{const r=new Uint8Array(n*4);De.decodeIndexBuffer(r,n,4,buf);const I=new Uint32Array(r.buffer),O=[];for(let i=0;i<n;i+=3)if(!gi.has(a[I[i]*4+3]))O.push(I[i],I[i+1],I[i+2]);console.log(file,n/3,'->',O.length/3);return[En.encodeIndexBuffer(new Uint8Array(new Uint32Array(O).buffer),O.length,4),O.length]};
 [cut[2],h.i]=fl(cut[2],h.i);h.b[2]=cut[2].length;if(lite){const k=cut.length-1;[cut[k],h.i2]=fl(cut[k],h.i2);h.b2=cut[k].length}
 fs.writeFileSync(`${dir}/${file}`,Buffer.concat(cut))};
run('suyak.bin',m,0);run('suyak.l.bin',m.l,1);fs.writeFileSync(dir+'/tana.json',JSON.stringify(J));
