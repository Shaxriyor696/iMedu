// miya.bin va miya.l.bin ni oçadi: node dec.mjs <tana> <çiqiş>
import fs from 'node:fs';import {MeshoptDecoder as De} from 'meshoptimizer';await De.ready;
const [,,dir,out]=process.argv,m=JSON.parse(fs.readFileSync(dir+'/tana.json')).sys.miya;
for(const [f,h,l] of [['miya.bin',m,''],['miya.l.bin',m.l,'l']]){const b=fs.readFileSync(`${dir}/${f}`);let o=0;const d=(k,n,z,c)=>{const r=new Uint8Array(n*z);De[k](r,n,z,b.subarray(o,o+=c));return r};
 fs.writeFileSync(`${out}/${l}a`,d('decodeVertexBuffer',h.v,8,h.b[0]));fs.writeFileSync(`${out}/${l}b`,d('decodeVertexBuffer',h.v,8,h.b[1]));fs.writeFileSync(`${out}/${l}i`,d('decodeIndexBuffer',h.i,4,h.b[2]));if(l)fs.writeFileSync(`${out}/${l}i2`,d('decodeIndexBuffer',h.i2,4,h.b2))}
