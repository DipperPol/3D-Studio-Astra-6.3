# Astra Video · Start with a sentence

[Back to the studio](README.md) · [Open the skill](.agents/skills/astra-video/SKILL.md) · [Three films](README.md#three-films) · [Blender setup](INSTALL.md)

Give the lead one sentence or a voice note. You can start before you have a story, references or a production method.

> $astra-video I want to make a short film about a night train. Just the brief for now. Ask me what's missing and recommend a direction.

**A useful first reply might be**

> I'd start inside the carriage. As the city lights disappear, a passenger's reflection comes into focus. Do you want quiet suspense or a chase? If you have an example, what should we borrow or avoid? I'd try 15 seconds with the wheels setting the pace. Wide or vertical?

You can answer in one message. “Suspense. Wide. I like the light at 00:08 in my example. Keep the camera still and leave out narration. Give me two endings in words first.” The next handoff is two written endings. The film waits.

## Use it in your workspace

1. Open this checkout in a client that reads `.agents/skills/`. To use it in another project, copy the entire [astra-video directory](.agents/skills/astra-video) into that project's `.agents/skills/`. Keep existing project instructions and compare any previous installation before replacing it. The [Codex skills guide](https://learn.chatgpt.com/docs/build-skills) covers discovery.
2. Start a fresh chat and invoke `$astra-video`. If the client does not list local skills, ask it to read `.agents/skills/astra-video/SKILL.md` and follow the instructions.
3. For the general [0xCodez Astra 3D Studio workflow](https://github.com/0xCodez/astra-3d-studio), open its own checkout. For a portrait of polished metal, the [Chrome tools](.agents/skills/astra-video/references/chrome.md) work from this repo or a copied skill. Keep the requested aspect ratio and time base.

No renderer or paid service is needed to discuss an idea. [The optional decision log](.agents/skills/astra-video/references/memory.md) uses Node.js built-ins. The same fields can live in an existing handoff document.

## Pick the next decision

| Ask for | What you should receive |
|---|---|
| A workflow, model advice or cost estimate | A written answer and relevant evidence. Existing footage stays untouched. |
| Ideas or a script | A premise, a turn and a concrete ending. Ask for alternatives if the choice matters. |
| A reference breakdown | A specific observation at a specific time, a decision and a way to test it. |
| A prompt to run yourself | The requested prompt, ready to copy. |
| A first look | A proposed test of the biggest risk, followed by the agreed sample when commissioned. |
| A shape or rig check | The reference, actual measurement, tolerance, worst frame and a targeted retest. Check the named revision only. |
| A Chrome plan | The subject, frame numbers, resolution, pass count and an estimate if timing data exists. Render only when requested. |
| A local edit | The selected version with only the requested change. Keep the source and verify both sides of the edit. |
| A continuation | The last decision, what stays fixed, what changed and the next open question. |

When you know the details, add the audience, intended feeling, first action, last image, reference and timecode, what to keep or avoid, length, screen, sound and the point where you want to decide. Skip anything you want the lead to propose.

## From brief to delivery

1. **Agree on the immediate outcome.** Ask up to three meaningful questions together. The lead makes a recommendation and records the story, look, sound, format, main risk and first handoff. Keep author choices distinct from suggestions.
2. **Test what could force a rebuild.** Once production is requested, compare styles at the same camera and instant. For motion, inspect the cause, contact and recovery at playback speed. Test a key voice in the scene. For complex edits, screen an early timed cut with sound.
3. **Carry decisions forward precisely.** Approval of lighting applies to lighting. A requested hold stays in place until the author answers about that version. A delegated project can continue within its brief. Check cost, uploads and publication separately.
4. **Finish and inspect the file.** Look at the actual export at the intended size and speed. Check the first and last frame, audio sync and each revised transition. Save the original, version and remaining limitations.

One lead owns the overall film. In the example team, Astra leads, Haiku finds sources, Sonnet checks technical inputs, Opus investigates complex motion and Fable offers an independent creative review. Use available specialists for distinct questions. The selected engine and hardware render the frames. [Team and provider checks](.agents/skills/astra-video/references/team.md) · [Production methods](.agents/skills/astra-video/references/methods.md).

For multi-stage work, keep `VIDEO.md` and its history with the project. On return, read the card alongside the source brief and latest decisions. Keep private notes outside the public skill. Transfer authorized sources and project records separately when changing devices.

## Fix a part before it costs a shot

For a complex model, choose the part that gets closest to the camera. Take three to five proportions from registered views. Keep the source and uncertainty alongside each target. Without a reliable physical scale, use ratios. For a character, map joint positions before weighting the costume.

1. **Write a test before building.** A wheel tread must meet the rail while a moving hinge needs clearance. Specify both surfaces, a signed range and the frames that matter. [Parts and bone plans](.agents/skills/astra-video/references/geometry.md)
2. **Check the actual revision.** Measure the evaluated geometry independently. After a design change, retest the component and the moving assembly. Compare matched views and the action at speed when production is authorized. For a live edit, the optional [Blender Lab connector](.agents/skills/astra-video/references/blender-mcp.md) can inspect a dedicated session. After a timeout check what already exists before retrying.
3. **Review one change at a time.** Rank the five most useful corrections, include every blocking issue and give a retest for each. Compare the same camera and instant. Keep raw takes separate from selects. Track time to the first shape decision and later geometry changes to learn where the tests help.
4. **Carry the right evidence forward.** A recurring character gets a [series card](.agents/skills/astra-video/references/memory.md#series-continuity). A recurring technical problem can become a [local lesson](.agents/skills/astra-video/references/memory.md#reusable-checks). Keep access, budget and creative decisions in the originating project.

## Production notes

The [three scene studies](README.md#three-films) use stills from finished work by [DipperPol](https://github.com/DipperPol). The short briefs on the front page are examples you can adapt. Each film used a different mix of tools.

- **Between Ticks** — The tram, city and clockwork were built in Blender. The cut also used selected cabin, hand and atmosphere elements from Kling 4.5 Preview via Higgsfield. Sound supplied the score and effects.
- **Tetherfall** — The suit and drone started as Tripo H3.5 meshes. Astra assembled the scene and animated the rescue in Blender. Claude Opus reviewed movement and staging. Blender Cycles rendered the frames on a rented GPU.
- **Whitevale** — Each location follows one five-second timing pattern. I used Blender Cycles on an NVIDIA L40S through Higgsfield, then combined frames and audio with FFmpeg.

The core [Blender exercise](INSTALL.md#4-build-your-first-shot) uses a local scene. Extra models, external footage and cloud hardware depend on the project. Tool marks identify the software used across these projects. Their owners have no sponsorship role in this guide.

## Why this order

- The [0xCodez sourcing method](https://github.com/0xCodez/astra-3d-studio/blob/main/studio/atlas/SOURCING.md) and [review process](https://github.com/0xCodez/astra-3d-studio/blob/main/studio/review.md) connect references to specific checks. In [Whitevale](README.md#how-i-used-it-in-whitevale), checking the same frame across passes isolates timing errors. Holding a pass gives the viewer time to read it while the action continues.
- [Blender Studio's storyboarding account](https://studio.blender.org/blog/project-gold-storyboarding-in-blender/) and [Disney Animation's layout process](https://www.disneyanimation.com/process/layout/) show how staging can be judged early. [Frame.io's comparison viewer](https://help.frame.io/en/articles/9952618-comparison-viewer) illustrates reviewing versions together.
- Posts from [@notaicult on defining a task](https://t.me/notaicult/1932), [reviewing previous work](https://t.me/notaicult/1753) and [comparing anonymous outputs](https://t.me/notaicult/1870) informed the intake and review questions. Model assignments here are a suggested working arrangement.
- [Semichenko's Blender workflow](https://x.com/semichenkko/status/2125607927939551327) led to these checks. [Kensei](https://x.com/0xKense1/status/2118717647357395170) describes recording parts and joints before assembly. [Nyxera](https://x.com/Nyxera0x/status/2118689860437315679) illustrates testing proportions and retaining corrections. [Movez](https://x.com/0xMovez/status/2120879442008457700) separates recurring character details and selected takes. The numeric examples here are local test fixtures.
- [Anthropic's multi-agent research](https://www.anthropic.com/engineering/multi-agent-research-system) and [Google Research on agent coordination](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) explain when independent tasks can benefit from parallel work. Neither measures this film workflow. Track time to the first useful decision, repeated requests and major rework after a render on your own projects.
- [Anthropic's handoff guidance](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) informs the separate record of decisions. [OpenAI's skill evaluation guide](https://developers.openai.com/blog/eval-skills) motivates checking realistic requests as well as file structure.

## Check the workflow

Try the [first-reply scenarios](tests/behavior.md) in separate conversations to check the intake, stopping points and recovery.

From this repository, run `node --test tests/cut.test.mjs` with a current Node.js LTS release. [The tests](tests/cut.test.mjs) use temporary text fixtures. They exercise planning boundaries, conflicting saves, partial decisions, approvals, changed evidence and recovery. No media or external services are involved.

For the [measurement tests](tests/test_preflight.py) and [local tools](tests/test_local_tools.py), run `python3 -B -m unittest discover -s tests -p "test_*.py"` with Python 3.11+. These tests use text and temporary folders. Some Chrome cases require its separate setup. Run `python3 astra.py bridge doctor --deep` after the optional Blender Lab setup to check the local connection in a temporary factory session.

For Chrome, run `python3 astra.py setup` once, then `python3 -m unittest discover -s tests -p test_chrome.py`. The [Python tests](tests/test_chrome.py) check the pinned driver with text fixtures. They replace Blender, image processing and downloads with test doubles. `python3 astra.py doctor --deep` checks the real local tools without rendering.
