// Native CTF episode adaptation, visual-only. 22 cuts on the same actual clock as Soov.
// Entire story audio/captions are applied privately after native render. No protected face files in public source.
import React,{useMemo,useEffect,useState} from 'react';
import {AbsoluteFill,Composition,useCurrentFrame,useVideoConfig,delayRender,continueRender,cancelRender} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {V,applyCamera,groundRig,FEET,ON_SEAT,fabricFinish,contactShadows,reviewFaces,actingBeat,loadRapier,createProbe,fitSeat,reachHand,lookAt} from 'blockrig/video';
import {buildCast,type Person} from './cast/characters';
import {showExpression} from './cast/reactions.js';
import {bedroom} from './world/Estate';
import {pieces,finish,lit} from './world/ShowPieces';
import {useAssetLibrary,type AssetLibrary} from './kit/assets';
import {usePost,POST_DEFAULTS} from './kit/post';
import {UnderScene} from './UnderScene';
import clock from './ep03-clock.json';
type FaceImages=Record<string,HTMLImageElement>;
const MODELS=Object.fromEntries(['pillowLong','radio','books','plantSmall1','plantSmall3','cabinetBedDrawer','lampRoundTable','tableCross','rugRectangle','loungeSofa','televisionVintage','bookcaseOpen','benchCushion','chairRounded','chairCushion'].map(n=>[n,'kenney/furniture-kit/'+n+'.glb']));MODELS.herb=MODELS.plantSmall1;
const AS={models:MODELS,pbr:{fabric:'textures/fabric',concrete:'textures/concrete'}};
type Shot=typeof clock[number];type Ang=Record<string,[number,number,number]>;
const PI=Math.PI; const W=(a:number[])=>(V(a[0],a[2],-a[1]));const ease=(u:number)=>u*u*(3-2*u);
const v=(a:number,b:number,c:number):[number,number,number]=>[a,b,c];
function ell(g:THREE.Group,x:number,y:number,z:number,a:number,b:number,c:number,m:THREE.Material){
 const ob=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),m);ob.position.set(x,y,z);ob.scale.set(a,b,c);ob.castShadow=true;ob.receiveShadow=true;g.add(ob);return ob;
}
function Scene({lib,shot,faces,frame,R}:{lib:AssetLibrary,shot:Shot,faces?:FaceImages,frame:number,R:any}){
 const {camera}=useThree() as any;const post=usePost({...POST_DEFAULTS,grade:.32,vignette:.20},true);
 const set=useMemo(()=>{
  const c=buildCast(null),p=pieces(lib),g=p.root,world=new THREE.Group();g.add(world);
  const room=bedroom(lib);world.add(room.root);room.update(0);
  const wood=finish('#ae734b',.06,.65),cream=lib.pbr('fabric',{color:'#f5e9d7',repeat:[3,3]}),blue=lib.pbr('fabric',{color:'#315e98',repeat:[5,4]}),green=lib.pbr('fabric',{color:'#285a60',repeat:[2,2]}),dark=finish('#353a46',.08,.53),brass=finish('#ffd795',.3,.5);
  // Keep donor bedroom's actual wall, window, shelving/lighting/knobs and mattress cloth. Raise bed for the story.
  const bedroomGroup=new THREE.Group();const keep:THREE.Object3D[]=[];
  for(const o of [...room.root.children]){
   if((o as any).isLight)continue;
   const b=new THREE.Box3().setFromObject(o);const sz=b.getSize(V(0,0,0)),q=b.getCenter(V(0,0,0));
   if(sz.x>16||q.z<-4.1)continue; // native shared room shell: preserve.
   if(q.y<.92&&Math.abs(q.x)<4.2&&Math.abs(q.z)<4.5&&sz.x>6.5) {o.visible=false;continue;} // open high bed replaces solid base
   keep.push(o);bedroomGroup.add(o);if(sz.x>7&&sz.z>4&&sz.y>.80&&sz.y<1.4){o.userData.noCollide=false;o.name='mattress/quilt';}
   if(Math.abs(q.x)<4.2&&Math.abs(q.z)<4.5&&q.y>.95){o.position.y+=2.40;}
  }
  world.add(bedroomGroup);
  const add=(grp:THREE.Group,obj:THREE.Object3D)=>{grp.add(obj);return obj;};
  function bx(grp:THREE.Group,w:number,h:number,d:number,x:number,y:number,z:number,m:THREE.Material,r=0){return add(grp,p.box(w,h,d,x,y,z,m,Math.min(r,.45*Math.min(w,h,d))));}
  function mdl(grp:THREE.Group,name:string,h:number,x:number,y:number,z:number,a=0){return add(grp,p.model(name,h,x,y,z,a));}
  for(const x of [-3.45,3.45])for(const z of [-3.8,3.8])bx(bedroomGroup,.39,3.2,.39,x,1.6,z,wood,.06);
  bx(bedroomGroup,7.45,.24,8.45,0,3.18,0,wood,.08);
  const dog=new THREE.Group();bedroomGroup.add(dog);
  const fur=finish('#ad7d50',0,.90),ear=finish('#64432f',0,.92);
  ell(dog,0,5.3,.4,.70,.38,.95,fur);ell(dog,0,5.26,-.72,.52,.46,.51,fur);ell(dog,0,5.35,-1.08,.38,.22,.30,cream);ell(dog,0,5.42,-1.3,.18,.10,.12,ear);
  for(const x of [-.23,.23])ell(dog,x,5.48,-1.16,.067,.076,.037,ear);
  dog.rotation.y=PI;for(const x of [-.40,.40]){ell(dog,x,5.10,-.82,.20,.17,.39,ear);for(const z of [-.25,1.0])ell(dog,x,5.63,z,.17,.50,.19,fur);}ell(dog,0,5.24,1.51,.16,.18,.42,fur);
  const living=new THREE.Group();world.add(living);
  mdl(living,'loungeSofa',2.76,0,0,-1.05,0);const rug=mdl(living,'rugRectangle',.07,0,.004,2.0) as any;rug.scale.x*=5.6/rug.userData.size.x;rug.scale.z*=4.1/rug.userData.size.z;
  const tv=mdl(living,'televisionVintage',2.25,-4.15,1.43,1.5,0);mdl(living,'cabinetBedDrawer',1.43,-4.15,0,1.5);
  tv.updateMatrixWorld(true);const tvb=new THREE.Box3().setFromObject(tv),tvsz=tvb.getSize(V(0,0,0)),tvc=tvb.getCenter(V(0,0,0));
  const screen=new THREE.Group();screen.position.copy(tvc);screen.position.z=tvb.max.z+.04;living.add(screen);
  const pitch=bx(screen,tvsz.x*.78,tvsz.y*.67,.06,0,0,0,lit('#278a54',1.05),.02);
  bx(screen,.035,tvsz.y*.60,.03,0,0,.052,cream);
  for(const x of [-tvsz.x*.20,tvsz.x*.20])for(const y of [-.27,0,.27])bx(screen,.095,.13,.03,x,y,.061,cream,.015);
  // All screen pieces follow the native TV when it is swung toward the seated elder.
  tv.attach(screen);tv.rotation.y=1.0;
  const clockFace=ell(living,6.28,7.12,-4.57,.65,.65,.10,finish('#f2e3c3',0,.75));
  bx(living,.064,.49,.06,6.28,7.36,-4.43,dark,.014);bx(living,.11,.25,.07,6.28,7.24,-4.38,dark,.018);
  for(let i=0;i<12;i++)ell(living,6.28+Math.sin(i*PI/6)*.54,7.12+Math.cos(i*PI/6)*.54,-4.41,.031,.031,.012,dark);
  const bank=new THREE.Group();world.add(bank);
  const bankSeats:any[]=[];for(const x of [-2.7,0,2.7]){const b=mdl(bank,'benchCushion',1.45,x,0,-.8);b.scale.x*=2.60/b.userData.size.x;b.scale.z*=1.82/b.userData.size.z;bankSeats.push(b);}
  bx(bank,1.4,4.35,1.25,-4.75,2.18,-1.8,dark,.12);
  bx(bank,1.12,.65,.09,-4.75,3.27,-1.14,lit('#5491b0',.82),.05);
  bx(bank,.7,.12,.08,-4.75,2.40,-1.14,cream,.015);
  const dining=new THREE.Group();world.add(dining);const table=mdl(dining,'tableCross',2.92,0,0,.93);
  table.scale.set(7/table.userData.size.x,1,4.2/table.userData.size.z);
  const chairs=new THREE.Group(),diningSeats:any[]=[];dining.add(chairs);for(const x of [-2.1,2.1]){const b=mdl(chairs,'chairCushion',2.8,x,0,-2.0,0);b.scale.x*=1.80/b.userData.size.x;b.scale.z*=1.85/b.userData.size.z;diningSeats.push(b);ell(chairs,x,2.97,.18,.56,.045,.56,cream);}
  const drape=new THREE.Group();dining.add(drape);const cloth=lib.pbr('fabric',{color:'#176465',repeat:[3,1]});
  bx(drape,7.05,.08,4.28,0,2.96,.93,cloth,.06);
  const folds:number[]=[],ix:number[]=[];const nx=50,ny=6;
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const x=-3.5+7*i/nx,f=j/ny,h=1.45+.08*Math.cos(8*x);folds.push(x,h+(2.93-h)*f,-1.18+.1*Math.cos(8*x));}
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let n=j*(nx+1)+i;ix.push(n,n+1,n+nx+1,n+1,n+nx+2,n+nx+1);}
  const geom=new THREE.BufferGeometry();geom.setAttribute('position',new THREE.Float32BufferAttribute(folds,3));geom.setIndex(ix);geom.computeVertexNormals();cloth.side=THREE.DoubleSide;const hem=new THREE.Mesh(geom,cloth);hem.castShadow=true;hem.receiveShadow=true;drape.add(hem);const hemBase=new Float32Array(geom.attributes.position.array);
  const hall=new THREE.Group();world.add(hall);
  bx(hall,3.35,7.0,.22,0,3.5,-4.56,dark,.10);for(const x of [-1.77,1.77])bx(hall,.17,7.1,.30,x,3.55,-4.39,brass,.04);ell(hall,1.25,2.8,-4.33,.10,.10,.08,brass);
  const stair=new THREE.Group();world.add(stair);
  for(let i=0;i<8;i++){bx(stair,.64,.52+i*.62,2.4,i*.63-2.1,.26+i*.31,-2,wood,.025);bx(stair,.64,.12,.17,i*.63-2.1,.54+i*.62,-.77,brass,.025);}
  const travel=mdl(world,'pillowLong',.5,0,0,0);travel.traverse((o:any)=>{if(o.isMesh)o.material=cream;});travel.scale.x*=1.6/travel.userData.size.x;const drag=mdl(world,'rugRectangle',.07,0,.005,0) as any;drag.scale.x*=5.1/drag.userData.size.x;drag.scale.z*=3.3/drag.userData.size.z;
  const foldMat=finish('#d8a09b',0,.86);foldMat.side=THREE.DoubleSide;
  const foldEdge=new THREE.Mesh(new THREE.BufferGeometry(),foldMat);foldEdge.visible=false;foldEdge.castShadow=true;foldEdge.receiveShadow=true;world.add(foldEdge);
  const ro=c.hero,ong=c.pros[1],father=c.pros[0],mother=c.pros[2],visitor=c.pros[3];
  const actors=[ro,ong,father,mother,visitor];for(const a of actors){g.add(a.rig.object);fabricFinish(a.rig,lib.pbr('fabric',{repeat:[2,2]}),{strength:.64});}
  const gray=finish('#54616d',.03,.63);for(const [key,part] of Object.entries(visitor.rig.parts as Record<string,THREE.Mesh>))if(!key.includes('Head'))part.material=gray;
  for(const a of actors){const marks:any={};for(const side of ['Left','Right']){const mark=new THREE.Object3D();a.rig.attachTo(mark,side+'GripAttachment');marks[side]=mark;}a.rig.object.userData.gripMarks=marks;}
  const shadows=contactShadows(actors.map(a=>a.rig));g.add(shadows.root);
  const key=new THREE.DirectionalLight('#ffd8a0',2.0);key.position.set(-4.2,8,2.9);key.castShadow=true;key.shadow.mapSize.set(1536,1536);Object.assign(key.shadow.camera,{left:-16,right:16,top:16,bottom:-16,near:.2,far:45});key.shadow.camera.updateProjectionMatrix();key.shadow.normalBias=.03;g.add(key);
  p.point(2.5,5.4,-3.4,'#83caff',85,16);p.point(-3.6,4.5,1.8,'#ffd8ae',48,13);const placementFill=new THREE.PointLight('#ffdeb8',24,5.2,2);placementFill.position.set(2.1,1.35,4.15);placementFill.visible=false;g.add(placementFill);
  room.root.traverse((o:any)=>{if(o.isDirectionalLight)o.intensity=.8;if(o.isHemisphereLight)o.intensity=.85;});
  return {g,world,bedroomGroup,dog,living,bank,bankSeats,dining,table,chairs,diningSeats,drape,hall,stair,travel,drag,foldEdge,hem,hemBase,actors,ro,ong,father,mother,visitor,shadows,placementFill};
 },[lib,faces]);
 const {g,world,bedroomGroup,dog,living,bank,bankSeats,dining,table,chairs,diningSeats,drape,hall,stair,travel,drag,foldEdge,hem,hemBase,actors,ro,ong,father,mother,visitor,shadows,placementFill}=set;
 const u=Math.max(0,Math.min(1,(frame-shot.start60)/Math.max(1,shot.end60-shot.start60-1))),k=ease(u),T=frame/60,b=.025*Math.sin(T*2.64),a=shot.action;
 for(const o of [bedroomGroup,dog,living,bank,dining,drape,hall,stair,travel,drag,foldEdge])o.visible=false;hem.geometry.attributes.position.array.set(hemBase);hem.geometry.attributes.position.needsUpdate=true;hem.geometry.computeVertexNormals();
 for(const p of actors){p.rig.object.visible=false;p.rig.object.rotation.set(0,0,0,'XYZ');p.rig.object.scale.setScalar(1);p.rig.resetPose();}
 placementFill.visible=a==='pillow';const contacts:any[]=[];let elderAirborne=false;const getGrip=(p:Person,side:'Left'|'Right')=>p.rig.object.userData.gripMarks[side].getWorldPosition(V(0,0,0));
 const touch=(p:Person,side:'Left'|'Right',target:THREE.Vector3,what:string,allowShift=0)=>{
  let e=reachHand(p.rig,side,target,{followForearm:true});
  for(let i=0;i<2&&allowShift&&e>.08;i++){const offset=target.clone().sub(getGrip(p,side));offset.y=0;if(offset.length()>.03){offset.setLength(Math.min(offset.length(),allowShift/2));p.rig.object.position.add(offset);p.rig.object.updateMatrixWorld(true);const ct=p.rig.object.userData.contact;if(ct){ct.x+=offset.x;ct.z+=offset.z;}e=reachHand(p.rig,side,target,{followForearm:true});}}
  contacts.push({what,side,error:+e.toFixed(3)});return e;
 };
 const pose=(p:Person,scale:number|number[],loc:number[],ang:Ang={},rot:number[]=[],face='neutral',support:number|null=0)=>{
   const rig=p.rig;rig.object.visible=true;if(typeof scale==='number')rig.object.scale.setScalar(scale);else rig.object.scale.set(...scale as [number,number,number]);
   rig.object.rotation.set(rot[0]??0,rot[1]??0,rot[2]??0);
   rig.object.position.copy(W(loc));
   rig.setPose(ang);rig.object.updateMatrixWorld(true);
   if(support!==null)groundRig(rig,support,FEET);
   actingBeat(rig,T,{seed:actors.indexOf(p)+1,clock:T,breath:.32,stance:0,arms:false});showExpression(p,face);
   for(const loose of p.loose??[])loose(T,{wind:.15});
 };
 const seat=(p:Person,scale:number,loc:number[],ang:Ang,rot:number[]=[],face='sleepy')=>{pose(p,scale,loc,ang,rot,face,null);groundRig(p.rig,loc[2],ON_SEAT);fitSeat(p.rig,{edge:{x:loc[0],z:-loc[1]+.85},normal:{x:0,z:1},clearance:.04,fix:true});};
 const modelSeat=(actor:Person,scale:number,model:THREE.Object3D,ang:Ang,face='sleepy')=>{
  model.updateMatrixWorld(true);const bb=new THREE.Box3().setFromObject(model),c=bb.getCenter(V(0,0,0)),sz=bb.getSize(V(0,0,0)),ray=new THREE.Raycaster(),samples:any[]=[];
  // Find upward horizontal seat surfaces closer to front than backrest. Use actual geometry, not a guessed top.
  for(const frac of [.16,.22,.28,.34,.40,.46,.52,.58]){const z=bb.max.z-sz.z*frac;ray.set(V(c.x,bb.max.y+.5,z),V(0,-1,0));for(const h of ray.intersectObject(model,true)){if(h.point.y>bb.min.y+.25&&h.point.y<bb.min.y+(sz.y<1.7?sz.y+.03:Math.min(1.9,sz.y*.85))){samples.push({z,y:h.point.y});break;}}}
  if(!samples.length)throw Error('no actual seat surface');
  const best=samples.sort((a,b)=>b.y-a.y||Math.abs(a.z-c.z)-Math.abs(b.z-c.z))[0];
  pose(actor,scale,[c.x,-best.z,0],ang,[0,0,0],face,null);const rig=actor.rig,hip=rig.jointPosition('LowerTorso',V(0,0,0));rig.object.position.x+=c.x-hip.x;rig.object.position.z+=best.z-hip.z;rig.object.updateMatrixWorld(true);
  groundRig(rig,best.y-.22,ON_SEAT);const fit=fitSeat(rig,{edge:{x:c.x,z:bb.max.z},normal:{x:0,z:1},clearance:.04,fix:true});
  const ct=rig.object.userData.contact;
  const measure=()=>{ray.set(V(ct.x,bb.max.y+.5,ct.z),V(0,-1,0));return ray.intersectObject(model,true).find(h=>h.point.y>bb.min.y+.25&&h.point.y<bb.min.y+(sz.y<1.7?sz.y+.03:Math.min(1.9,sz.y*.85)));};
  let actual=measure();for(let j=0;j<5&&!actual;j++){rig.object.position.z-=.10;rig.object.updateMatrixWorld(true);ct.z-=.10;actual=measure();}
  if(actual)groundRig(rig,actual.point.y-.22,ON_SEAT);const finalFit=fitSeat(rig,{edge:{x:c.x,z:bb.max.z},normal:{x:0,z:1},clearance:.04,fix:false});
  contacts.push({what:'native seat support',surfaceY:actual?+actual.point.y.toFixed(3):null,surfaceMissing:!actual,sink:.22,frontGap:+finalFit.gap.toFixed(3),moved:+fit.moved.toFixed(3)});
 };
 const lay=(p:Person,scale:number,loc:number[],ang:Ang,rot:number[],support:number,face='sleepy',anchor='hips')=>{pose(p,scale,loc,ang,rot,face,null);const rig=p.rig;rig.object.rotation.set(rot[0],rot[1],rot[2],'YXZ');rig.object.updateMatrixWorld(true);if(anchor==='hips'){const hip=rig.jointPosition('LowerTorso',V(0,0,0));const q=W(loc);rig.object.position.x+=q.x-hip.x;rig.object.position.z+=q.z-hip.z;rig.object.updateMatrixWorld(true);}const b=new THREE.Box3();for(const part of Object.values(rig.parts as Record<string,THREE.Mesh>))b.union(new THREE.Box3().setFromObject(part));rig.object.position.y+=support-b.min.y;rig.object.updateMatrixWorld(true);rig.object.userData.contact={ground:support,x:loc[0],z:-loc[1],seated:true};};
 const sleep:Ang={UpperTorso:v(-.22+b,0,0),Neck:v(-.52+b,0,.10),LeftUpperLeg:v(1.50,0,-.05),RightUpperLeg:v(1.50,0,.05),LeftLowerLeg:v(-1.50,0,0),RightLowerLeg:v(-1.50,0,0),LeftUpperArm:v(.10,0,-.12),RightUpperArm:v(.10,0,.13),LeftLowerArm:v(.30,0,0),RightLowerArm:v(.30,0,0)};
 if(shot.stage==='bed')bedroomGroup.visible=true;
 if(shot.stage==='living'||shot.stage==='drag')living.visible=true;if(shot.stage==='bank')bank.visible=true;
 if(shot.stage==='dining'||shot.stage==='dining-open'||shot.stage==='ending'){dining.visible=true;drape.visible=shot.stage!=='dining-open';chairs.visible=shot.stage==='dining-open';}
 if(shot.stage==='hall'||shot.stage==='stairs')hall.visible=true;
 if(a==='bed-danger'){
  bedroomGroup.updateMatrixWorld(true);const duvet=bedroomGroup.children.find(o=>o.name==='mattress/quilt'&&o.visible);if(!duvet)throw Error('actual broad native mattress/quilt object missing');
  const rays=new THREE.Raycaster(V(0,8,1.25),V(0,-1,0));
  const surface=rays.intersectObject(duvet,true).find(h=>h.point.y>4&&h.point.y<5.5);if(!surface)throw Error('actual broad native mattress/quilt surface unresolved');
  const restY=surface.point.y,slide=ease(Math.max(0,Math.min(1,(u-.68)/.18)));
  world.updateMatrixWorld(true);const floors:THREE.Object3D[]=[];world.traverse((o:any)=>{if(!o.isMesh)return;for(let q:any=o;q;q=q.parent)if(!q.visible)return;floors.push(o);});const floorray=new THREE.Raycaster(V(-6.60,1.0,1.25),V(0,-1,0));const floor=floorray.intersectObjects(floors,false).find(h=>h.point.y<.20&&h.point.y>-.45);if(!floor)throw Error('actual author bedroom landing floor surface unresolved');
  // Place exact native rig flat on actual mattress, then derive its physical trailing edge and fall release from geometry.
  const bodyBounds=()=>{const b=new THREE.Box3();for(const p of Object.values(ong.rig.parts as Record<string,THREE.Mesh>))b.union(new THREE.Box3().setFromObject(p));return b;};
  const mark=-6.6*slide;lay(ong,.70,[mark,-1.25,0],{Neck:v(-.12,0,.10)},[-PI/2,PI/2,0],restY-.20,'sleepy');const flat=bodyBounds();
  const bedBounds=new THREE.Box3().setFromObject(duvet),trailOffset=flat.max.x-mark;
  const releaseSlide=Math.max(.0,Math.min(1,(trailOffset-bedBounds.min.x)/6.6));
  let l=0,h=1;for(let j=0;j<20;j++){const m=(l+h)/2;if(ease(m)<releaseSlide)l=m;else h=m;}
  const releaseU=.68+.18*(l+h)/2,fall=ease(Math.max(0,Math.min(1,(u-releaseU)/Math.max(.001,1-releaseU))));
  const edgeCompression=.10*ease(Math.max(0,Math.min(1,(slide-.08)/.22)))+.085*ease(Math.max(0,Math.min(1,(slide-.30)/.47)));
  const supportY=(restY-.20-edgeCompression)*(1-fall)+(floor.point.y+.025)*fall;
  // Free fall starts exactly as the last physical trailing mesh clears the measured mattress edge.
  // Gravity/tumble is applied only airborne, preserving the bed and landing poses and clearing the bed.
  const tilt=.19*Math.sin(PI*fall)*ease(Math.max(0,Math.min(1,(bedBounds.min.x-flat.max.x)/.50)));ong.rig.object.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(V(0,0,1),tilt));ong.rig.object.updateMatrixWorld(true);
  const hip=ong.rig.jointPosition('LowerTorso',V(0,0,0)),targetHip=W([mark,-1.25,0]);ong.rig.object.position.x+=targetHip.x-hip.x;ong.rig.object.position.z+=targetHip.z-hip.z;ong.rig.object.updateMatrixWorld(true);
  ong.rig.object.position.y+=supportY-bodyBounds().min.y;ong.rig.object.updateMatrixWorld(true);
  const landed=bodyBounds();let hitSupport:any=null,score=Infinity;const supportRay=new THREE.Raycaster(),sample=V(0,0,0);
  // Actual native lowest mesh vertices (not skeleton/hip markers) are tested by downward rays against the actual duvet.
  for(const [name,obj] of Object.entries(ong.rig.parts as Record<string,THREE.Mesh>)){
   const pos=obj.geometry?.attributes?.position;if(!pos)continue;obj.updateMatrixWorld(true);
   for(let j=0;j<pos.count;j++){
    sample.set(pos.getX(j),pos.getY(j),pos.getZ(j)).applyMatrix4(obj.matrixWorld);
    if(sample.y>landed.min.y+.24||sample.x<bedBounds.min.x-.001||sample.x>bedBounds.max.x+.001||sample.z<bedBounds.min.z-.001||sample.z>bedBounds.max.z+.001)continue;
    supportRay.set(sample.clone().add(V(0,1.1,0)),V(0,-1,0));supportRay.far=1.65;
    const hit=supportRay.intersectObject(duvet,true).find(h=>Math.abs(h.point.y-restY)<.35);if(!hit)continue;
    const gap=sample.y-hit.point.y;if(gap<-.35||gap>.10)continue;const d=Math.abs(gap+.20)+.001*sample.distanceTo(targetHip);
    if(d<score){score=d;hitSupport={name,point:sample.clone(),actualSurface:hit.point.clone(),gap};}
   }
  }
  elderAirborne=fall>0&&fall<.999&&!hitSupport&&bedBounds.min.x-landed.max.x>=-.03;
  const contactPoint=hitSupport?.point??V(landed.getCenter(V(0,0,0)).x,landed.min.y,landed.getCenter(V(0,0,0)).z);
  // Rapier's native ground probe uses recorded contact x/z; actual tested trailing leg contact is the real support, not the suspended hips.
  ong.rig.object.userData.contact={ground:contactPoint.y,x:contactPoint.x,z:contactPoint.z,seated:true};
  contacts.push({what:'actual duvet and landing floor mesh',surfaceY:restY,floorY:floor.point.y,floorMesh:floor.object.name,supportY,actualBodyMin:landed.min.y,landingGap:fall>.999?landed.min.y-floor.point.y:null,slide,fall,releaseU,releaseSlide,edgeCompression,bedMinX:bedBounds.min.x,bedMaxX:bedBounds.max.x,bedObject:duvet.name,trailOffset,trailClearance:bedBounds.min.x-landed.max.x,tilt,actualNativeSupport:hitSupport?{part:hitSupport.name,point:hitSupport.point.toArray(),actualSurface:hitSupport.actualSurface.toArray(),gap:hitSupport.gap}:null,airborne:elderAirborne});

  pose(ro,.70,[-3.8-4.0*slide,-1.18+2.60*slide,0],{RightUpperArm:v(1.25,0,.15),RightLowerArm:v(.4,0,0)},[0,-.35,0],'scared');
  pose(visitor,[.80,1.48,.88],[.6,3.55,0],{LeftLowerLeg:v(0,0,0),RightLowerLeg:v(0,0,0)},[0,PI,0],'determined');
 }
 if(a==='tall'||a==='knees'){pose(visitor,[.8,1.48,.88],[0,1.8,0],{UpperTorso:v(a==='knees'?-.70*Math.sin(u*PI):b,0,0),LeftLowerLeg:v(0,0,0),RightLowerLeg:v(0,0,0)},[0,PI,0],'determined')}
 if(a==='dog')dog.visible=true;
 if(a==='heels'){lay(ro,.76,[0,-4.45,0],{LeftUpperLeg:v(0,0,-.14),RightUpperLeg:v(0,0,.14),LeftLowerLeg:v(-.05,0,0),RightLowerLeg:v(-.05,0,0)},[-PI/2,0,0],.06,'sleepy','root');pose(mother,.75,[2.7,-3.8,0],{UpperTorso:v(-.37,0,0),RightUpperArm:v(1.1,0,.10),RightLowerArm:v(.5,0,0)},[0,-PI/2,0],'scared');}
 if(a==='pillow'){
  const lower=ease(Math.max(0,Math.min(1,u/.80))),release=ease(Math.max(0,Math.min(1,(u-.80)/.20)));
  pose(mother,.70,[1.40,-(2.65+5.12-.25*lower-3.55+.50*release+.20),0],{UpperTorso:v(-.74-.48*lower+.10*release,0,0),Neck:v(-.30,0,0),LeftUpperLeg:v(2.1+.24*lower,0,0),RightUpperLeg:v(2.1+.24*lower,0,0),LeftLowerLeg:v(-1.72-.16*lower,0,0),RightLowerLeg:v(-1.72-.16*lower,0,0),LeftUpperArm:v(1.45-1.18*release,0,-.12)},[0,-PI-1.20,0],'happy',null);
  travel.visible=true;travel.position.copy(W([.80,-(2.65+3.68-.13*lower-3.55),0]));travel.rotation.set(0,-PI/2,0);travel.updateMatrixWorld(true);world.updateMatrixWorld(true);const fmesh:THREE.Object3D[]=[];world.traverse((o:any)=>{if(!o.isMesh||o===travel)return;for(let q:any=o;q;q=q.parent){if(!q.visible||q===travel)return;}fmesh.push(o);});
  const ray=new THREE.Raycaster(V(travel.position.x,1.5,travel.position.z),V(0,-1,0));const floor=ray.intersectObjects(fmesh,false).find(h=>h.point.y<.20&&h.point.y>-.45);if(!floor)throw Error('actual dining floor for cushion unresolved');
  const actorBox=()=>{const b=new THREE.Box3();for(const part of Object.values(mother.rig.parts as Record<string,THREE.Mesh>))b.union(new THREE.Box3().setFromObject(part));return b;};
  const support=new THREE.Box3();for(const [name,part] of Object.entries(mother.rig.parts as Record<string,THREE.Mesh>))if(name.includes('Foot')||name.includes('Leg')||name==='LowerTorso')support.union(new THREE.Box3().setFromObject(part));mother.rig.object.position.y+=floor.point.y+.025-support.min.y;mother.rig.object.updateMatrixWorld(true);mother.rig.object.userData.contact={ground:floor.point.y+.025,x:mother.rig.object.position.x,z:mother.rig.object.position.z,seated:true};
  const bbox=new THREE.Box3().setFromObject(travel);travel.position.y+=floor.point.y+.025+.47*(1-lower)-bbox.min.y;travel.updateMatrixWorld(true);
  const vbox=new THREE.Box3().setFromObject(travel),center=vbox.getCenter(V(0,0,0)),from=center.clone().add(V(-.02,.45,2)),pRay=new THREE.Raycaster(from,center.clone().sub(from).normalize()),hit=pRay.intersectObject(travel,true)[0];if(!hit)throw Error('actual native pillow surface unresolved');
  const hand=mother.rig.parts.LeftHand as THREE.Mesh;hand.geometry.computeBoundingBox();const hb=hand.geometry.boundingBox!,hc=hb.getCenter(V(0,0,0)),meshContact=V(hc.x,hc.y,hb.min.z),part=mother.rig.partCFrame('LeftHand').pos,localContact=meshContact.clone().sub(V(part[0],part[1],part[2]));
  const palm=()=>hand.localToWorld(meshContact.clone());const goal=hit.point.clone(),rest=palm(),rootOffset=V(0,0,0),aim=goal.clone().lerp(rest,release);
  if(release<1){reachHand(mother.rig,'Left',aim,{followForearm:true,contact:localContact});mother.rig.object.updateMatrixWorld(true);}

  const grip=palm(),actualFaceNormal=grip.clone().sub(hand.localToWorld(hc.clone())).normalize(),alignment=actualFaceNormal.dot(center.clone().sub(grip).normalize()),dir=center.clone().sub(grip).normalize(),hRay=new THREE.Raycaster(grip.clone().addScaledVector(dir,-2),dir),closest=hRay.intersectObject(travel,true)[0];
  contacts.push({what:'actual native LeftHand palm mesh placing/release',rootOffset:rootOffset.toArray(),goal:goal.toArray(),actualPalm:grip.toArray(),meshPoint:meshContact.toArray(),nativeLocalContact:localContact.toArray(),palmTowardPillow:alignment,lower,release,pillowMin:vbox.min.y,actualFloor:floor.point.y,floorGap:vbox.min.y-floor.point.y,gloveSurfaceGap:closest?closest.point.distanceTo(grip):null,goalError:grip.distanceTo(goal),motherBodyMin:actorBox().min.y,motherFloorGap:actorBox().min.y-floor.point.y,surfaceMissing:!closest});

  if([1545,1629,1680,1697,1714].includes(frame)){
   g.updateMatrixWorld(true);const hc=new THREE.Box3().setFromObject(mother.rig.parts.Head).getCenter(V(0,0,0)),seen=new Set<string>(),samples:THREE.Vector3[]=[],boxT=new THREE.Box3().setFromObject(table);
   mother.rig.object.traverse((o:any)=>{if(!o.isMesh||!o.visible||!o.geometry?.attributes?.position)return;const pp=o.geometry.attributes.position;for(let i=0;i<pp.count;i+=Math.max(1,Math.floor(pp.count/500))){const q=o.localToWorld(V(pp.getX(i),pp.getY(i),pp.getZ(i)));if(q.distanceTo(hc)>1.45||q.y<2.25||q.y>3.25||q.x<boxT.min.x-.02||q.x>boxT.max.x+.02||q.z<boxT.min.z-.02||q.z>boxT.max.z+.02)continue;const key=q.toArray().map(n=>n.toFixed(3)).join(',');if(seen.has(key))continue;seen.add(key);samples.push(q);}});
   const down=new THREE.Raycaster(),up=new THREE.Raycaster();let count=0,maxDepth=0;
   for(const q of samples){down.set(V(q.x,4.5,q.z),V(0,-1,0));up.set(V(q.x,2.15,q.z),V(0,1,0));const top=down.intersectObject(table,true).find(h=>h.point.y>2.55),bottom=up.intersectObject(table,true).find(h=>h.point.y>2.15&&h.point.y<2.92);if(top&&bottom&&bottom.point.y<top.point.y-.02&&q.y>bottom.point.y+.015&&q.y<top.point.y-.015){count++;maxDepth=Math.max(maxDepth,Math.min(q.y-bottom.point.y,top.point.y-q.y));}}
   contacts.push({what:'actual native head accessory vertices in actual table top slab',tested:samples.length,insideVertices:count,maxDepth});
  }

 }

 if(a==='bank'){modelSeat(ong,.80,bankSeats[1],sleep);pose(mother,.8,[3.75,.35,0],{},[0,PI-.3,0],'neutral');}
 if(a==='eat'){modelSeat(ong,.80,diningSeats[0],sleep);modelSeat(ro,.70,diningSeats[1],{...sleep,UpperTorso:v(0,0,0),Neck:v(.12,-.35,0)},'scared');touch(ong,'Right',V(-1.75,2.98,-1.03),'elder hand at table rim');touch(ro,'Left',V(1.75,2.98,-1.03),'hero hand at table rim');}
 if(a==='catch'){pose(ong,.85,[0,0,0],{Waist:v(.25+.5*k,0,-.16),Neck:v(.45,0,.12)},[0,PI,-.18*k],'sleepy');pose(father,.95,[-2.05,-.3,0],{RightUpperArm:v(1.50,0,.18),RightLowerArm:v(.6,0,0)},[0,PI/2,0],'scared');touch(father,'Right',ong.rig.jointPosition('LeftUpperArm',V(0,0,0)),'father supports elder');}
 if(a==='handoff'){
  const enter=ease(Math.max(0,Math.min(1,u/.30))),release=ease(Math.max(0,Math.min(1,(u-.70)/.30)));
  pose(ro,.72,[-1.25,-.9,0],{LeftUpperArm:v(.25+1.10*enter,0,-.10),RightUpperArm:v(.25+1.10*enter,0,.10),LeftLowerArm:v(.12+.23*enter,0,0),RightLowerArm:v(.12+.23*enter,0,0)},[0,PI/2,0],'happy');
  pose(father,.95,[1.20,.2,0],{LeftUpperArm:v(1.2-1.08*release,0,-.12),RightUpperArm:v(1.2-1.08*release,0,.12)},[0,-PI/2,0],'happy');
  pose(mother,.9,[3.65,2,0],{Neck:v(0,.18,0)},[0,PI,0],'happy');
  travel.visible=true;const dx=.42*(1-enter)-.42*release;travel.position.copy(W([dx,-.85,2.02]));travel.rotation.y=.10;
  travel.updateMatrixWorld(true);const centerP=new THREE.Box3().setFromObject(travel).getCenter(V(0,0,0));
  const actualPillow=(q:THREE.Vector3)=>{const dir=centerP.clone().sub(q).normalize(),shotRay=new THREE.Raycaster(q.clone().addScaledVector(dir,-2),dir);const hit=shotRay.intersectObject(travel,true)[0];if(!hit)throw Error('actual pillow grip surface unresolved');return hit.point;};
  const hNom=travel.position.clone().add(V(-.66-.40*(1-enter),.22-.18*(1-enter),0)),fNom=travel.position.clone().add(V(.66+.40*release,.22-.20*release,0));
  const heroGoal=enter>.97?actualPillow(hNom):hNom,fatherGoal=release<.03?actualPillow(fNom):fNom;
  const restingHero=getGrip(ro,'Right'),restingFather=getGrip(father,'Left');
  if(enter>.97)touch(ro,'Right',heroGoal,'hero pillow',.65);else if(enter>0)reachHand(ro.rig,'Right',restingHero.clone().lerp(heroGoal,enter),{followForearm:true});
  if(release<.03)touch(father,'Left',fatherGoal,'father pillow',.65);else if(release<1)reachHand(father.rig,'Left',fatherGoal.clone().lerp(restingFather,release),{followForearm:true});
  travel.updateMatrixWorld(true);
  const center=new THREE.Box3().setFromObject(travel).getCenter(V(0,0,0)),surfaceGap=(p:Person,side:'Left'|'Right')=>{const hand=getGrip(p,side),dir=center.clone().sub(hand).normalize(),ray=new THREE.Raycaster(hand.clone().addScaledVector(dir,-2),dir);const hit=ray.intersectObject(travel,true)[0];return hit?hit.point.distanceTo(hand):null;};
  contacts.push({what:'actual pillow surface transfer endpoints',enter,release,heroGap:surfaceGap(ro,'Right'),fatherLeftGap:surfaceGap(father,'Left'),fatherRightGap:surfaceGap(father,'Right')});
 }

 if(['sofa','shake','clock'].includes(a)){
  const sleepMix=a==='sofa'?ease(Math.max(0,Math.min(1,(u-.22)/.22))):1;seat(ong,.80,[0,.70,1.02],a==='sofa'?{...sleep,UpperTorso:v((-.22+b)*sleepMix,0,0),Neck:v(.08+(-.60+b)*sleepMix,-.25*(1-sleepMix),.10*sleepMix)}:sleep,[0,0,0],a==='sofa'&&u<.35?'happy':'sleepy');
  pose(ro,.70,[a==='shake'?2.55:1.85,a==='shake'?-.80:-.32,0],{RightUpperArm:v(a==='shake'?1.55+.19*Math.sin(2*PI*T):.1,0,.12),RightLowerArm:v(.4,0,0),Neck:v(.1,-.2,.03)},[0,-PI/2,0],'scared');if(a==='shake'){const left=ong.rig.jointPosition('LeftUpperArm',V(0,0,0)),right=ong.rig.jointPosition('RightUpperArm',V(0,0,0)),goal=left.distanceTo(ro.rig.object.position)<right.distanceTo(ro.rig.object.position)?left:right;const side=getGrip(ro,'Left').distanceTo(goal)<getGrip(ro,'Right').distanceTo(goal)?'Left':'Right';const outer=goal.clone().add(ro.rig.object.position.clone().sub(goal).setY(0).normalize().multiplyScalar(.23));outer.y-=.06;touch(ro,side,outer,'shake elder shoulder',.35);}
 }
 if(a==='stairs'){stair.visible=true;pose(ro,.74,[-2.25,-1.15,0],{Neck:v(-.26,0,0)},[0,PI/2,0],'scared');}
 if(a==='drag'){
  const dragZ=u<.5?.99+.26*Math.pow(u/.5,3/.52):.25+2*k; // first half starts beyond sofa; continuous position and derivative at canonical midpoint
  drag.visible=true;drag.position.copy(W([0,-dragZ,.03]));
  lay(ong,.85,[0,-dragZ,0],{Neck:v(.12,0,-.1)},[-PI/2,PI/2,0],.12,'sleepy');
  drag.updateMatrixWorld(true);const rb=new THREE.Box3().setFromObject(drag),zc=rb.max.z,top=rb.max.y;
  pose(ro,.68,[0,-zc-.73,0],{UpperTorso:v(-.80,0,0),LeftUpperLeg:v(1.30,0,0),RightUpperLeg:v(1.30,0,0),LeftLowerLeg:v(-1.70,0,0),RightLowerLeg:v(-1.70,0,0),LeftUpperArm:v(1.35,0,-.1),RightUpperArm:v(1.35,0,.1)},[0,PI,0],'determined');
  const targetL=V(.48,top+.19,zc),targetR=V(-.48,top+.19,zc);reachHand(ro.rig,'Left',targetL,{followForearm:true});reachHand(ro.rig,'Right',targetR,{followForearm:true});
  const hands=[{side:'Left',point:getGrip(ro,'Left')},{side:'Right',point:getGrip(ro,'Right')}].sort((a,b)=>a.point.x-b.point.x);const L=rb.min.x,R=rb.max.x;
  if(hands.every(h=>h.point.x>L+.1&&h.point.x<R-.1&&h.point.y>top-.03&&h.point.y<top+1.20&&Math.abs(h.point.z-zc)<.8)&&hands[1].point.x-hands[0].point.x>.12){
   // Deform the entire original rug footprint into one contiguous textile; both leading corners gather toward the two real gloves. Main body remains level under elder.
   const verts:number[]=[],idx:number[]=[],uv:number[]=[],rows=[0,.15,.32,.48,.62,.72,.80,.90,1],NX=28;
   for(let i=0;i<=NX;i++){const u=i/NX,edge=hands[0].point.clone().lerp(hands[1].point,u);edge.y-=.055*Math.sin(PI*u);for(const v of rows){const h=Math.max(0,(v-.66)/.34),w=h*h*(3-2*h);const x=L+(R-L)*u,z=rb.min.z+(zc-rb.min.z)*v;verts.push(x+(edge.x-x)*w,top+(edge.y-top)*w,z+(edge.z-z)*w);uv.push(u,v);}}
   for(let i=0;i<NX;i++)for(let j=0;j<rows.length-1;j++){const n=i*rows.length+j;idx.push(n,n+1,n+rows.length,n+1,n+rows.length+1,n+rows.length);}
   foldEdge.geometry.dispose();foldEdge.geometry=new THREE.BufferGeometry();foldEdge.geometry.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));foldEdge.geometry.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));foldEdge.geometry.setIndex(idx);foldEdge.geometry.computeVertexNormals();foldEdge.visible=true;drag.visible=false;foldEdge.updateMatrixWorld(true);
   for(const h of hands){const pos=foldEdge.geometry.attributes.position;let dist=Infinity;for(let i=0;i<pos.count;i++)dist=Math.min(dist,V(pos.getX(i),pos.getY(i),pos.getZ(i)).distanceTo(h.point));contacts.push({what:'native rug lifted edge '+h.side,error:dist});}
  }else{contacts.push({what:'rug grips not physically reachable',L:getGrip(ro,'Left').distanceTo(targetL),R:getGrip(ro,'Right').distanceTo(targetR)});}

 }
 if(a==='curtain'){
  drag.visible=true;drag.position.copy(W([0,-2,.035]));
  const drop=ease(Math.max(0,Math.min(1,(u-.10)/.72))),release=ease(Math.max(0,Math.min(1,(u-.74)/.24))),lift=.66*(1-drop);
  pose(ro,.72,[3.95,1.55,0],{RightUpperArm:v((1.45-.55*k)*(1-release)+.18*release,0,.12),RightLowerArm:v(.40*(1-release)+.12*release,0,0)},[0,-PI/2,0],'scared');
  // Preserve original cloth geometry and fixed upper seam; raise the held right corner, then lower and release it.
  // Actual native RightHand mesh surface (closest triangle to the cloth vertex), not merely wrist/attachment.
  drape.rotation.set(0,0,0);drape.updateMatrixWorld(true);const pos=hem.geometry.attributes.position,nearest=45;
  for(let i=0;i<pos.count;i++){
   const x=hemBase[i*3],y=hemBase[i*3+1],z=hemBase[i*3+2],row=Math.floor(i/51),w=Math.pow(1-row/6,1.5),spread=.13+.87*Math.exp(-Math.pow((x-2.80)/1.70,2));
   pos.setXYZ(i,x,y+lift*w*spread,z-.10*lift*w*spread);
  }
  pos.needsUpdate=true;hem.geometry.computeVertexNormals();hem.geometry.computeBoundingBox();hem.updateMatrixWorld(true);
  const src=V(pos.getX(nearest),pos.getY(nearest),pos.getZ(nearest)),goal=hem.localToWorld(src.clone()),free=getGrip(ro,'Right');
  if(release<1)reachHand(ro.rig,'Right',goal.clone().lerp(free,release),{followForearm:true});
  const hand=ro.rig.parts.RightHand as THREE.Mesh;hand.updateMatrixWorld(true);const p=hand.geometry.attributes.position,ix=hand.geometry.index,triangle=new THREE.Triangle(),q=V(0,0,0);let palm=V(0,0,0),dist=Infinity;
  const at=(i:number)=>V(p.getX(i),p.getY(i),p.getZ(i)).applyMatrix4(hand.matrixWorld);
  for(let i=0;i<(ix?.count??p.count);i+=3){triangle.set(at(ix?ix.getX(i):i),at(ix?ix.getX(i+1):i+1),at(ix?ix.getX(i+2):i+2));triangle.closestPointToPoint(goal,q);const d=q.distanceTo(goal);if(d<dist){dist=d;palm=q.clone();}}
  const delta=hem.worldToLocal(palm.clone()).sub(src),held=(1-release);
  if(release<.03&&delta.length()>.86)contacts.push({what:'native actual active curtain surface unreachable',error:delta.length(),drop,release});
  else if(release>=.03&&delta.length()>.86)contacts.push({what:'native actual intended curtain release separation',error:delta.length(),drop,release});
  const d=delta.multiplyScalar(held);
  for(let i=0;i<pos.count;i++){const q=V(pos.getX(i),pos.getY(i),pos.getZ(i)),row=Math.floor(i/51),w=Math.exp(-Math.pow((q.x-src.x)/.52,2))*Math.pow(1-row/6,1.4);q.addScaledVector(d,w);pos.setXYZ(i,q.x,q.y,q.z);}
  pos.needsUpdate=true;hem.geometry.computeVertexNormals();hem.geometry.computeBoundingBox();const vertex=hem.localToWorld(V(pos.getX(nearest),pos.getY(nearest),pos.getZ(nearest)));
  let seamDrift=0;for(let i=306;i<pos.count;i++)seamDrift=Math.max(seamDrift,V(pos.getX(i),pos.getY(i),pos.getZ(i)).distanceTo(V(hemBase[i*3],hemBase[i*3+1],hemBase[i*3+2])));
  const base=hem.localToWorld(V(hemBase[nearest*3],hemBase[nearest*3+1],hemBase[nearest*3+2]));
  contacts.push({what:'actual native right hand mesh and released cloth',contactGap:vertex.distanceTo(palm),palm:palm.toArray(),clothVertex:vertex.toArray(),baseVertex:base.toArray(),hemLift:vertex.y-base.y,lift,drop,release,shift:d.length(),topSeamDrift:seamDrift,actualHandSurface:dist});
 }

 if(a==='wake'||a==='punchline'){
  drape.visible=false;
  const payoff=a==='punchline',pay=payoff?ease(Math.max(0,Math.min(1,u/.45))):0;
  pose(ong,.48,[.86,-1.30,0],{...sleep,UpperTorso:v(.10-.24*pay,-.26*pay,0),LeftLowerLeg:v(-.30,0,0),RightLowerLeg:v(-.30,0,0),Neck:v(.12-.21*pay,payoff?.15-.89*pay:.15*k,-.10*pay),RightUpperArm:v(.28+1.17*pay,0,.12+.26*pay),RightLowerArm:v(.20+.47*pay,0,0)},[0,.15-.40*pay,0],'happy');
  pose(ro,.45,[-.90,-1.3,0],{...sleep,UpperTorso:v(.14*pay,0,-.10*pay),LeftLowerLeg:v(-.30,0,0),RightLowerLeg:v(-.30,0,0),Neck:v(.1-.33*pay,.2-.75*pay,.1),LeftUpperArm:v(.08+.67*pay,0,-.2),LeftLowerArm:v(.20+.45*pay,0,0)},[0,-.2,0],'scared');
 }
 let cp=W(shot.camera),target=W(shot.target),lens=shot.lens;
 const cams:Record<string,[number[],number[],number]>={
  'bed-danger':[[-4.9,-11.5,8.2],[-.7,-.55,4.35],17.5],dog:[[-4.1,-8.3,6.7],[0,0,4.3],27],heels:[[.15,-10.0,1.55],[.35,-4.25,.95],21],pillow:[[5.6,-5.8,2.55],[4.00,-1.55,1.05],20],
  bank:[[-2.9,-11.3,3.4],[-1.55,.8,2.45],23],eat:[[-6.1,-3.7,4.6],[0,1.15,2.65],17.5],catch:[[-.8,-11.2,4.4],[-.9,0,2.58],24],handoff:[[-.8,-12,4.6],[.45,.1,2.6],24],
  sofa:[[3.9,-11.5,4.5],[-1.4,-.1,2.70],20],shake:[[-.7,-9.2,4.2],[.85,.2,2.65],23],clock:u<.45?[[4.25,-5.8,6.4],[6.28,4.57,7.12],35]:[[-3.9,-8.4,2.35],[0,-2,.55],25],drag:[[5.8,-10.5,4.5],[.1,-2.6,1.20],20],curtain:[[.45,3.65,2.35],[3.1,1.20,1.65],17],
  knees:[[4.2,-7.2,1.4],[0,1.55,2.05],28],wake:[[-2.5,-2.9,1.40],[.1,-1.3,1.45],14],punchline:[[-2.5,-2.9,1.40],[.1,-1.3,1.45],14]};
 if(cams[a]){cp=W(cams[a][0]);target=W(cams[a][1]);lens=cams[a][2];}if(a==='bed-danger'){const sl=ease(Math.max(0,Math.min(1,(u-.68)/.18))),fl=ease(Math.max(0,Math.min(1,(u-.86)/.14)));cp.x-=3.4*sl;target.x-=4.85*sl;cp.y-=1.5*fl;target.y-=2.1*fl;}

 if(a==='pillow'){
  // Frozen actual native CTF canonical placement camera; track along the real pillow only, no per-frame search.
  g.updateMatrixWorld(true);const shown=(o:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(!q.visible)return false;return true;},belongs=(o:THREE.Object3D,root:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(q===root)return true;return false;};
  const meshes:THREE.Object3D[]=[];g.traverse((o:any)=>{if(o.isMesh&&shown(o))meshes.push(o);});
  const ray=new THREE.Raycaster(),seen=(eye:THREE.Vector3,h:THREE.Object3D)=>{const b=new THREE.Box3().setFromObject(h),q=b.getCenter(V(0,0,0)),sz=b.getSize(V(0,0,0));let n=0;
   for(const p of [q,q.clone().add(V(sz.x*.22,0,0)),q.clone().add(V(-sz.x*.22,0,0)),q.clone().add(V(0,sz.y*.22,0)),q.clone().add(V(0,0,sz.z*.22))]){const d=p.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=d.length()+.5;const hit=ray.intersectObject(h,true)[0];if(!hit)continue;ray.far=Math.max(0,hit.distance-.025);if(!ray.intersectObjects(meshes.filter(o=>!belongs(o,h)),false).length)n++;}return n;};
  const c=new THREE.Box3().setFromObject(travel).getCenter(V(0,0,0)),head=new THREE.Box3().setFromObject(mother.rig.parts.Head).getCenter(V(0,0,0)),receipt=contacts.find(q=>q.what==='actual native LeftHand palm mesh placing/release'),joint=V(...receipt.actualPalm as [number,number,number]),mid=c.clone().lerp(head,.19).add(V(0,.15,0));
  const eye=c.clone().add(V(-2.2,.9849969145614604,4)),dist=eye.distanceTo(mid),width=3.3,vf=2*Math.atan(width/(2*dist*.5625));cp=eye;target=mid;lens=24/(2*Math.tan(vf/2));
  const finalEye=eye.clone().add(mid.clone().sub(eye).normalize().multiplyScalar(.25*k));finalEye.x+=.035*Math.sin(T*1.7);
  const jvec=joint.clone().sub(finalEye);ray.set(finalEye,jvec.clone().normalize());ray.far=Math.max(0,jvec.length()-.025);const hits=ray.intersectObjects(meshes.filter(o=>!belongs(o,travel)&&!belongs(o,mother.rig.parts.LeftHand)),false);
  const cam=new THREE.PerspectiveCamera(vf*180/PI,.5625,.10,100);cam.position.copy(finalEye);cam.lookAt(mid);cam.updateMatrixWorld(true);const ndc=joint.clone().project(cam);
  contacts.push({what:'frozen actual rendered pillow camera all phases',eye:eye.toArray(),actualEye:finalEye.toArray(),target:mid.toArray(),lens,handRays:seen(finalEye,mother.rig.parts.LeftHand),pillowRays:seen(finalEye,travel),headRays:seen(finalEye,mother.rig.parts.Head),junctionBlocked:receipt.release<.03?hits.length>0:null,contactPixel:[(ndc.x+1)*270,(1-ndc.y)*480],blockingMesh:receipt.release<.03?(hits[0]?.object?.name??null):null,release:receipt.release});
 }

 if(a==='drag'){
  g.updateMatrixWorld(true);
  const gripL=getGrip(ro,'Left'),gripR=getGrip(ro,'Right'),elder=ong.rig.jointPosition('UpperTorso',V(0,0,0)),elderHead=ong.rig.jointPosition('Neck',V(0,0,0)),hero=ro.rig.jointPosition('UpperTorso',V(0,0,0));
  const shown=(o:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(!q.visible)return false;return true;};
  const allMesh:THREE.Object3D[]=[];g.traverse((o:any)=>{if(o.isMesh&&shown(o))allMesh.push(o);});
  const belongs=(o:THREE.Object3D,root:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(q===root)return true;return false;};
  const handMeshes=[ro.rig.parts.LeftHand,ro.rig.parts.RightHand].filter(Boolean),elderBlock=allMesh.filter(o=>!belongs(o,ong.rig.object));
  const ray=new THREE.Raycaster(),blocked=(eye:THREE.Vector3,q:THREE.Vector3,obs:THREE.Object3D[],margin=.14)=>{const d=q.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=Math.max(0,d.length()-margin);return ray.intersectObjects(obs,false).length>0;};
  const handRays=(eye:THREE.Vector3,h:THREE.Object3D)=>{const b=new THREE.Box3().setFromObject(h),q=b.getCenter(V(0,0,0)),sz=b.getSize(V(0,0,0));return [q,q.clone().add(V(sz.x*.24,0,0)),q.clone().add(V(-sz.x*.24,0,0)),q.clone().add(V(0,sz.y*.24,0)),q.clone().add(V(0,0,sz.z*.24))].filter(p=>{const d=p.clone().sub(eye);ray.set(eye,d.clone().normalize());ray.far=d.length()+.5;const face=ray.intersectObject(h,true)[0];if(!face)return false;ray.far=Math.max(0,face.distance-.025);return !ray.intersectObjects(allMesh.filter(o=>!belongs(o,h)),false).length;}).length;};const actualHandVisible=(e:THREE.Vector3,h:THREE.Object3D)=>handRays(e,h)>0;

  const center=gripL.clone().lerp(gripR,.5),mid=center.clone().lerp(elder,.40).add(V(0,.42,0));let best:any=null;
  const eye=center.clone().add(V(3.3005295349424473,3.7941191429227445,-4.8));cp=eye;target=center.clone().add(V(-.13578818602302106,.39735881699510933,-.6688988642237619));lens=13.003084502959002;
  contacts.push({what:'fixed canonical rug camera actual visibility all phases',visibleHands:handMeshes.filter(h=>actualHandVisible(eye,h)).length,handRays:handMeshes.map(h=>handRays(eye,h)),blockedElder:Number(blocked(eye,elder,elderBlock,.18))+Number(blocked(eye,elderHead,elderBlock,.18)),eye:eye.toArray(),lens});


 }
 if(a==='wake'||a==='punchline'){
  const head=(q:Person)=>q.rig.jointPosition('Neck',V(0,0,0)).add(V(0,.34,0));
  const subjects=[head(ro),head(ong),ro.rig.jointPosition('UpperTorso',V(0,0,0)),ong.rig.jointPosition('UpperTorso',V(0,0,0))];target=subjects[0].clone().lerp(subjects[1],.5).add(V(0,-.23,0));
  const visible=(o:THREE.Object3D)=>{for(let q:any=o;q;q=q.parent)if(!q.visible)return false;return true;};
  world.updateMatrixWorld(true);const mesh:THREE.Object3D[]=[];world.traverse((o:any)=>{if(o.isMesh&&visible(o))mesh.push(o);});
  const ray=new THREE.Raycaster(),eye=V(1.4,1.55,5.5),dist=eye.distanceTo(target);let blocked=0;
  for(const q of subjects){const v=q.clone().sub(eye);ray.set(eye,v.clone().normalize());ray.far=Math.max(0,v.length()-.15);if(ray.intersectObjects(mesh,false).length)blocked++;}
  cp=eye;const width=3.4,verticalFov=2*Math.atan(width/(2*dist*.5625));lens=24/(2*Math.tan(verticalFov/2));contacts.push({what:'frozen ending camera actual rays',blocked,position:cp.toArray(),target:target.toArray(),lens});

 }
 cp.add(target.clone().sub(cp).normalize().multiplyScalar(.25*k));cp.x+=.035*Math.sin(T*1.7);
 const fov=2*Math.atan(24/(2*lens))*180/PI;applyCamera(camera,{pos:cp,target,fov,near:.10,shake:0,roll:a==='tall'?-.035:0},T);
 camera.updateMatrixWorld(true);g.updateMatrixWorld(true);post?.set({dof:.24,splitTone:.31,grade:.32});post?.focus(target,camera,[target]);
 shadows.update({ground:()=>.023});
 // Native projection/collision probe on actual scene geometry, separate world only; character rig list retains poses.
 const present=actors.filter(x=>x.rig.object.visible);
 if(R){
  const probe=createProbe(R,world);
  const issues=probe.check(camera,present.map(x=>({name:x.name,rig:x.rig,airborne:a==='bed-danger'&&x===ong&&elderAirborne})),{captions:[.70,.80],seatLegs:true});
  const heads=reviewFaces(camera,present.map(x=>({name:x.name,head:x.rig.jointPosition('Neck',V(0,0,0)).add(V(0,.62,0))})));
  console.log('EP03_NATIVE_QA '+JSON.stringify({shot:shot.id,frame,colliders:probe.colliders,issues,faces:heads,contacts}));probe.free();
 }
 return <primitive object={g}/>;
}
function hemRotation(g:THREE.Group,k:number){g.rotation.x=.015*(1-k);}
function useAudit(){const [r,set]=useState<any>();const [h]=useState(()=>delayRender('Load native Rapier collision probe'));useEffect(()=>{loadRapier(()=>import('@dimforge/rapier3d-compat')).then(v=>{set(v);continueRender(h)}).catch(cancelRender)},[h]);return r;}
const Episode=({faces,step=1}:{faces?:FaceImages,step?:number})=>{
 const lib=useAssetLibrary(AS);const frame=useCurrentFrame()*step,R=useAudit();const {width,height}=useVideoConfig();
 const shot=clock.find(s=>s.start60<=frame&&frame<s.end60)??clock[clock.length-1],u=(frame-shot.start60)/Math.max(1,shot.end60-shot.start60-1);
 return <AbsoluteFill style={{background:'#17212c'}}>{lib&&R&&<ThreeCanvas width={width} height={height} shadows dpr={1} gl={{antialias:false,outputColorSpace:THREE.SRGBColorSpace,preserveDrawingBuffer:true}}>
 {shot.stage==='under'?<UnderScene key={shot.id} lib={lib} action={shot.action} u={u} R={R} frame={frame} shotId={shot.id}/>:<Scene key={shot.stage} lib={lib} shot={shot} frame={frame} R={R} faces={faces}/>}
 </ThreeCanvas>}</AbsoluteFill>
};

export const EP03FilmRoot=()=> <>
 <Composition id="Episode03GeometryStills" component={Episode} durationInFrames={clock[clock.length-1].end60} fps={60} width={540} height={960}/>
 <Composition id="Episode03Draft" component={Episode} defaultProps={{step:2}} durationInFrames={Math.ceil(clock[clock.length-1].end60/2)} fps={30} width={540} height={960}/>
 <Composition id="Episode03Final" component={Episode} durationInFrames={clock[clock.length-1].end60} fps={60} width={1080} height={1920}/>
 </>;
