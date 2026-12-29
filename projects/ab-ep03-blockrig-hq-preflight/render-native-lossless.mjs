// Exact pinned native CTF Remotion scene, source PNG capture and byte-verifiable RGB lossless intermediate.
// Final public runner picture-only. The locked private caption and audio mix is added locally once.
import {bundle} from '@remotion/bundler';
import {selectComposition,renderFrames,openBrowser} from '@remotion/renderer';
import {createHash} from 'node:crypto';
import {mkdirSync,writeFileSync,appendFileSync,readFileSync,existsSync,rmSync,statSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import path from 'node:path';
const [outName,a,b]=process.argv.slice(2),out=path.resolve(outName),start=Number(a),end=Number(b);
if(!Number.isInteger(start)||!Number.isInteger(end)||start<0||end<start||end>=7035)throw Error('Invalid exact final frame range');
const framesDir=path.join(out,'png-frames');mkdirSync(framesDir,{recursive:true});
const serveUrl=await bundle({entryPoint:path.resolve('src/full-entry.tsx'),publicDir:path.resolve('assets'),webpackOverride:c=>({...c,resolve:{...c.resolve,modules:[path.resolve('node_modules'),'node_modules'],alias:{...c.resolve?.alias,three:path.resolve('node_modules/three')}}})});
const chromiumOptions={gl:'swangle'},browserExecutable=existsSync('.browser-path')?readFileSync('.browser-path','utf8').trim():undefined;
const browser=await openBrowser('chrome',{chromiumOptions,browserExecutable,chromeMode:'headless-shell',logLevel:'warn'});
const qa=new Set(),rendered=new Map();const t=Date.now();
const log=message=>{const i=message.text.indexOf('EP03_NATIVE_QA ');if(i>=0){try{const row=JSON.parse(message.text.slice(i+'EP03_NATIVE_QA '.length));qa.add(row.frame);appendFileSync(path.join(out,'qa.ndjson'),JSON.stringify(row)+'\n')}catch(e){console.warn('QA parse failed:',e.message)}}};
const ff=(args)=>{const r=spawnSync('ffmpeg',args,{encoding:'utf8',maxBuffer:16*1024*1024});if(r.status!==0)throw Error('FFmpeg failure: '+r.stderr);return r.stdout;};
try{
 const comp=await selectComposition({serveUrl,id:'Episode03Final',puppeteerInstance:browser,chromiumOptions,browserExecutable,logLevel:'warn'});
 if(comp.width!==1080||comp.height!==1920||comp.fps!==60||comp.durationInFrames!==7035)throw Error('Native final composition mismatch');
 await renderFrames({composition:comp,serveUrl,inputProps:{},outputDir:null,frameRange:[start,end],imageFormat:'png',muted:true,puppeteerInstance:browser,chromiumOptions,browserExecutable,concurrency:1,logLevel:'warn',timeoutInMilliseconds:180000,onBrowserLog:log,onStart:()=>{},onFrameUpdate:(n)=>{if(n%20===0)console.log('NATIVE_PNG_RENDERED',n,'secs',(Date.now()-t)/1000)},onFrameBuffer:async(buffer,frame)=>{
  if(frame<start||frame>end||buffer.readUInt32BE(16)!==1080||buffer.readUInt32BE(20)!==1920)throw Error('Native PNG geometry mismatch');
  const name=String(frame).padStart(5,'0')+'.png';writeFileSync(path.join(framesDir,name),buffer);rendered.set(frame,createHash('sha256').update(buffer).digest('hex'));
 }});
 for(let f=start;f<=end;f++)if(!qa.has(f)||!rendered.has(f))throw Error('Missing actual native frame/QA '+f);
 const pattern=path.join(framesDir,'%05d.png'),picture=path.join(out,'picture.mp4'),n=end-start+1;
 const seq=['-framerate','60','-start_number',String(start),'-i',pattern,'-frames:v',String(n)];
 ff(['-v','error','-y',...seq,'-an','-c:v','libx264rgb','-crf','0','-preset','fast','-pix_fmt','rgb24','-color_range','pc','-movflags','+faststart',picture]);
 const md5=args=>ff(['-v','error',...args,'-pix_fmt','rgb24','-f','framemd5','-']).split('\n').filter(s=>s&&!s.startsWith('#')).map(s=>s.split(',').at(-1).trim());
 const before=md5(seq),after=md5(['-i',picture,'-frames:v',String(n)]);
 if(before.length!==n||after.length!==n||before.some((x,i)=>x!==after[i]))throw Error('RGB decoded pixels differ from exact native PNGs');
 writeFileSync(path.join(out,'pixel-receipt.json'),JSON.stringify({start,end,count:n,codec:'libx264rgb CRF0',pixelCompare:'exact RGB24 source PNG vs decoded MP4 per frame',sourcePngSha256:[...rendered.entries()].sort((x,y)=>x[0]-y[0]),rgbFrameMd5:before},null,2));
 writeFileSync(path.join(out,'motion-receipt.json'),JSON.stringify({profile:'final',start,end,width:comp.width,height:comp.height,fps:comp.fps,seconds:(Date.now()-t)/1000,qaRecords:qa.size,absent:[],pictureBytes:statSync(picture).size,losslessRgb:true},null,2));
 rmSync(framesDir,{recursive:true,force:true});console.log('NATIVE RGB LOSSLESS VERIFIED',n,'frames');
}finally{await browser.close({silent:true})}
