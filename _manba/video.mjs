// node video.mjs papka 800 800 http://127.0.0.1:4178/_vid.html [sahnalar] — N=kadrlar soni, CRF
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


const ev=async e=>{const r=await c('Runtime.evaluate',{expression:`(async()=>{while(!window.ok)await new Promise(r=>setTimeout(r,200));return ${e}})()`,awaitPromise:true,returnByValue:true});if(r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,600));return r.result.result.value};
const N=+(process.env.N||300);
for(const n of (mode==='0'?'12345':mode)){console.log(n,await ev(`sur(${n})`));const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',String(N/10),'-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','slow','-crf',process.env.CRF||'24','-profile:v','high','-g','60','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-an',`${out}/sahna-${n}.mp4`],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<N;i++){const b=Buffer.from(await ev(`vid(${n},${i},${N})`),'base64');if(!i)fs.writeFileSync(`${out}/v${n}-0.jpg`,b);if(i===N/2)fs.writeFileSync(`${out}/v${n}-1.jpg`,b);if(!f.stdin.write(b))await new Promise(r=>f.stdin.once('drain',r))}
 f.stdin.end();await new Promise(r=>f.on('close',r));console.log(n,fs.statSync(`${out}/sahna-${n}.mp4`).size>>10,'KB')}
ws.close();p.kill();await sl(400);fs.rmSync(dir,{recursive:true,force:true,maxRetries:5});process.exit()