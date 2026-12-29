<img src="assets/cover.png" width="100%" alt="3D Studio, Astra 6.3 by DipperPol. An astronaut above a planet, a red tram at midnight and a traveller in a high meadow.">

[**Get started**](#start-with-a-voice-note) &nbsp; · &nbsp; [Three films](#three-films) &nbsp; · &nbsp; [Check a shot](#check-a-shot-before-rendering) &nbsp; · &nbsp; [Chrome](#chrome-for-blender) &nbsp; · &nbsp; [Brief](#try-it-with-your-own-idea) &nbsp; · &nbsp; [Mac & Windows setup](INSTALL.md) &nbsp; · &nbsp; [Full workflow](WORKFLOW.md)

**Describe a scene. See the hardest two seconds first.** I use the [Astra Video skill](.agents/skills/astra-video) to turn a voice note into a shot plan, test the action in Blender and finish the film with sound.

<img src="assets/workflow.png" width="100%" alt="A voice note in T3 Code becomes a shot plan with GPT-6.3 Astra, a 3D scene in Blender, a test in Cycles and a final cut in FFmpeg.">

## Start with a voice note

[Download this repo](https://github.com/DipperPol/3D-Studio-Astra-6.3/archive/refs/heads/main.zip) and unzip it, or clone it with Git.

```sh
git clone --depth 1 https://github.com/DipperPol/3D-Studio-Astra-6.3.git
```

Open the folder in [T3 Code](https://t3.codes/) with Codex. Start a new chat, type `$astra-video` and describe your idea by voice or text. One sentence is enough.

> **You** — A tram is racing towards a gap in a bridge inside a clockwork city. Ask me what's missing. Stop at the brief.

> **Astra** — I'd show the gap before cutting to the driver. Dangerous or playful? Any reference for the light? Where will people watch it?

> **You** — Dangerous. A red tram, warm windows, a blue city at night. Wide screen, 24 seconds. Let the sound of the clock tell us how little time is left.

Astra asks up to three questions, skipping what you already covered. If you have a reference, share the timestamp and name the detail you like. If you're missing an ending, ask for two.

**Once the brief feels right**, say “Build the bridge shot. Show me the approach with sound and wait before rendering the full film.”

## How the shot gets made

1. **Brief the shot.** In T3 Code, GPT-6.3 Astra turns the conversation into a first image, a turning point and an ending. We agree on the camera, sound, length and what to see first.
2. **Build the scene.** Astra writes [Blender](https://www.blender.org/) Python for the geometry, animation, lighting and camera. For the tram, I check where the wheel will meet the rail while the scene is still simple.
3. **Watch a short test.** I compare clay, wireframe, colour and final light at the same instant. Then I watch two to five seconds at normal speed with sound. For a longer story I check the whole rough cut.
4. **Render the frames.** Blender Cycles runs locally or on a rented [Higgsfield GPU](https://higgsfield.ai/gpu). For cloud work, approve the upload and spending limit first. Time a sample frame, estimate the run and save numbered frames. Stop the GPU after downloading and checking the output.
5. **Finish the cut.** I line up sound with the action, use [FFmpeg](https://ffmpeg.org/) to combine the frames and audio, then watch the exported MP4 on a phone and at full size.

**Optional review.** Astra can run the whole workflow. On [Tetherfall](#tetherfall), Claude Opus also checked how the rescue would work. [Who does what](.agents/skills/astra-video/references/team.md)

**Already using [Astra 3D Studio by 0xCodez](https://github.com/0xCodez/astra-3d-studio)?** Copy the [astra-video folder](.agents/skills/astra-video) into the studio's `.agents/skills/` directory and start a fresh chat. The [setup guide](INSTALL.md) covers a local five-second shot from scratch.

## Check a shot before rendering

**Can you spot a sliding foot from two perfect poses?** The ankle lands at the right point and leaves from the same spot. In between, it moves 3 mm. Checking every frame of the planted step catches the slip on frame 2.

Try that test and a wheel on a rail from this folder. Both use small sets of measurements. All you need is **Python 3.11+**. On Windows, use `py -3` in place of `python3`.

```sh
python3 astra.py preflight demo --rig
python3 astra.py preflight demo
```

Each test first shows a good fit, then a deliberate fault. Look for **3 mm of drift** in the first and a **−10 mm gap** in the second. Neither command opens Blender.

> **Try it in chat** — $astra-video The camera gets close to a wheel as a bridge locks into place. Which three proportions would you take from the drawing? What should touch and what needs room to move? Give me the checks before we build.

For a real shot, Astra records dimensions in [parts.json](.agents/skills/astra-video/assets/measurements/wheel/parts.json) or bone landmarks in [joints.json](.agents/skills/astra-video/assets/measurements/stance/joints.json). It can then [measure a saved Blender scene](.agents/skills/astra-video/references/geometry.md#compare-a-revision), show which part missed its target and suggest the smallest fix. You can also [inspect a live working copy](.agents/skills/astra-video/references/blender-mcp.md) with the optional Blender Lab connector.

**Keep the lesson for the next film.** A verified fix can become a [private check](.agents/skills/astra-video/references/memory.md#reusable-checks) on your computer. The next time you plan a walk, Astra can recall the foot test. The character, look and approvals stay with the original film.

## Chrome for Blender

**What makes a polished watch look like metal?** As the watch turns, a bright strip of sky should travel across its edge. Check the same moment in clay, wireframe and polished metal. If the highlight hides a seam, you can turn down diffraction and grain on the saved EXRs without another Blender render.

[`astra.py`](astra.py) connects this repo to [Astra 3D Chrome by 0xCodez](https://github.com/0xCodez/Astra-3D-chrome). Try a plan from this folder with **Python 3.11+ and Git**. On Windows, replace `python3` with `py -3`.

```sh
python3 astra.py setup
python3 astra.py plan --demo --frames 0,120,239 --view all
```

The plan lists **3 moments × 3 passes = 9 exposures** for the Blue Hour jet. It leaves Blender closed. The preset uses a **70∶99 portrait frame at 24 fps**. For a wide film, keep the [regular Blender workflow](INSTALL.md).

> **Try it in chat** — $astra-video Plan a portrait of a polished watch. I want the horizon to slide over the crown. Budget three views at the first, middle and last frames in Chrome. Give me the plan only.

[Check Blender 5 and build your own subject](.agents/skills/astra-video/references/chrome.md#bring-your-own-subject) · [Change the finish without rendering again](.agents/skills/astra-video/references/chrome.md#change-the-finish) · [Check a take](.agents/skills/astra-video/references/chrome.md#check-a-take)

## Three films

### Between Ticks

**24 seconds · 24 fps · 20 shots** &nbsp; / &nbsp; A chase inside a pocket watch

<a href="assets/films/between-ticks-gap.jpg"><img src="assets/films/between-ticks-gap.jpg" width="49%" alt="A red tram approaches a gap in an elevated track. A giant clock and brass gears fill the other side."></a> <a href="assets/films/between-ticks-tram.jpg"><img src="assets/films/between-ticks-tram.jpg" width="49%" alt="A closer view of tram 59, its driver and the warm windows against the blue city."></a>

> Show a red tram racing towards a missing section of track. At midnight, reveal the whole city inside a pocket watch.

**Five frames to spare.** The last rail lifts into place on frame 295. The wheel crosses it on frame 300. At 24 fps, the difference between rescue and disaster is just over a fifth of a second.

### Tetherfall

**15 seconds · 24 fps · 360 frames** &nbsp; / &nbsp; A rescue in orbit

<a href="assets/films/tetherfall-contact.jpg"><img src="assets/films/tetherfall-contact.jpg" width="49%" alt="A rescue drone closes its metal jaws around a gold bar. Five lights on the latch turn green."></a> <a href="assets/films/tetherfall-orbit.jpg"><img src="assets/films/tetherfall-orbit.jpg" width="49%" alt="The rescue drone and astronaut drift together above the illuminated edge of a planet."></a>

> A broken tether sends an astronaut drifting away. Show exactly when the astronaut is safe without explaining it over the radio.

**Contact before confirmation.** Frames 250–278 show the jaws closing around the gold bar. Only then do the five lights turn green. The next shot pulls back so you can see the drone slow them both down.

### How I used it in Whitevale

**20 seconds · 24 fps · 480 frames** &nbsp; / &nbsp; Four places, one continuous walk

<a href="assets/whitevale/01-arcade.jpg"><img src="assets/whitevale/01-arcade.jpg" width="49%" alt="Waterside Arcade. The traveller approaches a castle between reflecting pools."></a> <a href="assets/whitevale/02-bell-garden.jpg"><img src="assets/whitevale/02-bell-garden.jpg" width="49%" alt="Bell Garden. Sunlight falls beneath a stone bridge."></a><br><a href="assets/whitevale/03-seven-winds.jpg"><img src="assets/whitevale/03-seven-winds.jpg" width="49%" alt="Temple of Seven Winds. A line of pennants leads uphill."></a> <a href="assets/whitevale/04-high-meadow.jpg"><img src="assets/whitevale/04-high-meadow.jpg" width="49%" alt="High Meadow. Sheep graze beside an aqueduct above the clouds."></a>

> Keep the traveller walking while the world builds itself around her. Change locations on a footstep.

**The walk never stops.** In the first cut, the mesh disappeared before I could read it. I gave the wireframe and base colour one full second each while the camera and the traveller kept moving.

<a href="assets/timing.png"><img src="assets/timing.png" width="100%" alt="Whitevale timing for one 120-frame shot. Hold clay for 8 frames, wireframe for 24, materials for 24 and final light for 28. Each of three transitions lasts 12 frames."></a>

The four views above show the **same instant**. During playback, each top-down wipe takes 12 frames. At **96 BPM** and **24 fps**, a step lands every 15 frames. Eight steps take exactly five seconds. That gave me natural cuts at 5, 10 and 15 seconds, with 32 steps across the film. [See the exact frame ranges](.agents/skills/astra-video/references/methods.md#the-whitevale-breakdown-only-when-requested)

## Try it with your own idea

Replace the brackets and paste this into a chat with the skill installed. Ask for the stage you want to reach today.

```text
$astra-video

[Subject] is [doing one action] in [a place].
I want the viewer to feel [emotion] by the last shot.
Make it [duration] in [wide or vertical format].
Take [one detail] from [optional link and timecode].
Keep [important detail]. Avoid [anything that would spoil it].

Ask only about missing choices that change the film.
Propose the opening, the turn and the final image.
Tell me which moment to test first. Stop at the brief.
```

For the **Whitevale reveal**, use this follow-up after choosing the shot.

```text
Build one five-second Blender shot at 24 fps.
Show frame 50 in clay, wireframe, base colour and final light.
Match the camera, pose and frame number across all passes.

Hold clay for 8 frames. Reveal each next pass from the top
down over 12 frames. Hold the wireframe for 24 frames,
the base colour for 24 and final light for 28.
Keep the action moving. Sync one sound to a visible contact.
Show a local preview and wait before the full render.
```

**After you approve the test**, you can finish in the same chat.

> Keep the approved camera and timing. Render locally, sync the sound and export an MP4. Check the first and last frames, the contact and the audio. Save the editable scene alongside the film.

**Picking up later?** Keep the brief, latest version and decisions with the project. The optional [local decision log](.agents/skills/astra-video/references/memory.md) records them in `VIDEO.md` and a private history. In a new chat, name the project and ask Astra to resume from the last decision. Move the notes with the project if you switch computers.

---

Films and guide by [@DipperPol](https://github.com/DipperPol) · Studio workflow by [0xCodez](https://github.com/0xCodez/astra-3d-studio) · [Production notes and credits](WORKFLOW.md#production-notes)

This repository includes the skill, measurement tools, guides and stills. Optional installers fetch [Blender Lab MCP](https://projects.blender.org/lab/blender_mcp/src/tag/v1.0.3) and [Chrome at a fixed revision](https://github.com/0xCodez/Astra-3D-chrome/tree/7ade88ba39ca9f9f170683e70a325131e2a54ff3) from their authors. Full movies and original film projects stay with their creators.
