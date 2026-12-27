# Resume a film without replaying the chat

Use one private folder for one film. Keep the ordinary brief, reference log and QA notes as the long-form record. The current card should fit in a short message. One coordinator updates it. Read the latest decision, then the relevant part of the original brief, before resuming.

## With no helper

Write the following in the existing handoff or a new `VIDEO.md` only if that name is free. The first request stays intact. If the user changes one decision, replace its active value and note the old value in history. Do not copy full conversations, private voice notes, credentials or account details.

```text
Project and current revision —
Original request —
Current deliverable and next stopping point —
Story, timing, look and sound —
References and the specific feature taken from each —
Confirmed by the author / proposed by the lead —
Preserve / exclude / superseded —
What changed, why, who decided and when —
Working file and evidence actually shown —
Open questions, QA gaps and separate permission limits —
Next action —
```

Example after a partial decision — “Author chose the subject and lighting. Keep the existing rough edit unchanged. Still waiting for approval of cut C.”

When handing over to another device, include the card, decision history, source files, dependencies and the proof it refers to. Use relative paths. Ignored working directories do not automatically travel with Git. Check the recipient has permission to receive these materials. Do not publish production notes in the reusable skill.

## With the optional helper

[cut.mjs](../scripts/cut.mjs) uses Node.js built-ins. Run from the repository root, replacing the skill path if installed elsewhere. Use an existing local project folder. Never point it at the repository root or a folder used by a different film. The helper manages its own `VIDEO.md` and one snapshot per decision under `video-log/`. It refuses to overwrite an unrelated or manually edited card. Do not combine manual and generated cards at the same path.

First check for prior decisions. When no card exists, read any project notes and start with `base` 0. For a planning-only discussion no media files are needed.

```sh
node .agents/skills/astra-video/scripts/cut.mjs show work/rail
```

The `save` command reads one UTF-8 JSON object from standard input. For example, a **text-only** planning session could save the following object from a local `decision.json` file.

```json
{
  "base": 0,
  "by": "user",
  "note": "The author wants an idea before any production.",
  "set": {
    "brief": "A late train crosses an impossible bridge. Just the story for now.",
    "version": "story-01",
    "mode": "ideas",
    "goal": "The viewer should sense a deadline without captions.",
    "keep": "A single train and a visible clock",
    "avoid": "No explanatory voiceover",
    "open": ["Does the train stop or cross?"],
    "next": "Offer two endings in words."
  }
}
```

macOS or Linux:

```sh
node .agents/skills/astra-video/scripts/cut.mjs save work/rail < decision.json
```

Windows PowerShell:

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -Raw -Encoding utf8 .\decision.json | node .agents/skills/astra-video/scripts/cut.mjs save work/rail
```

For the next decision send only the changes. Keep the latest base number. It is the entry number shown by `show`, independent of the creative version label. Never resolve a stale write by incrementing the number blindly.

```json
{"base":1,"by":"user","note":"Choose the crossing. Still text only.","set":{"version":"story-02","beats":"The clock strikes as the last wheel clears the gap.","open":[],"next":"Write the six-line treatment."}}
```

| Field | How to use it |
|---|---|
| `base`, `by`, `note` | Required per event. Use `user` for an actual decision, `lead` for an inference or check. Give a short factual reason. |
| `brief`, `version`, `mode`, `next` | Required at creation. Keep the first wording. Use `ideas` for planning only, `review` for a requested hold before the next stage, `auto` to continue within the brief. Only a user decision can lift a hold. |
| `lang` | Optional `en` or `ru` for the card. Otherwise inferred from the initial brief. Record the text in the author's language. |
| `goal`, `delivery`, `route`, `refs`, `beats`, `look`, `sound`, `keep`, `avoid`, `test` | One-line descriptions of the current direction. Prefix proposals or partial approvals explicitly. Changing any of these or the version invalidates the attached proof, check and release. |
| `confirmed`, `proposed` | Record only the specific choices the author made, separately from the lead's proposals. These labels do not release a cut. When content changes, update the corresponding creative field or version too. |
| `source`, `limits` | Current working files and constraints as plain notes. Changing a pointer alone is administrative. Change `version` too if the actual cut changes. Never put secrets in notes. |
| `open` | Array of material unresolved choices. Replace with `[]` only when resolved. New unresolved choices clear any final release. |
| `shown` | Top-level list of actual review file paths, relative to the project folder, using forward slashes. Files must be inside the project or the matching `renders/<slug>/`. Recording a new list resets prior checks and release. Do not invent a proof. |
| `checked` | Top-level text describing what was actually inspected on that version. A completed script cannot judge direction. |
| `approve` | Top-level short text from an explicit author decision **after** showing the current revision. Record it in a separate event with `by` set to `user`. Use `confirmed` for an approval of only one detail. Reserve `approve` for permission to pass the agreed stopping point. |

- `show` prints the latest card and reports stale or missing proof files. It withholds old checks and approval when it detects a discrepancy. Save a new version if the evidence changed or is gone, or record the actual files shown again. The earlier evidence remains in history.
- `history` lists who changed what and when. Read one numbered JSON snapshot if an earlier decision is disputed.
- `check` is an optional completeness check for a multi-stage film before an expensive pass. It expects no open questions, a goal, output, method, test, shown files, a recorded check and any required approval. It is **not** a condition for answering questions, writing a script or doing a precise edit.
- `restore` rebuilds a missing card from the latest intact entry. If a card has changed manually, preserve it, compare it to history and reconcile it deliberately. Never discard changes to silence a warning.

Exit codes are 0 for success, 1 for invalid input or a conflicting save, and 2 for stale evidence or an incomplete check. A stored fingerprint detects changed file contents. The helper cannot identify the speaker, verify actual artistic approval or grant permissions. Confirm those against the user's instructions. It has no production or network commands.
