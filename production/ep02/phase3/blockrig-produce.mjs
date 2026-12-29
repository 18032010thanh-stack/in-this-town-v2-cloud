import fs from 'node:fs';import path from 'node:path';import os from 'node:os';import crypto from 'node:crypto';import {execFileSync} from 'node:child_process';
import {getBundle,withStory} from '../../src/cli/bundle.mjs';
import {fromProject} from '../../src/cli/project.mjs';
import {frameFormat} from '../../src/cli/frame-format.mjs';
import {decode,profile} from '../../src/cli/picture-review.mjs';
import {suggest,decide} from '../../src/cli/refinement.mjs';
import {reviewMotion,createTimeline,directStory} from 'blockrig/video';
const [out,mode,first,last,shard]=process.argv.slice(2);const a=Number(first),b=Number(last);const step=mode==='pair'?24:1;
if(!['pair','slice','final'].includes(mode)||!Number.isSafeInteger(a)||!Number.isSafeInteger(b)||a<0||b>=7200||a>b||a%step!==0||b%step!==0||!shard)throw Error('Invalid permitted render range');
const expected=Array.from({length:1+(b-a)/step},(_,i)=>a+i*step);
const T=createTimeline(JSON.parse(fs.readFileSync('src/generated/story.json')),JSON.parse(fs.readFileSync('assets/audio/timings.json')),{captionWords:true});
if(T.TOTAL_FRAMES!==7200||T.FPS!==60||T.WIDTH!==1080||T.HEIGHT!==1920)throw Error('Native timeline drift');
const direction=directStory(T,{sections:[],film:true});if(Object.values(direction.shots).some(x=>!x.locked))throw Error('Approved directed stage must stay locked');
const {selectComposition,renderFrames,ensureBrowser,openBrowser}=await fromProject('@remotion/renderer');
const browserExecutable=fs.existsSync('.browser-path')?fs.readFileSync('.browser-path','utf8').trim():null,chromiumOptions={gl:'swangle'};
await ensureBrowser({browserExecutable});const {serveUrl,hash}=await getBundle();const browser=await openBrowser('chrome',{browserExecutable,chromiumOptions});
const root=path.resolve(out,shard);fs.mkdirSync(root,{recursive:true});
const hq=mode==='final',quality=mode==='slice'?'draft':'cinematic',scale=hq?1:.25;const format=hq?frameFormat(true,quality).capture:mode==='pair'?{imageFormat:'jpeg',jpegQuality:94}:frameFormat(false,quality).capture;
const concurrency=Number(process.env.EP02_TABS??2), read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
async function capture(label,fixes){
 const dir=path.join(root,label);fs.mkdirSync(dir,{recursive:true});const rows=new Map(),cine=new Map(),gpu=new Set(),errors=[];const start=Date.now();
 const inputProps=withStory({roblox:false,quality,cinematic:{sections:[],fixes,review:true,film:true},collide:true});
 const common={serveUrl,browserExecutable,chromiumOptions,puppeteerInstance:browser,inputProps};
 const composition=await selectComposition({...common,id:'Story'});
 if(composition.durationInFrames!==7200||composition.width!==1080||composition.height!==1920||composition.fps!==60)throw Error('Native composition drift');
 await renderFrames({...common,composition,outputDir:dir,frameRange:[a,b],everyNthFrame:step,...format,scale,muted:true,concurrency,timeoutInMilliseconds:180000,onStart:()=>{},onFrameUpdate:()=>{},onBrowserLog:({text,type})=>{
   if(text.startsWith('GPU '))gpu.add(text);
   if(text.startsWith('COLLIDE ')){try{const r=JSON.parse(text.slice(8));if(r.mounted)rows.set(r.frame,r)}catch{}}
   if(text.startsWith('CINE ')){try{const r=JSON.parse(text.slice(5));cine.set(r.frame,r)}catch{}}
   if(type==='error'&&/WebGL|context lost|Uncaught|shader/i.test(text))errors.push(text.slice(0,160));
 }});
 const files=fs.readdirSync(dir).filter(f=>/\.(png|jpe?g)$/.test(f)).sort((x,y)=>x.localeCompare(y,'en',{numeric:true}));
 const actual=expected.map(f=>rows.get(f)),meta=expected.map(f=>cine.get(f)),motion=reviewMotion(actual.filter(Boolean),{fps:60});
 const rec={author:'fc34e95149f1aa0188ba1cab161a682e400047ba',source_commit:process.env.GITHUB_SHA,mode,label,shard,quality,scale,hq,format,step,frames:expected,wall_seconds:(Date.now()-start)/1000,threads:concurrency,cpu:os.availableParallelism(),memory_bytes:os.totalmem(),gpu:[...gpu],bundle_hash:hash,cine:meta,rows:actual,motion,errors,files:files.map((f,i)=>({frame:expected[i],name:f,sha256:sha(path.join(dir,f))}))};
 fs.writeFileSync(path.join(dir,'native-production-qa.json'),JSON.stringify(rec,null,1));
 if(files.length!==expected.length||actual.some(x=>!x||!x.mounted||x.issues.length)||meta.some(x=>!x)||motion.issues.length||errors.length)throw Error('Native picture/staging gate failed '+label+' '+a);
 const list=path.join(dir,'frames.txt');fs.writeFileSync(list,files.map(f=>"file '"+f+"'\n").join(''));
 console.log('NATIVE_RANGE_CAPTURE_PASS',mode,label,a,b,expected.length,rec.wall_seconds);
 if(mode==='pair'){
  const values=decode(['-f','concat','-safe','1','-i',list],expected.length,meta);
  return {rec,values:values.map((x,i)=>({...x,frame:expected[i],file:label+'/'+files[i]}))};
 }
 // A native PNG capture is preserved bit-exact in a silent RGB H.264 lossless
 // intermediate; the original HQ CRF16 is applied once, with private captions.
 // Draft slice is small JPEG, native decode only for motion review.
 if(hq){
  const seq=path.join(dir,'sequence');fs.mkdirSync(seq,{recursive:true});files.forEach((f,i)=>fs.symlinkSync(path.join(dir,f),path.join(seq,String(i).padStart(8,'0')+'.png')));const pattern=path.join(seq,'%08d.png'),movie=path.join(root,'picture-rgb-lossless.mp4');
  execFileSync('ffmpeg',['-nostdin','-v','error','-y','-framerate','60','-start_number','0','-i',pattern,'-an','-c:v','libx264rgb','-crf','0','-preset','medium','-threads','4','-pix_fmt','rgb24','-movflags','+faststart',movie],{stdio:'inherit',timeout:3600000});
  const inf=JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,width,height,r_frame_rate,codec_name,pix_fmt','-of','json',movie],{encoding:'utf8'})).streams[0];
  if(Number(inf.nb_frames)!==expected.length||inf.width!==1080||inf.height!==1920||inf.r_frame_rate!=='60/1')throw Error('Incorrect lossless intermediate');
  // Sequence is explicit, contiguous and numerically ordered even across shot boundaries.
  // FFmpeg framemd5 avoids massive uncompressed raw frame storage.
  const md5Args=['-vf','format=rgb24','-f','framemd5','-'];
  const hashes=x=>x.toString().split('\n').filter(l=>l&&!l.startsWith('#')).map(l=>l.split(',').at(-1).trim());
  const s=hashes(execFileSync('ffmpeg',['-nostdin','-v','error','-framerate','60','-start_number','0','-i',pattern,...md5Args],{maxBuffer:32*1024*1024,timeout:3600000}));
  const d=hashes(execFileSync('ffmpeg',['-nostdin','-v','error','-i',movie,...md5Args],{maxBuffer:32*1024*1024,timeout:3600000}));
  if(s.length!==expected.length||d.length!==expected.length||s.some((x,i)=>x!==d[i]))throw Error('Native RGB pixels changed during lossless intermediate');
  fs.writeFileSync(path.join(root,'lossless-qa.json'),JSON.stringify({frameCount:s.length,exactPixelHashes:s,sha256:sha(movie),stream:inf},null,1));
  fs.rmSync(seq,{recursive:true,force:true});
  // Keep actual first, last and central source PNG in receipt for visual audit.
  const retain=new Set([files[0],files[Math.floor(files.length/2)],files.at(-1)]);
  for(const x of rec.files)if(!retain.has(x.name))fs.unlinkSync(path.join(dir,x.name));
 }
 return {rec};
}
try{
 if(mode==='pair'){
  const before=await capture('before',{});const forShot=(lst,s)=>lst.filter(x=>x.frame>=s.startFrame&&x.frame<s.endFrame);
  const shots=T.SHOTS.filter(s=>forShot(before.values,s).length);const candidates=Object.fromEntries(shots.map(s=>[s.id,suggest(forShot(before.values,s),s,direction.shots[s.id])]));
  if(Object.values(candidates).some(x=>Object.keys(x).length))throw Error('Locked director produced unexpected edit candidate');
  const after=await capture('candidate',candidates);
  const choices=shots.map(s=>({shot:s.id,samples:forShot(before.values,s).length,...decide(forShot(before.values,s),forShot(after.values,s),s,candidates[s.id])}));
  fs.writeFileSync(path.join(root,'native-paired-picture-review.json'),JSON.stringify({quality,step,frames:expected,choices,levels:{before:profile(before.values),candidate:profile(after.values)},before:before.values,after:after.values},null,1));
  if(choices.some(x=>x.accepted))throw Error('Unexpected unapproved candidate');
 }else await capture(mode,{});
}finally{await browser.close({silent:true})}
