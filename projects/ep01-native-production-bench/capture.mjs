import fs from "node:fs"; import path from "node:path"; import os from "node:os";import {execFileSync} from "node:child_process";
import {fromProject} from "./project.mjs";import {getBundle,withStory} from "./bundle.mjs";import {motionReports} from "./motion-reports.mjs";import {frameFormat} from "./frame-format.mjs";
const {renderFrames,selectComposition,ensureBrowser,openBrowser}=await fromProject("@remotion/renderer");
const out=process.env.EP01_BENCH_OUT;const browserExecutable=fs.readFileSync(".browser-path","utf8").trim();const chromiumOptions={gl:"swangle"};
await ensureBrowser({browserExecutable});const {serveUrl}=await getBundle();
const browser=await openBrowser("chrome",{browserExecutable,chromiumOptions});const qa=new Map(),receipts=[];
const config=({collide})=>withStory({roblox:false,debug:false,pictureOnly:true,quality:"cinematic",cinematic:{film:true,review:true},collide});
async function capture(name,ranges,scale,collide,hq){
 const dir=path.join(out,name);fs.mkdirSync(dir,{recursive:true});const inputProps=config({collide});
 const composition=await selectComposition({serveUrl,id:"Story",browserExecutable,chromiumOptions,inputProps,puppeteerInstance:browser});
 if(composition.width!==1080||composition.height!==1920||composition.fps!==60||composition.durationInFrames!==7800)throw Error("unexpected native composition "+JSON.stringify(composition));
 const format=frameFormat(hq,"cinematic");let total=0,t=Date.now(),fatal=[];
 for(const frameRange of ranges){
  total+=frameRange[1]-frameRange[0]+1;
  await renderFrames({composition,serveUrl,inputProps,outputDir:dir,frameRange,...format.capture,scale,muted:true,concurrency:2,browserExecutable,chromiumOptions,puppeteerInstance:browser,timeoutInMilliseconds:180000,
   onStart:()=>{},onFrameUpdate:()=>{},onBrowserLog:l=>{if(l.text.startsWith("COLLIDE ")){const x=JSON.parse(l.text.slice(8));if(x.frame>=frameRange[0]&&x.frame<=frameRange[1])qa.set(x.frame,x)}else if(/CONTEXT LOST|Shader Error|WebGL context lost/i.test(l.text)){fatal.push(l.text.slice(0,300));}}});
 }
 const elapsed=(Date.now()-t)/1000;const files=fs.readdirSync(dir).map(f=>[format.frameIndex(f),f]).filter(([n])=>n!==undefined).sort((a,b)=>a[0]-b[0]);
 const expected=ranges.flatMap(([a,b])=>Array.from({length:b-a+1},(_,j)=>a+j));if(fatal.length||files.length!==total||!expected.every((v,i)=>v===files[i][0]))throw Error("capture mismatch "+JSON.stringify({name,fatal,expected,files:files.map(x=>x[0])}));
 receipts.push({name,scale,hq,collide,quality:"cinematic",ranges,frames:total,elapsedSeconds:elapsed,framesPerSecond:total/elapsed,files:files.map(([frame,file])=>({frame,file}))});console.log(JSON.stringify(receipts.at(-1)));
 if(name==="valve-draft"){
  const seq=fs.mkdtempSync(path.join(os.tmpdir(),"ep01-v-"));for(let i=0;i<files.length;i++)fs.copyFileSync(path.join(dir,files[i][1]),path.join(seq,String(i).padStart(6,"0")+".jpg"));
  execFileSync("ffmpeg",["-y","-nostdin","-v","error","-framerate","60","-i",path.join(seq,"%06d.jpg"),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p",path.join(out,"valve-camera-native-draft.mp4")]);fs.rmSync(seq,{recursive:true});
  const rows=[...qa.values()].sort((a,b)=>a.frame-b.frame);if(rows.length!==total)throw Error("missing native collide rows "+rows.length+"/"+total);
  const motion=motionReports(rows,60);fs.writeFileSync(path.join(out,"valve-actual-native-motion.json"),JSON.stringify({rows,motion,scope:"all 71 contiguous rendered frames current native camera/pose; no full episode QA"},null,1));
 }
}
try{await capture("valve-draft",[[6735,6805]],.25,true,false);await capture("final-representative",[[1048,1048],[4655,4655],[6810,6810],[7053,7053]],1,false,true)}
finally{await browser.close({silent:true});fs.writeFileSync(path.join(out,"benchmark-receipt.json"),JSON.stringify({source:process.env.GITHUB_SHA,native:"fc34e95149f1aa0188ba1cab161a682e400047ba",receipts},null,2))}
