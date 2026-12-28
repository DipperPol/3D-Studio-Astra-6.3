# Chrome for Blender

Use [Astra 3D Chrome by 0xCodez](https://github.com/0xCodez/Astra-3D-chrome/tree/7ade88ba39ca9f9f170683e70a325131e2a54ff3) for a moving portrait of a reflective object. The preset has **240 frames at 24 fps**, numbered **0–239**, in a **70∶99** frame. Frame 120 is the reference pose. A general Blender scene is a better fit for a wide, square or 9∶16 delivery.

[Install](#install) · [Plan](#plan-the-work) · [Model](#bring-your-own-subject) · [Render](#render-a-take) · [Finish](#change-the-finish) · [Review](#check-a-take)

## Install

In the [DipperPol checkout](https://github.com/DipperPol/3D-Studio-Astra-6.3), use Python 3.11+ and a recent Git. On Windows, substitute `py -3` for `python3`. Planning and project setup work before Blender is installed.

```sh
python3 astra.py setup
python3 astra.py plan --demo --frames 0,120,239 --view all
```

`setup` downloads the upstream code at `7ade88ba39ca` and installs the Python wheels in a private virtual environment. It skips the gallery. The engine is shared by your local workspaces and the copied skill. A second setup reuses it. Run `setup --reinstall` to build a fresh environment if a Python installation changes. The previous one stays on disk.

**Using the skill in another workspace?** Run commands from that workspace and replace `python3 astra.py` with `python3 -IB "/path/to/astra-video/scripts/chrome"`. Point it at the [directory next to the skill](../scripts/chrome). Only the root launcher anchors files to the DipperPol checkout. In other workspaces keep `work/` and `renders/` private and excluded from version control.

The runtime lives under `~/.local/share/dipperpol/astra-chrome/`. To choose another location, set `ASTRA_CHROME_HOME` to the same absolute directory for setup and use. Project files stay in the workspace. No cloud account is required.

## Plan the work

`plan` reads the look, checks Python syntax and counts exposures. It does not import the project model, open Blender, create a take or judge the shot. Use `--json` for a machine-readable report. The jet is an explicit demo. Its geometry and timing tell you little about the cost of a new subject.

```sh
python3 astra.py plan --demo --frames 108:132 --quality proof --view all --movie
```

This selects frames 108 through 131. Each moment has a portrait, a clay view and a wire view. That makes **72 exposures** and one second of silent portrait video if rendered. The three views stay separate. `--movie` needs at least two consecutive frames and the portrait pass. For a cost estimate, add `--seconds-per-view` with your measured average seconds per frame per pass, on comparable hardware and settings. The estimate excludes setup and export.

| Quality | Pixels | Portrait samples | Clay and wire samples each |
|---|---:|---:|---:|
| `draft` | 420 × 594 | 8 | 8 |
| `proof` | 700 × 990 | 20 | 8 |
| `print` | 1400 × 1980 | 48 | 8 |

## Bring your own subject

Install [Blender 5.x](https://www.blender.org/download/) with Cycles. `doctor --deep` starts a factory session, checks Cycles and OpenImageDenoise, compiles the optional C++17 sky helper in a temporary directory and checks for the optional video tools. It renders nothing.

```sh
python3 astra.py doctor --deep
python3 astra.py new watch "A line of sky crosses the crown as the watch turns."
python3 astra.py plan --project watch --frames 0,120,239 --view all
```

`new` creates **text files** under `work/watch/`. The included ring measures light. The brief does not turn it into a watch. Keep the approved decisions in `BRIEF.md`, observations in `REFERENCES.md` and checks in `REVIEW.md`. If a decision log already exists, read it first.

1. Replace the starter geometry in `model.py`. `build(materials)` creates the subject. `Rig.pose(frame)` sets an absolute pose for each frame. `environment(cfg)` can add a wall or horizon behind the camera so the metal has something to reflect. Use metres and Z up. See the [model interface](https://github.com/0xCodez/Astra-3D-chrome/blob/7ade88ba39ca9f9f170683e70a325131e2a54ff3/docs/MODELLING.md).
2. In `look.json` set `scene.eye` and `scene.at`, then choose `scene.lens` in millimetres. Make the crown readable in clay. Separate the polished body (`chrome`), narrow bevel (`bright`), brushed joint (`satin`) and dark gasket (`seal`). Let a bright sky and a dark band cross the face as it turns.
3. Check highlights before adding stars. Empty `lens.marks` allow automatic candidates on a single frame and leave a sequence with natural highlights and bloom. For a tracked highlight, mark an exposed edge at frame 120 with `[u, v, width, power]`. Measure u and v from the upper left on a 0–1 scale. Start with a width of 0.18 and power of 1.2. See [the optical controls](https://github.com/0xCodez/Astra-3D-chrome/blob/7ade88ba39ca9f9f170683e70a325131e2a54ff3/docs/STYLE.md).

## Render a take

Run these commands only for requested media. Blender executes `model.py` as Python. Inspect any code you did not write. Use a fresh take for each revision. Check the first result before starting a sequence.

```sh
python3 astra.py render --project watch --take rim --view all --frames 120
python3 astra.py review --project watch --take rim
```

The result lives in `renders/watch/rim/` with separate `portrait/`, `clay/` and `wire/` folders. Each holds linear EXRs, developed PNGs, per-frame camera records and measurements. Chrome records the take in `astra.json` after completing the requested passes. Job files can contain absolute paths and private briefs. Keep them local.

For an approved motion test, use `--frames 108:132 --take turn --movie` on the render command in place of `--frames 120 --take rim --view all`. This creates a silent H.264 portrait preview. Sound and the final cut are separate steps. `--device auto` can fall back to CPU. Name a specific supported device such as `--device metal` or `--device optix` if a fallback would be too slow.

## Change the finish

When the camera and geometry are right, isolate an optical issue using the saved portrait EXRs. Choose a fresh name. The first command only reports what would change and the input space needed. The second writes a new set of PNGs.

```sh
python3 astra.py finish --project watch --from rim --take clean --clean --dry-run
python3 astra.py finish --project watch --from rim --take clean --clean
```

`--clean` removes added diffraction, grain and the print screen. Natural reflections, bloom and the tone curve remain. To isolate one variable, try `--strength 0` for diffraction alone, `--screen 0` for the print pattern or `--gain -0.5` for exposure. These are absolute settings. The new take contains independent copies of the portrait EXRs and camera records, plus the revised PNGs. Allow room for both takes. Blender stays closed. Changes to the camera, geometry, reflected environment or projected marks need another render.

## Check a take

`review` checks the completed take against its recorded plan. It checks files for presence and nonzero size, compares camera position and orientation at each frame, reports minimum subject coverage and points to the frame with the most near-white pixels. For a requested movie it checks the saved probe data. Add `--json` to use the numbers in a report.

Compare the named frame with its neighbours at full size. Can you follow the highlight around the crown? At phone size, can you still distinguish the crown from the body? The file checks cannot judge those details or verify playback. Inspect the exported movie separately.

| Symptom | Next check |
|---|---|
| Blender is missing | Set `BLENDER` to the full executable path. On macOS the standard app path is detected. On Windows the tool also checks Blender Foundation in Program Files. |
| A wheel is unavailable | Use a supported 64-bit Python with wheels for NumPy, Pillow, SciPy and OpenEXR, then run setup again. |
| No C++17 compiler | Set `CXX` to a compatible `clang++` or `g++`, or select `--plain-sky` for analytic lighting. Recheck the reflections under the intended final sky. |
| Movie export unavailable | Point `FFMPEG` and `FFPROBE` to matching binaries. The encoder needs `libx264`. |
| Interrupted take | Keep the partial files. Choose a fresh `--take`. A missing `astra.json` means the tool cannot confirm completion. |

[Python entry point](../scripts/chrome/__main__.py) · [Astra Video](../SKILL.md) · [Upstream project](https://github.com/0xCodez/Astra-3D-chrome)
