import fs from 'node:fs';import path from 'node:path';import os from 'node:os';import crypto from 'node:crypto';
import {getBundle,withStory} from '../../src/cli/bundle.mjs';
import {fromProject} from '../../src/cli/project.mjs';
import {frameFormat} from '../../src/cli/frame-format.mjs';
import {reviewMotion} from 'blockrig/video';
const [out,mode]=process.argv.slice(2);if(mode!=='hook-proof')throw Error('Only the owner-authorized benchmark mode is enabled in this revision');
const {selectComposition,renderFrames,ensureBrowser,openBrowser}=await fromProject('@remotion/renderer');
const browserExecutable=fs.existsSync('.browser-path')?fs.readFileSync('.browser-path','utf8').trim():null,chromiumOptions={gl:'swangle'};
await ensureBrowser({browserExecutable});const {serveUrl,hash}=await getBundle();const browser=await openBrowser('chrome',{browserExecutable,chromiumOptions});
const windows=[[0,2],[59,61],[208,212],[245,247],[284,286],[356,359]],qualities=[['cinematic',.25,false]],results=[];
try{
 for(const [quality,scale,hq] of qualities){
  const inputProps=withStory({roblox:false,quality,cinematic:{review:true,film:true},collide:true});
  const common={serveUrl,browserExecutable,chromiumOptions,puppeteerInstance:browser,inputProps};
  const composition=await selectComposition({...common,id:'EpisodeProof'});
  if(composition.durationInFrames!==7200||composition.width!==1080||composition.height!==1920||composition.fps!==60)throw Error('Native composition drift');
  for(const [a,b] of windows){
   const dir=path.join(out,quality+'-'+a),format={...frameFormat(hq,quality),capture:{imageFormat:'jpeg',jpegQuality:94}},rows=new Map(),cine=new Map(),gpu=new Set(),frames=new Set(),errors=[];
   fs.mkdirSync(dir,{recursive:true});const t=Date.now();
   await renderFrames({...common,composition,outputDir:dir,frameRange:[a,b],...format.capture,scale,muted:true,concurrency:1,timeoutInMilliseconds:180000,
    onStart:()=>{},onFrameUpdate:(_,frameIndex)=>frames.add(frameIndex),onBrowserLog:({text,type})=>{
     if(text.startsWith('GPU '))gpu.add(text);
     if(text.startsWith('COLLIDE ')){try{const r=JSON.parse(text.slice(8));if(r.mounted)rows.set(r.frame,r)}catch{}}
     if(text.startsWith('CINE ')){try{const r=JSON.parse(text.slice(5));cine.set(r.frame,r)}catch{}}
     if(type==='error'&&/WebGL|context lost|Uncaught|shader/i.test(text))errors.push(text.slice(0,160))
    }});
   const files=fs.readdirSync(dir).filter(f=>/\.(png|jpe?g)$/.test(f)).sort((x,y)=>x.localeCompare(y,'en',{numeric:true}));const expected=Array.from({length:b-a+1},(_,i)=>a+i);
   const actual=expected.map(f=>rows.get(f)),motion=reviewMotion(actual.filter(Boolean),{fps:60});
   const rec={author:'fc34e95149f1aa0188ba1cab161a682e400047ba',mode,quality,scale,hq,frames:expected,actualFrameUpdates:[...frames].sort((x,y)=>x-y),wall_seconds:(Date.now()-t)/1000,threads:1,cpu:os.availableParallelism(),memory_bytes:os.totalmem(),gpu:[...gpu],bundle_hash:hash,cine:[...cine.values()],rows:actual,motion,errors,files:files.map(f=>({name:f,sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(dir,f))).digest('hex')}))};
   fs.writeFileSync(path.join(dir,'native-benchmark.json'),JSON.stringify(rec,null,2));results.push({...rec,rows:undefined,cine:undefined,motion:undefined});
   if(files.length!==expected.length||actual.some(x=>!x||!x.mounted||x.issues.length)||cine.size!==expected.length||motion.issues.length||errors.length)throw Error('Native benchmark gate failed '+quality+' '+a);
  }
 }
}finally{fs.writeFileSync(path.join(out,'native-bench-summary.json'),JSON.stringify(results,null,2));await browser.close({silent:true})}
