// Native Remotion still-only runner, bundle and browser loaded once per shard.
import {bundle} from '@remotion/bundler';
import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import path from 'node:path';
const out=path.resolve(process.argv[2]);const frames=process.argv[3].split(',').map(Number);mkdirSync(out,{recursive:true});
const serveUrl=await bundle({entryPoint:path.resolve('src/full-entry.tsx'),publicDir:path.resolve('assets'),webpackOverride:c=>({...c,resolve:{...c.resolve,modules:[path.resolve('node_modules'),'node_modules'],alias:{...c.resolve?.alias,three:path.resolve('node_modules/three')}}})});
const chromiumOptions={gl:'swangle'};
const browserExecutable=existsSync('.browser-path')?readFileSync('.browser-path','utf8').trim():undefined;
const browser=await openBrowser('chrome',{chromiumOptions,browserExecutable,chromeMode:'headless-shell',logLevel:'warn'});
const receipts=[];let active=-1,qa=[];
const onBrowserLog=log=>{const i=log.text.indexOf('EP03_NATIVE_QA ');if(i>=0){try{qa.push(JSON.parse(log.text.slice(i+'EP03_NATIVE_QA '.length)));}catch{console.log('QA parse warning',active)}}};
try{
 const comp=await selectComposition({serveUrl,id:'Episode03GeometryStills',puppeteerInstance:browser,chromiumOptions,browserExecutable,logLevel:'warn'});
 for(const f of frames){
  active=f;qa=[];const start=Date.now(),file=path.join(out,String(f).padStart(5,'0')+'.png');
  await renderStill({composition:comp,serveUrl,frame:f,output:file,imageFormat:'png',puppeteerInstance:browser,chromiumOptions,browserExecutable,logLevel:'warn',timeoutInMilliseconds:120000,onBrowserLog});
  const bytes=readFileSync(file);if(bytes.length<5000||bytes.readUInt32BE(16)!==540||bytes.readUInt32BE(20)!==960)throw Error('Invalid native proof '+f);
  const row={frame:f,path:path.basename(file),sha256:createHash('sha256').update(bytes).digest('hex'),seconds:(Date.now()-start)/1000,qa:qa.filter(x=>x.frame===f)};
  receipts.push(row);writeFileSync(path.join(out,'stills-receipts.json'),JSON.stringify(receipts,null,2));console.log('FRAME',f,'seconds',row.seconds,'QA',row.qa.length);
 }
}finally{await browser.close({silent:true})}
