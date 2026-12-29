// Per-shot staging: where everyone stands, what they play, their faces, IK, tags and the world's state.
// Everything is computed from the shot and the time, so any frame can be rendered on its own.
import {townPerform} from "./Town";
import { showExpression } from "../cast/reactions.js";
import {surf} from "./CrowdSurf";
import {encore} from "./cues.js";
import type {HandCheck} from "blockrig/video";
import * as THREE from "three";
import { robloxLayer } from "blockrig/roblox";
import type { Cast, Person } from "../cast/characters";
import type { Shot } from "../kit";
import type { WorldState } from "../world/World";
import { finalePerformance, streetWalk as winnerTravel, gust, RETURN } from "./Finale";
import { laneStart, createKeyTrack, reachHand, actingBeat, seedOf, poseAt, groundRig, FEET, type Layer, lookAt, talkBeats, placeTag, useDevice, walkAlong, humanScale, V, smooth } from "blockrig/video";
import * as C from "../cast/clips";
import { approach, approachProgress, handCues, stepDelay, formation, jumpStart } from "./cues.js";
import { clamp01, easeInOut, easeOut } from "blockrig/video";
import { BAKERY, SCHOOL, HERO_STREET, PX, VAULT, TERMINAL, KEYBOARD, BARRIER_Z, STREET, LANES } from "../world/layout";
import { SHOTS, WIN_BPM, wordsOf } from "../story";

const PI = Math.PI;
const at = (id: string) => SHOTS.find((s) => s.id === id)!;
export function place(p: Person, x: number, z: number, rotY: number) { p.rig.object.visible = true; p.rig.object.position.set(x, 0, z); p.rig.object.rotation.set(0, rotY, 0); }
export function act(p: Person, layers: Layer[], t: number, expr?: string, animations?: Cast["animations"]) {
  // Keep distance-driven strides and our timed jump. Catalog gestures keep the original clip priority.
  const tracks = layers.map(layer => layer.timePosition !== undefined || layer.clip === C.celebrate
    ? layer : robloxLayer(layer, animations));
  poseAt(p.rig, tracks, t);
  if(p.lens){
    const up=expr==="determined" || expr==="furious" ? 0 : 1;
    p.lens.rotation.x=.54*up;
    p.lens.position.set(0,.31*up,-.01*up);
  }
  showExpression(p, expr);
  const x = Math.abs(p.rig.object.position.x);
  const pavement = x > STREET.roadHalf && x < STREET.buildingsAt;
  groundRig(p.rig, pavement ? 0.245 : 0, FEET, {
    preserveLift: layers.some(l => l.clip === C.celebrate || l.clip === C.jog.clip || l.clip === C.cheer),
  });
}
// Alternating bursts with a reading pause, followed by the final tap on "source".
const keyPosition = (key: number) => V(TERMINAL.x + KEYBOARD.x(key), KEYBOARD.top, TERMINAL.z + KEYBOARD.z(key));
const handTracks = handCues(wordsOf("s10")).map(({ side, presses }) => ({
  side, sample: createKeyTrack(presses, keyPosition),
}));

export function emptyState(): WorldState {
  return { keys: [], attackTime: -1, receipt: 0, sql: 0, schoolGlitch: 0, alarm: 0, flicker: 0, shatter: 0, sources: [], drones: 0, dronesFall: 0, vaultOpen: 0, reveal: -1, heroRank: "last", screen: 0, screenReveal: 0, streetSource: 0 };
}

export { approachProgress };

export function perform(shot: Shot, local: number, p: number, time: number, cast: Cast, audit=false): { state: WorldState; focus: THREE.Vector3; grips: HandCheck[]; confettiZ:number } {
  if(String(shot.id)!=="s02"){const {focus,grips}=townPerform(shot,local,p,cast,audit);const state=emptyState();state.heroRank="hidden";state.shatter=1;return {state,focus,grips,confettiZ:0};}
  const grips:HandCheck[]=[];
  let confettiZ=0;
  const s = emptyState(), { hero, baker, kids, pros, crowd, all } = cast;
  for (const q of all) { q.rig.object.visible = false; q.tag.visible = false; if (q.laptop) q.laptop.visible = false; }
  cast.winner.visible = false;
  const id = shot.id, street = ["s01", "s02", "s03", "s04", "s14", "s15"].includes(id);
  const focus = new THREE.Vector3(), words = wordsOf(id);
  const clock = shot.start + local;
  function play(q: Person, layers: Layer[], t: number, expr?: string, beat: Parameters<typeof actingBeat>[2] = {}) {
    act(q, layers, t, expr, cast.animations);
    const gait = layers.find(l => l.timePosition !== undefined && (l.clip === C.steps.clip || l.clip === C.jog.clip));
    const cycles = gait && gait.timePosition! / gait.clip.length;
    for (const update of q.loose ?? []) update(clock, {
      cycles, wind: street ? .14 + (id === "s15" && shot.location === "street" ? .86*gust(local) : 0) : .4, cue: beat.cue == null ? undefined : shot.start + beat.cue,
    });
    actingBeat(q.rig, local, { seed: seedOf(q.name), clock, breath: .78,
      stance: ["s10","s14","s15"].includes(id) || (pros.includes(q) && !street) ? 0 : gait ? .24 : .82,
      arms: !q.laptop?.visible && layers.every(l=>l.clip===C.idle), ...beat });
  }
  const rank = words.find(w => /^rank/i.test(w.word))?.start ?? 0.8;
  const payoff = words[words.length - 1]?.start ?? shot.dur * 0.72;

  if(street && (id !== "s04" || local < payoff)) s.heroRank="hidden";
  if (street && id !== "s14" && id !== "s15") {
    // townsfolk walking both ways along the pavements: one lane per direction (layout.ts LANES) and one speed per
    // lane, so nobody walks through anybody (npm run collide checks it)
    crowd.forEach((c, i) => {
      const dir = i % 2 ? 1 : -1, side = i % 4 < 2 ? 1 : -1, speed = 3.2 + (i % 4) * 0.25;
      // Keep walkers on the far pavement for the whole close-up. Nobody disappears mid-step.
      if (id === "s03" || (id === "s02" && side > 0) || (id === "s04" && side < 0)) return;
      const preferred = ((((shot.seed * speed * dir + i * 9.3) % 84) + 84) % 84) - 60;
      // Shift the entire path before walking. A per-frame visibility check made people pop out.
      const occupied: [number, number][] = side < 0
        ? [[SCHOOL.z - 4.42, SCHOOL.z + 4.42], [HERO_STREET.z - 2.68, HERO_STREET.z + 2.68]]
        : dir > 0 ? [[BAKERY.z - 4.3, BAKERY.z + 4.3]] : [];
      const z = laneStart(preferred, speed * dir * shot.dur, occupied) + local * speed * dir;
      place(c, side * (dir > 0 ? LANES.outer : LANES.inner), z, dir > 0 ? 0 : PI);
      const distance = time * speed + i * 1.17;
      play(c, [C.steps.layer(c.rig, distance)], time);
      C.steps.plant(c.rig, distance, { audit, ground: .245, sway: .065 + .016 * (i % 4) });
      // Look at the shop window, then turn back into the direction of travel.
      const shop = side > 0 ? BAKERY : SCHOOL;
      lookAt(c.rig, V(shop.x, 5, shop.z), { weight: 0.55 * smooth(1 - Math.abs(z - shop.z) / 9), body: 0.12 });
    });
    place(baker, BAKERY.x + 0.9, BAKERY.z, -PI / 2); play(baker, [{ clip: C.idle, at: -0.4 }], time, "happy");
    kids.forEach((k, i) => { place(k, SCHOOL.x + 2.2, SCHOOL.z - 1.75 + i * 3.5, PI / 2 + (i ? -0.3 : 0.3)); play(k, [{ clip: C.idle, at: -i }], time, "grin"); });
    place(hero, HERO_STREET.x, HERO_STREET.z, 0); play(hero, [{ clip: C.idle }], time, "neutral");
  }
  if (id === "s01") focus.set(0, 3, -10);
  if (id === "s02") {
    const cust = crowd[0]; place(cust, BAKERY.x - 2.30, BAKERY.z - 1.90, 2.20); play(cust, [{ clip: C.idle }], time, local<payoff-.32 ? "sidelong" : "gasp");
    const handoff = .48;
    play(baker, [{ clip: C.idle }, { clip: C.gasp, at: handoff, fade: .3, weight:.52*smooth((local-handoff)/.6) }], local, local < handoff ? "happy" : "gasp", { cue:handoff, reaction:.29 });
    actingBeat(cust.rig, local, { breath: 0, target: baker.rig.jointPosition("Neck"), cue: handoff - .48, reaction: .38 });
    lookAt(baker.rig, V(5, 4.3, 1), { weight: 0.85 });
    // Hold the LOWER CORNER rather than carrying the hand across the date/headline.
    // Target measured in the native receipt plane's rotated basis; reachHand solves native R15 chain.
    const rY=-PI/2+.5, handContact=V(0,.23,0);
    const lowerCorner=V(BAKERY.x-1.64-.70*Math.cos(rY), .245+humanScale(cast.hero.rig)(.92)+1.23-.93, BAKERY.z+.62+.70*Math.sin(rY));
    if(local>=handoff-.08){
      const side=(["Left","Right"] as const).reduce((best,k)=>cust.rig.jointPosition(k+"Hand").distanceTo(lowerCorner)<cust.rig.jointPosition(best+"Hand").distanceTo(lowerCorner)?k:best,"Left");
      let gap=reachHand(cust.rig,side,lowerCorner,{contact:handContact,orientation:new THREE.Quaternion()});
      if(gap>.12){
        // Only if this native R15 body variant cannot reach, slide its planted mark toward the sheet;
        // no stretched arms, no change of scale or paper position.
        const v=lowerCorner.clone().sub(cust.rig.object.position);v.y=0;
        cust.rig.object.position.addScaledVector(v.normalize(), Math.min(.38,gap+.03));
        cust.rig.object.updateWorldMatrix(true,true);
        gap=reachHand(cust.rig,side,lowerCorner,{contact:handContact,orientation:new THREE.Quaternion()});
      }
      (s as typeof s & { paperGripGap:number; paperGripSide:string }).paperGripGap=gap;
      (s as typeof s & { paperGripGap:number; paperGripSide:string }).paperGripSide=side;
      grips.push({who:cust.name,side,target:lowerCorner,contact:handContact,tolerance:.2});
    }
    s.receipt = 1; focus.set(BAKERY.x, 3, BAKERY.z);
  }
  if (id === "s03") {
    kids.forEach((k, i) => {
      const gesture = i ? C.applaud : C.cheer;
      play(k, [{ clip: C.idle }, { clip: gesture, at: 0.12 + i * 0.24, fade: 0.21 }], local, local < (words[2]?.start ?? .45)+i*.21 ? (i ? "raisedbrow" : "rosy") : (i ? "toothy" : "laugh"), {cue:payoff-.26+i*.14,reaction:.38});
      const glance = smooth((local - 1.6) / 0.4) * smooth((2.75 - local) / 0.4);
      lookAt(k.rig, kids[1 - i].rig.object.position.clone().setY(4), { weight: 0.55 * glance });
    });
    s.sql = easeOut(clamp01(local / 0.25)); s.schoolGlitch = 0.5 + 0.5 * Math.sin(local * 18); focus.set(SCHOOL.x + 2, 2.5, SCHOOL.z);
  }
  if (id === "s04") {
    const glance = smooth((local - rank + 0.22) / 0.25) * smooth((payoff - local) / 0.28);
    play(hero, [{ clip: C.idle }, { clip: C.lookUp, weight: 0.54 * glance },
      { clip: C.slump, at: payoff - 0.16, fade: 0.3, speed: 1.15, weight: 0.67 }], local,
      local < rank ? "neutral" : local < payoff-.1 ? "nervous" : local < payoff ? "sleepy" : "sad", { cue: payoff, reaction: -.68 });
    hero.rig.nudgeJoint("Neck", -0.29 * smooth((local - payoff + 0.08) / 0.29), 0, 0);
    talkBeats(hero.rig, words, local, { amount: 0.65 });
    focus.set(HERO_STREET.x, 3, HERO_STREET.z);
  }
  if (id === "s14") {
    // The whole street checks the result.
    crowd.forEach((c, i) => { const row = Math.floor(i / 4), col = i % 4; place(c, -6 + col * 4 + (row % 2) * 1.5, -4 - row * 5, 0); play(c, [{ clip: C.idle }, { clip: C.type, at: -i * 0.25, weight: 0.75 }], local, local < .14+.065*i ? "doubtful" : ["knowing","grin","toothy","raisedbrow"][i%4]); if (c.laptop) useDevice(c.laptop, c.rig, { scale: 0.75, drop: 0.43 }); });
    place(hero, 0, 6, 0); play(hero, [{ clip: C.idle }, { clip: C.armsCrossed, fade: 0.22 }], local, shot.dur-local<.54 ? "sidelong" : "smug");
    hero.rig.nudgeJoint("Neck",-.18*smooth((local-shot.dur+.52)/.4),0,0);
    talkBeats(hero.rig, words, local, { amount: 0.7 });
    place(baker, -7, 2, 0.3); play(baker, [{ clip: C.type }], local, "smug");
    kids.forEach((k, i) => { place(k, 6 + i * 2, 2.5, -0.3); play(k, [{ clip: C.type, at: -i * 0.2 }], local, "grin"); });
    for (const q of [baker, ...kids]) if (q.laptop) useDevice(q.laptop, q.rig, { scale: q === baker ? 0.88 : 0.62 });
    s.heroRank = "one"; s.streetSource = 1; focus.set(0, 3, 0);
  }

  if (id === "s15") {
    const b = local * WIN_BPM / 60, streetWalk = shot.location === "street";
    const take = finalePerformance(cast, shot.location ?? 'moon', b);
    const z = take.distance + (streetWalk ? 6 : 0);
    if(streetWalk && local>=encore.start){
      confettiZ=z-5.9;
      focus.copy(surf(cast,local,z,place,play,grips));
      s.heroRank="one";
    }else{
      place(hero, 0, z, 0);
      play(hero, take.layers, local, streetWalk && local >= RETURN ? "raisedbrow" : streetWalk && local>RETURN-.115 ? "sleepy" : "determined",
        streetWalk ? { cue: RETURN, reaction:.2 } : {});
      take.finish();
      if (streetWalk) C.steps.plant(hero.rig, take.distance, { audit, ground: .025, sway: .12 });
      else groundRig(hero.rig, 0, FEET);
      if (take.float) hero.rig.object.position.y += take.float * (2.65 + .13 * Math.sin(b*1.7));
      hero.rig.object.updateMatrixWorld(true);
      if (streetWalk) crowd.forEach((c, i) => {
        const side = i % 2 ? 1 : -1, row = Math.floor(i/2), at = -2 + row*4.7;
        place(c, side*4.6, at, -side*1.26);
        const arrival = winnerTravel.timeAt((at - 6) / C.steps.stride(hero.rig));
        const cue = arrival - .55 + (i % 3) * .09;
        play(c, [{clip:C.idle, at: -i*.17}], local, local < cue ? "neutral" : ["gasp","stunned","shocked"][i%3], {
          cue, reaction: .52, target: V(0,4.3,z), attention: .64 + .06 * (i % 4),
        });
      });
      s.heroRank = "one"; focus.set(0, 3, z);
    }
  }
  if (!street) {
    // the plaza: the crowd behind the barrier, the pros in front, the hero among the crowd until s09
    crowd.forEach((c, i) => {
      const x = PX - 22 + (i % 6) * 8.2 + (i > 5 ? 3 : 0), z = BARRIER_Z + 4.5 + (i > 5 ? 3 : 0); // an open strip in front of the barrier
      place(c, x, z, PI + (x - PX) * -0.012);
      const react = id === "s12" || id === "s13";
      const delay = .06 + .032 * ((seedOf(c.name) + 3 * i) % 10);
      const reaction = id === "s12" ? C.gasp : i % 3 ? C.applaud : C.cheer;
      const layers: Layer[] = [{ clip: C.crowdIdle, at: -i * 0.6 },
        react ? { clip: reaction, at: delay, fade: 0.24, speed: 0.88 + (i % 4) * 0.08 }
          : { clip: C.lookUp, weight: 0.36 + 0.22 * Math.sin(1.8 * time + i) }];
      const face = react && local >= delay ? (id === "s12" ? ["stunned","gasp","shocked"][i%3] : ["laugh","toothy","beaming","rosy"][i%4]) : id === "s08" ? "sad" : "neutral";
      play(c, layers, react ? local : time, face, react ? {
        cue: delay, reaction: .4 + .09 * (i % 4), target: V(PX, i % 3 ? 5 : 10, TERMINAL.z), attention: .58,
      } : {});
    });
    pros.forEach((q, i) => {
      const x = PX - 7.5 + i * 5, stepTime = local - i * stepDelay, stepIn = id === "s06" ? formation(stepTime) : ["s07", "s08", "s09", "s10", "s11", "s12", "s13"].includes(id) ? 1 : 0;
      place(q, x, BARRIER_Z - 3 - stepIn * 3, PI + (x - PX) * 0.03);
      const mood = id === "s08" || id === "s09" ? "sad" : id === "s12" || id === "s13" ? "shocked" : id === "s07" ? "furious" : "determined";
      const layers: Layer[] = [{ clip: C.idle, at: -i }];
      if (id === "s08" || id === "s09") {
        const drop = id === "s08" ? smooth((local - i * 0.08) / 0.45) : 1;
        layers.push({ clip: C.aim, weight: 1 - drop }, { clip: C.slump, timePosition: drop, weight: drop });
      } else if (id === "s12" || id === "s13") {
        layers.push({ clip: C.disbelief, at: id === "s12" ? .1 + i * .06 : -i * .05, fade: .16 });
      } else if (id !== "s05") {
        layers.push({ clip: C.aim, at: id === "s06" ? 0.42 + i * 0.075 : -i * 0.1, fade: 0.25 });
      }
      const walking = smooth(stepTime / .09) * (1 - smooth((stepTime - .48) / .14));
      if (id === "s06") layers.push({ ...C.steps.layer(q.rig, stepIn * 3), weight: walking });
      const surprise = id === "s12", failed = id === "s08";
      const cue = surprise ? payoff+.29+Math.abs(i-2)*.095 : payoff+i*.06;
      play(q, layers, id === "s06" || failed || surprise ? local : time,
        surprise ? (local < cue ? "determined" : ["stare","gasp","stunned","shocked"][i]) : failed && local<cue ? "doubtful" : mood, surprise || failed ? {
          cue, reaction: surprise ? .85 : -.55, target: V(PX - 1.5, surprise ? 4 : 8, TERMINAL.z), attention: surprise ? .8 : .27,
        } : {});
      if(id==="s07"){
        const recoil = Math.exp(-(((local-[.5,1.6,2.42,2.84][i])/.145)**2));
        q.rig.nudgeJoint("Neck",.18*recoil, (i-1.5)*.045, .052*recoil);
        q.rig.nudgeJoint("UpperTorso",.09*recoil,0,0);
      }
      if(q.lens && (failed || surprise)){
        const lift=smooth((local-(failed ? .015 : cue-.25))/.21);
        q.lens.rotation.x=.54*lift;
        q.lens.position.y=.31*lift;
        q.lens.position.z=-.01*lift;
      }
      if (failed) q.rig.nudgeJoint("Neck", .47 * smooth((local - i * .08) / .45), -.12, -.08);
      if (id === "s06") C.steps.plant(q.rig, stepIn * 3, {
        audit, ground: .02, weight: walking, path: d => ({ pos: { x, z: BARRIER_Z - 3 - d }, heading: PI + (x - PX) * .03 }),
      });
      if (surprise) {
        const delay=local-cue;
        const doubleTake=smooth((delay+.04)/.18)-smooth((delay-.24)/.2);
        q.rig.nudgeJoint("Neck", .14*doubleTake, (i===2 ? -.39 : .24)*smooth((delay-.17)/.23), .12*doubleTake);
        q.rig.nudgeJoint("UpperTorso", -.16*doubleTake, 0, 0);
        // Let the laptop sink with both wrists when the news lands.
        for (const side of ["Left", "Right"])
          q.rig.nudgeJoint(side+"UpperArm", -.21*smooth((delay+.07)/.26), 0, 0);
        q.rig.object.updateMatrixWorld(true);
      }
      if (q.laptop) useDevice(q.laptop, q.rig, { scale: 0.88, drop: surprise ? .28 : .3 });
    });
  }
  if (id === "s05") { place(hero, PX + 9, BARRIER_Z + 3, PI); play(hero, [{ clip: C.lookUp }], time, "neutral"); focus.set(PX, 10, VAULT.z); }
  if (id === "s06") { place(hero, PX + 9, BARRIER_Z + 3, PI); play(hero, [{ clip: C.idle }], time, "neutral"); focus.set(PX, 3, BARRIER_Z - 5); }
  if (id === "s07" || id === "s08") {
    const t7 = id === "s07" ? local : at("s07").dur + local, d7 = at("s07").dur;
    // Sources follow the screens right up to the last release.
    s.attackTime = t7;
    s.sources = pros.map(q => {
      q.rig.object.updateMatrixWorld(true);
      return q.laptop!.getWorldPosition(new THREE.Vector3()).add(V(0,.3,0));
    });
    s.drones = clamp01((t7 - d7 * 0.62) / 0.4); s.dronesFall = id === "s08" ? easeOut(clamp01(local / 0.8)) : 0;
    s.flicker = id === "s08" ? 1 : 0.5; s.alarm = id === "s07" ? 0.35 + 0.35 * Math.sin(t7 * 14) : Math.max(0, 0.5 - local);
    place(hero, PX + 9, BARRIER_Z + 3, PI); play(hero, [{ clip: C.lookUp }], time, "neutral");
    focus.set(PX, 8, VAULT.z + 8);
  }
  if (id === "s09") {
    const u = approachProgress(p), { pos, heading, length } = walkAlong(approach, u, { ahead: 2.3 });
    place(hero, pos.x, pos.z, heading);
    const weight = smooth(p / 0.1) * smooth((1 - p) / 0.12);
    play(hero, [{ clip: C.idle }, { ...C.jog.layer(hero.rig, u * length), weight }], local, p<.22 ? "doubtful" : "determined", {cue:payoff,reaction:.26});
    C.jog.plant(hero.rig, u * length, {
      path: d => walkAlong(approach, d / length, { ahead: 2.3 }), audit, ground: .02, weight,
    });
    lookAt(hero.rig, V(TERMINAL.x, 3.2, TERMINAL.z), { weight: 0.55, body: 0.18 });
    s.flicker = 0.4; focus.set(hero.rig.object.position.x, 2.5, hero.rig.object.position.z);
  }
  if (id === "s10" || id === "s11") {
    place(hero, TERMINAL.x, TERMINAL.z + 1.6, PI);
    const typing = id === "s10";
    play(hero, typing ? [{ clip: C.type }] : [{ clip: C.type, weight: 0.6 }, { clip: C.gasp, weight: 0.5, fade: 0.2 }], local, typing ? "sidelong" : "gasp");
    if (typing) {
      lookAt(hero.rig, V(TERMINAL.x, 3.54, TERMINAL.z), { weight: 0.65, body: 0 });
      const pause=smooth((local-.5)/.23)*(1-smooth((local-.93)/.21));
      hero.rig.nudgeJoint("Neck",.14*pause,.08*pause,-.08*pause);
      hero.rig.nudgeJoint("UpperTorso", -.15+.035*pause);
      for (const { side, sample } of handTracks) {
        const { target, key, depth } = sample(local);
        // The forward edge touches the key first. A flat one-stud hand covers the whole keyboard.
        const pitch = -.46 + .12 * smooth((target.y - KEYBOARD.top) / .15);
        reachHand(hero.rig, side, target, {
          orientation: new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), pitch),
          contact: V(0, -.15, -.49),
        });
        s.keys.push({ key, depth, target, side });
      }
    }
    s.screen = 1; s.screenReveal = id === "s11" ? clamp01(local / 0.5) : 0; s.flicker = 0.3;
    if (id === "s11") hero.rig.object.visible = false; // the camera is where the hero's head would be
    focus.set(TERMINAL.x, 2.8, TERMINAL.z);
  }
  if (id === "s12" || id === "s13") {
    const t12 = id === "s12" ? local : at("s12").dur + local;
    s.shatter = clamp01(t12 / 1.1); s.vaultOpen = easeInOut(clamp01((t12 - 0.3) / 0.9)); s.reveal = t12;
    s.screen = 1; s.screenReveal = 1;
    place(hero, TERMINAL.x - 1.5, TERMINAL.z + 2.2, PI * 0.15);
    if (id === "s12") play(hero, [{ clip: C.idle }, { clip: C.cheer, at: 0.16, fade: 0.2 }], local, "laugh");
    else {
      s.heroRank = local >= rank ? "one" : "last";
      play(hero, [{ clip: C.idle }, { clip: C.celebrate, at: jumpStart(payoff), fade: 0.12 }], local, local < rank ? "gasp" : "beaming", { cue: payoff, reaction: .5 });
      talkBeats(hero.rig, words, local, { amount: 0.7 });
    }
    focus.set(PX, 5, VAULT.z + 10);
  }
  for (const q of all) if (q.rig.object.visible) q.rig.updateFace(0);
  for (const q of all) {
    if (id === "s02") continue; // no CTF game ranks in the newspaper story
    if (!q.rig.object.visible) continue;
    // Let the skyline and the dome read clearly above the crowd in the plaza wides.
    if (!street && (crowd.includes(q) || ["s07", "s08", "s09", "s12"].includes(id))) continue;
    if (id === "s14" && shot.dur - local < 0.54) continue;
    if (id === "s15" || (q === hero && id === "s10")) continue; // tight over-shoulder insert
    const won = q === hero && s.heroRank === "one";
    if (q === hero && street && id !== "s04" && id !== "s14") continue;
    const from = q === hero ? (id === "s04" ? payoff-.045 : id === "s13" ? rank : -1) : -1;
    placeTag(won ? cast.winner : q.tag, q.rig, local, { from });
  }
  return { state: s, focus, grips, confettiZ };
}
