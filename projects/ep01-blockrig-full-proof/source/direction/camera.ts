import {townCamera} from "./Town";
import { HITS } from "../world/Volley";
import { approachProgress } from "./performance";
import {surfCamera} from "./CrowdSurf";
import {encore} from "./cues.js";
import { finaleCamera } from "./Finale";
// One camera recipe per shot (position, look-at, lens, shake), eased over the shot. Targets follow the cast.
import * as THREE from "three";
import { WIN_BPM, wordsOf } from "../story";
import type { Cast } from "../cast/characters";
import type { Shot } from "../kit";
import { smooth, fovPunch, orbitPath, easeInOut, easeOut, lerp, V, frame, cameraPath, matchCut, cameraKick, drift, whipPan, screenShot, impactShake, type Cam } from "blockrig/video";
import { BAKERY, SCHOOL, HERO_STREET, PX, VAULT, TERMINAL } from "../world/layout";

const mix = (a: THREE.Vector3, b: THREE.Vector3, t: number) => a.clone().lerp(b, t);
const head = (rig: any) => rig.jointPosition("Neck", new THREE.Vector3()).add(V(0, 0.6, 0));

export function insertAt(shot: Shot) {
  if(shot.id==="s14") return Math.max(0,shot.dur-.54);
  if(shot.id!=="s12") return Infinity;
  const words=wordsOf(shot.id);
  return (words[words.length-1]?.start??shot.dur*.72)+.2;
}

export function cameraFor(shot: Shot, p: number, local: number, cast: Cast, screen: THREE.Mesh): Cam {
  if(String(shot.id)!=="s02")return townCamera(shot,p,local,cast);
  const e = easeInOut(p), o = easeOut(p), { hero } = cast;
  switch (shot.id) {
    case "s01": return cameraPath([
      { t: 0, pos: V(-2, 40, 30), target: V(0, 35, -166), fov: 30.5 },
      { t: .31, pos: V(-1, 33, 28), target: V(0, 32, -147), fov: 34 },
      { t: .69, pos: V(.6, 12, 22), target: V(0, 9, -53), fov: 54 },
      { t: 1, pos: V(1.4, 5, 17), target: V(0, 4, -24), fov: 50 },
    ], p);
    case "s02": return { pos: mix(V(3.2, 3.9, 3.5), V(4.1, 3.8, 2.4), e), target: V(BAKERY.x-.62*e, 3.68, BAKERY.z + 0.35), fov: 46-6*e, shake: 0 };
    case "s03": return frame(cast.kids.map(k => head(k.rig)), { from: V(1, -0.06, 0.12), faceY: 0.42, size: 0.118, fov: 55, wide: lerp(1.16, 1.08, e) });
    case "s04": {
      const h = head(hero.rig);
      return { pos: h.clone().add(V(0.7, -0.65, lerp(6.2, 9.2, e))), target: h.clone().add(V(0, -0.55, 0)), fov: 47, shake: 0 };
    }
    case "s05": { const a = lerp(.55, .115, e), r = 79-8*e; return { pos: V(PX + Math.sin(a) * r, lerp(5, 9, e), VAULT.z + Math.cos(a) * r), target: V(PX, 17, VAULT.z), fov: 54, shake: 0 }; }
    case "s06": return frame(cast.pros.map(q => head(q.rig)), { from: V(1, .15-.24*e, -.73), faceY: 0.4, fov: 54, wide: lerp(1.12, 1, e) });
    case "s07": {
      let view = drift(cameraPath([
        {t:0, pos:V(PX+46,8,25), target:V(PX,9,-10), span:57},
        {t:.56, pos:V(PX+40,10,17), target:V(PX,9,-11), span:52},
        {t:1, pos:V(PX+33,13,13), target:V(PX,10,-11), span:46},
      ],p), local, {amount:.2,roll:.012,seed:7});
      for (const [i,hit] of HITS.entries()) view = cameraKick(view,local-hit.time,{
        amount:i===2 ? 1.45 : .55, roll:(i%2 ? -1 : 1)*(i===2 ? .036 : .013), duration:.21,
      });
      view.fov -= fovPunch(local,HITS[7].time,{amount:3,decay:.38}) + fovPunch(local,HITS[11].time,{amount:5,decay:.46});
      return whipPan(view,"out",shot.dur-local);
    }
    case "s08": {
      const h = head(cast.pros[2].rig);
      const view = cameraPath([
        {t:0, pos:V(PX+6,5.2,-5), target:V(PX+2.5,3.7,4), fov:54},
        {t:1, pos:V(PX+3.4,4.5,-1.5), target:V(PX+2.5,h.y-.45,4), fov:46},
      ],p);
      return whipPan(cameraKick(drift(view,local,{seed:8,amount:.05,roll:.006}),local-.05,{amount:.32}),"in",local);
    }
    case "s09": {
      // Stay above the crowd at the corner. Descend as the lane opens.
      const h = hero.rig.object.position.clone().setY(0);
      return orbitPath(h, [
        {t:0, angle:.29, radius:6.2, height:13, aim:1.4, fov:54},
        {t:.4, angle:.12, radius:6, height:14, aim:1.5, fov:55, roll:.045},
        {t:.72, angle:-.04, radius:6, height:11, aim:2, fov:57},
        {t:1, angle:-.15, radius:5.7, height:8.6, aim:3.1, fov:53},
      ],approachProgress(p));
    }
    case "s10": return orbitPath(V(PX, 0, TERMINAL.z + .25), [
      { t: 0, angle: -1.27, radius: 4.5, height: 3.94, aim: 2.76, fov: 43, roll: -.044 },
      { t: .57, angle: -1.47, radius: 4.07, height: 4.53, aim: 2.84, fov: 43, roll: -.018 },
      { t: 1, angle: -1.33, radius: 3.7, height: 5.84, aim: 3.12, fov: 43, roll: 0 },
    ], p);
    case "s11": return screenShot(screen, { p:smooth((local-.21)/.33), push:.164, pitch:0, fill:.96, fov:32, at:[.46,.43], safe:{x:[.04,.88],y:[.16,.72]} });
    case "s12": {
      // Cut to the same rival we met at the end of the volley.
      const reaction=local-insertAt(shot);
      if(reaction>=0){
        const q=smooth(reaction/.57);
        return frame([head(cast.pros[2].rig)], {
          from:V(.32-.16*q,.2,-1),faceY:.365,size:.205,fov:45,wide:1.35-.39*q,body:1.12,
        });
      }
      return { pos: mix(V(PX + 5, 3.5, TERMINAL.z + 9), V(PX + 16, 14, TERMINAL.z + 34), o), target: V(PX, 7, VAULT.z + 6), fov: 52, shake: impactShake(local, 0.08, { amount: 0.18 }) };
    }
    case "s13": {
      const h = hero.rig.object.position.clone().setY(4.7);
      return { pos: h.clone().add(V(0.72, 0.16, lerp(6.1, 5.85, e))), target: h.clone().add(V(0, 0.5, 0)), fov: 79, shake: 0 };
    }
    case "s15": return shot.location==="street" && local>=encore.start ? surfCamera(cast,local) : finaleCamera(cast, shot.location ?? 'moon', local * WIN_BPM / 60);
    case "s14": if (local >= insertAt(shot)) {
      const remain = (shot.dur - local) / 0.54;
      const h = head(hero.rig);
      const close = { pos: h.clone().add(V(0.55, -0.18, 3.6 + remain)), target: h, fov: 42, roll: -0.09 * remain, shake: 0 };
      return matchCut(close,h,{y:.35 + .14 * easeInOut(remain)});
    }
    // Aim along the street at a constant depth. A distant target beyond the
    // board made guardShot tilt down through the faces halfway up the crane.
    const lift = smooth((p - .38) / .43);
    return { pos: mix(V(.5,4.5,17), V(0,25,16), lift),
      target: mix(V(0,3.45,6), V(0,25.85,6), lift), fov: 50, shake: 0 };
  }
  return { pos: V(HERO_STREET.x + 20, 12, 20), target: V(0, 4, 0), fov: 50, shake: 0 };
}
