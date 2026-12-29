import fs from "node:fs";import path from "node:path";import {fromProject} from "./project.mjs";import {getBundle,withStory} from "./bundle.mjs";import {frameFormat} from "./frame-format.mjs";
const {renderFrames,selectComposition,ensureBrowser,openBrowser}=await fromProject("@remotion/renderer");
const out=process.env.EP01_OUT,browserExecutable=fs.readFileSync(".browser-path","utf8").trim(),chromiumOptions={gl:"swangle"};
await ensureBrowser({browserExecutable});const {serveUrl}=await getBundle(),browser=await openBrowser("chrome",{browserExecutable,chromiumOptions});const receipts=[];
async function cap(name,range,scale,collide,hq){
 const dir=path.join(out,name);fs.mkdirSync(dir,{recursive:true});const inputProps=withStory({roblox:false,debug:false,pictureOnly:true,quality:"cinematic",cinematic:{film:true,review:true},collide});
 const composition=await selectComposition({serveUrl,id:"Story",browserExecutable,chromiumOptions,inputProps,puppeteerInstance:browser});
 const fmt=frameFormat(hq,"cinematic"),fatal=[],t=Date.now();await renderFrames({composition,serveUrl,inputProps,outputDir:dir,frameRange:range,...fmt.capture,scale,muted:true,concurrency:2,browserExecutable,chromiumOptions,puppeteerInstance:browser,timeoutInMilliseconds:180000,onStart:()=>{},onFrameUpdate:()=>{},onBrowserLog:l=>{if(/CONTEXT LOST|Shader Error|WebGL context lost/i.test(l.text))fatal.push(l.text.slice(0,300))}});
 const f=fs.readdirSync(dir).map(x=>({name:x,frame:fmt.frameIndex(x)})).filter(x=>x.frame!==undefined).sort((a,b)=>a.frame-b.frame);
 if(fatal.length||f.length!==range[1]-range[0]+1||!f.every((v,i)=>v.frame===range[0]+i))throw Error("frame capture mismatch "+JSON.stringify({fatal,f,range}));
 receipts.push({name,range,scale,collide,hq,elapsedSeconds:(Date.now()-t)/1000,files:f});
}
try{await cap("draft-reused",[6735,6737],.25,true,false);await cap("draft-fresh",[6737,6737],.25,true,false);await cap("hq-reused",[6808,6810],1,false,true);await cap("hq-fresh",[6810,6810],1,false,true)}
finally{await browser.close({silent:true});fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify({source:process.env.GITHUB_SHA,native:"fc34e95149f1aa0188ba1cab161a682e400047ba",receipts},null,2))}
