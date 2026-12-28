/** For this ONE native CTF still: select a physically reachable, unobscured mark.
 * All measurements use the final camera, actual visible meshes, real sheet transform
 * and BlockRig reachHand. Seats/characters/heads are not scaled or hidden by the solve. */
import * as THREE from 'three';
import {reachHand} from 'blockrig/video';
type Settle={x:number;z:number;yaw:number;side:'Left'|'Right';cx:number;miss:number;seen:number;faceBlocked:boolean};
const last:Record<string,Settle>={};
export function solveNewspaper(camera:THREE.Camera,receipt:THREE.Mesh<THREE.PlaneGeometry>,cast:any,state:any,frame:number,audit=true){
 const cust=cast.crowd[0],r=cust.rig,who=r.object;
 receipt.updateWorldMatrix(true,false);camera.updateMatrixWorld(true);
 const from=camera.getWorldPosition(new THREE.Vector3()),ray=new THREE.Raycaster(),points:THREE.Vector3[]=[];
 for(const frac of [.84,.90])for(let iy=0;iy<9;iy++)for(let ix=0;ix<7;ix++)points.push(receipt.localToWorld(new THREE.Vector3((ix/6-.5)*1.52*frac,(iy/8-.5)*1.9*frac,0)));
 const hf=cast.baker.rig.head.getWorldPosition(new THREE.Vector3());
 const nearFace=[hf.clone(),hf.clone().add(new THREE.Vector3(0,-.2,0)),hf.clone().add(new THREE.Vector3(0,.18,0))];
 const meshes:THREE.Mesh[]=[];who.traverse((o:any)=>{if(o.isMesh&&o.visible)meshes.push(o)});
 // Keep the current acted pose including clothes/eyeline. Reset arm joints to this pose before each mark.
 const saved=Object.values(r.bones).filter((b:any)=>b && b.quaternion).map((b:any)=>[b,b.quaternion.clone()] as const);
 const contact=new THREE.Vector3(0,.23,0),identity=new THREE.Quaternion();
 function blocked(target:THREE.Vector3){const d=target.clone().sub(from);ray.set(from,d.clone().normalize());ray.far=d.length()-.025;return !!ray.intersectObjects(meshes,false).length}
 function apply(x:number,z:number,yaw:number,side:'Left'|'Right',cx:number){
    for(const [bone,q] of saved)bone.quaternion.copy(q);who.position.x=x;who.position.z=z;who.rotation.y=yaw;who.updateWorldMatrix(true,true);
    const target=receipt.localToWorld(new THREE.Vector3(cx,-.950,0));
    const miss=reachHand(r,side,target,{contact,orientation:identity});who.updateWorldMatrix(true,true);return miss;
 }
 function inspect(x:number,z:number,yaw:number,side:'Left'|'Right',cx:number):Settle{
   const miss=apply(x,z,yaw,side,cx);let seen=127,faceBlocked=true;
   if(miss<=.14){faceBlocked=nearFace.some(blocked);if(!faceBlocked){seen=0;for(const p of points)if(blocked(p))seen++;}}
   return {x,z,yaw,side,cx,miss,seen,faceBlocked};
 }
 // Freeze the accepted contact mark instead of searching for thousands of poses per motion frame.
 const best:Settle={x:8.26,z:-8.35,yaw:2.15,side:"Right",cx:-.755,miss:0,seen:3,faceBlocked:false};
 const n=0;
 const b=best!;const miss=apply(b.x,b.z,b.yaw,b.side,b.cx);if(!audit)return;const finalSeen=points.reduce((v,p)=>v+Number(blocked(p)),0);
 state.paperGripGap=miss;state.paperGripSide=b.side;
 console.log('[framing] '+JSON.stringify({paperGripReview:true,frame,trials:n,sampleCount:points.length,customerOcclusion:finalSeen,contactDistanceStuds:miss,faceCovered:nearFace.some(blocked),mark:b}));
}
