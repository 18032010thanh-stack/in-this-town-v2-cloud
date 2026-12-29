// Collision check (Rapier): renders every Nth frame small and fast with { collide: true }; the scene logs what it
// finds (src/kit/collide.ts) and this prints one line per problem with the shot and frames it spans.
//   blockrig collide              every 6th frame, the public version
//   blockrig collide --no-roblox  without the Roblox items and maps (used by default once downloaded)
//   blockrig collide --every 2    denser sampling
// Writes out/collide.json. Exit code 1 when something is found, so it can gate a render.
import {motionReports} from "./motion-reports.mjs";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
const { renderFrames, selectComposition, ensureBrowser, openBrowser } = await fromProject("@remotion/renderer");
import { getBundle, withStory } from "./bundle.mjs";
import { fromProject } from "./project.mjs";

const args = process.argv.slice(2), roblox = !args.includes("--no-roblox") && fs.existsSync("assets/roblox/cast.json"), ei = args.indexOf("--every"), every = ei >= 0 ? Number(args[ei + 1]) : 6;
if(!Number.isSafeInteger(every) || every<1) throw new Error("--every requires a positive integer");
const inputProps = withStory({ collide: true, roblox, debug: false, quality:"cinematic",pictureOnly:true,cinematic:{film:true,review:true} });
const critical = JSON.parse(fs.readFileSync(process.env.EP01_CRITICAL_PLAN,"utf8")),expectedSet=new Set(critical.frames),ignored=new Set();
const browserExecutable = fs.existsSync(".browser-path") ? fs.readFileSync(".browser-path", "utf8").trim() : null;
await ensureBrowser({ browserExecutable });
const { serveUrl } = await getBundle(); // built once, reused until the code changes (blockrig/src/cli/bundle.mjs)
const chromiumOptions = { gl: "swangle" };
const composition = await selectComposition({ serveUrl, id: "Story", browserExecutable, chromiumOptions, inputProps });
const outputDir = fs.mkdtempSync(path.join(os.tmpdir(), "collide-"));
const frames = new Map();
let errors = 0;
const browser = await openBrowser('chrome',{browserExecutable,chromiumOptions});
try{for(const frameRange of critical.ranges){await renderFrames({
  composition, serveUrl, inputProps, outputDir, browserExecutable, chromiumOptions, puppeteerInstance:browser, frameRange, everyNthFrame:1, imageFormat: "jpeg", jpegQuality: 30, scale: 0.15, muted: true, // no audio: only the logs matter
  concurrency: Math.max(1, Math.min(4, os.cpus().length >> 1)), timeoutInMilliseconds: 180000,
  onStart: ({ frameCount }) => console.log(`checking ${frameCount} critical frames ${frameRange.join("-")}...`),
  onFrameUpdate: () => {},
  onBrowserLog: (l) => {
    if (l.text.startsWith("COLLIDE ")) { const r = JSON.parse(l.text.slice(8)); if(expectedSet.has(r.frame))frames.set(r.frame,r);else ignored.add(r.frame); }
    else if (l.type === "error") { errors++; if (errors < 5) console.log(`  [browser error] ${l.text.slice(0, 300)}`); }
  },
});
 const checkpoint=process.env.EP01_PARTIAL_DIR; if(checkpoint){fs.mkdirSync(checkpoint,{recursive:true});fs.writeFileSync(path.join(checkpoint,'partial-frames.json'),JSON.stringify([...frames.values()].sort((a,b)=>a.frame-b.frame)));fs.writeFileSync(path.join(checkpoint,'partial-progress.json'),JSON.stringify({reported:frames.size,expected:critical.frames.length,lastCompletedRange:frameRange,scope:critical.scope,notFinal:true}));}
 }}catch(err){errors++;console.log('critical capture error '+String(err).slice(0,400));}finally{await browser.close({silent:true});fs.rmSync(outputDir,{recursive:true,force:true});}
fs.mkdirSync("out",{recursive:true});
const rows=[...frames.values()].sort((a,b)=>a.frame-b.frame);
fs.writeFileSync("out/critical-frames.json",JSON.stringify(rows));
const problems=[];const mark=(r,kind,detail)=>problems.push({frame:r.frame,shot:r.shot,kind,detail});
for(let i=0;i<rows.length;i++){const r=rows[i],c=r.cue??{},prev=rows[i-1];
 if(r.shot==="s02c"&&(!Number.isFinite(c.courier?.actualClearance)||c.courier.actualClearance<.10))mark(r,"delivery-body-clearance",c.courier);
 if(r.shot==="s05c" && (c.coach?.contacts?.length!==4 || c.coach.contacts.some(h=>h.gap>.20))) mark(r,"coach-contact",c.coach?.contacts);
 if(r.shot==="s06b"&&c.climb?.feet?.some(f=>f.planted&&Math.abs(f.gap)>.10))mark(r,"climb-planted-surface",c.climb.feet);
 if(r.shot==="s06b" && prev?.shot===r.shot && prev.frame+1===r.frame && Math.abs(c.climb.rootY-prev.cue.climb.rootY)>.25) mark(r,"climb-single-frame-snap",{delta:c.climb.rootY-prev.cue.climb.rootY});
 if(r.shot==="s07c" && c.reveal?.lakeVisible!==c.reveal?.expected)mark(r,"reservoir-cue",c.reveal);
 if(r.shot==="s08"){
  const attached=c.valve?.contacts?.filter(x=>x.attached)??[];
  if(!attached.length||attached.some(h=>h.gap>.20))mark(r,"valve-grip",attached);
  if(attached.length===2){const distance=Math.hypot(...attached[0].actual.map((v,j)=>v-attached[1].actual[j]));if(distance<.65)mark(r,"valve-hand-spacing",{distance,contacts:attached});}
  if(prev?.shot===r.shot&&prev.frame+1===r.frame){const a=c.valve.actorRoot,b=prev.cue.valve.actorRoot,delta=Math.hypot(a[0]-b[0],a[2]-b[2]);if(delta>.05)mark(r,"valve-stance-slide",{delta});}
 }
 if(r.shot==="s02d"&&c.cake?.phase===0&&c.cake.handBoxDistance>.35)mark(r,"cake-pre-release-contact",c.cake.handBoxDistance);
 if(r.shot==="s07"&&c.torch?.phase===0&&c.torch.handBoxDistance>.35)mark(r,"torch-pre-release-contact",c.torch.handBoxDistance);
 if(r.shot==="s02d"||r.shot==="s07"){
  const key=r.shot==="s02d"?"cake":"torch",p=c[key];
  const actualFloorGap=p.preciseFloorGap; // actual transformed solid vertices; broad AABB is diagnostic only
  if(p.phase>=.999&&(!Number.isFinite(actualFloorGap)||Math.abs(actualFloorGap)>.10))mark(r,key+"-floor-contact",p);
  if(Number.isFinite(actualFloorGap)&&actualFloorGap<-.05)mark(r,key+"-floor-penetration",actualFloorGap);
  if(p.settle>=.999&&(!Number.isFinite(p.preciseFloorGap)||Math.abs(p.preciseFloorGap)>.025||p.supportGaps.length!==2||p.supportGaps.some(g=>Math.abs(g)>.03)))mark(r,key+"-dual-rest-support",p);
  if(prev?.shot===r.shot&&prev.frame+1===r.frame&&prev.cue[key].phase===0&&p.phase>0){const delta=Math.hypot(...p.pos.map((v,j)=>v-prev.cue[key].pos[j]));if(delta>.35)mark(r,key+"-release-teleport",delta);}
 }
 if(r.shot==="s08b"&&c.local>=2.4&&c.flood.flames.some(f=>f.visible||f.intensity>.001))mark(r,"extinguished-fire-still-emitting",c.flood.flames);
}
const coverage=critical.events.map(e=>({...e,actual:critical.frames.filter(f=>f>=e.from&&f<=e.to&&frames.has(f)).length,expected:e.to-e.from+1}));
fs.writeFileSync("out/critical-cue-audit.json",JSON.stringify({scope:critical.scope,planned:critical.frames.length,reported:frames.size,ignoredUnrequested:[...ignored],coverage,problems,status:problems.length||frames.size!==critical.frames.length?"FAIL":"PASS"},null,2));

const review = motionReports([...frames.values()],composition.fps);
if(review){
  fs.mkdirSync("out",{recursive:true});
  fs.writeFileSync("out/motion.json",JSON.stringify(review,null,1));
  const {feet,comparisons,hands,joints,weather,warnings}=review;
  const b=review.bodies;
  if(b.checked)console.log("body bounds: "+b.checked+" part samples, "+b.fixed+" corrected, "+b.contacts+" accepted contacts, "+b.unresolved+" unresolved");
  console.log("motion: "+feet+" stance samples, "+comparisons+" slide comparisons, "+hands+" hand checks, "+joints+" joint checks, "+weather.fields+" weather fields");
  const {checked,fixed,protected:held,review:unresolved}=review.limbs;
  if(checked) console.log("limbs: "+checked+" samples, "+fixed+" corrected, "+held+" protected, "+unresolved+" unresolved. See out/motion.json");
  for(const w of warnings.slice(0,20)) console.log("  review "+w.shot+" frame "+w.frame+" "+w.who+" "+w.what+" "+w.kind);
  if(warnings.length>20) console.log("  "+(warnings.length-20)+" more warnings in out/motion.json");
  for(const {frame,shot,...issue} of review.issues) frames.get(frame).issues.push(issue);
}

// group: one line per (shot, kind, who, what) with its frame span and worst amount
const groups = new Map();
for (const r of [...frames.values()].sort((a, b) => a.frame - b.frame)) for (const i of r.issues) {
  const key = [r.shot, i.kind, i.who, i.what].join("|");
  const g = groups.get(key) ?? { shot: r.shot, ...i, first: r.frame, last: r.frame, count: 0, worst: i.amount ?? 0 };
  g.last = r.frame; g.count++; g.worst = Math.max(g.worst, i.amount ?? 0); groups.set(key, g);
}
const fps = composition.fps, sec = (f) => (f / fps).toFixed(2);
const say = {
  "body-clip": g=>g.who+" "+g.what+" bounds overlap by "+g.worst+" studs",
  "seat-clip": g=>g.who+" "+g.what+" intersects the seat under the hips",
  "foot-slide": g=>g.who+" "+g.what+" slides "+g.worst+" studs",
  "foot-float": g=>g.who+" "+g.what+" floats "+g.worst+" studs",
  "foot-clip": g=>g.who+" "+g.what+" penetrates the ground by "+g.worst+" studs",
  "foot-miss": g=>g.who+" "+g.what+" misses its stance by "+g.worst+" studs",
  "hand-miss": g=>g.who+" "+g.what+" misses contact"+(g.amount==null?"":" by "+g.worst+" studs"),
  "joint-extreme": g=>g.who+" "+g.what+" reaches "+g.worst+" degrees",
  "camera-shake": g=>"camera reverses repeatedly by "+g.worst+" "+g.what,
  "weather-tracking": g=>g.who+" moves "+g.worst+" studs with the lens",
  "asset-scale": g => g.who + " " + g.what + (g.amount == null ? "" : " (measured " + g.amount + " m)"),
  "asset-empty": g => g.who + " has " + g.what,
  "asset-shadow": g => g.who + " " + g.what,
  "asset-material": g => g.who + " " + g.what,
  "camera-inside": (g) => `camera is inside ${g.what}`,
  hidden: (g) => `${g.who}'s face is hidden by ${g.what}`,
  inside: (g) => `${g.who} is inside ${g.what}`,
  floating: (g) => `${g.who} floats ${g.worst} studs above ${g.what}`,
  sunk: (g) => `${g.who} is sunk ${g.worst} studs into ${g.what}`,
  stiff: (g) => `${g.who} rests on top of ${g.what} without sinking in (it is soft: ~${g.worst} studs, use restOn())`,
  overlap: (g) => `${g.who} and ${g.what} stand inside each other`,
  "caption-over-face": (g) => `${g.who}'s face is behind the captions (at ${Math.round(g.worst * 100)}% of the frame height): aim lower or keep the face in the upper half`,
};
const describe = (g) => (say[g.kind] ?? ((x) => `${x.kind}: ${x.who} / ${x.what}`))(g);
const list = [...groups.values()];for(const p of problems)list.push({shot:p.shot,kind:p.kind,who:"cue",what:"actual numeric cue check",first:p.frame,last:p.frame,count:1});
const expected=critical.frames.length;
const wrongIndex=[...frames.keys()].filter(f=>!Number.isInteger(f) || f<0 || f>=composition.durationInFrames || !expectedSet.has(f)).length;
if(frames.size!==expected || errors || wrongIndex){
  list.push({shot:"staging",kind:"missing-frames",who:"browser",what:frames.size+"/"+expected+" frames, "+errors+" errors, "+wrongIndex+" unexpected indices",
    first:0,last:composition.durationInFrames-1,count:Math.max(errors,wrongIndex,Math.abs(expected-frames.size))});
}
fs.mkdirSync("out", { recursive: true });
fs.writeFileSync("out/collide.json", JSON.stringify({ every, roblox, frames: frames.size, problems: list }, null, 1));
if (!frames.size) { console.log("no frames reported: is the probe wired into Video.tsx (collide prop)?"); process.exit(2); }
if (!list.length) { console.log(`collide: ${frames.size} frames, nothing found`); process.exit(0); }
for (const g of list) console.log(`${g.shot}  ${describe(g)}  (frames ${g.first}-${g.last}, ${sec(g.first)}-${sec(g.last)} s, ${g.count}x)`);
console.log(`collide: ${list.length} problem(s) in ${frames.size} frames -> out/collide.json. Check each with: npm run stills -- <shot>@<0..1>`);
process.exit(1);
