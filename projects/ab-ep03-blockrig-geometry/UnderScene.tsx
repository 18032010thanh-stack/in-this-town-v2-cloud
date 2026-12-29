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
function ellipse(root:THREE.Group,x:number,y:number,z:number,a:number,b:number,c:number,mat:THREE.Material){
 const m=new THREE.Mesh(new THREE.SphereGeometry(1,32,20),mat);m.scale.set(a,b,c);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;root.add(m);return m;
}
export function UnderScene({lib,action='under',u=0,R,frame=0,shotId='s16'}:{lib:AssetLibrary,action?:string,u?:number,R?:any,frame?:number,shotId?:string}){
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
   const fingers=Array.from({length:3},()=>{const m=new THREE.Mesh(new THREE.BoxGeometry(.115,.14,1),gray);m.castShadow=true;m.visible=false;g.add(m);return m;});const roGrip=new THREE.Object3D(),guestGrip=new THREE.Object3D();ro.rig.attachTo(roGrip,'RightGripAttachment');guest.rig.attachTo(guestGrip,'RightGripAttachment');
   g.userData.actors={ro,ong,guest,shoe,fingers,roGrip,guestGrip,roHome:ro.rig.object.position.clone(),ongHome:ong.rig.object.position.clone(),guestHome:r.object.position.clone(),drape};for(const a of [ro,ong,guest])a.rig.object.userData.noCollide=true;return g;
 },[lib]);
 const {ro,ong,guest,shoe,fingers,roGrip,guestGrip,roHome,ongHome,guestHome,drape}=all.userData.actors;const contacts:any[]=[];drape.position.y=0;drape.rotation.x=0;for(const f of fingers)f.visible=false;ro.rig.object.position.copy(roHome);ro.rig.object.visible=false;const k=u*u*(3-2*u); ong.rig.object.position.copy(ongHome);guest.rig.object.position.copy(guestHome);shoe.position.set(.15,0,Z-.40);shoe.children[4].visible=true;
 if(action==='reach'){guest.rig.setPose({LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0],RightUpperArm:[1.2*k,0,.15],RightLowerArm:[.25*k,0,0],UpperTorso:[-1.38*k,0,0]});groundRig(guest.rig,0,FEET);const e=reachHand(guest.rig,'Right',V(.26,.62,Z-.43),{followForearm:true});const grip=guestGrip.getWorldPosition(V(0,0,0));for(let i=0;i<3;i++){const m=fingers[i],start=grip.clone().add(V((i-1)*.24,0,0)),tip=V(.26+(i-1)*.32,.67+.045*Math.abs(i-1),Z-.43+.10*(i-1)),diff=tip.clone().sub(start);m.visible=true;m.position.copy(start.clone().lerp(tip,.5));m.scale.z=diff.length();m.quaternion.setFromUnitVectors(V(0,0,1),diff.normalize());}fingers[1].updateMatrixWorld(true);contacts.push({what:'native finger tip target',error:fingers[1].localToWorld(V(0,0,.5)).distanceTo(V(.26,.67,Z-.43))});drape.position.y=.16*k;}
 if(action==='pull'||action==='exit'){ong.rig.object.position.z+=1.9*(action==='exit'?1:k);shoe.children[4].visible=k<.4&&action==='pull';}
 if(action==='pull'){
  if(k<.82){
   ro.rig.object.visible=true;ro.rig.object.scale.setScalar(.72);const joint=ong.rig.jointPosition('RightFoot',V(0,0,0));ong.rig.object.updateMatrixWorld(true);const foot=ong.rig.parts.RightFoot,from=joint.clone().add(V(-.20,.16,2.2)),ray=new THREE.Raycaster(from,joint.clone().sub(from).normalize());const actualFoot=foot?ray.intersectObject(foot,true)[0]:null;const goal=actualFoot?actualFoot.point:joint;
   const rig=ro.rig,base={LeftUpperArm:[.32,0,-.20],LeftLowerArm:[.3,0,0],Neck:[-.12,.1,0]};
   const eye=V(-.65,.83,Z+2.85),look=V(.45,.69,Z-.43);
   applyCamera(camera,{pos:eye,target:look,fov:62,near:.11,shake:0},1);camera.updateMatrixWorld(true);
   const elderMid=ong.rig.jointPosition('LowerTorso',V(0,0,0)).lerp(ong.rig.jointPosition('Neck',V(0,0,0)),.5);const bounds=()=>{const b=new THREE.Box3();for(const part of Object.values(rig.parts as Record<string,THREE.Mesh>))b.union(new THREE.Box3().setFromObject(part));return b;};
   let best:any=null;
   for(const tilt0 of [-Math.PI/2,Math.PI/2])for(const dt of [-.26,0,.26])for(let j=0;j<8;j++)for(const arm of [.45,1.12,1.78])for(const elbow of [.1,.72]){
    const tilt=tilt0+dt,yaw=j*Math.PI/4,pose={...base,RightUpperArm:[arm,0,.16],RightLowerArm:[elbow,0,.09]};
    rig.object.position.set(0,0,0);rig.object.rotation.set(tilt,yaw,0,'YXZ');rig.setPose(pose);rig.object.updateMatrixWorld(true);rig.object.position.add(goal.clone().sub(roGrip.getWorldPosition(V(0,0,0))));rig.object.updateMatrixWorld(true);
    const b=bounds(),body=['Head','UpperTorso','LowerTorso','LeftUpperLeg','RightUpperLeg'].map(n=>rig.jointPosition(n,V(0,0,0)));
    const mid=rig.jointPosition('LowerTorso',V(0,0,0)).lerp(rig.jointPosition('Neck',V(0,0,0)),.5),apart=Math.hypot(mid.x-elderMid.x,mid.z-elderMid.z);let score=Math.abs(b.min.y-.055)*100+Math.max(0,1.60-apart)*200+Math.max(0,b.max.y-2.4)*10;
    for(const q of body){const ndc=q.clone().project(camera);if(ndc.z>-1&&ndc.z<1&&Math.abs(ndc.x)<.95&&Math.abs(ndc.y)<.95)score+=9;score+=Math.max(0,.8-q.distanceTo(eye))*12;}
    const shoulder=rig.jointPosition('RightUpperArm',V(0,0,0));score+=Math.max(0,.25-Math.abs(shoulder.x-goal.x))*4;
    if(!best||score<best.score)best={score,tilt,yaw,pose,pos:rig.object.position.clone(),minY:b.min.y,maxY:b.max.y,apart};
   }
   rig.object.position.copy(best.pos);rig.object.rotation.set(best.tilt,best.yaw,0,'YXZ');rig.setPose(best.pose);rig.object.updateMatrixWorld(true);
   const error=roGrip.getWorldPosition(V(0,0,0)).distanceTo(goal),b=bounds();rig.object.userData.contact={ground:.055,x:rig.object.position.x,z:rig.object.position.z,seated:true};
   contacts.push({what:'native hero grip to elder ankle exterior',error,surfaceMissing:!actualFoot,poseCandidate:{tilt:best.tilt,yaw:best.yaw,score:best.score,minY:b.min.y,maxY:b.max.y,floorGap:Math.abs(b.min.y-.055),torsoApart:best.apart},canonicalPlan:{position:rig.object.position.toArray(),rotation:[best.tilt,best.yaw,0,'YXZ'],scale:rig.object.scale.toArray(),pose:best.pose,goal:goal.toArray(),u,k}});
  }else{ro.rig.object.visible=false;shoe.children[4].visible=false;}
 } if(action==='exit'){guest.rig.object.position.z-=3.7*k;guest.rig.setPose({LeftLowerLeg:[0,0,0],RightLowerLeg:[0,0,0],RightUpperArm:[.28,0,.35],RightLowerArm:[.76,0,.12]});groundRig(guest.rig,0,FEET);const grip=guestGrip.getWorldPosition(V(0,0,0));shoe.position.copy(grip).sub(V(.04,.485,.45));shoe.children[4].visible=false;contacts.push({what:'slipper cuff side to native visitor grip',error:shoe.position.clone().add(V(.04,.485,.45)).distanceTo(grip)});}
 const held=guestGrip.getWorldPosition(V(0,0,0));let pos=action==='exit'?held.clone().add(V(-3.15,.8,3.4)):action==='reach'?V(-.66,.74,Z+2.65):action==='pull'&&k<.82?V(-.65,.83,Z+2.85):V(-.52,.73,Z+2.45);let target=action==='exit'?held.clone().lerp(shoe.position.clone().add(V(0,.43,0)),.5):action==='reach'?V(.05,.99,Z-.71):action==='pull'&&k<.82?V(.45,.69,Z-.43):V(.04,.80,Z-.7);
 if(action==='exit'){
  all.updateMatrixWorld(true);shoe.updateMatrixWorld(true);guest.rig.object.updateMatrixWorld(true);
  const shown=(o:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(!q.visible)return false;return true;};
  const belongs=(o:THREE.Object3D,root:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(q===root)return true;return false;};
  const actorMesh:THREE.Object3D[]=[],worldMesh:THREE.Object3D[]=[];
  all.traverse((o:any)=>{if(!o.isMesh||!shown(o)||belongs(o,shoe))return;if(belongs(o,guest.rig.object))actorMesh.push(o);else worldMesh.push(o);});
  const hand=guest.rig.parts.RightHand,nonHand=actorMesh.filter(o=>!hand||!belongs(o,hand)),bodyBoxes=actorMesh.map(o=>new THREE.Box3().setFromObject(o)),ray=new THREE.Raycaster();
  const points=[shoe.localToWorld(V(-.36,.45,0)),shoe.localToWorld(V(.04,.49,.45)),shoe.localToWorld(V(.25,.23,0))];
  const hit=(eye:THREE.Vector3,q:THREE.Vector3,obs:THREE.Object3D[],margin=.12)=>{const d=q.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=Math.max(0,d.length()-margin);return ray.intersectObjects(obs,false).length>0;};
  let best:any=null;
  for(let j=0;j<24;j++)for(const radius of [3.5,4.3,5.2])for(const y of [.55,1.15,1.75]){
   const ang=j*Math.PI/12,eye=held.clone().add(V(Math.cos(ang)*radius,y,Math.sin(ang)*radius));
   if(bodyBoxes.some(b=>b.clone().expandByScalar(.15).containsPoint(eye)))continue;
   const actorBlock=points.reduce((s,q)=>s+Number(hit(eye,q,actorMesh,.12)),0),worldBlock=points.reduce((s,q)=>s+Number(hit(eye,q,worldMesh,.12)),0);
   const gripBlock=Number(hit(eye,held,nonHand,.26))+Number(hit(eye,held,worldMesh,.20)),score=(actorBlock+worldBlock)*70+gripBlock*45+Math.abs(radius-4.3)*1.4+Math.abs(y-1.15)*.25;
   if(!best||score<best.score)best={eye,score,actorBlock,worldBlock,gripBlock};
  }
  if(best){pos=best.eye;contacts.push({what:'exit actual actor/world ray visibility',shoeActorBlocked:best.actorBlock,shoeWorldBlocked:best.worldBlock,gripBlocked:best.gripBlock,eye:best.eye.toArray(),cameraRelativeToGrip:best.eye.clone().sub(held).toArray(),targetRelativeToGrip:target.clone().sub(held).toArray(),fov:56,u,k});}
 }
 applyCamera(camera,{pos,target,fov:action==='under'?62:action==='pull'&&k<.82?73:action==='exit'?56:60,near:.11,shake:0},1);
 camera.updateMatrixWorld(true);fx?.set({dof:.24,splitTone:.31,grade:.32,bloom:action==='exit'?0:POST_DEFAULTS.bloom});const focus=action==='exit'?held.clone():V(.1,.45,Z-.4);fx?.focus(focus,camera,action==='exit'?[focus]:[V(.15,.42,Z-.40),V(-.43,.75,Z-2.18)]);
 all.updateMatrixWorld(true);if(R){const probe=createProbe(R,all);const actors=[ro,ong,guest].filter(a=>a.rig.object.visible);const issues=probe.check(camera,actors.map(a=>({name:a.name,rig:a.rig})),{captions:[.70,.80]});console.log('EP03_NATIVE_QA '+JSON.stringify({shot:shotId,frame,colliders:probe.colliders,issues,faces:action==='under'?[]:reviewFaces(camera,actors.map(a=>({name:a.name,head:a.rig.jointPosition('Neck',V(0,0,0)).add(V(0,.62,0))}))),contacts}));probe.free();}
 return <primitive object={all}/>;
}
const Proof=()=>{const lib=useAssetLibrary(AS);return <AbsoluteFill style={{background:"#1b222c"}}>{lib&&<ThreeCanvas width={540} height={960} shadows dpr={1} gl={{antialias:false,outputColorSpace:THREE.SRGBColorSpace,preserveDrawingBuffer:true}}><UnderScene lib={lib}/></ThreeCanvas>}</AbsoluteFill>};
export const EP03Root=()=><Composition id="UnderbedProof" component={Proof} durationInFrames={1} fps={60} width={540} height={960}/>;
