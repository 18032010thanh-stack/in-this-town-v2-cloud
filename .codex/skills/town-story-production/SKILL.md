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
   Preserve supplied dialogue exactly. For a narrated script, state the rule and consequence in
   the first 12 words, budget roughly 4.3 words per second, plant the loophole early and end on a
   visual callback. Show action in the first second.
2. **Build** — Use at least six distinct locations. Reuse sets, marks, cast, animation and shot choices.
   Add missing reusable sets to `projects/town-story-engine/setlib/`. Map each line to action,
   reaction and framing. Give each location a story purpose. State what each shot reveals and
   hold through action and reaction. Mark movement starts, destinations, contact and settling.
   Preserve authored faces, hair and role-specific outfits unless explicitly asked to change them.
   Keep continuous action in one place. Read only the needed schema in
   `bounce/tools/plan_story.py` from the engine pinned by `render.sh`.
3. **Validate & Preview** — Validate script, plan, audio and timing. Run Actions Check and read
   its `review.md` first. Resolve errors and use facing and movement warnings as review prompts.
   Run Blender exclusively
   in GitHub Actions. Use targeted motion review (one-based beats, e.g. `1,5@0.8`) before the full
   preview. On `town-story-engine-optimize`, use workflow dispatch for Check, review or preview.
4. **Visual QA & Fix** — Inspect the sheets and scrub the preview around actions. Check foot contact,
   eyelines of every visible story actor, anticipation, movement, settling and spoken or written cues.
   Open original frames for details and recheck changed
   beats at both boundaries. For unpacked frames, `qa.py sheets CLIP OUTPUT 1,5` focuses those beats.
5. **Final & Export** — After visual approval, add only `projects/town-story-engine/final-approval.json`
   with `preview_sha` and numeric `preview_run` to the approved tree. Push the paired final branch.
   Keep its tip as an additional parent if needed for fast-forward. Reuse cached ranges and approved
   input. Download and verify the final MP4.

For the next episode, mark each step boundary and total the Codex usage records by step.
Report cached input and reasoning as subsets and report mixed steps as such.

Keep the upstream engine checkout and the independent V2 project separate.
