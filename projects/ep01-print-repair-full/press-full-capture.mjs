import fs from "node:fs";import path from "node:path";import os from "node:os";import crypto from "node:crypto";import {execFileSync} from "node:child_process";
import {fromProject} from "./project.mjs";import {getBundle,withStory} from "./bundle.mjs";import {motionReports} from "./motion-reports.mjs";import {frameFormat} from "./frame-format.mjs";import {qaVideo} from "./qa.mjs";
const {renderFrames,selectComposition,ensureBrowser,openBrowser}=await fromProject("@remotion/renderer");
const plan=JSON.parse(fs.readFileSync(process.env.EP01_PLAN,'utf8'))[Number(process.argv[2])];if(!plan?.length)throw Error("missing shard plan");
const out=process.env.EP01_OUT;const browserExecutable=fs.readFileSync(".browser-path","utf8").trim(),chromiumOptions={gl:"swangle"};
await ensureBrowser({browserExecutable});const {serveUrl}=await getBundle();const browser=await openBrowser("chrome",{browserExecutable,chromiumOptions});
const inputProps=withStory({roblox:false,debug:false,pictureOnly:true,quality:"cinematic",cinematic:{film:true,review:true},collide:true});
const composition=await selectComposition({serveUrl,id:"Story",browserExecutable,chromiumOptions,inputProps,puppeteerInstance:browser});
if(composition.width!==1080||composition.height!==1920||composition.fps!==60||composition.durationInFrames!==7800)throw Error("native composition mismatch");
const format=frameFormat(false,"cinematic"),summary=[];let failed=false;
try{for(const shot of plan){
 const {id,start,end}=shot,dir=fs.mkdtempSync(path.join(os.tmpdir(),"ep01-br-draft-")),count=end-start,rows=new Map(),faces=new Map(),coach=new Map(),press=new Map(),fatal=[];let rec={id,start,end,frames:count,source:process.env.GITHUB_SHA};
 try{
  const t=Date.now();await renderFrames({composition,serveUrl,inputProps,outputDir:dir,frameRange:[start,end-1],imageFormat:"jpeg",jpegQuality:94,scale:.25,muted:true,concurrency:2,browserExecutable,chromiumOptions,puppeteerInstance:browser,timeoutInMilliseconds:180000,onStart:()=>{},onFrameUpdate:()=>{},
   onBrowserLog:l=>{if(l.text.startsWith("COLLIDE ")){const x=JSON.parse(l.text.slice(8));if(x.frame>=start&&x.frame<end)rows.set(x.frame,x)}else if(l.text.startsWith("CINE ")){const x=JSON.parse(l.text.slice(5));if(x.frame>=start&&x.frame<end)faces.set(x.frame,x.faces??[])}else if(l.text.startsWith("[town-press-contact] ")){const x=JSON.parse(l.text.slice("[town-press-contact] ".length));if(id==="s04b"&&x.frame>=start&&x.frame<end)press.set(x.frame,x)}else if(l.text.startsWith("[town-coach-contact] ")){const x=JSON.parse(l.text.slice("[town-coach-contact] ".length));if(id==="s05c"&&x.frame>=start&&x.frame<end)coach.set(x.frame+":"+x.who,x)}else if(/CONTEXT LOST|Shader Error|WebGL context lost/i.test(l.text))fatal.push(l.text.slice(0,300));}});
  rec.captureSeconds=(Date.now()-t)/1000;const files=fs.readdirSync(dir).map(f=>[format.frameIndex(f),f]).filter(([n])=>n!==undefined).sort((a,b)=>a[0]-b[0]);
  if(fatal.length||files.length!==count||!files.every(([n],i)=>n===start+i))throw Error("actual native frame mismatch "+JSON.stringify({fatal,received:files.length,expected:count,first:files[0],last:files.at(-1)}));
  if(rows.size!==count)throw Error("native diagnostics incomplete "+rows.size+"/"+count);
  const ordered=[...rows.values()].sort((a,b)=>a.frame-b.frame);if(!ordered.every((v,i)=>v.frame===start+i&&v.shot===id))throw Error("native diagnostics cut mismatch");
  const report=motionReports(ordered,60);const rawProblems=ordered.flatMap(x=>(x.issues??[]).map(y=>({frame:x.frame,...y})));const motionProblems=report?.issues??[];
  if(faces.size!==count)throw Error("native projected face records incomplete "+faces.size+"/"+count);
  fs.writeFileSync(path.join(out,id+".native-face-projection.json"),JSON.stringify([...faces.entries()].sort((a,b)=>a[0]-b[0]).map(([frame,faces])=>({frame,faces}))));
  if(id==="s05c"){const records=[...coach.values()].sort((a,b)=>a.frame-b.frame||a.who.localeCompare(b.who));const issues=records.filter(x=>Math.max(...x.gaps)>.05||x.clearance<.08||x.feet.some(f=>Math.abs(f[1]-(x.ground+.3))>.065));
   fs.writeFileSync(path.join(out,id+".native-coach-contact.json"),JSON.stringify({expected:count*2,actual:records.length,issues,records}));if(records.length!==count*2)rawProblems.push({kind:"custom-contact-missing",actual:records.length,expected:count*2});for(const x of issues)rawProblems.push({kind:"custom-coach-contact",frame:x.frame,who:x.who,gaps:x.gaps,clearance:x.clearance});}
  if(id==="s04b"){
   const records=[...press.values()].sort((a,b)=>a.frame-b.frame),issues=records.filter((x,i)=>!x.onDesk||x.bottomGap<.006||x.frontGap<.005||x.frontGap>.06||!Number.isFinite(x.paperMinY)||(i>0&&x.bottomGap>records[i-1].bottomGap+.0005));
   if(records.length!==count||!records.every((x,i)=>x.frame===start+i))issues.push({kind:"incomplete-actual-press-records",expected:count,actual:records.length});
   if(records.at(-1)?.bottomGap>.011)issues.push({kind:"no-final-real-desk-contact",bottomGap:records.at(-1)?.bottomGap});
   fs.writeFileSync(path.join(out,id+".native-press-contact.json"),JSON.stringify({expected:count,actual:records.length,issues,records}));for(const issue of issues)rawProblems.push({kind:"custom-press-contact",...issue});
  }
  fs.writeFileSync(path.join(out,id+".native-collide.json"),JSON.stringify({source:process.env.GITHUB_SHA,id,start,end,rows:ordered,motion:report,rawProblems,motionProblems},null,0));
  const seq=fs.mkdtempSync(path.join(os.tmpdir(),"ep01-seq-"));for(let i=0;i<files.length;i++){const src=path.join(dir,files[i][1]),dst=path.join(seq,String(i).padStart(6,"0")+".jpg");try{fs.linkSync(src,dst)}catch{fs.copyFileSync(src,dst)}}
  const video=path.join(out,id+".draft.mp4");execFileSync("ffmpeg",["-y","-nostdin","-v","error","-framerate","60","-i",path.join(seq,"%06d.jpg"),"-c:v","libx264","-preset","fast","-crf","24","-pix_fmt","yuv420p","-r","60",video]);fs.rmSync(seq,{recursive:true});
  const probe=JSON.parse(execFileSync("ffprobe",["-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate,nb_read_frames","-of","json",video]).toString()).streams[0];
  if(Number(probe.nb_read_frames)!==count||probe.width!==270||probe.height!==480||probe.r_frame_rate!=="60/1")throw Error("draft segment mismatch "+JSON.stringify(probe));
  const pictureQa=await qaVideo(video,{starts:[0]});fs.writeFileSync(path.join(out,id+".native-picture-qa.json"),JSON.stringify(pictureQa,null,1));const severe=pictureQa.problems.filter(p=>p.kind!=="frozen");
  rec={...rec,nativePictureProblemCount:severe.length,nativeExposureWarningCount:pictureQa.exposure?.warnings?.length??0,actual:count,probe,sha256:crypto.createHash("sha256").update(fs.readFileSync(video)).digest("hex"),rawProblemCount:rawProblems.length,motionProblemCount:motionProblems.length,status:rawProblems.length||motionProblems.length||severe.length?"FAIL_NATIVE_QA":"PASS",quality:"cinematic",scale:.25,pictureOnly:true};
  if(rec.status!=="PASS")failed=true;
 }catch(e){rec.status="FAIL_CAPTURE";rec.error=String(e).slice(0,400);failed=true;}finally{fs.rmSync(dir,{recursive:true,force:true});summary.push(rec);fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(summary,null,2));console.log(JSON.stringify(rec))}
}}
finally{await browser.close({silent:true});}
if(failed)process.exit(1);

