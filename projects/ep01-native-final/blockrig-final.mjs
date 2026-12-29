// Native author HQ PNG capture + exact lossless RGB intermediate; final native CRF16 once after private captions.
import fs from "node:fs";import path from "node:path";import os from "node:os";import crypto from "node:crypto";import {execFileSync} from "node:child_process";
import {fromProject} from "./project.mjs";import {getBundle,withStory} from "./bundle.mjs";import {frameFormat} from "./frame-format.mjs";import {qaVideo} from "./qa.mjs";
const {renderFrames,selectComposition,ensureBrowser,openBrowser}=await fromProject("@remotion/renderer");
const shot=JSON.parse(fs.readFileSync(process.env.EP01_PLAN,'utf8'))[Number(process.argv[2])];if(!shot)throw Error("missing authorized cut");
const {id,start,end,cutStart,cutEnd,partIndex,partCount}=shot,count=end-start,out=process.env.EP01_OUT;const browserExecutable=fs.readFileSync(".browser-path","utf8").trim(),chromiumOptions={gl:"swangle"};
await ensureBrowser({browserExecutable});const {serveUrl}=await getBundle();const browser=await openBrowser("chrome",{browserExecutable,chromiumOptions});
const inputProps=withStory({roblox:false,debug:false,pictureOnly:true,quality:"cinematic",cinematic:{film:true,review:true},collide:false});
const composition=await selectComposition({serveUrl,id:"Story",browserExecutable,chromiumOptions,inputProps,puppeteerInstance:browser});
if(composition.width!==1080||composition.height!==1920||composition.fps!==60||composition.durationInFrames!==7800)throw Error("native composition mismatch");
const format=frameFormat(true,"cinematic"),dir=fs.mkdtempSync(path.join(os.tmpdir(),"ep01-hq-")),fatal=[],cine=new Map(),press=new Map(),coach=new Map();let rec={source:process.env.GITHUB_SHA,native:"fc34e95149f1aa0188ba1cab161a682e400047ba",id,start,end,cutStart,cutEnd,partIndex,partCount,frames:count,quality:"cinematic",hq:true,pictureOnly:true,status:"PENDING"};
try{
 const t=Date.now();await renderFrames({composition,serveUrl,inputProps,outputDir:dir,frameRange:[start,end-1],...format.capture,scale:1,muted:true,concurrency:2,browserExecutable,chromiumOptions,puppeteerInstance:browser,timeoutInMilliseconds:180000,onStart:()=>{},onFrameUpdate:()=>{},onBrowserLog:l=>{if(l.text.startsWith("CINE ")){const c=JSON.parse(l.text.slice(5));if(c.frame>=start&&c.frame<end)cine.set(c.frame,c.faces??[]);}else if(l.text.startsWith("[town-press-contact] ")){const x=JSON.parse(l.text.slice("[town-press-contact] ".length));if(id==="s04b"&&x.frame>=start&&x.frame<end)press.set(x.frame,x)}else if(l.text.startsWith("[town-coach-contact] ")){const x=JSON.parse(l.text.slice("[town-coach-contact] ".length));if(id==="s05c"&&x.frame>=start&&x.frame<end)coach.set(x.frame+":"+x.who,x)}else if(/CONTEXT LOST|Shader Error|WebGL context lost/i.test(l.text))fatal.push(l.text.slice(0,300))}});
 rec.captureSeconds=(Date.now()-t)/1000;const files=fs.readdirSync(dir).map(f=>[format.frameIndex(f),f]).filter(([n])=>n!==undefined).sort((a,b)=>a[0]-b[0]);
 if(fatal.length||files.length!==count||!files.every(([n],i)=>n===start+i))throw Error("actual native frame mismatch "+JSON.stringify({fatal,received:files.length,expected:count,first:files[0],last:files.at(-1)}));
 const seq=fs.mkdtempSync(path.join(os.tmpdir(),"ep01-hqseq-"));for(let i=0;i<files.length;i++){const a=path.join(dir,files[i][1]),b=path.join(seq,String(i).padStart(6,"0")+".png");try{fs.linkSync(a,b)}catch{fs.copyFileSync(a,b)}}
 // Author HQ frameFormat PNG capture remains exact. Use an RGB lossless
 // transport intermediate so the final private native caption render performs
 // the author CRF16 BT.709 conversion exactly once, without double lossy encode.
 if(cine.size!==count)throw Error("Final native face projections incomplete "+cine.size+"/"+count);
 if(id==="s04b"){
  const records=[...press.values()].sort((a,b)=>a.frame-b.frame),issues=records.filter((x,i)=>!x.onDesk||x.bottomGap<.006||x.frontGap<.005||x.frontGap>.06||!Number.isFinite(x.paperMinY)||(i>0&&x.bottomGap>records[i-1].bottomGap+.0005));
  if(records.length!==count||!records.every((x,i)=>x.frame===start+i))issues.push({kind:"incomplete-actual-press",expected:count,actual:records.length});
  if(end===cutEnd&&records.at(-1)?.bottomGap>.011)issues.push({kind:"terminal-contact",bottomGap:records.at(-1)?.bottomGap});
  fs.writeFileSync(path.join(out,id+".native-press-contact.json"),JSON.stringify({expected:count,actual:records.length,issues,records}));if(issues.length)throw Error("HQ native paper contact failed");
 }
 if(id==="s05c"){
  const records=[...coach.values()].sort((a,b)=>a.frame-b.frame||a.who.localeCompare(b.who)),issues=records.filter(x=>Math.max(...x.gaps)>.05||x.clearance<.08||x.feet.some(f=>Math.abs(f[1]-(x.ground+.3))>.065));
  if(records.length!==count*2)issues.push({kind:"incomplete-HQ-coach",expected:count*2,actual:records.length});
  fs.writeFileSync(path.join(out,id+".native-coach-contact.json"),JSON.stringify({expected:count*2,actual:records.length,issues,records}));if(issues.length)throw Error("HQ native coach contact failed");
 }
 const pngSha256=files.map(([f,n])=>({frame:f,sha256:crypto.createHash("sha256").update(fs.readFileSync(path.join(dir,n))).digest("hex")}));
 const video=path.join(out,id+".hq-picture.mp4"),seqInput=["-framerate","60","-i",path.join(seq,"%06d.png"),"-frames:v",String(count)];
 execFileSync("ffmpeg",["-y","-nostdin","-v","error",...seqInput,"-an","-c:v","libx264rgb","-preset","fast","-crf","0","-pix_fmt","rgb24","-color_range","pc","-movflags","+faststart",video]);
 const rgbMd5=args=>execFileSync("ffmpeg",["-v","error",...args,"-pix_fmt","rgb24","-f","framemd5","-"],{encoding:"utf8",maxBuffer:8*1024*1024}).split("\n").filter(x=>x&&!x.startsWith("#")).map(x=>x.split(",").at(-1).trim());
 const pre=rgbMd5(seqInput),post=rgbMd5(["-i",video,"-frames:v",String(count)]);
 if(pre.length!==count||post.length!==count||pre.some((x,i)=>x!==post[i]))throw Error("HQ lossless RGB mismatch");
 fs.writeFileSync(path.join(out,id+".native-lossless-rgb.json"),JSON.stringify({id,start,end,count,pngSha256,rgbFrameMd5:pre,codec:"libx264rgb CRF0",pixelCompare:"exact RGB24 source native PNG vs decoded MP4 per frame"}));fs.rmSync(seq,{recursive:true});
 const probe=JSON.parse(execFileSync("ffprobe",["-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate,nb_read_frames,pix_fmt,color_range","-of","json",video]).toString()).streams[0];
 if(Number(probe.nb_read_frames)!==count||probe.width!==1080||probe.height!==1920||probe.r_frame_rate!=="60/1"||probe.pix_fmt!=="gbrp"||probe.color_range!=="pc")throw Error("HQ segment mismatch "+JSON.stringify(probe));
 fs.writeFileSync(path.join(out,id+".native-face-projection.json"),JSON.stringify([...cine.entries()].map(([frame,faces])=>({frame,faces})),null,0));
 const qa=await qaVideo(video,{starts:[0]});fs.writeFileSync(path.join(out,id+".native-picture-qa.json"),JSON.stringify(qa,null,1));
 const bad=qa.problems.filter(p=>p.kind!=="frozen");
 rec={...rec,losslessRgb:true,actual:count,probe,sha256:crypto.createHash("sha256").update(fs.readFileSync(video)).digest("hex"),nativeProblems:qa.problems,nativeExposureWarnings:qa.exposure?.warnings,status:bad.length||qa.exposure?.warnings?.length?"FAIL_NATIVE_QA":"PASS"};
} catch(e){rec.status="FAIL_CAPTURE";rec.error=String(e).slice(0,400)}
finally{await browser.close({silent:true});fs.rmSync(dir,{recursive:true,force:true});fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(rec,null,2));console.log(JSON.stringify(rec))}
if(rec.status!=="PASS")process.exit(1);
