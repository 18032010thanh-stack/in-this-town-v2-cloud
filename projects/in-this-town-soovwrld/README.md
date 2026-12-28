# In This Town — The tide knows / Con nước biết nói dối
A native Dot agent production: new original script, blocking, props, boat, camera, acting, sound, caption timing and color finishing on the supplied SoovWrld kit. Not the kit's original Ember Tide story. No Codex, ElevenLabs, Kaggle key, paid renderer or private credential.

Approved script (Vietnamese):
> Ở thị trấn tôi, cứ nói dối là nước dâng. Tôi bảo bố đèn biển sáng rồi. Sóng lập tức tràn qua mái nhà. Tôi chộp bộ đàm: “Bố ơi, con làm vỡ đèn.” Nước rút. Thuyền bố thoát ra. Mẹ gọi về: “Mẹ không sợ chút nào!” Sau lưng mẹ, cả mặt biển bỗng dựng đứng.

## Credits
Original characters, painted expression atlases, harbor world, effects helpers, rig and starter film by **SoovWrld** from [SoovWrld Ultimate Animation Kit](https://github.com/Soovier/soovwrld-ultimate-animation-kit), source commit 6421b59570ba16600e6f3c11634ad59cf73e80cb. Code MIT (see LICENSE), characters/world/face textures CC BY 4.0 (see LICENSE-ASSETS.md and https://creativecommons.org/licenses/by/4.0/). Modified: narrative, shot timing, actor roles and expressions, boat and beacon props, per-frame water staging, camera, lighting and captions. The exact supplied base set.blend is fetched and SHA-256 verified by bootstrap.sh to avoid a redundant large binary.
Vietnamese CPU voice model Piper VAIS1000 medium from https://huggingface.co/rhasspy/piper-voices/tree/main/vi/vi_VN/vais1000/medium; VAIS1000 dataset CC BY 4.0 per upstream model card. The voice output and Foley/percussion are freshly created for this production. No external copyrighted recordings or music. Read the checkbox audit for completed/pending review steps.
## Run
Install Python 3.10+, FFmpeg and a bold TTF; run bash bootstrap.sh (downloads Blender 5.3.1 and the exact licensed base scene).
Inside kit: prescribed smoke-test stills via Blender -- stills 25 8 list 1,58,140,231,315,386,465,550,656, then run near.py; inspect and fix. Standard draft: bash render-range.sh draft 1 686 2 draft, assemble from kit/draft. The isolated free public Actions workflow shards the same exact profile. Final only after the full-draft review receipt: 75% 28 samples at every frame, Lanczos upscale, one-word captions, same locked mix, 720 frames and 30 seconds.
Source is provided on a separate branch. Existing production workflows and main remain untouched.
