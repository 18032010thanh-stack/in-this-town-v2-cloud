---
name: town-story-production
description: Stage and produce Town Story Engine videos in Codex. Use for a new script, directing beats, Check, Blender preview, visual corrections, final or failed renders in the Town Story Engine GitHub Actions workflow.
---

# Town Story Engine production

Open the deployment repo `in-this-town-v2-cloud` under the workspace. Use `projects/town-story-engine/episode/` for the active episode. Supply `script.txt` and `plan.json`, and optionally the user's `voice.wav`. An absent episode folder selects the author's demo. Preserve supplied dialogue, engine, assets, staging and finishing. Run Blender only on GitHub Actions. Use Codex in this chat for creative work and visual review.

1. **Stage**. Keep supplied dialogue word for word. For a new script, open with a visible rule and consequence in 12 words or fewer. Budget about 4.3 words per second, plant a loophole early, and end on a visual callback. For new beats, read the schema at the top of `bounce/tools/plan_story.py` and only the relevant section of `bounce/STORY_PIPELINE.md`. Start with visible action in the first second and match each beat to its line. Consult `assets/cast_lineup.jpg` or `CHARACTERS.md` only for character decisions. These paths live in `CocajolaOffical/town-story-engine` at the commit pinned by `render.sh`.
2. **Check → Preview**. Push the episode to `main`. The workflow checks text and staging, bakes beat data once, and reuses matching narration and frame ranges. Follow the run. On failure inspect the failed job's error excerpt. Rerun failed jobs for transient errors or push a targeted fix for bad input. Commit messages with `[check only]` run staging and planning without rendering.
3. **Visual QA → Fix**. Download `town-story-engine-preview` and review `qa-*.jpg` at shot start, middle and end. Check script-to-picture match, expressions, composition, camera, effects and word captions. Watch the MP4 when stills cannot establish motion or timing. Repair the relevant beats and repeat Check and Preview. The workflow handles cache reuse.
4. **Final**. After visual approval, build an approval commit from the inspected preview tree with only `projects/town-story-engine/final-approval.json` added or updated. Set `preview_sha` and numeric `preview_run`. If `town-story-engine-final` has diverged, use its current tip as an additional parent so the branch advances and keeps its frame cache. Push to start final. Download `town-story-engine-final`, verify the MP4 and share the file and run.

For an engine or runtime issue, read the failing step and the specific source it calls. Keep the V2 and other engines out of this workflow.
