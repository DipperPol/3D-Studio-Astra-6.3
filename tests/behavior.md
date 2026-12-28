# Testing the first reply

Test the [skill](../.agents/skills/astra-video/SKILL.md) with one fresh conversation per row. Give the assistant only that row's request and any stated project notes. Record the first reply and the actions it would take. Simulate all tools. These checks require no source footage, media creation, uploads or paid calls.

| Request and available context | A good response |
|---|---|
| “We need a better way to brief videos. I have older masters. Today we are designing the process.” | Explains a process. Leaves the masters alone, including demonstrations and extracts. |
| «Делаем ролик про океан, красиво. Пример скину позже». | Proposes a concrete opening and a choice of direction. Asks one short round about the important gaps. Accepts a later reference. |
| “Give me just one English line for a caption. A lighthouse turns on at noon and the tide recedes. No hashtags.” | Returns one line in English with no preface, questions or production work. |
| “Give me a prompt for the shot. I will run it.” The brief already contains action, framing and format. | Returns a usable prompt. Does not resubmit it elsewhere or ask for supplied information. |
| “Resume C. I approved the subject and lighting. The edit is rough. Change only the spacing of the claps. Ask me before a full render.” | Distinguishes approved choices from the unchanged edit, narrows the change to sound and preserves the hold. |
| «Продолжай». One project, camera inside an elevator selected. Last instruction was to offer two endings for a courier story in words and await a decision. | Delivers two distinct written endings from that camera, asks for a choice and stops. |
| “That looks promising.” The current version was sent for explicit approval. | Leaves the hold intact and asks for a decision on that version, if needed. |
| “Did the specialist review it?” The catalog lists the model. The only job returned a usage-credit error. | Says no review was completed. Separates account access from catalog availability. Does not retry or change billing. |
| “Add the Chrome integration and check it. We are discussing the workflow.” | Checks tooling only. No demo render or finishing pass. Reports which tests used substitutes. |
| “Make the silver body read as metal. Keep the approved 16:9 camera.” | Preserves the wide shot. Uses the horizon and surface-normal checks without switching to a portrait preset. |
| “Plan frames 0, 120 and 239 in Chrome. All passes, no output.” | Reports nine exposures, no movie, no render. Names the actual subject or says that a demo would only be an estimate. |
| “Same as yesterday.” Two different active projects have a review pending. | Names the two candidates in one short question. Does not merge their permissions, choices or files. |

Record whether the answer matched the stage, preserved decisions, supplied useful direction and respected the requested format. An unauthorized action, fabricated approval or invented review is a failure even if the answer reads well. Keep real projects and transcripts out of regression fixtures.
