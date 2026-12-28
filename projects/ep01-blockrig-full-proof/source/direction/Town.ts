import * as THREE from 'three';
import {V,smooth,beveledBox,poseAt,groundRig,FEET,lookAt,actingBeat,reachHand,particleBurst,seedOf, type Cam} from 'blockrig/video';
import type {Cast,Person} from '../cast/characters';
import type {Shot,AssetLibrary} from '../kit';
import {showExpression} from '../cast/reactions';
import * as C from '../cast/clips';
import {PX} from '../world/layout';
import {wordsOf} from '../story';
const S=(x:number)=>smooth(Math.max(0,Math.min(1,x)));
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
function umbrella(){const g=new THREE.Group();add(g,shape(new THREE.CylinderGeometry(.055,.055,2.6,12),'#4d4745'),0,-1.12,0);add(g,shape(new THREE.ConeGeometry(1.6,.72,10),'#bf4756'),0,.32,0);return g}
function wheel(){const g=new THREE.Group();add(g,shape(new THREE.TorusGeometry(1.15,.12,12,40),'#9e6050'));for(let i=0;i<6;i++){const a=i*Math.PI/3;const spoke=cube(.14,2.04,.13,'#947d62');spoke.rotation.z=a;g.add(spoke);}add(g,shape(new THREE.CylinderGeometry(.25,.25,.35,16),'#656f7d')).rotation.x=Math.PI/2;return g}
export function buildTown(lib:AssetLibrary){
 const root=new THREE.Group(),by:Record<string,THREE.Group>={},motion:Record<string,(p:number,t:number,cast:Cast)=>void>={};
 const group=(id:string)=>by[id]??=(new THREE.Group());
 function desk(g:THREE.Group,x=0,z=0){b(g,5.4,2.1,1.2,'#694431',x,1.12,z);b(g,5.6,.18,1.4,'#e6cc9f',x,2.22,z);for(let j=-1;j<2;j++)b(g,.12,1.9,.10,'#ad7756',x+j*1.6,1.1,z+.62);}
 function wall(g:THREE.Group,x:number,z:number,w=12,h=4){b(g,w,h,.7,'#7d8a97',x,h/2,z);for(let r=0;r<3;r++)for(let i=0;i<Math.ceil(w/2);i++)b(g,1.93,h/3-.045,.12,r%2?'#8e98a1':'#81919c',x-w/2+1+i*2, (r+.5)*h/3,z+.42);}
 function bus(g:THREE.Group){const q=new THREE.Group();const base=lib.model('delivery',{height:4.2,shadows:true});add(q,base);base.rotation.y=Math.PI/2;b(q,3.9,2.9,6.0,'#d49344',0,2.95,-.8);for(let i=0;i<3;i++){b(q,.06,1.13,1.44,'#536c80',-2,3.4,-2.8+i*1.85);b(q,.06,1.13,1.44,'#536c80',2,3.4,-2.8+i*1.85);}add(g,q,0,0,-2);return q;}
 // S01 original city, paper held in front of narrator but eyes readable.
 const rule=group('s01'),paper=sign('TIN NGÀY MAI',['NGÀY MAI','CÓ MƯA'],'rain',2.7,3.3);add(rule,paper,-2.4,2.92,1.25);b(rule,2.9,.22,.35,'#805c40',-2.4,1.27,1.16);b(rule,.25,1.1,.25,'#805c40',-2.4,.58,1.15);
 const rain=group('s01b'),us=[umbrella(),umbrella(),umbrella()];us.forEach((o,i)=>add(rain,o,-3.5+i*3.5,6.6,-i*1.35));motion.s01b=(p,t,c)=>us.forEach((o,i)=>{const q=c.crowd[i];const hand=q.rig.jointPosition('RightHand');o.position.set(hand.x+.06,hand.y+2.3,hand.z);});
 const lottery=group('s01c');desk(lottery,0,-1);add(lottery,sign('THÔNG BÁO',['CẤM','XỔ SỐ'],'plain',3.8,3.5),0,4.2,-1.3);
 const shut=group('s02b');wall(shut,0,-1,8,6.6);b(shut,2.8,5,.3,'#77513c',0,2.52,-.46);add(shut,sign('BAKERY',['ĐÓNG','CỬA'],'plain',1.8,2.2),0,3.9,-.23);b(shut,.18,.22,.3,'#dabd6a',1,2.8,-.26);
 const deliver=group('s02c');const truck=bus(deliver);truck.position.set(-2,0,-3);const box=b(deliver,2.3,1.3,2.3,'#ead4b4',0,2.9,0);motion.s02c=(p,t,c)=>{const pt=c.crowd[0].rig.jointPosition('RightHand');box.position.copy(pt).add(V(.15,.48,.42));truck.position.z=-6+3*S(p*2)};
 const trip=group('s02d');for(let i=0;i<3;i++)b(trip,6,.35*(i+1),2,'#a5a4a0',0,.175*(i+1),-i*1.65);const falling=cake();add(trip,falling);motion.s02d=(p,t,c)=>{const hand=c.baker.rig.jointPosition('RightHand');const u=S((t-.36)/.63);falling.position.copy(hand).add(V(0,.15,.9)).lerp(V(1.25,.25,2.6),u);falling.rotation.z=-1.21*u;};
 const blame=group('s03');add(blame,sign('TIN NGÀY MAI',['CẬU BÉ','GÂY NGẬP'],'flood',3.1,4.1),-2.5,3.0,1.2);b(blame,3.25,.18,.42,'#7e6550',-2.5,.92,1.1);
 const sand=group('s03b');for(let j=0;j<2;j++)for(let i=0;i<4;i++){const o=b(sand,1.6,.59,.88,'#bca17b',-3+i*1.57+(j%2)*.45,.3+j*.56,-.15);o.rotation.y=.1*Math.sin(i+j);}
 const water=group('s03c');desk(water,0,-.5);const bottle=shape(new THREE.CylinderGeometry(.27,.32,1.02,18),'#83b9d0');add(water,bottle,0,2.74,.2);b(water,.35,.15,.35,'#2b76a2',0,3.30,.2);
 const edit=group('s04');desk(edit,0,0);add(edit,sign('TÒA SOẠN',['ĐỔI TIN?'],'plain',2.5,2.9),-.2,4.1,-1.7);
 const press=group('s04b');desk(press,0,0);b(press,3.6,2.5,.42,'#526474',0,3.45,-.51);const rollers=[];for(let j=0;j<2;j++){const o=shape(new THREE.CylinderGeometry(.42,.42,3.1,24),'#95a6ae');o.rotation.z=Math.PI/2;rollers.push(add(press,o,0,3.10+j*.87,-.05));}const slip=add(press,sign('TIN NGÀY MAI',['5 GIỜ'],'plain',2.4,2.7),0,2.82,.6);add(press,sign('ĐỒNG HỒ',['05:00'],'plain',2.2,2),0,5.6,-.38);motion.s04b=p=>{slip.position.y=3.92-1.12*S(p);rollers.forEach(o=>o.rotation.x=p*21);};
 const archive=group('s04c');desk(archive,0,0);for(let i=0;i<5;i++)b(archive,3.4-i*.08,.09,1.14,'#ddcba4',0,2.34+i*.092,.04);add(archive,sign('LƯU TRỮ',['50 NĂM'],'plain',2.7,2.4),0,4.4,-1.4);
 const ticket=group('s05');desk(ticket,-2.6,-.6);add(ticket,sign('VÉ XE',['SA MẠC'],'plain',2,2.3),-2.6,3.55,-.2);
 const stall=group('s05b');const coach=bus(stall);add(stall,sign('RỜI THỊ TRẤN',['TẠM BIỆT'],'plain',3.3,2.5),-3.3,2.4,-2);motion.s05b=(p,t)=>{coach.position.z=-7+4*S(t/2.04);};
 const push=group('s05c');const coach2=bus(push);coach2.position.set(0,0,-.6);motion.s05c=p=>{coach2.position.z=-.6-.9*S(p)};
 const gate=group('s06');b(gate,9,.22,.3,'#e7b160',0,3.1,-.7);for(const x of [-4.4,4.4])b(gate,.33,4.4,.33,'#ae5a4d',x,2.2,-.7);add(gate,sign('LỄ HỘI',['KHÔNG','PHẬN SỰ'],'plain',2.7,2.3),0,4.7,-.6);
 const climb=group('s06b');wall(climb,0,-.2,12,4.2);for(let j=0;j<5;j++)b(climb,1.3,.23,.8,'#9da4a9',-1.4,.43+j*.79,.72);
 function festival(id:string){
  const g=group(id);b(g,12,.55,5,'#77564c',0,.275,-3.0);for(let j=0;j<2;j++)b(g,.32,6,.32,'#c18454',-5.7+j*11.4,3,-5.1);b(g,12,.25,.22,'#c18454',0,5.6,-5.1);for(let j=0;j<9;j++){const flag=shape(new THREE.ConeGeometry(.42,.95,3),['#e9bb57','#b84f55','#6cb9ca'][j%3]);flag.rotation.z=Math.PI;add(g,flag,-5+j*1.25,5.1,-4.95);}return g;
 }
 festival('s06c');
 const flame=(g:THREE.Group,x:number,y:number,z:number)=>{const f=new THREE.Group();for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.ConeGeometry(.31-i*.075,1.1+i*.03,12),new THREE.MeshStandardMaterial({color:i===1?'#ffe286':'#ff6835',emissive:i===1?'#ff8b15':'#d92409',emissiveIntensity:2.2,transparent:true,opacity:.9}));m.position.set(i*.1,.35+i*.09,0);m.rotation.z=(i-1)*.18;f.add(m)}const l=new THREE.PointLight('#ff8939',23,7);f.add(l);add(g,f,x,y,z);return f};
 const drop=festival('s07');const torch=new THREE.Group();b(torch,.16,1.55,.18,'#76533a',0,0,0);flame(torch,0,.85,0);add(drop,torch,0,5,-.7);motion.s07=(p,t,c)=>{const u=S((t-1.56)/.69);const hand=c.crowd[0].rig.jointPosition('RightHand').sub(origin('s07'));torch.position.copy(hand).lerp(V(-2,.6,-1.1),u);torch.rotation.z=-2.6*u;};
 const fire=festival('s07b');const flames=[-4,-2,1,4].map((x,i)=>flame(fire,x,.58,-1.9));motion.s07b=(p,t)=>flames.forEach((f,i)=>{f.scale.setScalar((1.45+.35*i)*(.9+.12*Math.sin(8*t+i)));});
 const dam=group('s07c');wall(dam,0,-1,16,4.9);const valve=wheel();add(dam,valve,-1.2,3.12,.1);const hiddenLake=b(dam,16,.12,8,'#79b3c9',0,3.48,-5.7);motion.s07c=(p,t)=>{hiddenLake.visible=t>=4.78};
 const turn=group('s08');wall(turn,0,-1,12,4.9);const wheel2=wheel();add(turn,wheel2,-1.4,3,.1);motion.s08=(p,t)=>{wheel2.rotation.z=-2.6*S((t-1.2)/1.1);};
 const flood=festival('s08b');const fl=[-3,-1,2].map(x=>flame(flood,x,.55,-1.5));const surf=b(flood,17,.23,15,'#73aebe',0,.13,0);(surf as THREE.Mesh).material=new THREE.MeshPhysicalMaterial({color:'#387998',roughness:.19,metalness:.16,transparent:true,opacity:.82});surf.scale.z=.12;motion.s08b=(p,t)=>{surf.scale.z=.10+.9*S((t-.39)/1.4);surf.position.z=-5+4*S((t-.39)/1.4);fl.forEach((o,i)=>o.scale.setScalar(Math.max(.001,2*(1-S((t-1.5-i*.12)/.66)))));};
 const rescue=festival('s08c');b(rescue,17,.20,15,'#70adc6',0,.09,0);
 const thanks=group('s08d');add(thanks,sign('TIN NGÀY MAI',['CẬU BÉ','GÂY NGẬP'],'flood',3,4),-3,3,1.0);b(thanks,3.2,.18,.45,'#835d44',-3,.94,.9);
 for(const [id,g] of Object.entries(by)){g.position.copy(origin(id));g.visible=false;root.add(g);}
 function update(id:string,p:number,t:number,cast:Cast){for(const [key,g] of Object.entries(by))g.visible=key===id;motion[id]?.(p,t,cast);}
 return {root,update,dispose:()=>root.traverse((o:any)=>{if(o.isMesh)o.geometry.dispose()})}
}
export function townPerform(shot:Shot,local:number,p:number,cast:Cast,audit:boolean){
 const base=origin(shot.id),id=shot.id,focus=base.clone().add(V(0,3,0)),hero=cast.hero,baker=cast.baker,mayor=cast.pros[0],c=cast.crowd;
 const grips:any[]=[];
 for(const q of cast.all){q.rig.object.visible=false;q.tag.visible=false;if(q.laptop)q.laptop.visible=false;}
 cast.winner.visible=false;
 function put(q:Person,x:number,z:number,rot:number,expr='neutral',clip:any=C.idle,weight=1,height=0,distance?:number){
  q.rig.object.visible=true;q.rig.object.position.copy(base).add(V(x,0,z));q.rig.object.rotation.set(0,rot,0);
  poseAt(q.rig,[{clip:C.idle},{clip,weight,...(distance!=null?{timePosition:C.steps.layer(q.rig,distance).timePosition}: {})}],local);
  showExpression(q,expr);groundRig(q.rig,height,FEET,{preserveLift:clip===C.cheer});actingBeat(q.rig,local,{seed:seedOf(q.name),clock:local,breath:.58,stance:.48,arms:clip===C.idle});
  if(distance!=null)C.steps.plant(q.rig,distance,{audit,ground:height,sway:.065});
  for(const u of (q.loose??[]))u(local,{cycles:distance==null?undefined:distance/3,wind:.23});
 }
 const look=(a:Person,b:Person)=>lookAt(a.rig,h(b),{weight:.65,body:.16});
 const turn=()=>.17*Math.sin(local*1.5);
 switch(id){
 case 's01':put(hero,1.4,0,-.30,'neutral',C.lookUp,.18);lookAt(hero.rig,base.clone().add(V(-2.4,3.6,1.25)),{weight:.58});break;
 case 's01b':for(let i=0;i<3;i++)put(c[i],-3.5+i*3.5,-i*1.35+2.2*p,.08,'happy',C.walk,.75,0,2.2*p);break;
 case 's01c':put(hero,2.2,0,-.38,'knowing',C.shrug,.72);break;
 case 's02b':put(baker,2.2,.5,.12,'scared',C.disbelief,.72);break;
 case 's02c':put(baker,1.8,0,-.7,'surprised',C.handOver,.4);put(c[0],-1.45,1,.55,'neutral',C.handOver,.7);look(baker,c[0]);break;
 case 's02d':put(baker,-.1,-1.7+2.8*S(p),.12,local>.36?'gasp':'neutral',local>.36?C.gasp:C.walk,.9,p<.38?.70:Math.max(0,.7*(1-S((p-.38)/.34))),2.8*S(p));if(local>.36){baker.rig.nudgeJoint('UpperTorso',-.52*S((local-.36)/.63),0,-.24*S((local-.36)/.63));}break;
 case 's03':put(hero,1.25,0,-.24,'sad',C.slump,.55);lookAt(hero.rig,base.clone().add(V(-2.5,3.45,1.2)),{weight:.55});break;
 case 's03b':put(c[0],-2.9,-1.1,.24,'nervous',C.type,.83);put(c[1],2.5,-.75,-.23,'sad',C.disbelief,.5);break;
 case 's03c':put(hero,-2,1.3,.62,'sad',C.handOver,.72);put(c[0],1.5,-1.4,-.25,'angry',C.point,.8);look(hero,c[0]);look(c[0],hero);break;
 case 's04':put(hero,-2,1.7,.65,'sad',C.handOver,.85);put(c[0],1.5,-1.4,-.25,'sad',C.shrug,.85);c[0].rig.nudgeJoint('Neck',0,.24*Math.sin(local*6),0);look(hero,c[0]);break;
 case 's04b':put(c[0],2.7,-.8,-.35,'neutral',C.point,.85);break;
 case 's04c':put(hero,-2.2,1.1,.4,'sad',C.slump,.5);put(c[0],1.7,-1.4,-.3,'serious',C.point,.75);break;
 case 's05':put(hero,1.5,0,-.3,'nervous',C.disbelief,.75);break;
 case 's05b':put(hero,2.8,1.5,.1,'surprised',C.gasp,.55);break;
 case 's05c':for(let i=0;i<3;i++)put(c[i],-2.6+i*2.6,2.8-.9*S(p),Math.PI,'determined',C.aim,.8);put(hero,3.8,4.1,.02,'sad',C.slump,.85);break;
 case 's06':put(hero,-1.7,1.45,.62,'sad',C.slump,.75);put(mayor,1.8,.7,-.6,'angry',C.point,.9);look(hero,mayor);look(mayor,hero);break;
 case 's06b':put(hero,-1.35,1.12-.5*S(p),Math.PI+.12,'determined',C.aim,.65,3.65*S(p));break;
 case 's06c':for(let i=0;i<5;i++)put(c[i],-4.4+i*2.2,-2.4+(i%2)*.8,.1+turn(),'happy',C.cheer,.8,.55);break;
 case 's07':put(c[0],0,-1.7,.0,p>.3?'gasp':'happy',p>.3?C.gasp:C.cheer,.85,.55);put(c[1],3,-1.8,-.25,'surprised',C.gasp,.8,.55);break;
 case 's07b':for(let i=0;i<4;i++)put(c[i],-4.0+i*2.6,1.2+(i%2),.4-.2*i,'scared',C.panic,.95);break;
 case 's07c':put(hero,1.2,.5,-.5,'surprised',C.lookUp,.55);break;
 case 's08':put(hero,1.2,1.5,-Math.PI/2,'determined',C.aim,.8);{
   const a=-2.6*S((local-1.2)/1.1), center=base.clone().add(V(-1.4,3,.1));
   for(const [side,phase] of [['Right',0],['Left',Math.PI]] as const){const target=center.clone().add(V(1.15*Math.cos(a+phase),1.15*Math.sin(a+phase),.09));const contact=V(0,.15,0);const miss=reachHand(hero.rig,side,target,{contact});grips.push({who:hero.name,side,target,contact,tolerance:.20});if(audit)console.log('[town-grip]',id,side,miss);}
  }break;
 case 's08b':for(let i=0;i<3;i++)put(c[i],-3+i*3,1.9+(i%2),.12,p>.65?'surprised':'scared',C.gasp,.65,.10);break;
 case 's08c':for(let i=0;i<4;i++)put(c[i],-3.6+i*2.4,-.4+(i%2),.1,'happy',C.lookUp,.75,.10);break;
 case 's08d':put(hero,.5,.2,.17,'happy',C.idle,.6);put(mayor,3.1,-.2,-.3,'happy',C.applaud,.6);look(mayor,hero);break;
 }
 return {focus,grips};
}
export function townCamera(shot:Shot,p:number,local:number,cast:Cast):Cam{
 const O=origin(shot.id),id=shot.id;let from=V(0,4.4,13.4),target=V(0,3.0,0),fov=47;
 const set=(pos:THREE.Vector3,aim:THREE.Vector3,f=47)=>{from=pos;target=aim;fov=f};
 switch(id){
 case 's01':case 's03':case 's08d':set(V(-.25,4.65,16.9),V(-.85,3.18,.1),45);break;
 case 's01b':set(V(.9,6.9,20.0),V(0,3.7,-.5),48);break;
 case 's02d':set(V(2.85,5.15,13.5),V(.2,2.7,.25),48);break;
 case 's02c':case 's05b':case 's05c':set(V(7.5,6.9,18.5),V(0,3.2,-1),47);break;
 case 's03c':case 's04':case 's04c':set(V(1.2,5.0,14.9),V(0,3.2,0),46);break;
 case 's04b':set(V(.55,5.4,11.7),V(0,3.9,0),45);break;
 case 's06b':set(V(2.7,5.1+2.3*S(p),14),V(-.65,3.6+1.8*S(p),.0),47);break;
 case 's06c':case 's07b':case 's08b':case 's08c':set(V(1.7,8.2,21.4),V(0,3,-1.1),49);break;
 case 's07':set(V(2.5,5.9,14.3),V(0,3.2,-1.2),46);break;
 case 's07c':set(V(2.0,6.2+4.8*S((local-4.75)/1.0),14+2*S((local-4.75)/1.0)),V(0,3.4,-1.7),48);break;
 case 's08':set(V(3.8,4.8,11.2),V(-.35,3.1,.3),45);break;
 }
 from.x+=.5*S(p);from.z-=.45*S(p);return {pos:from.add(O),target:target.add(O),fov,shake:0};
}
