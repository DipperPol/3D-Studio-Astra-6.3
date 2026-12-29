# Choose the method that fits the request

Read only the section you need. These are decision guides. A production recipe applies once the user asks for that production step.

## Reference, direction or written prompt

For a reference, identify its specific contribution. A source may establish light but tell you nothing about speed. Log the original page or local label, author, timestamp, observation, assumption, one design decision and its check. If playback is unavailable, state that. Do not treat a still as evidence of motion or a transcript as evidence of timbre. Use generic search terms for real objects and actions. Respect offline and private work.

Turn “cinematic” or “dynamic” into an effect the author can judge. Ask what changes for the viewer. Offer two options when a real choice is open, with a reason to choose one. For example, a chase can keep the camera near a wheel to sell speed or stay wide so the audience can read a narrowing escape route. A different color grade won't settle that choice.

If asked only for a prompt, give copyable text. Include the opening image, identity anchors, location and scale, action in causal order, framing, light, movement, sound, ending, constraints and any reference timecodes that matter. Do not add a model-specific parameter without checking support. Leave the user in control of execution.

## One original 3D shot

When working inside [Astra 3D Studio](https://github.com/0xCodez/astra-3d-studio), read that checkout's `AGENTS.md`, `START_HERE.md` and the selected brief. Run that studio's commands in its own checkout. The optional [Chrome tools](chrome.md) can run in the DipperPol checkout or from a copied skill.

1. Choose one to three relevant studies by action. In the studio checkout, `npm run study -- "subject and action"` searches the library. Inspect the actual evidence. Look for a wide view, the important joint or surface, and motion at a known speed when relevant. Reuse an approved study only where it applies.
   For a complex subject, read [geometry checks](geometry.md) before building. Identify the largest close-up and how long it lasts. Name the detail that must survive that view. Write a measured target for that component and a separate test for its connection to the assembly.
2. Use the route for the chosen engine. The studio's `npm run brief -- "one sentence" --slug my-shot` scaffolds a new Three.js scene only. Replace calibration objects, labels and checks. For Blender and Unreal use the appropriate adapters and production notes. Keep the active module, scale, axes, pivots, clock and random seed explicit. Never mix Blender's Z-up with the web scene's Y-up silently.
3. For the studio's coded route, create the visible work in code following its restrictions. Keep authored assets portable. No generated substitutes or downloaded backdrops. A separately requested external workflow belongs in its own project and is subject to its own permissions.
   Give a risky part its own function or module. Share dimensions between geometry and motion, then measure the result independently. Reuse a material group for related finishes where construction warrants it. Localize wear to real handling and contact. Check the isolated part in the reference view and then fit it back into the moving assembly.
4. Compose for the intended lens. Check the silhouette at 360 px, the contact in close-up, the hardest angle and the largest projected size across the shot. Use foreground, middle distance and horizon to show scale. Model thickness at exposed edges and supports wherever weight is carried. Hide no structural error behind glow.
5. For comparisons lock camera, time, pose, crop, resolution and exposure unless the change itself is under review. Compare clay, wire and final. A base-color pass is useful when texture and lighting are hard to separate. For Three.js preserve `?t=`, `?pass=final|clay|wire`, `?ui=0`, `window.__frameReady` and `window.__sceneQA`. Use fresh capture paths. Stop local servers you start.
6. If metal looks like plastic, inspect shape and normals without the material. Identify the bright and dark environment reflected by the broad face, including behind the camera. Separate machined edges, brushed joints, glass and seals. Watch the highlight move before adding glints. For a compatible portrait, [plan a Chrome take](chrome.md). For other formats, use [the lighting study](https://github.com/0xCodez/Astra-3D-chrome/blob/7ade88ba39ca9f9f170683e70a325131e2a54ff3/docs/STYLE.md) in the active scene.

## Motion, acting and a sequence

- Design the decisive event. Before a fall, show what the character loses contact with. Before a punch sends someone backward, show the wind-up, contact and transfer of weight. An effect begins at the event or after a justified delay. Preserve the reaction long enough to understand it.
- For a recurring character, recover the [identity card](memory.md#series-continuity). Before rigging, register landmarks on aligned views and choose [bone endpoints and planted intervals](geometry.md#bones-and-planted-intervals). Inspect both the reach and the recovery in costume. Tune weights for that garment and motion.
- Track the shoulder, elbow, wrist, fingers and the held object as one chain. Check contacts and clearance between key poses. Look for sliding feet, unexplained size changes or props passing through bodies. In a stylized shot preserve the intended exaggeration.
- Give each camera move a purpose. A fixed landmark helps a moving camera show distance. Across a cut check eyelines, travel direction, relative scale, costume, hand, prop and sound. Check both sides of the edit, including the first frame after it.
- Lock an identifiable event to the audio clock. Test key dialogue in context before the final pass. Distinguish speaker, performance, processing and mix. Loud music must not erase the impact the viewer is supposed to hear. Listen at normal speed and, if useful, quietly in mono. Compare early, middle and late cues for drift.
- For a loop compare pose and velocity at zero and the intended duration. Omit the duplicate endpoint in the export. Check the seam by playing through it twice. A static camera and a moving subject can make an ideal loop.
- For an uncertain direction, compare a short excerpt on the same timeline before expanding the rest. Do not infer native detail from an upscaled file or smooth motion from a contact sheet.

## The Whitevale breakdown, only when requested

The [DipperPol example](https://github.com/DipperPol/3D-Studio-Astra-6.3#how-i-used-it-in-whitevale) explains how a moving shot is built. It is an optional presentation style. A clean cinematic film does not need a mesh reveal.

At 24 fps a five-second section has 120 frames. The original timing uses inclusive, one-based frame numbers.

| Frames | Readable change | Frames used |
|---|---|---:|
| 1–8 | Clay silhouette | 8 |
| 9–20 | Reveal the wire from the top | 12 |
| 21–44 | Let the viewer inspect the wire | 24 |
| 45–56 | Reveal the base material | 12 |
| 57–80 | Hold that material | 24 |
| 81–92 | Reveal light and atmosphere | 12 |
| 93–120 | Hold the finished look | 28 |

Keep animation running during each hold. At frame 50 compare the two source passes. A second outline means camera, pose, blur or timing has diverged. At 96 BPM and 24 fps one beat occupies 15 frames. Eight beats land on the next five-second boundary. This makes a natural change of world on a footfall. Recalculate for a different tempo or frame rate. Do not copy the numbers into an unrelated film.

## Interface or repository explainer

Start from the promised result. When the request calls for an immediately legible picture, open on a populated composition and animate a meaningful change. Avoid a long logo reveal or constant rotations that hide the object. If a link completes in a terminal, update the matching card, the count and the visible consequence together. A collapsed panel should expose the newest relevant row.

Check type at phone size, title collisions, readable dwell time, safe edges and contrast. Keep the simulated screen distinct from an actual execution claim. Verify real project names, public URLs, commands, counts and versions when used. Do not force a fixed repository count, logo, layout, language, light theme or aspect ratio onto a new request.

## Supplied footage and edits

Inspect the active source, time base, native dimensions, orientation, usable sound and requested edit range. Preserve the original and the approved parts of the cut. For a montage choose a clear establishing view and purposeful inserts. Respect requests for still photos, a fixed angle, an unaltered audio track or no extra movement. A crop to portrait must retain the subject, captions and contact throughout the movement. Check transitions and audio around each change. Match the requested delivery format. When asked for an MP4, a link to the editing interface is insufficient.

## External generation or hybrid work

Use this route only when explicitly selected and permitted in the current project. A question about a provider is research. Preparing a prompt for the author to use ends at the prompt. A GPU rental for Blender is a separate capability from asking a model to generate a clip.

Before executing, verify supported inputs, duration, output size, exact model, acceptable uploads and current price. Use only permitted inputs. Do not share source footage when a selected frame is what the author cleared. If authorized, test the most uncertain moment, then decide whether a longer run adds value. Keep shot identity, screen direction, first/last pose and handover timing consistent. Preserve usable takes. Charge only within the agreed limits. Never treat a successful request as proof that the returned motion or audio works.

## Text accompanying a video

If asked for copy, lead with a specific event visible in the selected version. Follow the requested language, length, link position and count. For a bilingual post, keep the translation natural. Distinguish tools actually used from tools the reader might try. Verify frame counts, timings and cost before making claims. Avoid invented first-person claims, trials or testimonials. If the task is a post, deliver the post. Do not re-render, attach unrelated assets or publish it without authorization.
