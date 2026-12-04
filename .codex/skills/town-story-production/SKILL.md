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
   Preserve supplied dialogue exactly. Open with the rule and consequence, plant the loophole
   early and end on a visual callback. Use 12 opening words and 4.3 words per second as planning
   guides for narration. Show action in the first second.
2. **Build** — Use at least nine distinct locations. Reuse sets, marks, cast and animation.
   If needed, add up to three reusable sets to `projects/town-story-engine/setlib/`.
   Camera and lighting variations do not count as locations. Give each location a story purpose.
   Map each line to a visible action and reaction. Start from a raised Player Camera: a readable
   subject, nearby people and the place in one wide or medium frame. Then choose by purpose:
   `follow` tracks travel (put the moving actor first in `on`); `push` stresses a decision or reaction;
   `pull` reveals surroundings or isolation; `orbit` reveals spacing or sides of a group.
   Use a high/top angle for blocking, a low angle for scale and a closer angle for a key reaction.
   Use `hold` for a readable before/after reveal or a deliberate pause. Cut when the shot adds
   information, keeping screen direction and clear sightlines. Use the engine's motion and lens
   defaults. Check the plan schema before exposing an engine-only option; connect it only for a
   shot that needs it.
   Mark movement starts, destinations, contact and settling. Name who leads, who reacts and who
   they look at. Stagger reactions and use subtle moving holds unless the story calls for stillness
   or synchrony. Give background actors only activity that belongs to the location.
   Pick existing Blender looks for normal life, escalation and payoff. Record meaningful
   look changes in the beat plan and check the set responds. Change looks at a story cut or visible
   source change. Motivate the key with the set's sun, window or fixture. Use existing fill first
   and add rim only if a silhouette needs separation against a darker background.
   Preserve authored faces, hair and role-specific outfits unless explicitly asked to change them.
   Keep continuous action in one place. Read only the needed schema in
   `bounce/tools/plan_story.py` from the engine pinned by `render.sh`.
3. **Validate & Preview** — Validate script, plan, audio and timing. Run Actions Check and read
   its `review.md` first. Resolve errors and use facing and movement warnings as review prompts.
   Run Blender only on GitHub Actions. Check camera choices in the opening 10-second pilot,
   watching subject readability, screen direction and reveals. Review targeted motion before the full preview
   (one-based beats, e.g. `1,5@0.8`). On `town-story-engine-optimize`, use workflow dispatch.
4. **Visual QA & Fix** — Scrub key actions and check foot contact, eyelines and motion. Inspect
   the rule, consequence and solution with sound muted and text hidden. Fix any unclear link.
   Use short dialogue-free captions in a safe lower area. Show payoff text at or after the reveal.
   Check the graded hook, darkest planned beat and payoff at phone size. If a face or silhouette
   merges into the background, check it in grayscale. Improve framing or separation before adding light.
   Read `audio-qa.json` from the preview and listen to key cues at a fixed volume. Rebalance music
   and SFX if cues vanish or peaks dominate. Use reference loudness figures as guidance.
   Open original frames as needed and recheck changed beats at both boundaries.
   For unpacked frames, `qa.py sheets CLIP OUTPUT 1,5` focuses those beats.
5. **Final & Export** — After visual approval, add only `projects/town-story-engine/final-approval.json`
   with `preview_sha` and numeric `preview_run` to the approved tree. Push the paired final branch.
   Keep its tip as an additional parent if needed for fast-forward. Reuse cached ranges and approved
   input. Download and verify the final MP4.

For the next episode, mark each step boundary and total the Codex usage records by step.
Report cached input and reasoning as subsets and report mixed steps as such.

Keep the upstream engine checkout and the independent V2 project separate.
