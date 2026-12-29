// Word-synced captions (blockrig/remotion Captions, shared and tested in BlockRig) in this video's font: Montserrat
// ExtraBold, white with a thick black outline, one highlighted word, speaker tags on dialogue lines.
import { staticFile } from "remotion";
import { Captions as BaseCaptions, CAPTION_TOP } from "blockrig/remotion";

// Same Montserrat v31 WOFF2 URL as upstream loadFont, locally cached because headless DNS is blocked. SIL OFL.
let ready: Promise<unknown> | undefined;
export const captionFont = { fontFamily:"Montserrat", waitUntilDone:()=> ready ??= new FontFace("Montserrat",`url(${staticFile("fonts/montserrat-exact.woff2")})`,{style:"normal",weight:"800"}).load().then(face=>(document.fonts as unknown as {add:(f:FontFace)=>FontFaceSet}).add(face)) };

const { fontFamily } = captionFont;
export { CAPTION_TOP, fontFamily };
export const Captions = (p: Parameters<typeof BaseCaptions>[0]) => <BaseCaptions fontFamily={fontFamily} {...p} />;
