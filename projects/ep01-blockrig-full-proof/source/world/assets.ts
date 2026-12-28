// Every downloaded asset this video uses (assets/manifest.json lists where they come from; npm run assets
// fetches them; assets/credits.json has the licences).
import type { AssetList } from "../kit";

const COM = "kenney/city-kit-commercial/", ROAD = "kenney/city-kit-roads/", CAR = "kenney/car-kit/";
export const SHOPS = ["building-a", "building-b", "building-c", "building-d", "building-e", "building-f", "building-g", "building-h", "building-i", "building-j"];
export const SKYSCRAPERS = ["building-skyscraper-a", "building-skyscraper-b", "building-skyscraper-c", "building-skyscraper-d", "building-skyscraper-e"];

export const ASSETS: AssetList = {
  skies: { day: "hdri/day.hdr", storm: "hdri/storm.hdr" },
  models: {
    palm:"kenney/nature-kit/tree_palmDetailedTall.glb",
    sport:"kenney/car-kit/sedan-sports.glb",
    ...Object.fromEntries(["radio","speakerSmall","plantSmall3","speaker","lampRoundTable","cabinetBedDrawer","pillowLong","rugRounded","plantSmall2","bookcaseOpen"].map(n=>[n,"kenney/furniture-kit/"+n+".glb"])),
    cabinet: "kenney/furniture-kit/kitchenCabinetUpperDouble.glb",
    coffee: "kenney/furniture-kit/kitchenCoffeeMachine.glb",
    herb: "kenney/furniture-kit/plantSmall1.glb", books: "kenney/furniture-kit/books.glb",
    grassTuft: "kenney/nature-kit/grass_leafs.glb", treeSmall: "kenney/city-kit-suburban/tree-small.glb", treeLarge: "kenney/city-kit-suburban/tree-large.glb",
    ...Object.fromEntries([...SHOPS, ...SKYSCRAPERS].map((n) => [n, `${COM}${n}.glb`])),
    streetLight: `${ROAD}light-square.glb`, dumpster: `${ROAD}dumpster.glb`, cone: `${ROAD}construction-cone.glb`, trafficLight: `${ROAD}traffic-light.glb`,
    signStreet: `${ROAD}road-sign-street.glb`, barrier: `${ROAD}construction-barrier.glb`,
    delivery: `${CAR}delivery.glb`, sedan: `${CAR}sedan.glb`, taxi: `${CAR}taxi.glb`, police: `${CAR}police.glb`, suv: `${CAR}suv.glb`,
  },
  pbr: { fabric: "textures/fabric", asphalt: "textures/asphalt", concrete: "textures/concrete" },
};
