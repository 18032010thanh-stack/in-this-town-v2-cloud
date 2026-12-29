import * as THREE from 'three';
import {cframeToMatrix} from 'blockrig';
import {V,smooth,beveledBox,poseAt,groundRig,FEET,lookAt,actingBeat,reachHand,particleBurst,wetSurface,seedOf, type Cam} from 'blockrig/video';
import type {Cast,Person} from '../cast/characters';
import type {Shot,AssetLibrary} from '../kit';
import {showExpression} from '../cast/reactions';
import * as C from '../cast/clips';
import {glow} from '../world/vfx';
import {PX} from '../world/layout';
import {wordsOf} from '../story';
const S=(x:number)=>smooth(Math.max(0,Math.min(1,x)));
const tripSteps=Array.from({length:3},(_,i)=>({x:0,z:-i*1.65,w:6,d:2,h:.35*(i+1)}));
const climbSteps=Array.from({length:5},(_,i)=>({x:-1.4,z:6.55-i*1.40,w:3.1,d:1.52,h:.545+.79*i}));
type Step={x:number,z:number,w:number,d:number,h:number};
const actualStepGround=(base:THREE.Vector3,steps:Step[])=>(x:number,z:number)=>steps.reduce((h,k)=>Math.abs(x-base.x-k.x)<=k.w/2&&Math.abs(z-base.z-k.z)<=k.d/2?Math.max(h,k.h+base.y):h,base.y);
type WalkPath={path:(d:number)=>{pos:THREE.Vector3;heading:number};ground?:number|((x:number,z:number)=>number);sway?:number;ankleRoll?:boolean;shinClearance?:boolean};

const h=(p:Person)=>p.rig.jointPosition('Neck').add(V(0,.45,0));
type Item={o:THREE.Object3D,p:THREE.Vector3,r:THREE.Euler};
const groups:Record<string,string[]>={s01:['hero'],s01b:['crowd'],s01c:['hero'],s02b:['baker'],s02c:['baker','crowd'],s02d:['baker'],s03:['hero'],s03b:['crowd'],s03c:['hero','crowd'],s04:['hero','crowd'],s04b:['crowd'],s04c:['hero','crowd'],s05:['hero'],s05b:['hero'],s05c:['hero','crowd'],s06:['hero','pros'],s06b:['hero'],s06c:['crowd'],s07:['crowd'],s07b:['crowd'],s07c:['hero'],s08:['hero'],s08b:['crowd'],s08c:['crowd'],s08d:['hero','pros']};
const origin=(id:string)=>V(['s06','s07','s08'].includes(id.slice(0,3))?PX:0,0,0);
const mats=new Map<string,THREE.MeshStandardMaterial>();
function mat(c:string){if(!mats.has(c))mats.set(c,new THREE.MeshStandardMaterial({color:c,roughness:.62}));return mats.get(c)!}
const cube=(w:number,y:number,d:number,c:string)=>new THREE.Mesh(beveledBox(w,y,d,Math.min(.08,w*.09,y*.09,d*.09)),mat(c));
function shape(geo:THREE.BufferGeometry,c:string){return new THREE.Mesh(geo,mat(c));}
function add(g:THREE.Group,o:THREE.Object3D,x=0,y=0,z=0){o.position.set(x,y,z);o.traverse((n:any)=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});g.add(o);return o;}
const b=(g:THREE.Group,w:number,h:number,d:number,c:string,x:number,y:number,z:number)=>add(g,cube(w,h,d,c),x,y,z);
function sign(head:string,lines:string[],kind='plain',w=2.9,h=3.7){
 const c=document.createElement('canvas');c.width=640;c.height=820;const ctx=c.getContext('2d')!;ctx.fillStyle='#f1dfb8';ctx.fillRect(0,0,640,820);ctx.fillStyle='#794a39';ctx.fillRect(20,18,600,125);ctx.textAlign='center';ctx.fillStyle='#fff6df';ctx.font='bold 56px Arial';ctx.fillText(head,320,102);
 ctx.fillStyle='#272d31';ctx.font='bold 72px Arial';lines.forEach((l,i)=>ctx.fillText(l,320,235+i*85));
 if(kind==='rain'){ctx.fillStyle='#738ba6';for(let i=0;i<3;i++){ctx.beginPath();ctx.ellipse(230+i*85,530-(i%2)*40,100,65,0,0,2*Math.PI);ctx.fill();}ctx.strokeStyle='#4e90c9';ctx.lineWidth=17;for(let i=0;i<6;i++){ctx.beginPath();ctx.moveTo(135+i*70,605);ctx.lineTo(100+i*70,670);ctx.stroke();}}
 if(kind==='flood'){ctx.fillStyle='#273c47';ctx.fillRect(250,480,140,110);ctx.fillStyle='#edc795';ctx.fillRect(267,399,106,91);ctx.fillStyle='#73aecc';ctx.fillRect(100,594,440,146);ctx.fillStyle='#c2e3ed';for(let i=0;i<5;i++)ctx.fillRect(100+i*88,604+(i%2)*28,56,9);}
 ctx.fillStyle='#a58b71';for(let i=0;i<4;i++)ctx.fillRect(95,746+i*12,450-i*15,4);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;
 return new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:t,side:THREE.DoubleSide,roughness:1}));
}
function cake(){const g=new THREE.Group();for(let i=0;i<3;i++){const r=1.05-.24*i;add(g,shape(new THREE.CylinderGeometry(r,r,.48,40),i%2?'#db9b83':'#fff0d3'),0,.38+i*.48,0);add(g,shape(new THREE.TorusGeometry(r*.94,.06,8,32),'#b75362'),0,.55+i*.48,0).rotation.x=Math.PI/2;}return g;}
function umbrella(){const g=new THREE.Group();add(g,shape(new THREE.CylinderGeometry(.055,.055,3.6,14),'#4d4745'),0,-1.4,0);add(g,shape(new THREE.ConeGeometry(1.6,.72,12),'#bf4756'),0,.37,0);return g}
function wheel(){const g=new THREE.Group();add(g,shape(new THREE.TorusGeometry(1.15,.12,12,40),'#9e6050'));for(let i=0;i<6;i++){const a=i*Math.PI/3;const spoke=cube(.14,2.04,.13,'#947d62');spoke.rotation.z=a;g.add(spoke);}add(g,shape(new THREE.CylinderGeometry(.25,.25,.35,16),'#656f7d')).rotation.x=Math.PI/2;return g}
function river(w:number,d:number){
 const geo=new THREE.PlaneGeometry(w,d,52,52);geo.rotateX(-Math.PI/2);const ma=new THREE.MeshPhysicalMaterial({color:'#27748e',metalness:.24,roughness:.17,transparent:false,envMapIntensity:.95,clearcoat:1,clearcoatRoughness:.19});wetSurface(ma,{roughness:.16,darken:.12,reflection:1.8})(1);
 const o=new THREE.Mesh(geo,ma);o.receiveShadow=true;o.userData.noCollide=true;
 const pos=geo.attributes.position;const xz=Array.from({length:pos.count},(_,i)=>[pos.getX(i),pos.getZ(i)]);
 const height=(x:number,z:number,t:number)=>.075*Math.sin(x*2.1+z*1.6-t*3.2)+.042*Math.sin(z*4.7+x*.8+t*2.7);
 const foam=new THREE.Group();const strips:Array<{geo:THREE.BufferGeometry,x:number,z:number}>=[];for(let i=0;i<18;i++){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(18*3),3));const m=new THREE.Line(g,new THREE.LineBasicMaterial({color:'#c4eff2',transparent:true,opacity:.48}));foam.add(m);strips.push({geo:g,x:-w*.42+(i%6)*w*.14,z:-d*.4+Math.floor(i/6)*d*.32});}o.add(foam);
 const pose=(t:number)=>{for(let i=0;i<pos.count;i++){const [x,z]=xz[i];pos.setY(i,height(x,z,t));}pos.needsUpdate=true;geo.computeVertexNormals();
 for(const [j,a] of strips.entries()){const p=a.geo.attributes.position;for(let i=0;i<18;i++){const z=a.z+.45*Math.sin((i+j)*.24+t),x=a.x+i*.10;p.setXYZ(i,x,height(x,z,t)+.022,z);}p.needsUpdate=true;a.geo.computeBoundingSphere();}};return {o,pose};
}
export function buildTown(lib:AssetLibrary){
 const root=new THREE.Group(),by:Record<string,THREE.Group>={},motion:Record<string,(p:number,t:number,cast:Cast)=>void>={};
 const contacts:any[]=[];
 const group=(id:string)=>by[id]??=(new THREE.Group());
 function desk(g:THREE.Group,x=0,z=0){b(g,5.4,2.1,1.2,'#694431',x,1.12,z);b(g,5.6,.18,1.4,'#e6cc9f',x,2.22,z);for(let j=-1;j<2;j++)b(g,.12,1.9,.10,'#ad7756',x+j*1.6,1.1,z+.62);}
 function wall(g:THREE.Group,x:number,z:number,w=12,h=4){b(g,w,h,.7,'#7d8a97',x,h/2,z);for(let r=0;r<3;r++)for(let i=0;i<Math.ceil(w/2);i++)b(g,1.93,h/3-.045,.12,r%2?'#8e98a1':'#81919c',x-w/2+1+i*2, (r+.5)*h/3,z+.42);}
 function bus(g:THREE.Group){const q=new THREE.Group();const base=lib.model('delivery',{height:4.2,shadows:true});add(q,base);base.rotation.y=0;add(g,q,0,0,-2);return q;}
 // S01 original city, paper held in front of narrator but eyes readable.
 const rule=group('s01'),paper=sign('TIN NGÀY MAI',['NGÀY MAI','CÓ MƯA'],'rain',2.7,3.3);add(rule,paper,-2.4,2.92,1.25);b(rule,2.9,.22,.35,'#805c40',-2.4,1.27,1.16);b(rule,.25,1.1,.25,'#805c40',-2.4,.58,1.15);
 const rain=group('s01b'),us=[umbrella(),umbrella(),umbrella()];us.forEach((o,i)=>add(rain,o,-3.5+i*3.5,6.6,-i*1.35));motion.s01b=(p,t,c)=>us.forEach((o,i)=>{const q=c.crowd[i];const hand=q.rig.jointPosition('RightHand');o.position.set(hand.x+.06,hand.y+3.2,hand.z);});
 const lottery=group('s01c');desk(lottery,0,-1);add(lottery,sign('THÔNG BÁO',['CẤM','XỔ SỐ'],'plain',3.8,3.5),0,4.2,-1.3);
 const shut=group('s02b');b(shut,3,.65*10,.7,'#81919c',-4.5,3.25,-1);b(shut,3,.65*10,.7,'#81919c',4.5,3.25,-1);b(shut,6,.55,.7,'#81919c',0,6.0,-1);b(shut,2.75,5.6,.3,'#77513c',-1.6,2.8,-.46);add(shut,sign('BAKERY',['ĐÓNG','CỬA'],'plain',1.7,2.2),-1.6,3.9,-.23);b(shut,.18,.22,.3,'#dabd6a',-.5,2.8,-.26);
 const deliver=group('s02c');const truck=bus(deliver);truck.position.set(-3.0,0,-3);const box=b(deliver,1.75,1.25,1.75,'#ead4b4',0,2.9,0);motion.s02c=(p,t,c)=>{const pt=c.baker.rig.jointPosition('RightHand');box.position.copy(pt).add(V(0,.45,.45));truck.position.z=-5+2*S(p*2);truck.updateWorldMatrix(true,true);
  const rig=c.crowd[0].rig,root=rig.object,body=new THREE.Box3();
  for(const part of ['Head','UpperTorso','LowerTorso','LeftUpperLeg','LeftLowerLeg','LeftFoot','RightUpperLeg','RightLowerLeg','RightFoot'] as const){const o=rig.parts[part];if(o)body.union(new THREE.Box3().setFromObject(o));}
  const clear=body.min.z-new THREE.Box3().setFromObject(truck).max.z;
  if(clear<.12){root.position.z+=.12-clear;root.updateWorldMatrix(true,true);}
  const after=new THREE.Box3();for(const part of ['Head','UpperTorso','LowerTorso','LeftUpperLeg','LeftLowerLeg','LeftFoot','RightUpperLeg','RightLowerLeg','RightFoot'] as const){const o=rig.parts[part];if(o)after.union(new THREE.Box3().setFromObject(o));}
  const actualClear=after.min.z-new THREE.Box3().setFromObject(truck).max.z;root.userData.deliveryClearance=actualClear;
  const l=rig.jointPosition('LeftFoot'),r=rig.jointPosition('RightFoot');if(root.userData.contact){root.userData.contact.x=(l.x+r.x)/2;root.userData.contact.z=(l.z+r.z)/2;}
  console.log('[town-courier-clearance]',actualClear);};
 const trip=group('s02d');for(const q of tripSteps)b(trip,q.w,q.h,q.d,'#a5a4a0',q.x,q.h/2,q.z);const falling=cake();add(trip,falling);
 // Measured actual f1781 (last native frame before cue .36) prop origin
 // from run52431857240/artifact18107388688. Detach at the real release,
 // never track the subsequent surprised arm pose.
 const cakeRelease=V(-2.081806462797318,3.2852995782263594,.17905548449437025);
 falling.rotation.z=-1.21;falling.updateWorldMatrix(true,true);
 const cakeRestY=-new THREE.Box3().setFromObject(falling).min.y,cakeImpactClearance=cakeRestY+new THREE.Box3().setFromObject(falling,true).min.y;falling.rotation.z=0;
 motion.s02d=(p,t,c)=>{const hand=c.baker.rig.jointPosition('RightHand');
  if(t<=.36){falling.position.copy(hand).add(V(0,.15,.9));falling.rotation.z=0;}
  else{const u=Math.max(0,Math.min(1,(t-.36)/.63)),dest=V(1.25,cakeRestY,2.6),v=cakeRelease.clone().lerp(dest,u);v.y=cakeRelease.y+(cakeRestY-cakeRelease.y)*u*u;falling.position.copy(v);falling.rotation.z=-1.21*u;
   if(t>.99){const settle=S((t-.99)/.28);falling.rotation.z=-1.21+(-2.0344439020197367+1.21)*settle;falling.position.y=0;falling.updateWorldMatrix(true,true);falling.position.y=-new THREE.Box3().setFromObject(falling,true).min.y+.025*settle+cakeImpactClearance*(1-settle);}
  }
 };
 const blame=group('s03');add(blame,sign('TIN NGÀY MAI',['CẬU BÉ','GÂY NGẬP'],'flood',3.1,4.1),-2.5,3.0,1.2);b(blame,3.25,.18,.42,'#7e6550',-2.5,.92,1.1);b(blame,.25,.83,.28,'#7e6550',-2.5,.43,1.1);b(blame,1.1,.14,.75,'#7e6550',-2.5,.07,1.1);
 const sand=group('s03b');for(let j=0;j<2;j++)for(let i=0;i<4;i++){const o=shape(new THREE.SphereGeometry(1,20,12),'#bca17b');o.scale.set(.86,.34,.49);add(sand,o,-3+i*1.57+(j%2)*.45,.33+j*.60,-.15);o.rotation.y=.1*Math.sin(i+j);}
 const water=group('s03c');desk(water,0,-.5);const bottle=shape(new THREE.CylinderGeometry(.27,.32,1.02,18),'#83b9d0');add(water,bottle,0,2.74,.2);b(water,.35,.15,.35,'#2b76a2',0,3.30,.2);
 const edit=group('s04');desk(edit,0,0);add(edit,sign('TÒA SOẠN',['ĐỔI TIN?'],'plain',2.8,2.6),-.2,6.1,-1.7);for(const x of [-1.25,.85]){b(edit,.20,4.95,.22,'#795d49',x,2.47,-1.82);b(edit,.64,.14,.66,'#795d49',x,.07,-1.82);}
 const press=group('s04b');desk(press,0,0);b(press,3.6,2.5,.42,'#526474',0,3.45,-.51);const rollers:THREE.Object3D[]=[];for(let j=0;j<2;j++){const o=shape(new THREE.CylinderGeometry(.42,.42,3.1,24),'#95a6ae');o.rotation.z=Math.PI/2;rollers.push(add(press,o,0,3.10+j*.87,-.05));}const slip=add(press,sign('TIN NGÀY MAI',['5 GIỜ'],'plain',2.4,2.7),0,2.82,.6);add(press,sign('ĐỒNG HỒ',['05:00'],'plain',2.2,2),0,5.6,-.38);motion.s04b=p=>{slip.position.y=3.92-1.12*S(p);rollers.forEach(o=>o.rotation.x=p*21);};
 const archive=group('s04c');desk(archive,0,0);for(let i=0;i<5;i++)b(archive,3.4-i*.08,.09,1.14,'#ddcba4',0,2.34+i*.092,.04);add(archive,sign('LƯU TRỮ',['50 NĂM'],'plain',2.7,2.4),0,4.4,-1.4);
 const ticket=group('s05');desk(ticket,-2.25,-.6);add(ticket,sign('VÉ XE',['SA MẠC'],'plain',2.3,2.6),-2.25,3.65,-.2);const handTicket=sign('VÉ',['SA MẠC'],'plain',.65,.82);add(ticket,handTicket);motion.s05=(p,t,c)=>{handTicket.position.copy(c.hero.rig.jointPosition('RightHand')).add(V(0,.33,.38));};
 const stall=group('s05b');const coach=bus(stall);add(stall,sign('RỜI THỊ TRẤN',['TẠM BIỆT'],'plain',3.3,2.5),-3.3,5.4,-2);for(const x of [-4.4,-2.2]){b(stall,.18,4.3,.18,'#617181',x,2.15,-2.08);b(stall,.6,.14,.6,'#617181',x,.07,-2.08);}motion.s05b=(p,t)=>{coach.position.z=-7+4*S(t/2.04);};
 const push=group('s05c');const coach2=bus(push);coach2.position.set(0,0,-.6);
 // Story-specific push rail on the ORIGINAL Kenney delivery model, supported
 // by two brackets raycast into actual cab body. No substitute vehicle.
 coach2.updateWorldMatrix(true,true);
 const stock=new THREE.Box3().setFromObject(coach2),stockMeshes:THREE.Object3D[]=[];
 coach2.traverseVisible((o:any)=>{if(o.isMesh)stockMeshes.push(o)});
 const pushY=2.75,railZ=stock.max.z-coach2.position.z+.16;
 const gripRail=b(coach2,2.36,.24,.24,'#8d9ca7',0,pushY,railZ);gripRail.name='Coach native-mounted push rail';
 const mountRay=new THREE.Raycaster();
 for(const x of [-.82,.82]){
  mountRay.set(V(x,pushY,stock.max.z+1),V(0,0,-1));
  const hit=mountRay.intersectObjects(stockMeshes,false)[0];
  if(hit){const inset=hit.point.z-coach2.position.z-.055,L=railZ-inset;const bracket=b(coach2,.18,.19,L,'#65717a',x,pushY,(railZ+inset)/2);bracket.name='Coach rail bracket';console.log('[town-rail-mount]',x,hit.object.name,'length',L,'body-hit',JSON.stringify(hit.point.toArray()));}
  else console.log('[town-rail-mount]',x,'NO_MOUNT');
 }
 motion.s05c=(p,t,c)=>{
  coach2.position.z=-.6-.9*S(p);coach2.updateWorldMatrix(true,true);const bounds=new THREE.Box3().setFromObject(coach2),mid=bounds.getCenter(V(0,0,0));const meshes:THREE.Object3D[]=[];coach2.traverseVisible((o:any)=>{if(o.isMesh)meshes.push(o)});
  for(let j=0;j<2;j++){
   const who=c.crowd[j],rig=who.rig,root=rig.object;const rear=j===0,axis=rear?V(0,0,1):V(-1,0,0),tangent=rear?V(1,0,0):V(0,0,1);
   const yaw=rear?Math.PI:Math.PI/2,seed=rear?V(mid.x,2.75,bounds.max.z+1):V(bounds.min.x-1,2.75,mid.z);
   const saved=Object.values(rig.bones).filter((o:any)=>o?.quaternion).map((o:any)=>[o,o.quaternion.clone()] as const),ray=new THREE.Raycaster();
   type Option={targets:THREE.Intersection[],mark:THREE.Vector3,gaps:number[],clearance:number,score:number};
   let best:Option|undefined;
   const reset=(mark:THREE.Vector3)=>{for(const [bone,q] of saved)bone.quaternion.copy(q);root.position.x=mark.x;root.position.z=mark.z;root.rotation.y=yaw;root.updateWorldMatrix(true,true);};
   const solve=(targets:THREE.Intersection[],mark:THREE.Vector3)=>{
    reset(mark);const sides=['Right','Left'] as const;const gaps=sides.map((side,k)=>reachHand(rig,side,targets[k].point,{contact:V(0,.15,0),followForearm:true}));
    root.updateWorldMatrix(true,true);const body=new THREE.Box3();
    for(const part of ['Head','UpperTorso','LowerTorso','LeftUpperLeg','LeftLowerLeg','LeftFoot','RightUpperLeg','RightLowerLeg','RightFoot'] as const){const o=rig.parts[part];if(o)body.union(new THREE.Box3().setFromObject(o));}
    // A pusher's non-arm volume must stay entirely outside the vehicle's outer
    // extent along its approach axis, including tires and bumper; hands alone touch.
    const clearance=body.isEmpty()?-999:rear?body.min.z-bounds.max.z:bounds.min.x-body.max.x;
    return {gaps,clearance};
   };
   for(const y of [2.45,2.75,3.05])for(const spacing of [.45,.62,.76]){
    const hits:THREE.Intersection[]=[];for(const side of [1,-1]){const from=seed.clone().addScaledVector(tangent,spacing*side);from.y=y;ray.set(from,axis.clone().negate());const hit=ray.intersectObjects(meshes,false)[0];if(hit)hits.push(hit);}
    if(hits.length!==2)continue;const center=hits[0].point.clone().add(hits[1].point).multiplyScalar(.5);
    // At yaw PI the right hand lies on +X; at +PI/2 the right lies +Z.
    for(const distance of (rear?[1.12,1.27,1.42,1.58,1.78,1.98]:[1.12,1.27,1.42,1.58,1.78]))for(const shift of [-.18,0,.18]){
     const mark=center.clone().addScaledVector(axis,distance).addScaledVector(tangent,shift),{gaps,clearance}=solve(hits,mark),score=Math.max(...gaps)+.18*(gaps[0]+gaps[1])+15*Math.max(0,.08-clearance);
     if(!best||score<best.score)best={targets:hits,mark,gaps,clearance,score};
     if(Math.max(...gaps)<.02&&clearance>=.08)break;
    }
   }
   if(best){const {gaps,clearance}=solve(best.targets,best.mark);
    // Record actual post-IK relocated stance anchor and hand constraints for
    // native motionSample; does not move the approved pose.
    const l=rig.jointPosition('LeftFoot'),r=rig.jointPosition('RightFoot');
    if(root.userData.contact){root.userData.contact.x=(l.x+r.x)/2;root.userData.contact.z=(l.z+r.z)/2;}
    for(let k=0;k<2;k++){contacts.push({who:who.name,side:k===0?'Right':'Left',target:best.targets[k].point.clone(),contact:V(0,.15,0),tolerance:.20});console.log('[town-coach-grip]',who.name,k===0?'Right':'Left',gaps[k],best.targets[k].object.name,'clearance',clearance,'target',JSON.stringify(best.targets[k].point.toArray()),'mark',JSON.stringify(best.mark.toArray()));}
   }
   else console.log('[town-coach-grip]',who.name,'NO_SURFACE');
  }
 };
 const gate=group('s06');b(gate,9,.22,.3,'#e7b160',0,6.03,-.7);for(const x of [-4.4,4.4]){b(gate,.33,6.3,.33,'#ae5a4d',x,3.15,-.7);b(gate,.69,.15,.69,'#ae5a4d',x,.075,-.7);}add(gate,sign('LỄ HỘI',['KHÔNG','PHẬN SỰ'],'plain',2.7,2.3),0,6.15,-.6);
 const climb=group('s06b');wall(climb,0,-.2,12,4.2);for(const q of climbSteps){const o=b(climb,q.w,q.h,q.d,'#9da4a9',q.x,q.h/2,q.z);o.name='Wall stair foothold';}
 function festival(id:string){
  const g=group(id);b(g,12,.55,5,'#77564c',0,.275,-3.0);for(let j=0;j<2;j++)b(g,.32,6,.32,'#c18454',-5.7+j*11.4,3,-5.1);b(g,12,.25,.22,'#c18454',0,5.6,-5.1);for(let j=0;j<9;j++){const flag=shape(new THREE.ConeGeometry(.42,.95,3),['#e9bb57','#b84f55','#6cb9ca'][j%3]);flag.rotation.z=Math.PI;add(g,flag,-5+j*1.25,5.1,-4.95);}return g;
 }
 festival('s06c');
 const flame=(g:THREE.Group,x:number,y:number,z:number)=>{const f=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.ConeGeometry(.31-i*.075,1.1+i*.03,12),new THREE.MeshStandardMaterial({color:i===1?'#ffe286':'#ff6835',emissive:i===1?'#ff8b15':'#d92409',emissiveIntensity:2.2,transparent:true,opacity:.9}));m.position.set(i*.1,.35+i*.09,0);m.rotation.z=(i-1)*.18;f.add(m)}const l=new THREE.PointLight('#ff8939',80,7);f.add(l);const halo=glow('#ff802d',2.15,.73);halo.position.y=.62;f.add(halo);add(g,f,x,y,z);return f};
 const drop=festival('s07');const torch=new THREE.Group();
 const torchShaft=b(torch,.23,1.62,.24,'#76533a',0,0,0),torchCap=b(torch,.31,.28,.32,'#d4ac65',0,-.66,0);flame(torch,0,.85,0);
 // Derive resting height from the actual solid shaft + cap, NOT the
 // transparent flame halo. Target is open plaza z3.2 (outside the stage).
 torch.rotation.z=-2.10;torch.updateWorldMatrix(true,true);
 const solidTorchBox=()=>new THREE.Box3().setFromObject(torchShaft).union(new THREE.Box3().setFromObject(torchCap));
 const preciseTorchBox=()=>new THREE.Box3().setFromObject(torchShaft,true).union(new THREE.Box3().setFromObject(torchCap,true));
 const torchRestY=-solidTorchBox().min.y,torchImpactClearance=torchRestY+preciseTorchBox().min.y;torch.rotation.z=0;
 const torchRelease=V(397.9405081324938,4.710994878612616,-1.0859962028102645).sub(origin('s07'));
 add(drop,torch,0,5,-.7);
 motion.s07=(p,t,c)=>{const hand=c.crowd[0].rig.jointPosition('RightHand').sub(origin('s07'));
  if(t<=1.56){torch.position.copy(hand);torch.rotation.z=0;}
  else{const u=Math.max(0,Math.min(1,(t-1.56)/.69)),dest=V(-2.8,torchRestY,3.2),v=torchRelease.clone().lerp(dest,u);v.y=torchRelease.y+(torchRestY-torchRelease.y)*u*u;torch.position.copy(v);torch.rotation.z=-2.10*u;
   if(t>2.25){const settle=S((t-2.25)/.24);torch.rotation.z=-2.10+(-1.6007611269144455+2.10)*settle;torch.position.y=0;torch.updateWorldMatrix(true,true);torch.position.y=-preciseTorchBox().min.y+.02*settle+torchImpactClearance*(1-settle);}
  }
 };
 const fire=festival('s07b');const flames=[-4,-2,1,4].map((x,i)=>flame(fire,x,.58,3.0));const sparks=flames.map((f,i)=>{const burst=particleBurst({count:35,seed:818+i,colors:['#ffac55','#ffe1a0'],size:.10,life:1.4,speed:1.5,up:4,spread:.4,acceleration:V(0,-2,0)});f.add(burst.root);return burst});motion.s07b=(p,t)=>flames.forEach((f,i)=>{f.scale.setScalar((1.50+.18*i)*(.9+.12*Math.sin(8*t+i)));sparks[i].update((t+i*.21)%1.4);});
 const dam=group('s07c');wall(dam,0,-1,16,4.9);const valve=wheel();add(dam,valve,-1.2,3.12,.1);const hiddenLake=river(16,8);add(dam,hiddenLake.o,0,3.48,-5.7);motion.s07c=(p,t)=>{hiddenLake.o.visible=t>=4.78;hiddenLake.pose(t)};
 const turn=group('s08');wall(turn,0,-1,12,4.9);const wheel2=wheel();add(turn,wheel2,-1.4,3.12,.1);b(turn,.27,.27,1.1,'#656f7d',-1.4,3.12,-.38);motion.s08=(p,t)=>{wheel2.rotation.z=-2.6*S((t-1.2)/1.1);};
 const flood=festival('s08b');const fl=[-3,-1,2].map(x=>flame(flood,x,.55,-1.5));const surf=river(19,20);add(flood,surf.o,0,.38,-5);surf.o.scale.z=.1;motion.s08b=(p,t)=>{surf.o.scale.z=.10+.9*S((t-.39)/1.4);surf.o.position.z=-5+4*S((t-.39)/1.4);surf.pose(t);fl.forEach((o,i)=>{const a=1-S((t-1.5-i*.12)/.66);o.visible=a>.0015;o.scale.setScalar(Math.max(.001,2*a));o.traverse((v:any)=>{if(v.isPointLight)v.intensity=80*a;});});};
 const rescue=festival('s08c');const still=river(19,20);add(rescue,still.o,0,.35,0);motion.s08c=(p,t)=>still.pose(t);
 const thanks=group('s08d');add(thanks,sign('TIN NGÀY MAI',['CẬU BÉ','GÂY NGẬP'],'flood',2.75,3.7),-2.6,3,1.0);b(thanks,2.95,.18,.45,'#835d44',-2.6,1.1,.9);b(thanks,.27,1.0,.28,'#835d44',-2.6,.5,.9);b(thanks,1.12,.14,.74,'#835d44',-2.6,.07,.9);
 for(const [id,g] of Object.entries(by)){g.position.copy(origin(id));g.visible=false;root.add(g);}
 function update(id:string,p:number,t:number,cast:Cast){contacts.length=0;for(const [key,g] of Object.entries(by))g.visible=key===id;motion[id]?.(p,t,cast);}
 function audit(id:string,camera:THREE.Camera,cast:Cast){
  if(id!=='s05c'&&id!=='s08')return;
  root.updateWorldMatrix(true,true);camera.updateMatrixWorld(true);
  const obj=id==='s05c'?coach2:wheel2,box=new THREE.Box3().setFromObject(obj),proj:THREE.Vector3[]=[];
  for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z])proj.push(V(x,y,z).project(camera));
  const screen={x:[Math.min(...proj.map(p=>p.x)),Math.max(...proj.map(p=>p.x))],y:[Math.min(...proj.map(p=>p.y)),Math.max(...proj.map(p=>p.y))]};
  let rimVisible=0,rimInFrame=0;if(id==='s08'){
   const meshes:THREE.Object3D[]=[];cast.hero.rig.object.traverseVisible((o:any)=>{if(o.isMesh)meshes.push(o)});
   const from=camera.getWorldPosition(V(0,0,0)),ray=new THREE.Raycaster();
   for(let i=0;i<32;i++){const a=i*Math.PI/16,point=wheel2.localToWorld(V(1.15*Math.cos(a),1.15*Math.sin(a),.12)),q=point.clone().project(camera),d=point.clone().sub(from);ray.set(from,d.clone().normalize());ray.far=d.length()-.025;if(Math.abs(q.x)<1&&Math.abs(q.y)<1){rimInFrame++;if(!ray.intersectObjects(meshes,false).length)rimVisible++;}}
  }
  let heroScreen:any=null,heroVisible=0,heroSamples=0;
  if(id==='s05c'){
   const hb=new THREE.Box3().setFromObject(cast.hero.rig.object),hq:THREE.Vector3[]=[];
   for(const x of [hb.min.x,hb.max.x])for(const y of [hb.min.y,hb.max.y])for(const z of [hb.min.z,hb.max.z])hq.push(V(x,y,z).project(camera));
   heroScreen={x:[Math.min(...hq.map(p=>p.x)),Math.max(...hq.map(p=>p.x))],y:[Math.min(...hq.map(p=>p.y)),Math.max(...hq.map(p=>p.y))]};
   const others:THREE.Object3D[]=[];coach2.traverseVisible((o:any)=>{if(o.isMesh)others.push(o)});for(const q of cast.all)if(q!==cast.hero&&q.rig.object.visible)q.rig.object.traverseVisible((o:any)=>{if(o.isMesh)others.push(o)});
   const from=camera.getWorldPosition(V(0,0,0)),ray=new THREE.Raycaster();
   for(const part of ['Head','UpperTorso','LowerTorso','LeftFoot','RightFoot'] as const){
    const o=cast.hero.rig.parts[part];if(!o)continue;const b=new THREE.Box3().setFromObject(o),pt=b.getCenter(V(0,0,0)),pp=pt.clone().project(camera),d=pt.sub(from);heroSamples++;ray.set(from,d.clone().normalize());ray.far=d.length()-.025;if(Math.abs(pp.x)<1&&Math.abs(pp.y)<1&&!ray.intersectObjects(others,false).length)heroVisible++;
   }
  }
  const receipt={id,screen,rimVisible,rimInFrame,heroScreen,heroVisible,heroSamples};console.log('[town-prop-framing] '+JSON.stringify(receipt));return receipt;
 }
 function handPoint(rig:any,side:string,contact:THREE.Vector3){
  // Exactly the native motionSample's R15 local contact -> world transform.
  const name=side+'Hand',joint=rig.body.bind.find((j:any)=>j.name===name),bone=rig.bones[name];
  const rest=contact.clone().add(V(0,0,0).fromArray(rig.partCFrame(name).pos));
  const q=new THREE.Quaternion().setFromRotationMatrix(cframeToMatrix(joint));const offset=rest.sub(V(0,0,0).fromArray(joint.pos)).applyQuaternion(q.invert());
  bone.updateWorldMatrix(true,false);return offset.applyMatrix4(bone.matrixWorld);
 }
 const boxRecord=(o:THREE.Object3D)=>{const box=new THREE.Box3().setFromObject(o);return {pos:o.getWorldPosition(V(0,0,0)).toArray(),min:box.min.toArray(),max:box.max.toArray()}};
 function actualGround(root:THREE.Object3D,x:number,z:number){
  const meshes:THREE.Object3D[]=[];root.traverseVisible((o:any)=>{if(o.isMesh){let ok=true;for(let p=o;p;p=p.parent)if(p.userData.noCollide){ok=false;break;}if(ok)meshes.push(o)}});
  const ray=new THREE.Raycaster(V(x,1.20,z),V(0,-1,0),0,8);
  for(const h of ray.intersectObjects(meshes,false)){
   const n=h.face?.normal.clone().transformDirection(h.object.matrixWorld);if(n&&n.y<.4)continue;
   return {y:h.point.y,name:h.object.name};
  }
  return null;
 }
 function cueState(id:string,p:number,t:number,cast:Cast,worldRoot:THREE.Object3D){
  const state:any={local:t,progress:p};
  if(id==='s02d'){
   falling.updateWorldMatrix(true,true);
   const hand=handPoint(cast.baker.rig,'Right',V(0,.15,0)),bb=new THREE.Box3().setFromObject(falling);
   const ground=actualGround(worldRoot,1.25,2.6);state.cake={...boxRecord(falling),phase:Math.max(0,Math.min(1,(t-.36)/.63)),hand:hand.toArray(),handBoxDistance:bb.distanceToPoint(hand),release:cakeRelease.toArray(),ground,floorGap:ground?bb.min.y-ground.y:null,preciseFloorGap:ground?new THREE.Box3().setFromObject(falling,true).min.y-ground.y:null,settle:S((t-.99)/.28),rotationZ:falling.rotation.z,supportGaps:ground?[[0,1],[4,5]].map(ids=>Math.min(...ids.map(i=>new THREE.Box3().setFromObject(falling.children[i],true).min.y))-ground.y):[]};
  }
  if(id==='s02c')state.courier={actualClearance:cast.crowd[0].rig.object.userData.deliveryClearance,delivery:boxRecord(truck)};
  if(id==='s05c')state.coach={...boxRecord(coach2),contacts:contacts.map(c=>{const actor=cast.all.find(q=>q.name===c.who)!;const point=handPoint(actor.rig,c.side,c.contact);return {who:c.who,side:c.side,gap:point.distanceTo(c.target),actual:point.toArray(),target:c.target.toArray()}})};
  if(id==='s06b'){
   const r=cast.hero.rig,floor=actualStepGround(origin(id),climbSteps),plants=r.object.userData.contact?.plants??[];
   const feet=['LeftFoot','RightFoot'].map(name=>{const rec=boxRecord((r.parts as any)[name]),x=(rec.min[0]+rec.max[0])/2,z=(rec.min[2]+rec.max[2])/2;return {name,...rec,planted:plants.some((q:any)=>q.joint===name),actualFloor:floor(x,z),gap:rec.min[1]-floor(x,z)}});
   state.climb={rootY:r.object.position.y,actualStanceGround:r.object.userData.contact?.ground,feet};
  }
  if(id==='s07'){torch.updateWorldMatrix(true,true);const hand=handPoint(cast.crowd[0].rig,'Right',V(0,.15,0)),bb=solidTorchBox(),ground=actualGround(worldRoot,origin('s07').x-2.8,3.2);state.torch={pos:torch.getWorldPosition(V(0,0,0)).toArray(),min:bb.min.toArray(),max:bb.max.toArray(),phase:Math.max(0,Math.min(1,(t-1.56)/.69)),hand:hand.toArray(),handBoxDistance:bb.distanceToPoint(hand),release:torchRelease.clone().add(origin('s07')).toArray(),ground,floorGap:ground?bb.min.y-ground.y:null,preciseFloorGap:ground?preciseTorchBox().min.y-ground.y:null,settle:S((t-2.25)/.24),rotationZ:torch.rotation.z,supportGaps:ground?[torchShaft,torchCap].map(o=>new THREE.Box3().setFromObject(o,true).min.y-ground.y):[]}}
  if(id==='s07c')state.reveal={lakeVisible:hiddenLake.o.visible,expected:t>=4.78,water:boxRecord(hiddenLake.o)};
  if(id==='s08'){
   const center=wheel2.getWorldPosition(V(0,0,0)),plan=cast.hero.rig.object.userData.valveQA;
   state.valve={center:center.toArray(),rotation:wheel2.rotation.z,actorRoot:cast.hero.rig.object.position.toArray(),actorYaw:cast.hero.rig.object.rotation.y,contacts:(plan??[]).map((c:any)=>{const target=V(0,0,0).fromArray(c.target),actual=handPoint(cast.hero.rig,c.side,V(0,.15,0)),v=actual.clone().sub(center);return {...c,actual:actual.toArray(),actualAngle:Math.atan2(v.y,v.x),radialGap:Math.abs(Math.hypot(v.x,v.y)-1.15),gap:actual.distanceTo(target)}})};
  }
  if(id==='s08b')state.flood={water:boxRecord(surf.o),waterScaleZ:surf.o.scale.z,flames:fl.map(o=>{const lights:number[]=[];o.traverse((v:any)=>{if(v.isPointLight)lights.push(v.intensity)});return {scale:o.scale.x,visible:o.visible,intensity:Math.max(0,...lights)}})};
  return state;
 }
 return {root,update,audit,contacts,cueState,dispose:()=>root.traverse((o:any)=>{if(o.isMesh)o.geometry.dispose()})}
}
export function townPerform(shot:Shot,local:number,p:number,cast:Cast,audit:boolean){
 const base=origin(shot.id),id=shot.id,focus=base.clone().add(V(0,3,0)),hero=cast.hero,baker=cast.baker,mayor=cast.pros[0],c=cast.crowd;
 const grips:any[]=[];
 for(const q of cast.all){q.rig.object.visible=false;q.tag.visible=false;if(q.laptop)q.laptop.visible=false;}
 cast.winner.visible=false;
 function put(q:Person,x:number,z:number,rot:number,expr='neutral',clip:any=C.idle,weight=1,height=0,distance?:number,walking?:WalkPath){
  q.rig.object.visible=true;q.rig.object.position.copy(base).add(V(x,0,z));q.rig.object.rotation.set(0,rot,0);
  poseAt(q.rig,[{clip:C.idle},{clip,weight,...(distance!=null?{timePosition:C.steps.layer(q.rig,distance).timePosition}: {})}],local);
  showExpression(q,expr);groundRig(q.rig,height,FEET,{preserveLift:clip===C.cheer});actingBeat(q.rig,local,{seed:seedOf(q.name),clock:local,breath:.58,stance:.48,arms:clip===C.idle});
  if(distance!=null)C.steps.plant(q.rig,distance,{audit,ground:height,sway:.025,...walking});
  for(const u of (q.loose??[]))u(local,{cycles:distance==null?undefined:distance/3,wind:.23});
 }
 const look=(a:Person,b:Person)=>lookAt(a.rig,h(b),{weight:.65,body:.16});
 const turn=()=>.17*Math.sin(local*1.5);
 switch(id){
 case 's01':put(hero,1.4,0,-.30,'neutral',C.lookUp,.18);lookAt(hero.rig,base.clone().add(V(-2.4,3.6,1.25)),{weight:.58});break;
 case 's01b':for(let i=0;i<3;i++){const x=-4.25+i*4.25,z0=-i*1.35,d=2.2*p;put(c[i],x,z0+d,0,'happy',C.walk,.75,0,d,{path:q=>({pos:base.clone().add(V(x,0,z0+q)),heading:0}),ground:0,sway:.025});}break;
 case 's01c':put(hero,2.2,0,-.38,'knowing',C.shrug,.72);break;
 case 's02b':put(baker,1.2,-2.4,.12,'scared',C.slump,.70);break;
 case 's02c':put(baker,2.4,1.7,-.45,'surprised',C.disbelief,.7);put(c[0],-2.5,3.15,.35,'neutral',C.handOver,.55);look(baker,c[0]);break;
 case 's02d':{const x=-.1,z0=-1.7,d=2.8*S(p),floor=actualStepGround(base,tripSteps);put(baker,x,z0+d,0,local>.36?'gasp':'neutral',local>.36?C.gasp:C.walk,.9,floor(base.x+x,base.z+z0+d),d,{path:q=>({pos:base.clone().add(V(x,0,z0+Math.max(-.5,Math.min(3.1,q)))),heading:0}),ground:floor,sway:.025,ankleRoll:true});if(local>.36){baker.rig.nudgeJoint('UpperTorso',-.52*S((local-.36)/.63),0,-.24*S((local-.36)/.63));}}break;
 case 's03':put(hero,1.25,0,-.24,'sad',C.slump,.55);lookAt(hero.rig,base.clone().add(V(-2.5,3.45,1.2)),{weight:.55});break;
 case 's03b':put(c[0],-2.9,-1.1,.24,'nervous',C.type,.83);put(c[1],2.5,-.75,-.23,'sad',C.disbelief,.5);break;
 case 's03c':put(hero,-2.50,1.60,.48,'sad',C.slump,.80);put(c[0],2.15,-1.4,-.25,'angry',C.shrug,.77);look(hero,c[0]);look(c[0],hero);break;
 case 's04':put(hero,-2.4,1.7,.46,'sad',C.handOver,.58);put(c[0],2.1,-1.4,-.25,'sad',C.shrug,.70);c[0].rig.nudgeJoint('Neck',0,.24*Math.sin(local*6),0);look(hero,c[0]);break;
 case 's04b':put(c[0],2.7,-.8,-.35,'neutral',C.point,.85);break;
 case 's04c':put(hero,-2.2,1.1,.4,'sad',C.slump,.5);put(c[0],1.7,-1.4,-.3,'serious',C.point,.75);break;
 case 's05':put(hero,1.5,.35,-.28,'nervous',C.disbelief,.65);break;
 case 's05b':put(hero,3.4,2.7,-.28,'surprised',C.gasp,.55);break;
 case 's05c':put(c[0],0,3.0-.9*S(p),Math.PI,'determined',C.aim,.8);put(c[1],-3.7,-.5,Math.PI/2,'determined',C.aim,.8);put(c[2],2.8,-2.0,-1.25,'determined',C.aim,.55);put(hero,-4.15,-5.05,.72,'sad',C.slump,.85);break;
 case 's06':put(hero,-2.3,1.55,.40,'sad',C.slump,.75);put(mayor,2.25,.2,-.45,'angry',C.shrug,.85);look(hero,mayor);look(mayor,hero);break;
 case 's06b':{const x=-1.35,z0=6.55,d=5.60*S(p),floor=actualStepGround(base,climbSteps);put(hero,x,z0-d,Math.PI,'determined',C.aim,.65,floor(base.x+x,base.z+z0-d),d,{path:q=>({pos:base.clone().add(V(x,0,z0-Math.max(-.20,Math.min(5.6,q)))),heading:Math.PI}),ground:floor,sway:.025,ankleRoll:true});if(audit)for(const f of ['LeftFoot','RightFoot']){const o=hero.rig.parts[f];if(o){o.updateWorldMatrix(true,true);const bb=new THREE.Box3().setFromObject(o),c=bb.getCenter(V(0,0,0));console.log('[town-foot]',id,f,'height-gap',bb.min.y-floor(c.x,c.z))}}}break;
 case 's06c':for(let i=0;i<5;i++)put(c[i],-4.4+i*2.2,-2.4+(i%2)*.8,.1+turn(),'happy',C.cheer,.8,.55);break;
 case 's07':put(c[0],0,-1.7,.0,p>.3?'gasp':'happy',p>.3?C.gasp:C.cheer,.85,.55);put(c[1],3,-1.8,-.25,'surprised',C.gasp,.8,.55);break;
 case 's07b':for(let i=0;i<4;i++)put(c[i],-4.0+i*2.6,1.2+(i%2),.4-.2*i,'scared',C.panic,.95);break;
 case 's07c':put(hero,1.2,.5,-.5,'surprised',C.lookUp,.55);break;
 case 's08':{
   const q=2.6*S((local-1.2)/1.1),center=base.clone().add(V(-1.4,3.12,.1));
   const sides=['Right','Left'] as const,contact=V(0,.15,0);
   // Side-on operating position; each grip follows a material point during
   // contact, with staggered regrips returning the hand to the left sector.
   const targets=sides.map(side=>{
    const windows=side==='Left'?[[.50,.78,.78],[1.22,1.50,.72],[1.94,2.22,.72]]:[[.78,1.12,.95],[1.50,1.90,1.00]];
    let phase=-q,acc=0,lift=0,attached=true;
    for(const [start,end,offset] of windows){
     if(q>=end){acc+=offset;continue}
     if(q>=start){const u=S((q-start)/(end-start));phase=-start+acc+((-q+acc+offset)-(-start+acc))*u;attached=false;lift=.25*Math.sin(Math.PI*u)}
     else phase=-q+acc;break;
    }
    if(attached)phase=-q+acc;
    const theta=Math.PI+(side==='Left'?-.38:.55)+phase;
    return {target:center.clone().add(V(1.15*Math.cos(theta),1.15*Math.sin(theta),.115+lift)),attached,theta};
   });
   type Mark={x:number,z:number,yaw:number,gaps:number[],visible:number,score:number};
   let best:Mark|undefined;
   const cam=base.clone().add(V(6.6,6.5,15)),ray=new THREE.Raycaster();
   const solve=(x:number,z:number,yaw:number)=>{
    put(hero,x,z,yaw,'determined',C.aim,.75);
    const gaps=sides.map((side,k)=>reachHand(hero.rig,side,targets[k].target,{contact,followForearm:true}));
    hero.rig.object.updateWorldMatrix(true,true);const meshes:THREE.Object3D[]=[];hero.rig.object.traverseVisible((o:any)=>{if(o.isMesh)meshes.push(o)});
    let visible=0;for(let i=0;i<32;i++){const a=i*Math.PI/16,point=center.clone().add(V(1.15*Math.cos(a),1.15*Math.sin(a),.12)),d=point.sub(cam);ray.set(cam,d.clone().normalize());ray.far=d.length()-.025;if(!ray.intersectObjects(meshes,false).length)visible++;}
    return {gaps,visible};
   };
   // Keep a single real stance at the proven visible side mark across the
   // entire turn. No switching between independently fit actor root marks.
   {const x=-3.20,z=1.0,yaw=2.25,{gaps,visible}=solve(x,z,yaw);best={x,z,yaw,gaps,visible,score:Math.max(...gaps)};}
   if(best){const {gaps,visible}=solve(best.x,best.z,best.yaw);hero.rig.object.userData.valveQA=targets.map((c,k)=>({side:sides[k],target:c.target.toArray(),theta:c.theta,attached:c.attached}));for(let k=0;k<2;k++){if(targets[k].attached)grips.push({who:hero.name,side:sides[k],target:targets[k].target,contact,tolerance:.20});if(audit)console.log('[town-grip]',id,sides[k],gaps[k],'mark',best.x,best.z,best.yaw,'rim-visible',visible,'attached',targets[k].attached,'theta',targets[k].theta,'spin',q,'target',JSON.stringify(targets[k].target.toArray()));}}
 }break;
 case 's08b':for(let i=0;i<3;i++)put(c[i],-3+i*3,1.9+(i%2),.12,p>.65?'surprised':'scared',C.gasp,.65,.10);break;
 case 's08c':for(let i=0;i<4;i++)put(c[i],-3.6+i*2.4,-.4+(i%2),.1,'happy',C.lookUp,.75,.10);break;
 case 's08d':put(hero,.65,.35,.17,'happy',C.idle,.6);put(mayor,3.65,-.55,-.25,'happy',C.shrug,.52);look(mayor,hero);break;
 }
 return {focus,grips};
}
export function townCamera(shot:Shot,p:number,local:number,cast:Cast):Cam{
 const O=origin(shot.id),id=shot.id;let from=V(0,4.4,13.4),target=V(0,3.0,0),fov=47;
 const set=(pos:THREE.Vector3,aim:THREE.Vector3,f=47)=>{from=pos;target=aim;fov=f};
 switch(id){
 case 's01':case 's03':set(V(-.25,4.65,16.9),V(-.85,3.18,.1),45);break;
 case 's08d':set(V(-.7,5.05,23.0),V(-.65,3.3,.1),46);break;
 case 's01b':set(V(.9,7.15,23.6),V(0,4.0,-.5),48);break;
 case 's02d':set(V(2.85,5.15,13.5),V(.2,2.7,.25),48);break;
 case 's02b':set(V(-.6,5.25,19.2),V(0,3.5,-.5),45);break;
 case 's02c':case 's05b':set(V(9.5,6.9,20.5),V(-.5,3.3,-1),43);break;
 case 's05c':set(V(-25.5,11.2,10.2),V(-.8,2.9,-1.7),55);break;
 case 's04c':set(V(1.2,5.0,14.9),V(0,3.2,0),46);break;
 case 's03c':set(V(.5,5,17.7),V(0,3.2,0),46);break;
 case 's04':set(V(.8,5.6,18.9),V(0,3.7,0),46);break;
 case 's05':set(V(-.2,4.65,16.8),V(-.8,3.18,0),45);break;
 case 's04b':set(V(.55,5.4,11.7),V(0,3.9,0),45);break;
 case 's06':set(V(.6,5.6,18.5),V(0,3.6,0),45);break;
 case 's06b':set(V(4.7,5.1+2.3*S(p),16.5),V(-.65,3.6+1.8*S(p),2.6-2.1*S(p)),47);break;
 case 's06c':set(V(1.7,8.2,21.4),V(0,3,-1.1),49);break;
 case 's07b':case 's08b':case 's08c':set(V(1.7,8.6,22.4),V(0,3,-.3),48);break;
 case 's07':set(V(-1.2,5.9,17.0),V(-.6,3.0,.2),46);break;
 case 's07c':set(V(2.0+6*S((local-4.75)/1.0),6.2+6.6*S((local-4.75)/1.0),14+2*S((local-4.75)/1.0)),V(0,3.7,-1.7),46);break;
 case 's08':set(V(6.6,6.5,15),V(-2.35,3.0,.35),45);break;
 }
 from.x+=.5*S(p);from.z-=.45*S(p);return {pos:from.add(O),target:target.add(O),fov,shake:0};
}
