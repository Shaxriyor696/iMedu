// node shot.mjs out w h url [scrollY|full] [js]
import {spawn} from 'node:child_process';
const [,,out,w,h,url,mode='0',js='']=process.argv;import fs from 'node:fs';
const port=9300+Math.floor(Math.random()*500),dir=`${process.env.S}/cp${port}`;
const p=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new',`--remote-debugging-port=${port}`,`--user-data-dir=${dir}`,'--hide-scrollbars','--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','about:blank'],{stdio:'ignore'});
const sl=t=>new Promise(r=>setTimeout(r,t));let t;for(let i=0;i<40&&!t;i++){await sl(250);try{t=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type=='page')}catch{}}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const m={};
ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id)m[d.id]?.(d);else if(d.method=='Runtime.exceptionThrown')console.log('ERR',d.params.exceptionDetails.exception?.description);else if(d.method=='Network.loadingFailed')console.log('NETFAIL',d.params.errorText)};
const c=(method,params={})=>new Promise(r=>{m[++id]=r;ws.send(JSON.stringify({id,method,params}))});
await c('Page.enable');await c('Runtime.enable');await c('Network.enable');
await c('Emulation.setDeviceMetricsOverride',{width:+w,height:+h,deviceScaleFactor:+(process.env.D||1),mobile:+w<700});
await c('Page.navigate',{url});await sl(+(process.env.W||6000));

const L={};for(const n of [1,2,3,4,5,6]){const r=await c('Runtime.evaluate',{expression:`(async()=>{while(!window.ok)await new Promise(r=>setTimeout(r,200));return kadr(${n})})()`,awaitPromise:true,returnByValue:true});const d=JSON.parse(r.result.result.value);const b=Buffer.from(d.b,'base64');fs.writeFileSync(`${out}/sahna-${n}.webp`,b);if(d.lb.length)L[n]=d.lb;console.log(n,b.length>>10,'KB')}
console.log(JSON.stringify(L));ws.close();p.kill();await sl(400);fs.rmSync(dir,{recursive:true,force:true,maxRetries:5});process.exit()