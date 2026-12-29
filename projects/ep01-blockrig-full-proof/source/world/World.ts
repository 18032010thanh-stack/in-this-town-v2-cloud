// A tree-lined shopping street and the Vault plaza across town.
// Built once; update(state, time, focus) poses everything for one frame from the story state.
import type { CascadeOptions } from "blockrig/video";
import * as THREE from "three";
import { vaultEffects } from "./Volley";
import { domeMaterial, hologramMaterial, glow, tick } from "./vfx";
import { STREET, LANES, BAKERY, SCHOOL, HERO_STREET, PX, VAULT, TERMINAL, KEYBOARD, BARRIER_Z } from "./layout";
import { CSM } from "three/examples/jsm/csm/CSM.js";
import { smooth, createSkyCache, createCascades, lightShaft, beveledBox, keyBank, windowBlinds, streetTrim, vehiclePass, tileRelief, auditAssets, exposureMultiplier, wetSurface, rainCover, wetGlass, treeCanopy, treeWind, grassPatch, dustMotes, humanScale, Plan, rect, circle, rng } from "blockrig/video";
import { applyLook, createLighting, createWeather, LOOK, type Daylight, type Weather, type AssetLibrary } from "../kit";
import { SHOPS, SKYSCRAPERS } from "./assets";

export type WorldState = {
  keys: { side:"Left"|"Right"; key: number; depth: number; target: THREE.Vector3 }[];
  receipt: number; sql: number; schoolGlitch: number;
  attackTime: number; alarm: number; flicker: number; shatter: number;
  sources: THREE.Vector3[];
  drones: number; dronesFall: number; vaultOpen: number; reveal: number;
  heroRank: "hidden" | "last" | "one"; screen: number; screenReveal: number; streetSource: number;
};

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d")!; draw(g);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.userData.redraw = (d: (g: CanvasRenderingContext2D) => void) => { g.clearRect(0, 0, w, h); d(g); t.needsUpdate = true; }; return t;
};
const neonText = (g: CanvasRenderingContext2D, s: string, x: number, y: number, size: number, col: string, align: CanvasTextAlign = "center") => {
  g.font = `800 ${size}px Consolas, monospace`; g.textAlign = align; g.textBaseline = "middle"; g.shadowColor = col; g.shadowBlur = Math.min(3, size * 0.06); g.fillStyle = col; g.fillText(s, x, y); g.shadowBlur = 0;
};
const neon = (colour: string) => new THREE.MeshBasicMaterial({ color: colour, toneMapped: false });
const std = (colour: string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: colour, roughness: 0.6, ...o });
function boxAt(parent: THREE.Object3D, w: number, h: number, d: number, x: number, y: number, z: number, mat: THREE.Material, shadow = true, bevel = 0) {
  const m = new THREE.Mesh(beveledBox(w, h, d, bevel), mat); m.position.set(x, y, z); m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m;
}
function holo(parent: THREE.Object3D, tex: THREE.Texture, w: number, h: number, colour: string, x: number, y: number, z: number, ry = 0) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), hologramMaterial(tex, colour)); m.position.set(x, y, z); m.rotation.y = ry; parent.add(m); return m;
}

export function buildWorld(renderer: THREE.WebGLRenderer, scene: THREE.Scene, lib: AssetLibrary, m = humanScale(5.1), shadows: CascadeOptions = {}) {
  const trees: THREE.Object3D[] = [], crowns: THREE.InstancedMesh[] = [];
  const grassRoots: THREE.Vector3[] = [], scatter = rng(247);
  function plantGrass(x: number, y: number, z: number) {
    for (let i = 0; i < 14; i++) {
      const a = i * 2.4, radius = .44 + scatter() * .77;
      grassRoots.push(new THREE.Vector3(x + radius*Math.cos(a), y, z + radius*Math.sin(a)));
    }
  }
  const root = new THREE.Group(), r = rng(7);
  applyLook(renderer);
  const skies=createSkyCache(renderer);
  const lighting = createLighting({ sky: false, shadowSize: 32, shadowMap: 2048 });
  root.add(lighting.root);
  let cascades: ReturnType<typeof createCascades> | undefined;
  function makeTree(name: string, height: number, seed: number) {
    const tree = lib.model(name, { height, shadows: true });
    const crown = treeCanopy({ height, base: height * (name === "treeLarge" ? 0.42 : 0.22), radius: Math.min(2.5,height*(.213+.033*Math.sin(seed*1.7))), seed });
    tree.add(crown); crowns.push(crown);
    trees.push(tree);
    return tree;
  }
  const haze = new THREE.FogExp2("#c4dcf1", 0.004);
  scene.fog = haze;

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), std("#838589"));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; root.add(ground);
  const street = new THREE.Group(); root.add(street);

  const asphalt = lib.pbr("asphalt", { repeat: [STREET.roadHalf * 2 / 6, 260 / 6], color: "#a2aeba", roughness:.78 });
  const slabs = lib.pbr("concrete", { repeat: [(STREET.buildingsAt - STREET.roadHalf) / 4, 260 / 4], color: "#f5efdf" });
  const roadMesh = new THREE.Mesh(new THREE.BoxGeometry(STREET.roadHalf * 2, 0.04, 260), asphalt); roadMesh.position.set(0, 0.005, -60); roadMesh.receiveShadow = true; street.add(roadMesh);
  for (const s of [-1, 1]) {
    boxAt(street, STREET.buildingsAt - STREET.roadHalf, 0.25, 260, s * (STREET.roadHalf + STREET.buildingsAt) / 2, 0.12, -60, slabs).userData.label = "sidewalk";
  }
  const edges = streetTrim({ width: STREET.roadHalf * 2, length: 260, rise: .256, crossing: SCHOOL.z + 60, seed: 35 });
  edges.root.position.set(0,.025,-60);
  street.add(edges.root);

  // ---- the 2D plan (Plan from blockrig/video) before anything is placed: road and sidewalks, and a stage in front of
  // the bakery and in front of the school and the hero's spot (where the s01-s06 cameras stand and people act).
  // Buildings, props, lamps and cars go only where they fit; PlanLab draws it from above.
  const plan = new Plan(), Z0 = 30, Z1 = -190, midZ = (Z0 + Z1) / 2, len = Z0 - Z1, kerb = STREET.roadHalf + 1.5;
  plan.zone("road", rect(0, midZ, STREET.roadHalf * 2, len), "#555");
  for (const s of [-1, 1]) plan.zone(`sidewalk${s > 0 ? "R" : "L"}`, rect(s * (STREET.roadHalf + STREET.walkHalf) / 2, midZ, STREET.walkHalf - STREET.roadHalf, len), "#bbb");
  // the townsfolk's walking lanes: nothing stands in them (they would walk through it)
  for (const s of [-1, 1]) for (const lane of ["inner", "outer"] as const) plan.zone(`lane${s > 0 ? "R" : "L"}-${lane}`, rect(s * LANES[lane], midZ, LANES.width, len), "#5dade2");
  const stage = (name: string, x0: number, x1: number, z0: number, z1: number) => plan.zone(name, rect((x0 + x1) / 2, (z0 + z1) / 2, Math.abs(x1 - x0), Math.abs(z1 - z0)), "#f2c94c");
  stage("stage-bakery", kerb, STREET.buildingsAt - 0.2, BAKERY.z - 8, BAKERY.z + 8);
  stage("stage-school-hero", -(STREET.buildingsAt - 0.2), -kerb, SCHOOL.z - 12, HERO_STREET.z + 5);
  // the two set pieces first (their own fronts are the stages), so the street's buildings make room for them
  plan.place("bakery", rect(BAKERY.x + 4.65, BAKERY.z, 5.1, 9), { force: true, except: ["stage-bakery"], color: "#9b59b6" });
  plan.place("school", rect(SCHOOL.x - 6, SCHOOL.z, 8, 16), { force: true, except: ["stage-school-hero"], color: "#9b59b6" });

  // Keep the street open to the sky. Set taller buildings back behind the shops.
  for (const side of [-1, 1]) for (let z = 26, i = 0; z > -147; i++) {
    const name = SHOPS[Math.floor(r() * SHOPS.length)];
    const b = lib.model(name, { scale: m(3) / 0.4, shadows: true }), size = b.userData.size as THREE.Vector3;
    const along = size.x, deep = size.z, zc = z - along / 2;
    let x = side * (STREET.buildingsAt + deep / 2 + r() * 1.5);
    if (!plan.place(`building${side > 0 ? "R" : "L"}${i}`, rect(x, zc, deep, along))) {
      x += side * 8; // behind the set piece
      if (!plan.place(`building${side > 0 ? "R" : "L"}${i}`, rect(x, zc, deep, along))) { z -= along + 1.5 + r() * 2.5; continue; }
    }
    // Give the plaster on each shop a different wash without mutating the shared GLTF material.
    const paint = ["#ffe0bc", "#a4d8e4", "#f9ad8e", "#f4deb4", "#9bd5c2"];
    b.traverse((part) => {
      if (!(part instanceof THREE.Mesh)) return;
      part.material = part.material.clone();
      part.material.color.set(paint[(i + (side > 0 ? 2 : 0)) % paint.length]);
    });
    b.position.set(x, 0, zc); b.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2; street.add(b);
    // Projecting cornices and shop colours alternate along each block.
    const front=x-side*(deep/2+.055), width=Math.min(11,along*.69);
    const shade=std(["#166681","#ba4843","#18786d","#343557"][(i+(side>0?2:0))%4]);
    if(size.y>8 && along>5){
      const canopy=boxAt(street,1.37,.29,width,front-side*.42,6.47,zc,shade);
      canopy.rotation.z=side*.13;
      boxAt(street,.12,.18,width,front-side*1.08,6.31,zc,neon("#ffdda1"),false);
      if(i%3!==1)boxAt(street,.43,.28,along*.97,front,size.y-.44,zc,std("#f0e8db"));
    }
    z -= along + 1.5 + r() * 2.5;
  }
  const soil = new THREE.CylinderGeometry(1.44, 1.44, .02, 12), earth = std("#59473a", { roughness: .96 });
  for (const side of [-1, 1]) {
    for (let z = 18; z > -182; z -= 23) {
      const highrise = lib.model(SKYSCRAPERS[Math.floor(r() * SKYSCRAPERS.length)], { width: 17 + 3 * r(), shadows: false });
      const size = highrise.userData.size as THREE.Vector3;
      const x = side * (56 + r() * 9);
      if (!plan.place(`tower-${side}-${z}`, rect(x, z, size.x, size.z))) continue;
      highrise.position.set(x, 0, z);
      street.add(highrise);
    }
    for (let z = 20; z > -140; z -= 15) {
      const x = side * 13.5;
      if (!plan.place(`tree-${side}-${z}`, circle(x, z, 2.4), { color: "#568945" })) continue;
      const tree = makeTree(r() < 0.5 ? "treeLarge" : "treeSmall", 9 + r() * 3, side * 101 + z);
      tree.position.set(x, 0.25, z);
      tree.rotation.y = r() * Math.PI;
      street.add(tree);
      const pit = new THREE.Mesh(soil, earth);
      pit.position.set(x, .25, z); pit.receiveShadow = true; pit.userData.noCollide = true;
      street.add(pit); plantGrass(x, .259, z);
    }
  }
  // Street lamps and roadside furniture
  for (const s of [-1, 1]) for (let z = s < 0 ? 14 : 20; z > -120; z -= 26) {
    if (Math.abs(z - (s < 0 ? SCHOOL.z : BAKERY.z)) < 12) continue;
    if (!plan.place(`light${s > 0 ? "R" : "L"}${z}`, circle(s * (STREET.roadHalf + 0.53), z, 0.35, 8), { except: [`sidewalk${s > 0 ? "R" : "L"}`], color: "#f1c40f" })) continue;
    const l = lib.model("streetLight", { height: m(4.1), shadows: true }); l.position.set(s * (STREET.roadHalf + 0.53), 0.25, z); l.rotation.y = s < 0 ? -Math.PI / 2 : Math.PI / 2; street.add(l);
  }
  // street props (Kenney City Kit Roads: dumpsters, cones, traffic lights, signs) on the sidewalks, wherever they fit
  // (never on a stage); parked cars (Kenney Car Kit) further down, clear of each other
  const heights = { dumpster: 1.15, cone: 0.62, trafficLight: 3.6, signStreet: 2.7, barrier: 1 };
  const props = Object.keys(heights) as (keyof typeof heights)[];
  for (let z = 24, k = 0; z > -130; z -= 7 + r() * 5, k++) for (const s of [-1, 1]) {
    if (r() < 0.35) continue;
    // its real footprint (the model's measured size, turned to face the street), just beyond the outer lane
    const name = props[Math.floor(r() * props.length)], f = lib.model(name, { height: m(heights[name]), shadows: true }), sz = f.userData.size as THREE.Vector3;
    const px = s * (LANES.outer + LANES.width / 2 + 0.3 + sz.z / 2);
    if (!plan.place(`${name}${s > 0 ? "R" : "L"}${k}`, rect(px, z, sz.z, sz.x), { except: [`sidewalk${s > 0 ? "R" : "L"}`], color: "#e67e22" })) continue;
    f.position.set(px, 0.25, z); f.rotation.y = s > 0 ? -Math.PI / 2 : Math.PI / 2; street.add(f);
  }
  for (let z = -45; z > -130; z -= 26) for (const s of [-1, 1]) {
    const car = lib.model(["sedan", "taxi", "police", "suv"][Math.floor(r() * 4)], { width: m(1.76) });
    const size = car.userData.size as THREE.Vector3;
    const cx = s * (STREET.roadHalf - size.x / 2 - 0.32), cz = z + s * 6;
    if (s > 0) continue; // leave a full lane for the taxi
    if (!plan.place(`car${s > 0 ? "R" : "L"}${z}`, rect(cx, cz, size.x, size.z), { except: ["road"], color: "#e67e22" })) continue;
    car.position.set(cx, 0.025, cz); car.rotation.y = s > 0 ? Math.PI : 0; street.add(car);
  }

  const taxi = lib.model("taxi", { width: m(1.76) });
  taxi.userData.noCollide = true; // moving, clear of the acting area before the street fills
  street.add(taxi);
  const lane = STREET.roadHalf/2;
  const drive = vehiclePass(taxi, {
    start: new THREE.Vector3(lane,.025,5), end: new THREE.Vector3(lane,.025,-148),
    wheels: part => /^wheel-(front|back)-(left|right)$/.test(part.name), speed: 12.4,
  });

  // ---- bakery: storefront, awning, counter with bread, a receipt hologram ----
  const bakery = new THREE.Group(); bakery.position.set(BAKERY.x, 0, BAKERY.z); bakery.userData.label = "bakery"; street.add(bakery);
  plan.place("bakery counter", rect(BAKERY.x - 0.4, BAKERY.z, 1.36, 5.9), { force: true, except: ["stage-bakery", "sidewalkR", "laneR-outer"], color: "#9b59b6" }); // juts onto the sidewalk: walkers step out there
  const ivory = std("#fff1ce"), terracotta = std("#d9483c"), oak = std("#9f512a");
  const windowPane = std("#42637a", { roughness: 0.18, metalness: 0.18 });
  boxAt(bakery, 3.7, 9, 9, 5.35, 4.5, 0, std("#e9a95c"));
  boxAt(bakery, 6.5, 0.4, 9.5, 4.2, 9, 0, ivory);
  // The serving window looks into a shallow room behind the baker.
  const glaze = std("#a1c5ba", { roughness: .27 });
  boxAt(bakery, .16, 6.2, 8.7, 3.46, 3.55, 0, glaze);
  boxAt(bakery, 1.5, 2.45, 9, 2.75, 7.78, 0, terracotta);
  for (const side of [-1, 1]) {
    boxAt(bakery, 1.6, 6.4, .32, 2.72, 3.42, side * 4.32, ivory);
  }
  for (const side of [-1, 0, 1]) {
    const cupboard = lib.model("cabinet", { width: 2.63 });
    cupboard.rotation.y = -Math.PI/2;
    cupboard.position.set(3.36 - cupboard.userData.size.z/2, 4.85, side*2.65);
    bakery.add(cupboard);
    boxAt(bakery, 1, .065, 2.58, 2.84, 4.83, side*2.65, std("#fff2d3", { emissive: "#ffbf69", emissiveIntensity: 1.6 }));
  }
  boxAt(bakery, 1.34, 2.59, 8.3, 2.69, 1.55, 0, oak);
  boxAt(bakery, 1.42, .11, 8.32, 2.69, 2.9, 0, ivory, true, .032);
  for (const side of [-1, 1]) {
    const item = lib.model(side > 0 ? "coffee" : "herb", { height: side > 0 ? 1.36 : 1.02 });
    item.position.set(2.58, 2.955, 2.52 * side); item.rotation.y = -Math.PI/2 + .18 * side;
    bakery.add(item);
  }
  const taskLight = new THREE.PointLight("#ffdc9a", 5.6, 5);
  taskLight.position.set(2.05,4.51,1.35); bakery.add(taskLight);
  for (let i = 0; i < 11; i++) {
    const stripe = i % 2 ? ivory : terracotta, z = (i - 5) * 0.82;
    boxAt(bakery, 3.5, 0.12, 0.82, 0.5, 7.06, z, stripe).rotation.z = 0.23;
    boxAt(bakery, 0.12, 0.42, 0.82, -1.2, 6.49, z, stripe);
  }
  const counter = m(0.92), top = 0.245 + counter;
  boxAt(bakery, 1.1, counter - 0.18, 5.6, -0.4, 0.245 + (counter - 0.18) / 2, 0, oak).userData.asset = "counter";
  boxAt(bakery, 1.36, 0.18, 5.9, -0.4, top - 0.09, 0, ivory, true, .042);
  const oakTrim = std("#ce7540", { roughness: .51 });
  for (const y of [.43, top - .34]) boxAt(bakery, .065, .13, 5.6, -.98, y, 0, oakTrim, true, .016);
  for (let i = -3; i <= 3; i++) {
    const plank = std(["#a55631", "#bb6134", "#a94e28"][Math.abs(i) % 3], { roughness: .62 });
    boxAt(bakery,.055,counter-.86,.769,-.972,top - counter/2 - .085,i*.795,plank,true,.016);
  }
  for (let i = -2; i <= 2; i++) {
    const loaf = new THREE.Mesh(new THREE.CapsuleGeometry(0.21, 0.5, 4, 8), std("#d98a3a"));
    loaf.rotation.z = Math.PI / 2;
    loaf.rotation.y = 0.25 * i;
    loaf.position.set(-0.4, top + 0.21, i);
    bakery.add(loaf);
    for (const x of [-0.18, 0, 0.18]) boxAt(loaf, 0.2, 0.055, 0.08, 0, x, 0.18, ivory).rotation.y = 0.35;
  }
  const shopLight = new THREE.PointLight("#ffe1af", 4, 6);
  shopLight.position.set(-1, 5.3, 0);
  bakery.add(shopLight);
  const signTex = canvasTex(1024, 256, (g) => neonText(g, "BAKERY", 512, 138, 178, "#fff2bc"));
  holo(bakery, signTex, 6, 1.5, "#ffc35c", 1.95, 8.26, 0, -Math.PI / 2);
  const receiptTex = canvasTex(512, 640, (g) => {
    // Printed notice adapted from the bakery receipt. Ivory sheet, dark ink; a tipped wedding cake reads without captions.
    g.fillStyle="#fff0c5";g.fillRect(0,0,512,640);
    g.fillStyle="#712b30";g.fillRect(16,16,480,79);g.fillStyle="#fff4db";g.textAlign="center";g.font="bold 50px Georgia";g.fillText("TIN NGÀY MAI",256,76);
    g.fillStyle="#2d2030";g.font="bold 90px Georgia";g.fillText("BÁNH",256,197);g.fillText("SẼ RƠI",256,302);
    g.fillRect(30,327,452,7);
    g.save();g.translate(258,454);g.rotate(0.18);
    for(const [x,y,ww,hh] of [[-148,36,296,65],[-109,-28,218,70],[-67,-82,134,65]]){
      g.fillStyle="#a94d56";g.fillRect(x,y,ww,hh);g.fillStyle="#f2ce9c";g.fillRect(x+6,y+6,ww-12,17);
      for(let i=x+14;i<x+ww-10;i+=23){g.beginPath();g.arc(i,y+20,9,0,Math.PI);g.fill();}
    }
    g.fillStyle="#452839";g.fillRect(-169,99,338,13);g.restore();
    g.fillStyle="#43383a";g.fillRect(32,584,448,5);g.fillRect(32,598,284,4);
  });
  const receipt = holo(bakery, receiptTex, 1.52, 1.9, "#e1b187", -1.64, top + 1.23, .62, -Math.PI / 2 + 0.5);

  // ---- school: building, a glitching sign, the SQL hologram ----
  const school = new THREE.Group(); school.position.set(SCHOOL.x, 0, SCHOOL.z); school.userData.label = "school"; street.add(school);
  const brick = std("#c55940"), navy = std("#1e3850");
  const door = m(2.2), floor = m(3);
  school.position.y = 0.245;
  boxAt(school, 8, floor * 2, 16, -6, floor, 0, brick);
  for (const y of [0.55, floor, 2 * floor - 0.15]) boxAt(school, 8.45, 0.42, 16.5, -6, y, 0, ivory);
  for (const z of [-7.6, -3.1, 3.1, 7.6]) boxAt(school, 0.4, 2 * floor, 0.4, -2, floor, z, ivory);
  const windows: ReturnType<typeof windowBlinds>[] = [];
  for (const z of [-5.3, 5.3]) for (const y of [floor / 2, 1.5 * floor]) {
    const room = std("#335467", { emissive: z < 0 ? "#6e5238" : "#113248", emissiveIntensity: .64 });
    boxAt(school, .06, 3, 3.38, -1.94, y, z, room);
    for (const s of [-1,1]) {
      boxAt(school,.46,3.18,.18,-1.74,y,z+s*1.7,ivory,true,.022);
      boxAt(school,.46,.16,3.55,-1.74,y+s*1.51,z,ivory,true,.022);
    }
    const blind = windowBlinds(3.15, 1.32, { count: 7, color: "#adc8c9" });
    blind.mesh.rotation.y = Math.PI / 2;
    blind.mesh.position.set(-1.78, y + .75, z);
    school.add(blind.mesh); windows.push(blind);
    const books = lib.model("books", { width: .61 });
    books.scale.z = .22 / books.userData.size.z;
    books.position.set(-1.77, y-1.43, z+.77); books.rotation.y = Math.PI/2;
    school.add(books);
    const glass = std("#92c8dd", { roughness: .09, metalness: .18, transparent: true, opacity: .22, depthWrite: false });
    boxAt(school,.022,2.85,3.2,-1.652,y,z,glass,false);
    boxAt(school, 0.15, 2.95, 0.12, -1.6, y, z, ivory);
    boxAt(school, 0.15, 0.12, 3.35, -1.6, y + 0.55, z, ivory);
    boxAt(school, 0.6, 0.15, 3.85, -1.7, y - 1.6, z, ivory, true, .024);
  }
  boxAt(school, 0.35, door, 5.6, -1.8, door / 2, 0, navy);
  for (const side of [-1, 1]) {
    boxAt(school, 0.18, door - 1.3, 2.4, -1.56, door / 2 + 0.28, 1.34 * side, windowPane);
    boxAt(school, 0.15, 1, 0.14, -1.38, m(1.05), 0.36 * side, ivory);
  }
  boxAt(school, 2.4, 0.32, 6.45, -0.8, door + 0.16, 0, navy);
  const schoolTex = canvasTex(1024, 256, (g) => neonText(g, "SCHOOL", 512, 138, 180, "#fff5cc"));
  const schoolSign = holo(school, schoolTex, 6, 1.5, "#7bffcb", -1.6, door + 1.62, 0, Math.PI / 2);
  const sqlTex = canvasTex(1024, 256, (g) => neonText(g, "' OR 1=1--", 512, 128, 140, "#ff2e88"));
  const sql = holo(school, sqlTex, 4.4, 1.1, "#ff2e88", 2.4, 5.73, 0, Math.PI / 2);

  // ---- rooftop scoreboard ----
  const boardTex = canvasTex(1024, 640, () => {});
  const drawBoard = (heroRank: WorldState["heroRank"]) => boardTex.userData.redraw((g: CanvasRenderingContext2D) => {
    const won=heroRank==="one", accent=won ? "#74ffd0" : "#ff7391";
    g.fillStyle="#071729"; g.fillRect(0,0,1024,640);
    g.fillStyle="#fcd95c"; g.fillRect(42,47,16,76);
    neonText(g,"WORLD CTF",94,92,104,"#ffde73","left");
    neonText(g,heroRank==="hidden" ? "01:00" : "LIVE",963,97,51,"#a5e6ff","right");
    // Keep the actual rank hidden until the narrator finishes the pause.
    g.fillStyle=won ? "#083e3d" : "#421d35"; g.fillRect(36,158,952,192);
    g.fillStyle=accent; g.fillRect(36,158,12,192);
    neonText(g,"YOU",87,262,102,"#f6f8ff","left");
    neonText(g,won ? "#1" : heroRank==="hidden" ? "#???" : "LAST",932,262,154,accent,"right");
    for(const [i,name] of ["0xDEAD","r00tkit","nullbyte"].entries()){
      const y=408+i*86;
      if(i%2===0){g.fillStyle="#12263c";g.fillRect(36,y-40,952,78);}
      neonText(g,"#"+(i+(won?2:1)),160,y,54,"#ffdc6b","left");
      neonText(g,name,305,y,54,"#ecf7ff","left");
      neonText(g,["1336","1200","1150"][i],812,y,53,"#accde6","right");
    }
  });
  drawBoard("last"); let boardState = "last";
  const frame = std("#354359");
  const display = new THREE.Mesh(new THREE.PlaneGeometry(56, 35), new THREE.MeshBasicMaterial({ map: boardTex, fog: false, toneMapped: false }));
  display.position.set(0, 45, -166);
  street.add(display);
  boxAt(street, 58, 37, 1.2, 0, 45, -166.7, frame, true, .34);
  for (const x of [-19, 0, 19]) {
    boxAt(street, 1.1, 6, 1.2, x, 24, -167, frame);
    const office = lib.model("building-j", { width: 18.9, shadows: false });
    office.scale.y = 23 / office.userData.size.y;
    office.position.set(x, 0, -171.5);
    street.add(office);
  }

  // Fill the gaps below the roof and along the horizon beyond the street.
  for (let i = -3; i <= 3; i++) {
    const block = lib.model(SKYSCRAPERS[(i + 4) % SKYSCRAPERS.length], { width: 18, shadows: false });
    block.scale.y = (34 + r() * 9) / block.userData.size.y;
    block.position.set(19 * i, 0, -210);
    street.add(block);
  }

  // ---- plaza: tiles, barriers, searchlights, the Vault and its dome ----
  const plaza = new THREE.Group(); plaza.position.set(PX, 0, 0); root.add(plaza);
  // The nearest buildings sit beyond the camera orbit and the outer edge of the tiled square.
  for (let i = 0; i < 30; i++) {
    const a = i * 2 * Math.PI / 30;
    const tower = lib.model(SKYSCRAPERS[Math.floor(r() * SKYSCRAPERS.length)], { width: 13 + r() * 5, shadows: false });
    const radius = 100 + r() * 22;
    tower.position.set(radius * Math.sin(a), 0, VAULT.z + radius * Math.cos(a));
    tower.rotation.y = a + Math.PI;
    plaza.add(tower);
  }
  // A lower row hides the far edge of the square between towers.
  for (let i = 0; i < 32; i++) {
    const a = i * 2 * Math.PI / 32;
    const shop = lib.model(i % 2 ? "building-j" : "building-e", { width: 16.2, shadows: false });
    shop.position.set(86 * Math.sin(a), 0, VAULT.z + 86 * Math.cos(a));
    shop.rotation.y = a + Math.PI;
    plaza.add(shop);
    // Leave the south side open for the low orbit and the straight-on crowd shot.
    if (i < 4 || i === 31) continue;
    const tree = makeTree(i % 3 ? "treeLarge" : "treeSmall", 10 + r() * 4, 104 + i);
    tree.position.set(75 * Math.sin(a + 0.08), 0, VAULT.z + 75 * Math.cos(a + 0.08));
    plaza.add(tree);
  }
  // A final layer of offices closes the horizon beyond the plaza.
  for (let i = 0; i < 16; i++) {
    const a = 2 * Math.PI * i / 16;
    const block = lib.model("building-j", { width: 63, shadows: false });
    block.position.set(160 * Math.sin(a), 0, VAULT.z + 160 * Math.cos(a));
    block.rotation.y = a + Math.PI;
    plaza.add(block);
  }
  const tileTex = canvasTex(512, 512, (g) => { g.fillStyle = "#394862"; g.fillRect(0, 0, 512, 512); g.strokeStyle = "#172036"; g.lineWidth = 2; for (let i = 0; i <= 512; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.moveTo(0, i); g.lineTo(512, i); g.stroke(); } });
  tileTex.wrapS = tileTex.wrapT = THREE.RepeatWrapping; tileTex.repeat.set(8, 8);
  const tiles = new THREE.Mesh(new THREE.CircleGeometry(80, 64), new THREE.MeshStandardMaterial({ color: "#ffffff", map: tileTex,
    ...tileRelief({ tiles: 8, repeat: 8 }), roughness: .81, metalness: .035 }));
  tiles.userData.asset = "paving";
  const wetTiles = wetSurface(tiles.material, { roughness: .38, darken: .14, reflection: 1.45 });
  tiles.rotation.x = -Math.PI / 2; tiles.position.set(0, 0.02, VAULT.z + 10); tiles.receiveShadow = true; plaza.add(tiles);
  const stripe = canvasTex(256, 64, (g) => { for (let i = -64; i < 256; i += 32) { g.fillStyle = "#ffd60a"; g.beginPath(); g.moveTo(i, 64); g.lineTo(i + 16, 64); g.lineTo(i + 48, 0); g.lineTo(i + 32, 0); g.fill(); } });
  stripe.wrapS = THREE.RepeatWrapping; stripe.repeat.set(4, 1);
  const barriers = new THREE.Group(); plaza.add(barriers);
  for (let x = -26; x <= 26; x += 6.5) { if (Math.abs(x) < 3) continue; boxAt(barriers, 6, 1.1, 0.35, x, m(0.92) - 0.55, BARRIER_Z, new THREE.MeshStandardMaterial({ map: stripe, color: "#ffffff", roughness: 0.6 })); boxAt(barriers, 0.2, m(0.8), 0.2, x - 2.6, m(0.4), BARRIER_Z, std("#333")); boxAt(barriers, 0.2, m(0.8), 0.2, x + 2.6, m(0.4), BARRIER_Z, std("#333")); }
  const lights = [[-24,-17],[24,-17],[-32,34],[32,34]].map(([x,z]) => {
    const shaft = lightShaft({color:"#abdfff",length:79,radius:6});
    const lamp = new THREE.Vector3(x, .54, z);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(.52,.6,.5,12), std("#343e5c"));
    base.position.set(x,.27,z); plaza.add(base,shaft.root);
    const flare = glow("#98dfff",2.4,.7); flare.position.copy(lamp); plaza.add(flare);
    return {shaft,lamp};
  });
  // The Vault has a stepped crown, a glass curtain wall and a two-part door facing +Z.
  const vault = new THREE.Group(); vault.position.set(0, 0, VAULT.z); vault.userData.label = "vault"; plaza.add(vault);
  const steel = std("#415470", { roughness: 0.32, metalness: 0.45 });
  const glass = std("#183454", { roughness: 0.14, metalness: 0.32 });
  const trim = std("#bbc7cb"), teal = neon("#23e4cd");
  boxAt(vault, 12, 44, 12, 0, 22, 0, glass);
  for (let y = 9; y <= 44; y += m(3)) {
    boxAt(vault, 12.5, 0.8, 12.5, 0, y, 0, steel);
    boxAt(vault, 12.6, 0.12, 12.6, 0, y + 0.38, 0, trim);
  }
  for (const side of [-1, 1]) {
    for (const z of [-5.8, 5.8]) boxAt(vault, 1.1, 45, 1.1, 5.8 * side, 22.5, z, trim);
    boxAt(vault, 0.22, 36, 0.15, 5.8 * side, 27, 6.4, teal);
    boxAt(vault, 1.5, 7.6, 1.4, 4.35 * side, 3.8, 6, steel);
    boxAt(vault, 0.2, 7, 0.2, 3.38 * side, 3.5, 6.55, teal);
    for (const x of [1, 3]) boxAt(vault, 0.14, 35, 0.22, x * side, 26.5, 6, steel);
  }
  // Inlaid V above the dome, high enough to see over the force field.
  boxAt(vault, 8, 7.8, 0.45, 0, 29.9, 6.4, navy);
  for (const side of [-1, 1]) {
    boxAt(vault, 1.15, 6.3, 0.2, side * 1.25, 29.9, 6.7, teal).rotation.z = -side * 0.42;
  }
  boxAt(vault, 12.8, 1, 2.6, 0, 7.55, 6, trim);
  boxAt(vault, 12.8, 0.16, 2.6, 0, 7.02, 6, teal);
  for (let i = 0; i < 3; i++) {
    const width = 12 - i * 3;
    boxAt(vault, width, 2, width, 0, 45 + i * 2, 0, steel);
    boxAt(vault, width, 0.12, width, 0, 46 + i * 2, 0, teal);
  }
  const inner = new THREE.Mesh(new THREE.PlaneGeometry(5, 6.4), neon("#fff3c4")); inner.position.set(0, 3.2, 6.02); vault.add(inner);
  const doorL = boxAt(vault, 2.6, 6.6, 0.5, -1.3, 3.3, 6.2, std("#2b3045", { roughness: 0.3, metalness: 0.9 })), doorR = boxAt(vault, 2.6, 6.6, 0.5, 1.3, 3.3, 6.2, std("#2b3045", { roughness: 0.3, metalness: 0.9 }));
  const doorGlow = boxAt(vault, 0.08, 6.6, 0.55, 0, 3.3, 6.2, neon("#19e3c4"), false);
  const flagTex = canvasTex(512, 256, (g) => { g.fillStyle = "#0b0b0b"; g.fillRect(0, 0, 512, 256); neonText(g, "flag{", 256, 90, 70, "#39ff88"); neonText(g, "it_was_in", 256, 160, 54, "#39ff88"); neonText(g, "the_source}", 256, 215, 46, "#39ff88"); });
  const flag = holo(vault, flagTex, 4, 2, "#39ff88", 0, 4, 7.55); flag.visible = false;
  const dome = new THREE.Mesh(new THREE.SphereGeometry(VAULT.radius, 96, 48, 0, Math.PI * 2, 0, Math.PI / 2), domeMaterial("#19e3c4")); dome.position.set(0, 0, VAULT.z); dome.renderOrder = 5; plaza.add(dome);
  const domeGlow = glow("#19e3c4", 70, 0.25); domeGlow.position.set(0, 14, VAULT.z); plaza.add(domeGlow);

  // the public terminal at the vault door
  const term = new THREE.Group(); term.position.set(TERMINAL.x - PX, 0, TERMINAL.z); term.userData.label = "terminal"; plaza.add(term);
  boxAt(term, 1.95, 2.64, 1.0, 0, 1.32, 0, std("#1b1f2c", { roughness: 0.3, metalness: 0.7 }), true, .06);
  boxAt(term, 2.14, 0.08, 1.1, 0, 2.68, 0.1, std("#2a3044", { metalness: 0.6 }));
  const deck = keyBank({ columns: 11, rows: 4, pitchX: KEYBOARD.x(1)-KEYBOARD.x(0), pitchZ: KEYBOARD.z(11)-KEYBOARD.z(0),
    thickness: KEYBOARD.thickness, labels: [..."1234567890−QWERTYUIOP[ASDFGHJKL;↵ZXCVBNM,./↑"] });
  deck.caps.userData.asset = "kioskKeys";
  deck.root.position.set(0, KEYBOARD.top - KEYBOARD.thickness, (KEYBOARD.z(0)+KEYBOARD.z(KEYBOARD.count-1))/2);
  term.add(deck.root);
  const keyTrim = std("#526a7c", { metalness: .75, roughness: .32 });
  const slot = std("#0b131c", { roughness: .82 });
  boxAt(term, 1.97, .013, .602, 0, 2.718, .31, slot, true, .004);
  boxAt(term, 1.91, .116, .127, 0, 2.772, -.024, keyTrim, true, .046);
  boxAt(term, 1.74, .036, .026, 0, 2.525, .51, keyTrim, true, .009);
  boxAt(term, .39, .025, .022, .64, 2.472, .51, neon("#3cffcf"), false);
  for (let i = 0; i < 5; i++) boxAt(term, .43, .036, .012, -.64, 2.37 - .08*i, .503, slot);
  const screenTex = canvasTex(1024, 640, () => {});
  const SRC = ["<html>", "<head>", "  <title>VAULT // login</title>", "</head>", "<body>", "  <form action=\"/auth\">", "    <input name=\"pw\" type=\"password\">", "  </form>", "  <!-- flag{it_was_in_the_source} -->", "</body>", "</html>"];
  const drawScreen = (mode: number, reveal: number) => screenTex.userData.redraw((g: CanvasRenderingContext2D) => {
    g.fillStyle = "#03060c"; g.fillRect(0, 0, 1024, 640);
    if (mode < 1) { neonText(g, "VAULT // LOGIN", 512, 220, 72, "#19e3c4"); g.strokeStyle = "#19e3c4"; g.lineWidth = 4; g.strokeRect(262, 330, 500, 80); neonText(g, "password: ________", 512, 370, 40, "#8fb3c9"); return; }
    neonText(g, "view-source:vault.final", 24, 34, 30, "#8fb3c9", "left");
    // Leave the solution off-screen during typing. On the chime the
    // selection expands into an enlarged view of the wrapped comment.
    const zoom=smooth((reveal-.48)/.42);
    g.save();
    g.translate(0,-100*zoom);
    SRC.forEach((l,i)=>{
      if(i===8 && reveal<.56) return;
      const hot=i===8;
      neonText(g,l,28,90+i*48,34,hot?"#8bfabd":"#e483b3","left");
    });
    g.restore();
    if(zoom>0){
      g.globalAlpha=zoom;
      g.fillStyle="#020e16ed";g.fillRect(0,0,1024,640);
      neonText(g,"VIEW SOURCE   /   LINE 09",72,87,46,"#afd2db","left");
      g.fillStyle="#073b32";g.fillRect(46,153,932,421);
      g.fillStyle="#52ff9a";g.fillRect(46,153,12,421);
      neonText(g,"<!-- flag{",95,240,84,"#73feb0","left");
      neonText(g,"it_was_in_the_source",95,367,73,"#ffffff","left");
      neonText(g,"} -->",95,487,84,"#73feb0","left");
      g.globalAlpha=1;
    }
  });
  drawScreen(0, 0); let screenState = "0:0";
  const lid = boxAt(term, 2.14, 1.39, 0.08, 0, 3.53, -0.15, std("#202b3f", { metalness: 0.42 }), true, .023);
  lid.rotation.x = -0.25;
  boxAt(lid, .096, .033, .009, 0, .656, .043, slot, false, .003);
  boxAt(lid, .023, .018, .011, 0, .656, .045, neon("#7fc9d9"), false, .004);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(2, 1.25), new THREE.MeshBasicMaterial({ map: screenTex, toneMapped: false }));
  screen.position.set(0, 3.54, -0.1); screen.rotation.x = -0.25; term.add(screen);
  const screenGlow = glow("#19e3c4", 3.5, 0.35); screenGlow.position.set(0, 3.54, 0.2); term.add(screenGlow);

  // the plaza in the plan too (its own area, far off on +X): the terminal's stage must stay outside the dome
  plan.area("plaza", circle(PX, VAULT.z + 10, 80, 40), "#58a55c");
  plan.zone("dome", circle(PX, VAULT.z, VAULT.radius, 48), "#19e3c4");
  plan.place("vault", rect(PX, VAULT.z, 12, 12), { force: true, except: ["dome"], color: "#9b59b6" });
  plan.zone("stage-terminal", circle(TERMINAL.x, TERMINAL.z + 3, 3, 16), "#f2c94c");
  plan.place("terminal", rect(TERMINAL.x, TERMINAL.z + 0.08, 2.14, 1.15), { except: ["stage-terminal"], color: "#9b59b6" });

  // ---- drones, beams and bursts (moving: not colliders for npm run collide) ----
  const droneGeo = new THREE.BoxGeometry(0.9, 0.25, 0.9), droneMat = std("#1a1a22", { metalness: 0.7, roughness: 0.3 });
  const drones = Array.from({ length: 22 }, (_, i) => { const d = new THREE.Group(); d.add(new THREE.Mesh(droneGeo, droneMat)); const eye = glow(i % 2 ? "#ff2e88" : "#ff4d5e", 1.8, 0.9); d.add(eye); d.userData.noCollide = true; plaza.add(d); d.visible = false; return d; });
  const volley = vaultEffects(plaza);

  const spillA = new THREE.PointLight("#19e3c4", 40, 30, 1.6), spillB = new THREE.PointLight("#ff2e88", 40, 30, 1.6); root.add(spillA, spillB);
  const breeze = treeWind(crowns, { seed: 55 });
  const verge = grassPatch(lib.model("grassTuft", {}), grassRoots, { seed: 28, height: .48 });
  const dust = dustMotes({ width: 25, height: 8, depth: 39, seed: 39 });
  dust.points.position.set(0,4,0);
  street.add(verge.mesh, dust.points);
  const wind = new THREE.Vector3();
  // Cover the plaza orbit, with impacts just above the tile surface.
  const cover = rainCover();
  const beads = wetGlass({width:2, height:1.25, border:.19, seed:71});
  beads.mesh.position.z = .005;
  screen.add(beads.mesh);
  const weather = createWeather({ cover, area: 72, drops: 22500, splashes: 9200, ground: tiles.position.y });
  weather.root.userData.noCollide = true; root.add(weather.root);

  function update(s: WorldState, time: number, focus: THREE.Vector3, env: { gloss?:number; audit?: import("blockrig/video").WeatherReview[]; weather: Weather; daylight: Daylight; storm: boolean; local: number; traffic?: number; gust?: number; rigs: readonly import("blockrig").Rig[]; camera: THREE.Camera; people: THREE.Object3D[]; stagedRoots?: THREE.Object3D[] }) {
    drive(env.traffic ?? -1);
    tick(root, time);
    windows.forEach((blind, i) => blind.set(.45 + .32 * Math.sin(1.55 * time + i * 1.73)));
    const { storm, daylight } = env;
    const w = env.weather;
    wind.set(3 + 16*w.wind + 10*(env.gust ?? 0), 0, -1.3);
    breeze.update(time, wind);
    verge.update(time, wind);
    // Instantaneous gusts flex foliage. Dust drifts with the prevailing wind.
    wind.x = 3 + 16*w.wind;
    dust.update(env.local, wind, storm || w.rain || w.snow ? 0 : .42);
    scene.backgroundRotation.y = env.local * (storm ? .005 : .002);
    wetTiles(w.wet * (env.gloss ?? 1));
    renderer.toneMappingExposure = LOOK.exposure * exposureMultiplier(storm ? .09 : -.06);
    beads.update(time, w.wet * .82);
    cover.clear();
    if (w.rain || w.snow) {
      for (const rig of env.rigs) cover.actor(rig);
      for (const prop of barriers.children) cover.object(prop);
      cover.object(lid);
      cover.roof(TERMINAL.x, TERMINAL.z + .1, 2.14, 1.1, KEYBOARD.top);
      cover.roof(PX, VAULT.z, 12, 12, 44);
    }
    const { flash } = weather.update(env.weather, time, env.local, env.camera, undefined, env.audit);
    // Lift the shade under the shop awnings and keep sunlight off the white uniforms at full strength.
    const light = storm ? daylight : { ...daylight, sunIntensity: 2.6, fill: 1.4 };
    lighting.update({ time: light, flash, focus, bounce: storm
      ? {color:"#88b9ed",strength:.44} : {color:"#ead8bd",strength:.31} });
    cascades ??= createCascades(CSM, scene, env.camera as THREE.PerspectiveCamera, { ...shadows, transmission: { ...shadows.transmission, foliage: trees }, maxFar: 205 });
    cascades.update(lighting.sun, [root, ...env.people, ...(env.stagedRoots ?? [])]);
    scene.environment = lib.sky(storm ? "storm" : "day");
    scene.background = skies.get(scene.environment);
    scene.backgroundIntensity = (storm ? 0.18 : 1.13) * (1 + 2 * flash);
    scene.environmentIntensity = LOOK.env * (storm ? 0.7 : 1.7);
    haze.color.set(daylight.horizon);
    // Keep the near pavement crisp, lighten the distant skyline in the dry street shots.
    haze.density = (storm ? .0048 : .0041) + w.fog * .012;
    spillA.intensity = spillB.intensity = storm ? 40 : 0;
    spillA.position.set(focus.x - 7, 5, focus.z + 4); spillB.position.set(focus.x + 7, 5, focus.z - 2);
    // street props
    receipt.visible = s.receipt > 0; receipt.scale.setScalar(Math.max(0.001, s.receipt)); (receipt.material as any).uniforms.uGlitch.value = 1 - s.receipt;
    sql.visible = s.sql > 0; sql.scale.setScalar(Math.max(0.001, s.sql)); (schoolSign.material as any).uniforms.uGlitch.value = s.schoolGlitch;
    const bs = s.heroRank; if (bs !== boardState) { boardState = bs; drawBoard(bs); }
    // dome
    const du = (dome.material as THREE.ShaderMaterial).uniforms;
    du.uAlarm.value = s.alarm; du.uFlicker.value = s.flicker; du.uShatter.value = s.shatter; dome.visible = s.shatter < 0.999; domeGlow.material.opacity = 0.25 * (1 - s.shatter);
    lights.forEach(({shaft,lamp},i) => {
      const sweep = time*.43 + i*1.6;
      const aim = lamp.clone().add(new THREE.Vector3(-Math.sign(lamp.x)*(.45 + .125*Math.sin(sweep)),1,.085*Math.cos(sweep)));
      shaft.update(lamp,aim,time,storm ? .63 + .2*env.weather.fog : .045);
    });
    // drones circle, dive at the dome, then drop
    drones.forEach((d, i) => {
      d.visible = s.drones > 0;
      if (!d.visible) return;
      const a = (i / drones.length) * Math.PI * 2 + s.attackTime * 0.6, rad = 38 - 12 * s.drones, y = 26 + 6 * Math.sin(s.attackTime * 2 + i) - 10 * s.drones;
      const fall = s.dronesFall, fy = Math.max(0.3, y - fall * fall * 40);
      d.position.set(Math.cos(a) * rad, fy, VAULT.z + Math.sin(a) * rad * 0.7 + 8); d.rotation.set(fall * 2 * (i % 3), a, fall * (i % 2 ? 1 : -1));
    });
    const contacts = volley(s.attackTime,s.sources,drones,s.reveal).slice(-8);
    for (let i=0; i<8; i++) {
      const h=contacts[i];
      if (h) du.uHit.value[i].set(h.p.x,h.p.y,h.p.z,time-h.age);
      else du.uHit.value[i].w=-99;
    }
    // vault door, flag, terminal screen
    doorL.position.x = -1.3 - s.vaultOpen * 2.6; doorR.position.x = 1.3 + s.vaultOpen * 2.6; doorGlow.visible = s.vaultOpen < 0.05;
    flag.visible = s.vaultOpen > 0.2; flag.position.y = 4 + s.vaultOpen * 3; flag.scale.setScalar(0.4 + s.vaultOpen);
    deck.press(s.keys);
    const key = `${s.screen}:${s.screenReveal}`; if (key !== screenState) { screenState = key; drawScreen(s.screen, s.screenReveal); }
  }
  // Inspect static geometry once during staging, before the first shot hides unused locations.
  function audit() {
    const car = { width: [1.55, 2.1], height: [1.05, 2.4], depth: [2.8, 5.9], lit: true, shadows: true } as const;
    const tree = { height: [2, 7], lit: true, shadows: true } as const;
    return auditAssets(root, m, {
      treeLarge: tree, treeSmall: tree, sedan: car, taxi: car, suv: car,
      streetLight: { height: [3.6, 6], lit: true, shadows: true },
      police: car, cone: { height: [.4, .96], lit: true, shadows: true },
      counter: { height: [.78, 1.04], lit: true, shadows: true },
      kioskKeys: { width: [.45, .8], depth: [.12, .28], lit: true },
      paving: { lit: true },
    });
  }
  display.visible=false;vault.visible=false;term.visible=false;dome.visible=false;domeGlow.visible=false;
  const hideCompetition=()=>{display.visible=false;vault.visible=false;term.visible=false;dome.visible=false;domeGlow.visible=false};
  return { root, skies, update, screen, receipt, plan, barriers, audit,hideCompetition,
    dispose() { cascades?.dispose(); skies.dispose(); }
  };
}
