import React,{useMemo} from "react";
import {AbsoluteFill,Composition} from "remotion";
import {ThreeCanvas} from "@remotion/three";
import {useThree} from "@react-three/fiber";
import * as THREE from "three";
import {V,applyCamera,groundRig,FEET,fabricFinish,faceDecalFit,contactShadows,subjectLights,reachHand,createProbe,reviewFaces} from "blockrig/video";
import {buildCast} from "./cast/characters";
import {bedroom} from "./world/Estate";
import {pieces,finish} from "./world/ShowPieces";
import {useAssetLibrary,type AssetLibrary} from "./kit/assets";
import {usePost,POST_DEFAULTS} from "./kit/post";
const MODELS=Object.fromEntries(["pillowLong","radio","books","plantSmall1","plantSmall3","cabinetBedDrawer","lampRoundTable","tableCross","rugRectangle","loungeSofa","televisionVintage","bookcaseOpen"].map(n=>[n,"kenney/furniture-kit/"+n+".glb"])); MODELS.herb=MODELS.plantSmall1;
const AS={models:MODELS,pbr:{fabric:"textures/fabric",concrete:"textures/concrete"}};
const Z=4.7;
const PULL_PLAN={"position":[4.42050086735974,0.44549161156297457,6.419596309722421],"rotation":[1.3107963267948965,4.71238898038469,0,"YXZ"],"scale":[0.72,0.72,0.72],"pose":{"LeftUpperArm":[0.32,0,-0.2],"LeftLowerArm":[0.3,0,0],"Neck":[-0.12,0.1,0],"RightUpperArm":[1.78,0,0.16],"RightLowerArm":[0.72,0,0.09]},"goal":[0.8800000491646545,0.47999996066827655,5.105668165536392],"u":0.49848024316109424,"k":0.49772037176188716}; // approved F5399 exact canonical native frame, a0e300a SHA-identical capture
const HOLD_PLAN={position:[2.1237744329576262,-.042308712911132584,5.232789558350824],rotation:[.43,5.235987755982989,0],left:[.7381337869025235,.8653888147034189,6.377760648255843],right:[.7381337869025235,.8531196494112315,5.700087633737993],eye:[-1.2,1.4,7.4],target:[.8361781582869329,1.0875686703513918,5.980600513644696],pose:{UpperTorso:[-.7,0,0],LeftUpperLeg:[1.3,0,0],RightUpperLeg:[1.3,0,0],LeftLowerLeg:[-1.7,0,0],RightLowerLeg:[-1.7,0,0],Neck:[-.12,0,0],LeftUpperArm:[1.4,0,-.15],RightUpperArm:[1.4,0,.15],LeftLowerArm:[.45,0,0],RightLowerArm:[.45,0,0]}}; // deterministic native R15 geometry-only two-hand candidate; actual CTF/world still required
function ellipse(root:THREE.Group,x:number,y:number,z:number,a:number,b:number,c:number,mat:THREE.Material){
 const m=new THREE.Mesh(new THREE.SphereGeometry(1,32,20),mat);m.scale.set(a,b,c);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;root.add(m);return m;
}
export function UnderScene({lib,action='under',u=0,R,frame=0,shotId='s16'}:{lib:AssetLibrary,action?:string,u?:number,R?:any,frame?:number,shotId?:string}){
 if(action==='exit'&&u<.40)action='hold'; // intentional cut timed to heard slipper, first hold ankle in both hands
 const {camera,scene}=useThree() as any;
 const fx=usePost({...POST_DEFAULTS,grade:.32,vignette:.18},true);
 const all=useMemo(()=>{
   const c=buildCast(null), room=bedroom(lib), p=pieces(lib),g=p.root;g.add(room.root);room.update(.2);
   // Reuse the source bedroom unmodified, moving it behind the dining threshold.
   room.root.position.z=-7;room.root.traverse((o:any)=>{if(o.isDirectionalLight)o.intensity=1.43;if(o.isHemisphereLight)o.intensity=.81;});
   const floor=p.box(24,.16,20,0,-.10,4,finish("#93613e",.08,.40));
   // Fine boards continue the source bedroom timber floor.
   for(let i=-12;i<=12;i++){p.box(.018,.012,20,i,.001,4,finish("#543c2b",.04,.62));}
   p.model("loungeSofa",2.48,4.85,.002,-1.8,-.9);p.model("bookcaseOpen",5.3,-4.95,0,-3.6,.3);
   const dining=p.model("tableCross",2.92,0,0,Z+2.04);const size=dining.userData.size;dining.scale.set(7/size.x,1,4.2/size.z);
   const rug=p.model("rugRectangle",.067,.70,.003,Z+1.62,.03);rug.scale.x*=3.75/rug.userData.size.x;rug.scale.z*=5.40/rug.userData.size.z;
   const cloth=lib.pbr("fabric",{color:"#176465",repeat:[3,1]});
   // Hem partly lifted by the rug. Surface and folds single mesh; one slit at feet.
   const verts:number[]=[],idx:number[]=[];const nx=75,ny=8;
   for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const x=-3.56+i*7.12/nx, u=i/nx,v=j/ny;const edge=1.45+.43*Math.exp(-((x-.18)**2)/1.8)+.076*Math.cos(7*x);verts.push(x,edge+(2.99-edge)*v,Z-.083+Math.cos(7*x)*.10*(1-.6*v));}
   for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let n=j*(nx+1)+i;idx.push(n,n+1,n+nx+1,n+1,n+nx+2,n+nx+1);}
   const geom=new THREE.BufferGeometry();geom.setAttribute("position",new THREE.Float32BufferAttribute(verts,3));geom.setAttribute("uv",new THREE.Float32BufferAttribute(Array.from({length:(nx+1)*(ny+1)},(_,k)=>[k%(nx+1)/nx,Math.floor(k/(nx+1))/ny]).flat(),2));geom.setIndex(idx);geom.computeVertexNormals();cloth.side=THREE.DoubleSide;const drape=new THREE.Mesh(geom,cloth);drape.castShadow=true;drape.receiveShadow=true;g.add(drape);
   p.box(7.15,.07,4.24,0,2.96,Z+2.04,cloth,.03);
   const cast=[c.hero,c.pros[1],c.pros[3]];const [ro,ong,guest]=cast;
   // Author rigs fully intact. Offset the lying rig by its ankle so the shoe is just outside.
   ong.rig.object.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0,0,-1),V(1,0,0),V(0,-1,0)));ong.rig.setPose({LeftUpperLeg:[-.02,0,.04],RightUpperLeg:[.15,0,-.20],RightLowerLeg:[-.42,0,0],Neck:[-.17,.12,.15]});
   ong.rig.object.updateMatrixWorld(true);const a=ong.rig.jointPosition("RightFoot",V(0,0,0));ong.rig.object.position.add(V(.88,.48,Z-.54).sub(a));g.add(ong.rig.object);
   // Hero peers out from beside his grandfather, holding his breath; only his reaching hand/cuff belong in this intimate POV.
   ro.rig.object.rotation.set(1.38,0,-1.64,"YXZ");ro.rig.object.scale.setScalar(.82);
   ro.rig.setPose({RightUpperArm:[1.61,0,.18],RightLowerArm:[.28,.04,.08],LeftUpperArm:[.38,0,-.26],Neck:[-.18,-.3,0]});
   ro.rig.object.updateMatrixWorld(true);const hand=ro.rig.jointPosition("RightHand",V(0,0,0));ro.rig.object.position.add(V(-.77,.47,Z+.33).sub(hand));/* The boy IS this floor POV; his body cannot occupy his own lens. R15 remains staged to camera-left. */ro.rig.object.visible=false;g.add(ro.rig.object);
   const fg=lib.pbr("fabric",{repeat:[2,2]});fabricFinish(ro.rig,fg,{strength:.64});fabricFinish(ong.rig,fg,{strength:.64});
   // Locked knees; make the guest tall without creating a replacement skeleton.
   const r=guest.rig;r.object.scale.set(.72,1.51,.91);r.object.rotation.y=Math.PI+.14;r.setPose({LeftUpperLeg:[0,0,-.05],RightUpperLeg:[.012,0,.06],LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0]});r.object.position.set(-.25,0,Z-2.18);groundRig(r,0,FEET);g.add(r.object);const grounded=contactShadows([r]);grounded.update({ground:()=>.023});g.add(grounded.root);
   // Story-specific sock/slipper visually distinct against the timber; retain the underlying R15 ankle.
   const terr=finish("#ae3c2e",.02,.91),seam=finish("#f5c3a0",.01,.78),sole=finish("#4a2530",.04,.75);
   const sock=finish("#e8d7b7",.02,.91); if(ong.rig.parts.RightFoot)ong.rig.parts.RightFoot.material=sock;
   const gray=finish("#54616d",.03,.63);for(const [k,part] of Object.entries(guest.rig.parts as Record<string,THREE.Mesh>))if(!k.includes("Head"))part.material=gray;
   const shoe=new THREE.Group();shoe.position.set(.15,0,Z-.40);g.add(shoe);
   ellipse(shoe,0,.15,0,.78,.14,.45,sole);ellipse(shoe,0,.23,0,.75,.14,.43,terr);
   ellipse(shoe,-.26,.43,0,.52,.35,.44,terr);ellipse(shoe,.04,.485,0,.112,.26,.45,seam);ellipse(shoe,.25,.45,0,.21,.19,.32,sock);
   for(const sg of [-1,1])ellipse(shoe,-.37+.10*sg,.54,.32,.050,.058,.025,seam);
   // One warm domestic practical against cooler hall spill. Keep the close clue clear.
   const key=new THREE.DirectionalLight("#ffdda8",2.0);key.position.set(-4,6,Z+2);key.castShadow=true;key.shadow.mapSize.set(1024,1024);g.add(key);
   p.point(-2.6,1.95,Z+1.1,"#ffe0ab",10,7);p.point(.5,4,Z-4.0,"#86cfff",77,15);g.add(new THREE.HemisphereLight("#c8deee","#b18c7a",1.06));
   const fingers=Array.from({length:3},()=>{const m=new THREE.Mesh(new THREE.BoxGeometry(.115,.14,1),gray);m.castShadow=true;m.visible=false;g.add(m);return m;});const roGrip=new THREE.Object3D(),roLeft=new THREE.Object3D(),guestGrip=new THREE.Object3D();ro.rig.attachTo(roGrip,'RightGripAttachment');ro.rig.attachTo(roLeft,'LeftGripAttachment');guest.rig.attachTo(guestGrip,'RightGripAttachment');
   g.userData.actors={ro,ong,guest,shoe,fingers,roGrip,roLeft,guestGrip,grounded,roHome:ro.rig.object.position.clone(),ongHome:ong.rig.object.position.clone(),guestHome:r.object.position.clone(),drape};for(const a of [ro,ong,guest])a.rig.object.userData.noCollide=true;return g;
 },[lib]);
 const {ro,ong,guest,shoe,fingers,roGrip,roLeft,guestGrip,grounded,roHome,ongHome,guestHome,drape}=all.userData.actors;const contacts:any[]=[];let pullDelta=V(0,0,0);drape.position.y=0;drape.rotation.x=0;for(const f of fingers)f.visible=false;ro.rig.object.position.copy(roHome);ro.rig.object.visible=false;const k=u*u*(3-2*u); ong.rig.object.position.copy(ongHome);guest.rig.object.position.copy(guestHome);guest.rig.setPose({LeftUpperLeg:[0,0,-.05],RightUpperLeg:[.012,0,.06],LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0]});guest.rig.object.updateMatrixWorld(true);shoe.position.set(.15,0,Z-.40);shoe.children[4].visible=true;
 if(action==='reach'){guest.rig.setPose({LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0],RightUpperArm:[1.2*k,0,.15],RightLowerArm:[.25*k,0,0],UpperTorso:[-1.38*k,0,0]});groundRig(guest.rig,0,FEET);const e=reachHand(guest.rig,'Right',V(.26,.62,Z-.43),{followForearm:true});const grip=guestGrip.getWorldPosition(V(0,0,0));for(let i=0;i<3;i++){const m=fingers[i],start=grip.clone().add(V((i-1)*.24,0,0)),tip=start.clone().lerp(V(.26+(i-1)*.32,.67+.045*Math.abs(i-1),Z-.43+.10*(i-1)),.12+.88*Math.min(1,u/.45)**2*(3-2*Math.min(1,u/.45))),diff=tip.clone().sub(start);m.visible=true;m.position.copy(start.clone().lerp(tip,.5));m.scale.z=diff.length();m.quaternion.setFromUnitVectors(V(0,0,1),diff.normalize());}fingers[1].updateMatrixWorld(true);contacts.push({what:u>=.45?'native finger tip target':'intentional reach before tip arrives',error:u>=.45?fingers[1].localToWorld(V(0,0,.5)).distanceTo(V(.26,.67,Z-.43)):null,phase:Math.min(1,u/.45)});drape.position.y=.16*k;}
 if(action==='pull'||action==='exit'||action==='hold'){ong.rig.object.position.z+=1.9*(action==='pull'?k:1);shoe.children[4].visible=k<.4&&action==='pull';}
 let actualHold:any=null;
 if(action==='hold'){
  if(frame!==6024)throw Error('Select two-hand CTF pose only at canonical frame 6024; freeze actual proof before endpoints');
  const rig=ro.rig;rig.object.visible=true;all.updateMatrixWorld(true);ong.rig.object.updateMatrixWorld(true);
  const foot=ong.rig.parts.RightFoot,fb=new THREE.Box3().setFromObject(foot),fc=fb.getCenter(V(0,0,0)),joint=ong.rig.jointPosition('RightFoot',V(0,0,0)),em=ong.rig.jointPosition('LowerTorso',V(0,0,0)).lerp(ong.rig.jointPosition('Neck',V(0,0,0)),.5);
  const surface=(d:THREE.Vector3)=>{const q=fc.clone().addScaledVector(d.normalize(),4);return new THREE.Raycaster(q,fc.clone().sub(q).normalize()).intersectObject(foot,true)[0]?.point;};
  const pairs=[[V(1,1,.2),V(-1,1,.2)],[V(.2,1,1),V(.2,1,-1)],[V(1,.15,1),V(-1,.15,1)],[V(0,1,1),V(0,1,-1)],[V(1,.1,0),V(-1,.1,0)]].map(p=>p.map(surface)).filter(p=>p[0]&&p[1]&&p[0].distanceTo(p[1])>.25);
  if(!pairs.length)throw Error('No distinct actual CTF ankle exterior targets');
  const box=()=>{const b=new THREE.Box3();for(const part of Object.values(rig.parts as Record<string,THREE.Mesh>))b.union(new THREE.Box3().setFromObject(part));return b;};
  const base=[{pitch:.43,legs:{UpperTorso:[-.7,0,0],LeftUpperLeg:[1.3,0,0],RightUpperLeg:[1.3,0,0],LeftLowerLeg:[-1.7,0,0],RightLowerLeg:[-1.7,0,0]}},{pitch:1.45,legs:{}},{pitch:1.75,legs:{}}];
  const candidates:any[]=[];
  for(const state of base)for(let i=0;i<12;i++)for(const dist of [1.6,2,2.4,2.8])for(const off of [-.6,0,.6])for(const pair of pairs)for(const reverse of [false,true]){
   const [l,r]=reverse?[pair[1],pair[0]]:[pair[0],pair[1]],yaw=i*Math.PI/6,pose={...state.legs,Neck:[-.12,0,0],LeftUpperArm:[1.4,0,-.15],RightUpperArm:[1.4,0,.15],LeftLowerArm:[.45,0,0],RightLowerArm:[.45,0,0]};
   rig.object.scale.setScalar(.72);rig.object.rotation.set(state.pitch,yaw,0,'YXZ');rig.object.position.copy(fc).add(V(-Math.sin(yaw)*dist+Math.cos(yaw)*off,0,-Math.cos(yaw)*dist-Math.sin(yaw)*off));rig.setPose(pose as any);rig.object.updateMatrixWorld(true);rig.object.position.y+=.055-box().min.y;rig.object.updateMatrixWorld(true);
   reachHand(rig,'Left',l,{followForearm:true});reachHand(rig,'Right',r,{followForearm:true});rig.object.updateMatrixWorld(true);
   const b=box(),hm=rig.jointPosition('LowerTorso',V(0,0,0)).lerp(rig.jointPosition('Neck',V(0,0,0)),.5),apart=Math.hypot(hm.x-em.x,hm.z-em.z),lg=roLeft.getWorldPosition(V(0,0,0)).distanceTo(l),rg=roGrip.getWorldPosition(V(0,0,0)).distanceTo(r),gap=Math.abs(b.min.y-.055),e=Math.max(lg,rg);
   if(e>.20||gap>.13||apart<1.50||b.max.y>2.82)continue;
   const inter=new THREE.Box3().setFromObject(rig.parts.LeftHand).intersect(new THREE.Box3().setFromObject(rig.parts.RightHand)),sz=inter.isEmpty()?V(0,0,0):inter.getSize(V(0,0,0)),overlap=sz.x*sz.y*sz.z;
   const score=e*5+gap*3+Math.max(0,2-apart)+overlap*10+(state.pitch<1?0:.15);
   candidates.push({score,position:rig.object.position.toArray(),rotation:[state.pitch,yaw,0],pose,left:l.toArray(),right:r.toArray(),lg,rg,gap,apart,height:b.max.y,hip:hm.toArray(),overlap});
  }
  if(!candidates.length)throw Error('No grounded actual CTF dual grip candidate');
  candidates.sort((a,b)=>a.score-b.score);
  const applyPlan=(p:any)=>{rig.object.position.fromArray(p.position);rig.object.rotation.set(p.rotation[0],p.rotation[1],0,'YXZ');rig.setPose(p.pose);rig.object.updateMatrixWorld(true);reachHand(rig,'Left',V(...p.left as [number,number,number]),{followForearm:true});reachHand(rig,'Right',V(...p.right as [number,number,number]),{followForearm:true});all.updateMatrixWorld(true);};
  const shown=(o:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(!q.visible)return false;return true;},belongs=(o:THREE.Object3D,root:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(q===root)return true;return false;};
  let best:any=null;
  for(const p of candidates.slice(0,8)){
   applyPlan(p);const meshes:THREE.Object3D[]=[];all.traverse((o:any)=>{if(o.isMesh&&shown(o))meshes.push(o);});
   const ray=new THREE.Raycaster(),seen=(eye:THREE.Vector3,h:THREE.Object3D)=>{const b=new THREE.Box3().setFromObject(h),q=b.getCenter(V(0,0,0)),s=b.getSize(V(0,0,0));let n=0;for(const pt of [q,q.clone().add(V(s.x*.24,0,0)),q.clone().add(V(-s.x*.24,0,0)),q.clone().add(V(0,s.y*.24,0)),q.clone().add(V(0,0,s.z*.24))]){const d=pt.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=d.length()+.5;const hit=ray.intersectObject(h,true)[0];if(!hit)continue;ray.far=Math.max(0,hit.distance-.025);if(!ray.intersectObjects(meshes.filter(o=>!belongs(o,h)),false).length)n++;}return n;};
   const target=V(...p.left as [number,number,number]).lerp(V(...p.right as [number,number,number]),.5).lerp(V(...p.hip as [number,number,number]),.23);
   for(const x of [-2.7,-1.8,-.8,.5,1.8,2.6])for(const dz of [-1.1,-.5,.4,1.3,2.2])for(const y of [.95,1.35,1.80,2.20]){
    const eye=V(x,y,fc.z+dz),dist=eye.distanceTo(target);if(dist<1.65||dist>4.6)continue;
    const ls=seen(eye,rig.parts.LeftHand),rs=seen(eye,rig.parts.RightHand),ss=seen(eye,foot);
    const score=p.score+(5-ls)*1.5+(5-rs)*1.5+(5-ss)*.65+Math.abs(dist-2.8)*.15+Math.abs(y-1.4)*.12;
    if(!best||score<best.score)best={...p,score,eye:eye.toArray(),target:target.toArray(),rays:[ls,rs,ss],footCenter:fc.toArray(),joint:joint.toArray(),candidateCount:candidates.length};
   }
  }
  if(!best)throw Error('No actual CTF dual grip camera candidate');applyPlan(best);actualHold=best;
  const l=V(...best.left as [number,number,number]),r=V(...best.right as [number,number,number]);rig.object.userData.contact={ground:.055,x:rig.object.position.x,z:rig.object.position.z,seated:true};
  contacts.push({what:'actual CTF canonical dual grip select once',left:roLeft.getWorldPosition(V(0,0,0)).distanceTo(l),right:roGrip.getWorldPosition(V(0,0,0)).distanceTo(r),floorGap:Math.abs(box().min.y-.055),height:box().max.y,gripSeparation:l.distanceTo(r),plan:best});
 }

 if(action==='pull'){
  if(k<.82){
   ro.rig.object.visible=true;const rig=ro.rig;rig.object.scale.set(...PULL_PLAN.scale as [number,number,number]);
   const joint=ong.rig.jointPosition('RightFoot',V(0,0,0));ong.rig.object.updateMatrixWorld(true);const foot=ong.rig.parts.RightFoot,from=joint.clone().add(V(-.20,.16,2.2)),ray=new THREE.Raycaster(from,joint.clone().sub(from).normalize());const surface=foot?ray.intersectObject(foot,true)[0]:null;const goal=surface?surface.point:joint;
   pullDelta=goal.clone().sub(V(...PULL_PLAN.goal as [number,number,number]));rig.object.position.copy(V(...PULL_PLAN.position as [number,number,number])).add(pullDelta);rig.object.rotation.set(PULL_PLAN.rotation[0] as number,PULL_PLAN.rotation[1] as number,0,'YXZ');rig.setPose(PULL_PLAN.pose as any);rig.object.updateMatrixWorld(true);
   const box=new THREE.Box3();for(const part of Object.values(rig.parts as Record<string,THREE.Mesh>))box.union(new THREE.Box3().setFromObject(part));rig.object.userData.contact={ground:.055,x:rig.object.position.x,z:rig.object.position.z,seated:true};
   const mid=rig.jointPosition('LowerTorso',V(0,0,0)).lerp(rig.jointPosition('Neck',V(0,0,0)),.5),elderMid=ong.rig.jointPosition('LowerTorso',V(0,0,0)).lerp(ong.rig.jointPosition('Neck',V(0,0,0)),.5);

   contacts.push({what:'frozen canonical hero grip actual ankle exterior',error:roGrip.getWorldPosition(V(0,0,0)).distanceTo(goal),surfaceMissing:!surface,floorGap:Math.abs(box.min.y-.055),torsoApart:Math.hypot(mid.x-elderMid.x,mid.z-elderMid.z),canonical:true});
  }else{ro.rig.object.visible=false;shoe.children[4].visible=false;}
  // Brief closing fingers after the pull starts, before the empty shoe reveal. No change at prior midpoint.
  if(action==='pull'&&k>.57&&k<.80){const q=Math.min(1,(k-.57)/.10)*Math.min(1,(.80-k)/.08);guest.rig.setPose({LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0],RightUpperArm:[.75*q,0,.15],RightLowerArm:[.24*q,0,0],UpperTorso:[-.9*q,0,0]});groundRig(guest.rig,0,FEET);reachHand(guest.rig,'Right',V(.26,.62,Z-.43),{followForearm:true});const palm=guestGrip.getWorldPosition(V(0,0,0));for(let i=0;i<3;i++){const start=palm.clone().add(V((i-1)*.17,0,0)),dest=V(.26+(i-1)*.19,.67,Z-.43+.09*(i-1)),tip=start.clone().lerp(dest,.35+.65*q),d=tip.clone().sub(start),f=fingers[i];f.visible=true;f.position.copy(start.clone().lerp(tip,.5));f.scale.z=d.length();f.quaternion.setFromUnitVectors(V(0,0,1),d.normalize());}contacts.push({what:'intentional finger closure phase',progress:q});}
 } if(action==='exit'){guest.rig.object.position.z-=3.7*k;const stride=.095*Math.sin((u-.5)*Math.PI*4);guest.rig.setPose({LeftUpperLeg:[stride,0,0],RightUpperLeg:[-stride,0,0],LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0],RightUpperArm:[.28,0,.35],RightLowerArm:[.76,0,.12]});groundRig(guest.rig,0,FEET);const grip=guestGrip.getWorldPosition(V(0,0,0));shoe.position.copy(grip).sub(V(.04,.485,.45));shoe.children[4].visible=false;contacts.push({what:'slipper cuff side to native visitor grip',error:shoe.position.clone().add(V(.04,.485,.45)).distanceTo(grip)});}
 const held=guestGrip.getWorldPosition(V(0,0,0));const earlyPull=(action==='pull'&&k<.82)||action==='hold';
 let pos=action==='exit'?held.clone().add(V(4.3,1.15,0)):action==='reach'?V(-.66,.74,Z+2.65):action==='hold'?V(...actualHold.eye as [number,number,number]):earlyPull?V(-.65,.83,Z+2.85).addScaledVector(pullDelta,1.0):V(-.52,.73,Z+2.45);
 let target=action==='exit'?held.clone().add(V(-.02,-.0275,-.225)):action==='reach'?V(.05,.99,Z-.71):action==='hold'?V(...actualHold.target as [number,number,number]):earlyPull?V(.45,.69,Z-.43).addScaledVector(pullDelta,1.0):V(.04,.80,Z-.7);
 if(action==='exit'||earlyPull){
  all.updateMatrixWorld(true);
  const shown=(o:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(!q.visible)return false;return true;},belongs=(o:THREE.Object3D,root:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(q===root)return true;return false;};
  const meshes:THREE.Object3D[]=[];all.traverse((o:any)=>{if(o.isMesh&&shown(o))meshes.push(o);});const ray=new THREE.Raycaster();
  const block=(eye:THREE.Vector3,q:THREE.Vector3,obs:THREE.Object3D[],margin=.12)=>{const d=q.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=Math.max(0,d.length()-margin);return ray.intersectObjects(obs,false).length>0;};
  const meshRays=(eye:THREE.Vector3,h:THREE.Object3D)=>{if(!h)return 0;const b=new THREE.Box3().setFromObject(h),q=b.getCenter(V(0,0,0)),s=b.getSize(V(0,0,0));return [q,q.clone().add(V(s.x*.24,0,0)),q.clone().add(V(-s.x*.24,0,0)),q.clone().add(V(0,s.y*.24,0)),q.clone().add(V(0,0,s.z*.24))].filter(p=>{const d=p.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=d.length()+.5;const hit=ray.intersectObject(h,true)[0];if(!hit)return false;ray.far=Math.max(0,hit.distance-.025);return !ray.intersectObjects(meshes.filter(o=>!belongs(o,h)),false).length;}).length;};const meshVisible=(e:THREE.Vector3,h:THREE.Object3D)=>meshRays(e,h)>0;
  const shoePts=[shoe.localToWorld(V(-.36,.45,0)),shoe.localToWorld(V(.04,.49,.45)),shoe.localToWorld(V(.25,.23,0))],obs=meshes.filter(o=>!belongs(o,shoe));
  const shoeVisible=shoePts.filter(q=>!block(pos,q,obs)).length;
  if(action==='exit')contacts.push({what:'frozen carry camera actual visibility',shoeVisible,handVisible:meshVisible(pos,guest.rig.parts.RightHand)});
  else contacts.push({what:'frozen pull camera actual visibility',shoeVisible,sockVisible:meshVisible(pos,ong.rig.parts.RightFoot),rightGloveVisible:meshVisible(pos,ro.rig.parts.RightHand),rightGloveRays:meshRays(pos,ro.rig.parts.RightHand),...(action==='hold'?{leftGloveVisible:meshVisible(pos,ro.rig.parts.LeftHand),leftGloveRays:meshRays(pos,ro.rig.parts.LeftHand)}:{})});
 }
 applyCamera(camera,{pos,target,fov:action==='under'?62:action==='hold'?70:earlyPull?73:action==='exit'?56:60,near:.11,shake:0},1);
 grounded.update({ground:()=>.023});camera.updateMatrixWorld(true);fx?.set({dof:.24,splitTone:.31,grade:.32,bloom:action==='exit'?0:POST_DEFAULTS.bloom});const focus=action==='exit'?held.clone():action==='hold'?target.clone():V(.1,.45,Z-.4);fx?.focus(focus,camera,action==='exit'?[focus]:[V(.15,.42,Z-.40),V(-.43,.75,Z-2.18)]);
 all.updateMatrixWorld(true);if(R){const probe=createProbe(R,all);const actors=[ro,ong,guest].filter(a=>a.rig.object.visible);const issues=probe.check(camera,actors.map(a=>({name:a.name,rig:a.rig})),{captions:[.70,.80]});console.log('EP03_NATIVE_QA '+JSON.stringify({shot:shotId,frame,colliders:probe.colliders,issues,faces:action==='under'?[]:reviewFaces(camera,actors.map(a=>({name:a.name,head:a.rig.jointPosition('Neck',V(0,0,0)).add(V(0,.62,0))}))),contacts}));probe.free();}
 return <primitive object={all}/>;
}
const Proof=()=>{const lib=useAssetLibrary(AS);return <AbsoluteFill style={{background:"#1b222c"}}>{lib&&<ThreeCanvas width={540} height={960} shadows dpr={1} gl={{antialias:false,outputColorSpace:THREE.SRGBColorSpace,preserveDrawingBuffer:true}}><UnderScene lib={lib}/></ThreeCanvas>}</AbsoluteFill>};
export const EP03Root=()=><Composition id="UnderbedProof" component={Proof} durationInFrames={1} fps={60} width={540} height={960}/>;
