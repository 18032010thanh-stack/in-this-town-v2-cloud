// Native CTF Remotion motion renderer; exact approved staging source. Video-only, locked private mix/captions not exposed.
import {bundle} from '@remotion/bundler';
import {selectComposition,renderMedia,openBrowser} from '@remotion/renderer';
import {mkdirSync,writeFileSync,appendFileSync,readFileSync,existsSync} from 'node:fs';
import path from 'node:path';
const [outName,profile,a,b]=process.argv.slice(2);
const out=path.resolve(outName), start=Number(a),end=Number(b);mkdirSync(out,{recursive:true});
const ids={draft:'Episode03Draft',final:'Episode03Final'};if(!ids[profile]||!Number.isInteger(start)||end<start)throw Error('Bad native profile/range');
const serveUrl=await bundle({entryPoint:path.resolve('src/full-entry.tsx'),publicDir:path.resolve('assets'),webpackOverride:c=>({...c,resolve:{...c.resolve,modules:[path.resolve('node_modules'),'node_modules'],alias:{...c.resolve?.alias,three:path.resolve('node_modules/three')}}})});
const chromiumOptions={gl:'swangle'}, browserExecutable=existsSync('.browser-path')?readFileSync('.browser-path','utf8').trim():undefined;
const browser=await openBrowser('chrome',{chromiumOptions,browserExecutable,chromeMode:'headless-shell',logLevel:'warn'});
const records=new Set();const t=Date.now();let previous=0;
const onBrowserLog=log=>{const i=log.text.indexOf('EP03_NATIVE_QA ');if(i>=0){try{const row=JSON.parse(log.text.slice(i+'EP03_NATIVE_QA '.length));records.add(row.frame);appendFileSync(path.join(out,'qa.ndjson'),JSON.stringify(row)+'\n')}catch(e){console.warn('QA parse failed:',e.message)}}};
try{
 const composition=await selectComposition({serveUrl,id:ids[profile],puppeteerInstance:browser,chromiumOptions,browserExecutable,logLevel:'warn'});
 if(end>=composition.durationInFrames)throw Error('Frame out of range');
 console.log('MOTION_PROFILE',JSON.stringify({profile,start,end,width:composition.width,height:composition.height,fps:composition.fps}));
 await renderMedia({composition,serveUrl,codec:'h264',crf:profile==='final'?16:23,outputLocation:path.join(out,'picture.mp4'),frameRange:[start,end],muted:true,puppeteerInstance:browser,chromiumOptions,browserExecutable,concurrency:1,logLevel:'warn',timeoutInMilliseconds:180000,onBrowserLog,onProgress:p=>{if(p.renderedFrames>=previous+15){previous=p.renderedFrames;console.log('FRAMES',p.renderedFrames,'elapsed_seconds',(Date.now()-t)/1000)}}});
 const absent=[];for(let f=start;f<=end;f++)if(!records.has(f*(profile==='draft'?2:1)))absent.push(f);
 writeFileSync(path.join(out,'motion-receipt.json'),JSON.stringify({profile,start,end,fps:composition.fps,width:composition.width,height:composition.height,seconds:(Date.now()-t)/1000,qaRecords:records.size,absent},null,2));
 if(absent.length)throw Error('Native frame QA missing '+absent.length);
}finally{await browser.close({silent:true})}
