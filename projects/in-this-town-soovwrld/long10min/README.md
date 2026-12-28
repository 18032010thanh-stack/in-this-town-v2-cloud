# IN THIS TOWN — Con nước biết nói dối / Lời thật thắp sáng bến cảng
Original 10-minute expansion, created by native Dot agent in the user-authorized separate public source branch. The exact 30-second approved story remains the prologue. This is a stills-stage research/production checkpoint, not a completed motion render, not final video.

## Stage and constraints
- 20 × 30 s modules, 24 fps/14,400 total frames, 84 authored shots, portrait composition. At the two 34-frame title ranges (687–720, 14367–14400), final post would use graphic title cards instead of rendering redundant 3D plates.
- Approved reference kit, actual Blender 5.3.1, exact set.blend hash. Use genuine 25%/8-sample image renders. The long_still_engine.py guard rejects all other profiles and title frames. All still proof/lens checks and repairs precede any motion work.
- The publicly committed workflow is restricted to this branch/path and a specific commit marker; outputs only JPG proof frames and receipt. It cannot render movies. Audit every plate and repair failing shots; lens checker is separate and pending whole-film PASS.
- Story voice is generated locally with Piper Vietnamese/VAIS1000, no ElevenLabs or paid API. Timing ledger made from measured Vosk ASR with explicit phonetic proxies, not human phone-level alignment. Existing 30-second audio is locked, reused without change. Private audio proof and raw logs are not published. Later Foley/music must be original or authorized; no reference-track reconstruction.
- Motion implementation and complete 10-minute audio mix, draft, post and final remain pending. No assertion that these stages are complete.

## Reproduction
Run bash bootstrap.sh to fetch and verify Blender and the licensed source asset. Inside kit, invoke Blender 5.3.1 with --gpu-backend opengl -b set.blend --python-exit-code 1 -P long_still_engine.py -- still-proof 25 8 list 811,3511,6211. 
Use long-still-gate-manifest.json for exact frame indices. near_long.py is a geometric review tool, not evidence of a pass until its actual per-shot output is audited.

## Credits and license
Base scene, rigged characters, painted expression atlases, original world, helper and demo code: **SoovWrld** [Ultimate Animation Kit](https://github.com/Soovier/soovwrld-ultimate-animation-kit/tree/6421b59570ba16600e6f3c11634ad59cf73e80cb). Code MIT, original scene/reference assets CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); exact asset and Blender hashes in bootstrap. Changes: original narrative, shot timing, role assignments, stage construction, hand props, weather/water staging, rig acting, lighting/camera, Vietnamese word timing. License files retained. VAIS1000 voice dataset credited CC BY 4.0 per https://huggingface.co/rhasspy/piper-voices/tree/main/vi/vi_VN/vais1000/medium . No third-party recording or music copied.
