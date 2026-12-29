"""Native EP02 hook motion only; locked Foley contact1.0s + release4.1s.
Preserve actual CTF world, rig, native CSM/post; no story/audio text added.
"""
from pathlib import Path
p=Path('src/episode/Production.ts');s=p.read_text()
a="gate.rotation.y=Math.PI/2;gate.position.set(-10.7,.245,1.3);ball.position.set(-6.85,.925,1.95);"
b=a+"ball.rotation.set(.13,.5,.1); // native absolute-frame reset; no dependence on previous page/cut"
assert s.count(a)==1;s=s.replace(a,b)
a=""" case '01a':case '01b':crack.visible=true; ball.position.set(-13.78+(1-p)*1.05,4.03+(1-p)*.35,2.7);if(q.id==='01b')ball.position.set(-13.78,Math.max(.925,3.8-4.4*p),2.68);
  view=cam([-10.65,4.4,7.95],[-14.77,3.02,2.70],58);focus.copy(ball.position);break;"""
b=""" case '01a':case '01b':{
  crack.visible=true;
  const pane=crack.getObjectByName('Window glass')!;pane.updateWorldMatrix(true,false);
  const front=new THREE.Box3().setFromObject(pane).max.x,tangent=front+exactRadius(ball)+.008;
  const flight=E(t,0,1.0),hold=Math.max(0,t-1.0),release=Math.max(0,t-4.1),fall=Math.min(1,release/.62);
  let x=-13.02+(tangent+13.02)*flight;
  if(t>=1.0)x=tangent+.012*Math.abs(Math.sin(Math.PI*12*hold))*Math.exp(-hold*5);
  if(t>=4.1)x=tangent+.48*E(release,0,.9);
  let y=4.05+(1-flight)*.18-(4.05-.925)*fall*fall;
  if(release>=.62)y=.925+.17*Math.sin(Math.PI*E(release,.62,.99));
  ball.position.set(x,y,2.7);ball.rotation.set(.13+1.1*flight+.08*Math.sin(Math.PI*10*hold)*Math.exp(-hold*5),.5+2.8*E(release,0,1.15),.1);
  crack.children.filter(o=>o.name==='Radial crack').forEach((o,i)=>{o.visible=i<4||t>=1.0+(i-4)*.012});
  const down=E(t,4.1,4.8);view=cam([-10.65,4.4-.16*down,7.95],[-14.36-.37*flight,3.02-.20*down,2.70],61-3*flight);
  focus.copy(ball.position);break;
 }"""
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
p=Path('src/Video.tsx');s=p.read_text()
a="const contact:any[]=[];const measure="
b="""const contact:any[]=[];if(beat.id==='01a'||beat.id==='01b'){const pane=ep.crack.getObjectByName('Window glass');if(!pane)throw Error('Native window mesh missing');const gap=nativeSphereGap(pane,ep.ball),bounds=nativeBallFrameBounds(ep.ball,camera),cracks=ep.crack.children.filter((o:THREE.Object3D)=>o.name==='Radial crack'&&o.visible).length;contact.push({who:'football',what:'native glass tangent/timed cracks',gap:+gap.toFixed(5),cracks,bounds,pos:ep.ball.getWorldPosition(new THREE.Vector3()).toArray()});if(gap<-.001||(frame===60&&(gap<.001||gap>.015)))issues.push({kind:'glass-ball-contact',who:'football',what:'Window glass',amount:gap});if((frame<60&&cracks!==4)||(frame>=68&&cracks!==9))issues.push({kind:'glass-event',who:'football',what:'Timed cracks',amount:cracks});if(bounds.left< -1||bounds.right>1||bounds.top>1||bounds.bottom< -1)issues.push({kind:'hook-ball-crop',who:'football',what:'Actual sphere in opening'})}const measure="""
assert s.count(a)==1;p.write_text(s.replace(a,b))
