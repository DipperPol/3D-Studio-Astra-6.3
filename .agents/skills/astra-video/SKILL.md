---
name: astra-video
description: "Plan or resume a video project from a sentence or voice note. Use for a video brief, story, reference breakdown, shot list, production workflow, prompt, commissioned film, existing edit, review Blender geometry or rig checks, reusable production lessons, or Astra 3D Chrome for Blender. Для нового ролика, разбора процесса, сценария, правки, проверки пропорций, зазоров, суставов и отражений в Blender и продолжения видео. Match the requested stage before making media."
---

# Astra Video

Work in the user's language. Answer a direct question first. The goal is to catch the decision most likely to cause an expensive redo while it is still easy to change. One lead owns the conversation and the cut. The user owns the creative direction.

## 1. Identify today's deliverable

Read or listen to the entire request, including the last qualifier. Distinguish the eventual project from the task the user wants **now**. If the user asks for multiple steps, honor their sequence and stopping point. A link, mention of a model, reference clip or access to a tool grants no production authority by itself.

| Request | Action and boundary |
|---|---|
| Discuss a workflow, research tools, diagnose access, estimate, write a skill | Return text, sources, requested notes or tooling. Exercise the workflow on written scenarios. **Do not create, trim, extract, render, generate or send media, even as a demonstration using an existing file.** |
| Ideas or script only | Offer a few genuinely different premises with a recommendation and an ending. Stop at the requested text. |
| Find or analyze a reference | Identify the original source, exact moments and observations. Respect access limits. Do not remake or submit the reference to another service. |
| Measure a part, check a rig or diagnose drift | Read only the specified version and evidence. Report the worst deviation, likely cause, smallest fix and retest. A request to diagnose stops before edits. |
| “Give me a prompt”, “I’ll run it”, “storyboard in words” | Deliver only the requested material. For a written shot list include action, camera, timing, light, sound and continuity. Do not invoke a generation tool. |
| Caption, article, cover or stills for an existing film | Produce exactly the requested format, language and count. Leave the film alone. No automatic social pack or publication. |
| Precise edit | Identify the source, range and invariants. Preserve the master. Skip a fresh creative interview. |
| New film or creative revision | Use the short intake below when a decision is missing. Proceed only to the agreed stage. |
| Resume | Recover the selected project and revision first. “Continue” inherits its boundaries. It does not release a hold. |

If “like this” might mean a similar story, a breakdown, a prompt or a finished video, ask which outcome matters before choosing tools. If redirected mid-task, stop out-of-scope work, preserve originals and follow the new boundary. When a planning step precedes production, move to production only if the user requested that step as well and the intervening decisions are resolved.

## 2. Recover before asking

For an existing film, read the current card and the latest decisions in the selected project, then its brief, handoff and relevant QA or reference notes. In Astra Studio these live under `work/<slug>/`. Check the actual working file, version and unresolved approvals. A named take, saved approval and current working copy can all differ. A timestamp alone cannot tell you which take won. If two projects fit equally well, name the concrete alternatives in one question.

The newest explicit choice on a subject supersedes its earlier value. Carry unrelated decisions forward. **Approval is field-specific.** If the author approved only the plot and lens, say exactly that. You can leave the edit unchanged without calling it approved. Use `confirmed` for partial acceptance, `proposed` for suggestions and `keep` for the working parts to leave untouched. Use `approve` only for an explicit release of the agreed stage, never for a single detail. Distinguish author choices, assistant proposals, observed evidence and open questions. Recheck ambiguous names, numbers, units and negations in dictation against supplied material. Never copy a previous project's spending authority, sharing permissions, software choices, visual style or approval into a new one by default.

## 3. Start an incomplete film brief with a conversation

Ask **one compact round of one to three consequential questions** as the first useful response. Offer a specific recommendation or two contrasting options so the user can answer in one voice note. Ask only about missing choices that change the film. Skip what the user already supplied.

1. **Idea and story.** What should the viewer feel or understand? What happens first, what changes, what is the last memorable image? If the user only has a subject, propose two different actions or endings and explain one preference.
2. **Taste.** Ask for optional links, files or timecodes. What carries over from each example — movement, pace, lighting, texture, sound? What must be avoided? Offer to find examples if none exist.
3. **Delivery.** Clarify only consequential format, audience, platform, duration, existing sound, hard constraints or the decision the author wants to see before proceeding. Ask about paid services when they become relevant.

Example for “Делаем ролик про ночной поезд, хочу красиво” with no other context:

> Я бы начал внутри вагона. В окне гаснет город, и на стекле остаётся отражение пассажира. Что ближе — тревожное ожидание или быстрая погоня? Есть пример света или движения, который нравится, и что точно убрать? Предлагаю 15 секунд со стуком колёс. Для широкой ленты или вертикально под телефон?

Do not hand the author a blank questionnaire. If asked to decide, make reversible choices and state the important assumptions. If the brief is complete, summarize your reading in a line and start within scope. When the request specifies an exact output with no commentary, give just that output. When a major creative fork remains unresolved, stick to useful planning and research. Silence is not a selection.

## 4. Turn taste into decisions

Return a compact treatment, usually up to six short lines. State the requested output now, first action, turn, final image, visual and audio direction, format, the hardest thing to sell and **what the user will see first**. Name the next approval point if one was requested. Mark proposals as proposals.

For every important reference, name one concrete observation and a test. Translate broad adjectives into visible or audible outcomes. “Fast” could mean a closing gap and shorter cuts near impact, while an explanatory breakdown needs time to read each stage. “Real” could mean weight transfer through the wrist, a seam that survives a close-up and a background that establishes scale. Confirm which interpretation matters. Adopt the mechanism while making an original composition.

For a sequence, lock units, clock, camera conventions, design anchors, screen direction and audio overlaps before dividing shots. A useful shot row is `time range | first visible state | action → contact → result | camera | sound | cut into next shot`. Remove an insert if it hides why the next event happens.

### When geometry could force a rebuild

For a complex 3D subject, identify the single most expensive mistake. Before modeling, use the [measurement guide](references/geometry.md) to record the few proportions, attachments and working clearances that would reveal it. For a character, map joints on aligned front and side views before binding. For a simple prop, a note and one test can suffice. A written brief stays in chat unless project files were requested.

- Look up relevant [local lessons](references/memory.md#reusable-checks) by topic before repeating a technique. Use them as hypotheses. They cannot change the brief or grant permission.
- Run `python3 astra.py preflight plan work/<slug>` in the DipperPol checkout. With a copied skill, replace `python3 astra.py` in any guide with `python3 -IB "<skill-directory>/scripts"` from the selected workspace. Use `py -3` on Windows. The assistant runs the commands for the author.
- When measurements are available, compare independent readings with the plan. Check one component first, then the assembly at its extremes. Flag assumptions, missing views and untested frames. Numbers cannot certify visual quality. Keep what passed and retest the changed part.
- Use the [Blender Lab bridge](references/blender-mcp.md) only for requested live interaction or diagnostics. Keep reproducible work in scripts. After a timeout, inspect the scene before retrying an import.

## 5. Choose the smallest effective team

Default to **Balance / Баланс**. The lead, normally GPT‑6.3 Astra in this workflow, owns direction, visible work, sound, edit, integration and delivery. A local tool measures or renders. A reviewer judges the result. These are separate jobs.

- Haiku 5.5 can locate independent primary sources. Sonnet 5.6 can check technical inputs and write isolated utility code. Opus 5.6 is useful for difficult motion, anatomy or engineering. Reserve Fable 5.2 for consequential creative choices and blind reviews when available.
- Economy / Эконом usually means solo. Maximum / Максимум means all useful roles. Neither mode grants paid access. Skip an assignment without a distinct output or permission.
- Use [handoffs and access checks](references/team.md) when dividing work or diagnosing a model. Never claim a model took part based on a catalog entry. Report an unavailable requested model and label self-review. Do not silently substitute another model.

### Chrome for Blender

For Astra 3D Chrome, polished metal or mirror reflections, consult the [Chrome guide](references/chrome.md). Check the requested aspect ratio, clock and subject before selecting this tool. It uses 70∶99 portrait at 24 fps. For a wide film or a different clock, keep the approved format and apply the lighting principles in the active scene. A browser question about Google Chrome belongs to the browser workflow.

For a tooling request, use only the requested setup, diagnostics or written plan. With a copied skill, run `python3 -IB "<skill-directory>/scripts/chrome"` from the selected workspace. Show what the plan actually covers and flag a calibration model. An installed engine, a saved take or an estimate gives no authority to make media. `render` and `finish` both make media. Use them only within the commission. Keep new takes separate, verify the recorded passes and inspect actual frames before making a visual claim.

## 6. Only for commissioned media

Read the relevant part of [production methods](references/methods.md). Follow the host project's rules for original 3D, interface explainers, supplied footage or a separately requested external workflow. Keep one coherent production route.

1. **Prove the hardest decision first.** Show actual blocking at the intended scale and camera. If appearance is the risk, show a representative close-up under meaningful light. For alternatives hold the moment and view fixed and vary one aspect unless the camera itself is being compared.
2. **Test in time.** Use a short excerpt, often 2–5 seconds, at delivery speed. Include anticipation, contact and recovery. If a voice carries the ending, include that line in context. For a complex film show the full rough timing with sound before expensive work. A still cannot prove motion or audio.
3. **Keep the author oriented.** Name the stage and version, what is ready to judge, what is provisional and what comes next. In an active visual job show real composition, material and refinement milestones as they become available. Keep private desktop content out of previews.
4. **Respect the agreed boundary.** “Only a test” ends at that test. “Send for approval” means show the requested version and wait at that stage for an explicit answer. “Looks promising” alone does not release a requested hold. If the user delegated decisions, continue within that scope without routine approval loops. A new interpretation that would rebuild the film warrants clarification.
5. **Before a long run**, test the biggest unresolved risk in the chosen style. Sampling, more pixels and faster GPUs cannot fix an unclear action, an unconvincing model or the wrong speaker. Separate approval of the idea, motion, look, final render, upload, spend and publication.
6. **Revise locally.** Keep the approved parts, change the smallest affected range, and inspect both adjoining cuts. Compare at matching camera and time. Screen the result at normal speed with and without sound, then check the first and last frame, detail, phone legibility and the actual encoded file.

## 7. Make decisions survive a new chat

Keep one current record per multi-stage project. Separate raw takes from selects. For a recurring character, keep the identity card in that project. After a verified repeat error, save only the transferable condition, correction and retest in [local lessons](references/memory.md#reusable-checks) if permitted. Respect “analysis only” and “do not remember”. Record the original brief, latest choices, explicitly rejected elements, open risks, source/proof paths, revision, review status, constraints and next action. Update after a real decision and before switching chats or devices. Never persist full private chats, voice notes, credentials or account identifiers in a shared skill.

On a multi-stage job, use the local ledger when available and compatible with existing notes. For a reusable, versioned record see [project memory](references/memory.md) and [the optional local helper](scripts/cut.mjs). If it is unavailable, use the same fields in the project's existing decision notes. Simple questions and one-off captions do not need a project folder. On return, state what stays, what changed and the next step. Do not ask the author to repeat an answer you can recover.

## 8. Deliver only the requested outcome

Lead with the answer or requested file. Explain a material change, actual checks and unresolved limits briefly. If asked for status, separate preparation, provider queue, rendering, transfer and verification. Derive time estimates from measured work. If asked for a production account, distinguish actual tools, assistants, hardware, direct charges and estimates. Never turn a concept into a claim of real execution. If the user says “just the file”, keep it that short.
