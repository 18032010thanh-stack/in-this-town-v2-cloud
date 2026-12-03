---
name: town-story-production
description: Produce Town Story Engine videos from script to verified GitHub Actions artifact.
---

# Town Story Engine

Run `python projects/town-story-engine/production.py` from the deployment checkout for the next step.
Once Actions starts, add `--run ID --stage STAGE --watch --dest OUTPUT`.
The script polls every 10 minutes, prints changed counts, and stops if cancelled.
It downloads and verifies artifacts with GitHub authentication and retries a failed attempt once with
`--retry-failed`. If auth is only available in the GitHub connector, download using the artifact ID.
Inspect logs only for the reported failed job.

1. **Prepare** — Use `projects/town-story-engine/episode/` for script, plan and supplied audio/timing.
   Preserve narration. For a new script, hook with a visible rule and consequence.
2. **Build** — Use at least six distinct locations. Reuse sets, marks, cast, animation and shot choices.
   Add missing reusable sets to `projects/town-story-engine/setlib/`. Map each line to action,
   reaction and framing. Keep continuous action in one place. Read only the needed schema in
   `bounce/tools/plan_story.py` from the engine pinned by `render.sh`.
3. **Validate & Preview** — Run Actions Check. Fix validator failures. Run Blender exclusively
   in GitHub Actions. Use targeted motion review (one-based beats, e.g. `1,5@0.8`) before the full
   preview. On `town-story-engine-optimize`, use workflow dispatch for Check, review or preview.
4. **Visual QA & Fix** — Inspect the sheets and scrub the preview around actions. Check foot contact,
   eyelines, movement and effects against dialogue. Open original frames for details and recheck changed
   beats at both boundaries. For unpacked frames, `qa.py sheets CLIP OUTPUT 1,5` focuses those beats.
5. **Final & Export** — After visual approval, add only `projects/town-story-engine/final-approval.json`
   with `preview_sha` and numeric `preview_run` to the approved tree. Push the paired final branch.
   Keep its tip as an additional parent if needed for fast-forward. Reuse cached ranges and approved
   input. Download and verify the final MP4.

Keep the upstream engine checkout and the independent V2 project separate.
