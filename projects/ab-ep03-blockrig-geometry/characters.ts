// The cast, built with BlockRig's avatar mode: BodyColors + drawn Shirt/Pants templates (their CTF jerseys and
// hoodies), props welded on by attachments, and a floating rank tag over every head. With the Roblox items
// (assets/roblox, the default once downloaded): premium catalog hair and anime face accessories per emotion;
// without them: procedural hair only.
import * as THREE from "three";
import reactions from "../../assets/reactions.json";
import { reactionItem } from "./reactions.js";
import { createFace, createRig } from "blockrig";
import { avatarRig, defaultAvatar, type RobloxBody } from "blockrig/roblox";
import { hoodie, teamJacket, chefJacket, uniformShirt, tee, cargo, jeans, shorts } from "./wardrobe";
import { hair, baseballCap, chefHat, headphones, visor, glasses, outlined, AT, type HairStyle } from "./props";
import { createVisualRefiner, faceDecalFit, followThrough, avatarAmbient, rng, nameTag, appDevice } from "blockrig/video";
import type { RobloxCast, RobloxHair } from "./roblox";
type FaceImages=Record<string,HTMLImageElement>;

export type Person = {
  face: ReturnType<typeof createFace> | null; decal?: THREE.Mesh; layeredDecals: Set<string>;
  decalOffsets: Map<string, number>; restingFace?: string; expression?: string;
  refinement: ReturnType<typeof createVisualRefiner>;
  lens?: THREE.Group; headset?: THREE.Object3D; loose?: ReturnType<typeof followThrough>[]; rig: any; tag: THREE.Sprite; laptop?: THREE.Object3D; name: string; faceSets?: Record<string, THREE.Object3D[]> };
type Rb = { decals: Record<string, HTMLImageElement>; avatar?: RobloxBody | null; outfit?: string; hair?: RobloxHair; headset?: RobloxHair; clothing: RobloxCast["clothing"]; faces?: Record<string, RobloxHair[]>; skin?: string };
export type Cast = { winner: THREE.Sprite; hero: Person; baker: Person; kids: Person[]; pros: Person[]; crowd: Person[]; all: Person[]; animations: RobloxCast["animations"] };

const skin = (c: string) => ({ HeadColor3: c, TorsoColor3: c, LeftArmColor3: c, RightArmColor3: c, LeftLegColor3: c, RightLegColor3: c });
const SKINS = ["#f1c27d", "#e0ac69", "#c68642", "#8d5524", "#ffdbac", "#f5d0b5", "#a5683f", "#6b4226"];

function person(name: string, o: {
  skin: string; shirt: HTMLCanvasElement; pants: HTMLCanvasElement; shape?: string; scale?: object; hair?: THREE.Object3D;
  hat?: THREE.Object3D; face?: THREE.Object3D; neck?: THREE.Object3D; back?: THREE.Object3D; rank: string; rankColour?: string; expression?: string; seed?: number;
  rb?: Rb;
}): Person {
  const rb = o.rb, outfit = rb?.outfit;
  const clothing = {
    shirt: (outfit && rb?.clothing[outfit + "Shirt"]) || o.shirt,
    pants: (outfit && rb?.clothing[outfit + "Pants"]) || o.pants,
  };
  const colour = rb?.skin ?? o.skin;
  const scale = o.shape === "child" ? { height: 0.83, width: 0.76, depth: 0.8 }
    : o.shape === "buff" ? { width: 1.08 } : o.shape === "slender" ? { width: 0.88 }
    : o.shape === "tall" ? { height: 1.08 } : {};
  const rig = rb?.avatar
    ? avatarRig({ avatar: rb.avatar, scale, skin: colour, clothing, outline: 0.022, shadows: true })
    : createRig({ shape: o.shape as any, scale: o.scale, bodyColors: skin(colour), clothing, outline: 0.035, shadows: true });
  // Keep the hair from casting a hard shadow across the eyes.
  const wear = (a: RobloxHair, color = 0xffffff) => {
    const obj = rig.addAccessory(a.mesh, { attachment: a.attachment, map: a.map, scale: a.scale, offset: a.offset, color });
    obj.castShadow = false;
    return obj;
  };
  const loose: ReturnType<typeof followThrough>[] = [];
  const hairItem = rb?.hair ? wear(rb.hair) : undefined;
  if (!hairItem && o.hair) {
    rig.attachTo(o.hair, "HairAttachment");
    loose.push(followThrough(o.hair, { seed: o.seed }));
  }
  // Roblox face accessories (one set per emotion), all attached, shown per shot by act()
  const cheeks: THREE.Mesh[] = [];
  let faceSets: Record<string, THREE.Mesh[]> | undefined;
  if (o.rb?.faces) {
    const made = new Map<RobloxHair, THREE.Mesh>();
    faceSets = Object.fromEntries(Object.entries(o.rb.faces).map(([emotion, items]) => [emotion, items.filter(Boolean).map((f) => {
      if (!made.has(f)) { const m = wear(f); m.visible = false; made.set(f, m); if (f.cheek) cheeks.push(m); }
      return made.get(f)!;
    })]));
  }
  const headset=rb?.headset ? wear(rb.headset,0x39eccd) : undefined;
  if(!headset && o.hat)rig.attachTo(o.hat,"HatAttachment");
  if (o.face) rig.attachTo(o.face, "FaceFrontAttachment", AT([0, -0.1, 0]));
  if (o.neck) rig.attachTo(o.neck, "HairAttachment");
  if (o.back) rig.attachTo(o.back, "BodyBackAttachment", AT([0, 0, -0.32]));
  if (o.back) loose.push(followThrough(o.back, { seed: o.seed, pivot: new THREE.Vector3(0, 0, -.32), amount: .8 }));
  const refinement = createVisualRefiner(rig, {
    hair: hairItem ? [hairItem] : [], headwear: headset ? [headset] : [], faces: faceSets, cheeks,
  });
  if (hairItem && rb?.hair) loose.push(followThrough(hairItem, {
    pivot: new THREE.Vector3().fromArray(rb.hair.attachment.cframe.pos), seed:o.seed, amount:.65,
  }));
  // https://create.roblox.com/docs/reference/engine/classes/Decal
  const layeredDecals = new Set(rb?.faces ? Object.entries(reactions).filter(([, r]) => "eyes" in r).map(([key]) => key) : []);
  const face = rb && Object.keys(rb.decals).length ? createFace({ images: rb.decals, size: rb.faces ? 512 : 1000 }) : null;
  const fit = faceDecalFit(rig);
  const decal = face ? rig.addFaceDecal(face, fit) : undefined;
  if (decal) decal.visible = false;
  const decalOffsets = new Map<string, number>();
  for (const [key, image] of Object.entries(rb?.decals ?? {})) {
    if (!layeredDecals.has(key)) decalOffsets.set(key, faceDecalFit(rig, image).y - fit.y);
  }
  avatarAmbient(rig.object, name==="hero" ? .085 : .065);
  const tag = nameTag(o.rank, { color: o.rankColour ?? "#00e5ff", height: name === "hero" ? 0.54 : 0.42 })!;
  const restingFace = name === "hero" ? "deadpan" : o.expression;
  return { rig, tag, name, faceSets, face, restingFace, decal, decalOffsets, layeredDecals, refinement, loose, headset: headset ?? (name==="hero" ? o.hat : undefined) };
}
function backpack(colour: string) {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: colour, roughness: 0.75 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.4, 0.55), m); g.add(outlined(b));
  const p = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.55, 0.2), new THREE.MeshStandardMaterial({ color: "#222", roughness: 0.8 })); p.position.set(0, -0.3, 0.35); g.add(outlined(p));
  return g;
}
// The team standings are visible on each laptop in the plaza.
function laptop(lines: string[], color: string) {
  return appDevice("laptop", { app: "terminal", shell: "bash", banner: false, prompt: false,
    fontSize: 34, lines: lines.map(out => ({ out, color: "#39ff88" })) }, { color, px: 512, detailed: true });
}

/** Only Decal images resolved by the Roblox cast loader for this project. */
export function reactionDecals(rb: RobloxCast): Record<string, HTMLImageElement> {
  const decals: Record<string, HTMLImageElement> = {};
  for (const [name, r] of Object.entries(reactions)) {
    const image = rb.decals[reactionItem(rb, r)];
    if (image && (!("eyes" in r) || rb.faces[r.eyes])) decals[name] = image;
  }
  return decals;
}

/** Roblox face accessories per emotion (manifest keys in assets/manifest.json), for a boy's or a girl's set of faces. */
export function faceSets(rb: RobloxCast | null, who: "boy" | "girl"): Record<string, RobloxHair[]> {
  const F = (...names: string[]) => names.map((n) => rb?.faces[n]).filter(Boolean) as RobloxHair[];
  // one face (or a face plus an overlay, like a blush) per emotion; a missing item falls back to the next name
  const or = (...names: string[]) => { const f = names.map((n) => rb?.faces[n]).find(Boolean); return f ? [f] : []; };
  const blush = F("faceBlush").map(item => ({ ...item, cheek: true }));
  const boyFaces = (): Record<string, RobloxHair[]> => ({ neutral: or("faceFang", "faceRanker"), happy: F("faceFang"), grin: or("faceLaugh", "faceFang"), laugh: or("faceLaugh", "faceFang"), smug: F("faceFang"), wink: F("faceFang"),
    embarrassed: [...F("faceAnime"), ...blush], determined: F("faceRanker"), angry: F("faceRanker"), furious: [...F("faceRanker"), ...F("faceAngerVein")], shocked: F("facePotato"), scared: F("facePotato"),
    sad: F("faceCrying"), hurt: F("faceCrying"), sleepy: or("faceSleepy", "faceAnime"), dazed: or("faceDizzy", "facePotato") });
  const girlFaces = (): Record<string, RobloxHair[]> => ({ neutral: or("faceSmile", "faceHearts"), happy: F("faceSmile"), grin: F("faceSmile"), laugh: or("faceLaugh", "faceSmile"), smug: F("faceHearts"), wink: F("faceHearts"),
    embarrassed: [...F("faceHearts"), ...blush], determined: F("faceSharpEyes"), angry: F("faceSharpEyes"), furious: F("faceSharpEyes", "faceAngerVein"), shocked: F("faceChibi"), scared: F("faceChibi"),
    sad: F("faceCrying"), hurt: F("faceCrying"), sleepy: or("faceSleepy", "faceSparkle"), dazed: or("faceDizzy", "faceChibi") });
  const sets = who === "boy" ? boyFaces() : girlFaces();
  if (who === "girl" && sets.neutral.length) sets.neutral.push(...blush);
  for (const [name, r] of Object.entries(reactions)) {
    const item = reactionItem(rb, r), { fallback } = r;
    const face = rb?.faces[item];
    if (face) sets[name] = [face];
    else if ("eyes" in r && rb?.decals[item] && rb.faces[r.eyes]) sets[name] = F(r.eyes);
    else if ("eyes" in r || !rb?.decals[item]) sets[name] = sets[fallback]?.length ? sets[fallback] : sets.neutral;
  }
  return sets;
}

/** Apply once to the current pose, after camera and echo sampling. Preserve prop and partner contacts. */
export function refineCast(cast: Cast, camera: THREE.Camera, id: string) {
  for (const actor of cast.all) {
    if (!actor.rig.object.visible || !actor.rig.head.visible) continue;
    const lead = actor === cast.hero;
    const contact = lead ? ["s10","s20","s21"].includes(id) :
      actor === cast.baker || cast.pros.includes(actor) || ["s14","s15","s16"].includes(id);
    actor.refinement.update(camera, {
      lockedArms: contact ? ["Left","Right"] : lead && id === "s16" ? ["Left"] : [],
    });
  }
}

export function buildCast(rb: RobloxCast | null = null, privateFaces?:FaceImages): Cast {
  const avatar = defaultAvatar(rb), decals = rb ? reactionDecals(rb) : {};
  const sets = { boy: faceSets(rb, "boy"), girl: faceSets(rb, "girl") };
  const look = (who: "boy" | "girl", hair?: string, outfit?: string): Rb | undefined => {
    if (!rb || !Object.keys(rb.faces).length) return privateFaces ? {decals:privateFaces,clothing:{}} : undefined;
    const faces = { ...sets[who] };
    const hero = outfit === "hero";
    if (hero) {
      if (rb.faces.funNervous) faces.embarrassed = [rb.faces.funNervous];
      if (rb.faces.funCry) faces.sad = [rb.faces.funCry];
      if (rb.faces.funGrin) faces.happy = [rb.faces.funGrin];
      if (rb.faces.funSmirk) faces.smug = [rb.faces.funSmirk];
      if (rb.faces.funLaugh) faces.laugh = [rb.faces.funLaugh];
    }
    return { avatar, outfit, clothing: rb.clothing, headset: hero ? rb.hair.headset : undefined,
      hair: hair ? rb.hair[hair] : undefined, faces, decals, skin: faces.neutral?.find(f => f.plate)?.plate ?? undefined };
  };
  const proStyles = ["h4Hair","g5Hair","n2Hair","n3Hair"];
  const hero = person("hero", { rb: look("boy", "heroHair", "hero"),
    skin: "#f1c27d", shirt: hoodie("#2b2f3a", "#19e3c4", "{ }"), pants: cargo("#4a4f5c", "#f2f2f2", "#19e3c4"),
    hair: hair("messy", "#2a1d14", { streak: "#19e3c4", seed: 4 }), hat: headphones("#19e3c4", "#19e3c4"),
    rank: "#8,000,000,000", rankColour: "#ff4d5e", expression: "neutral", seed: 2,
  });
  const baker = person("baker", {
    skin: "#8d5524", shape: "buff", shirt: chefJacket(), pants: jeans("#33363d", "#2a2a2a", "#ffd166"),
    hat: chefHat(), rank: "#4,021", rankColour: "#ffd166", expression: "happy", seed: 5, rb: look("boy"), // under his chef hat
  });
  const kids = [
    person("kid1", { skin: "#ffdbac", shape: "child", scale: { head: 1.15 }, shirt: uniformShirt("#e63946"), pants: shorts("#1d3557"), hair: hair("pigtails", "#6b3a1e", { tie: "#ff4d8d", seed: 7 }), back: backpack("#ff7eb6"), rank: "#77", rankColour: "#7bff8a", expression: "grin", seed: 8, rb: look("girl", "sisterHair") }),
    person("kid2", { skin: "#c68642", shape: "child", scale: { head: 1.15 }, shirt: uniformShirt("#2a9d8f"), pants: shorts("#1d3557"), hair: hair("buzz", "#1a1a1a"), hat: baseballCap("#ffb703"), back: backpack("#4cc9f0"), rank: "#78", rankColour: "#7bff8a", expression: "grin", seed: 9, rb: look("boy") }), // keeps his cap
  ];
  const proHair: [HairStyle, string][] = [["spiky", "#f72585"], ["slick", "#e9ecef"], ["swept", "#7209b7"], ["bun", "#111111"]];
  const pros = proHair.map(([style, colour], i) => {
    const trim=["#48d9ff","#ffd052","#ff2e88","#b18bff"][i];
    // Keep the weld on the head. Rotate only the glasses around their temples.
    const lens=i===2 ? visor(trim) : undefined;
    const frame=lens ? new THREE.Group() : undefined;
    if(frame && lens) frame.add(lens);
    const p = person(`pro${i}`, {
      skin: SKINS[(i * 3 + 1) % SKINS.length], shape: i % 2 ? "slender" : "tall", shirt: teamJacket("#222334", trim, String(i + 1).padStart(2, "0")), pants: cargo("#252637", "#141521", trim),
      hair: hair(style, colour, { seed: 20 + i, streak: i === 2 ? "#ff2e88" : undefined }), face: frame ?? (i===0 ? glasses("#143a5b") : undefined), rank: `#${i + 1}`, rankColour: "#ffd60a", expression: "determined", seed: 30 + i,
      rb: look(i % 2 ? "girl" : "boy", proStyles[i]),
    });
    p.lens=lens;
    p.laptop = laptop(["WORLD FINAL", "TEAM " + (i + 1), "VAULT LOCKED"], "#1d1f26");
    return p;
  });
  const r = rng(99), crowd: Person[] = [];
  const shirts = () => { const c = ["#e63946", "#2a9d8f", "#f4a261", "#8338ec", "#3a86ff", "#fb5607", "#06d6a0", "#ffbe0b"][Math.floor(r() * 8)]; const k = r(); return k < 0.4 ? tee(c, ["0x41", "pwn", "root", "GG", "</>", "nop"][Math.floor(r() * 6)]) : k < 0.75 ? hoodie(c, "#ffffff", ["#", "$_", "~/"][Math.floor(r() * 3)]) : teamJacket(c, "#ffffff", String(10 + Math.floor(r() * 89)), "TEAM"); };
  const pants = () => { const k = r(); return k < 0.45 ? jeans() : k < 0.8 ? cargo(["#3d405b", "#264653", "#5f0f40"][Math.floor(r() * 3)]) : shorts(["#023047", "#6a040f"][Math.floor(r() * 2)]); };
  const styles: HairStyle[] = ["messy", "swept", "spiky", "bun", "afro", "slick", "pigtails", "buzz"];
  const hairCols = ["#1a1a1a", "#3b2414", "#8a5a2b", "#d9b26f", "#b33c2a", "#5a189a", "#00b4d8", "#e5e5e5"];
  for (let i = 0; i < 12; i++) {
    const k = r(), girl = i % 2 === 1;
    const style = (girl ? ["g6Hair", "n1Hair", "g5Hair", "n3Hair", "sisterHair", "g6Hair"]
      : ["h5Hair", "h7Hair", "h4Hair", "n0Hair", "h6Hair", "n2Hair"])[i >> 1];
    const outfit = ["n2", "sister", undefined, "mom", "n0", undefined][i % 6];
    crowd.push(person(`crowd${i}`, {
      skin: SKINS[Math.floor(r() * SKINS.length)], shape: ["classic", "slender", "classic", "buff", "tall"][Math.floor(r() * 5)], shirt: shirts(), pants: pants(),
      hair: hair(styles[Math.floor(r() * styles.length)], hairCols[Math.floor(r() * hairCols.length)], { seed: 50 + i, streak: r() < 0.25 ? "#19e3c4" : undefined }),
      face: k < 0.3 ? glasses() : undefined, hat: k > 0.8 && style !== "g5Hair" ? headphones(["#ff2e88", "#19e3c4", "#ffd166"][i % 3], "#ffffff") : undefined,
      rank: `#${(Math.floor(r() * 9_000_000) + 1000).toLocaleString("en-US")}`, rankColour: "#19e3c4", expression: ["chiseled","rosy","knowing","freckles","raisedbrow","happy","sidelong","beaming","smirk","pout","grin","swagger"][i], seed: 60 + i,
      rb: look(girl ? "girl" : "boy", style, outfit),
    }));
  }
  // everyone in the street gets a laptop for the last shot (view-source, green screens)
  [...crowd, baker, ...kids].forEach((c, i) => {
    c.laptop = laptop(["WORLD FINAL", "VAULT OPEN", "RANK   #1"], ["#2a2d34", "#3b2f4a", "#24343b"][i % 3]);
  });
  const all = [hero, baker, ...kids, ...pros, ...crowd];
  return { hero, baker, kids, pros, crowd, all, animations: rb?.animations ?? {}, winner: nameTag("#1", { color: "#ffd60a", height: 0.76 })! };
}
