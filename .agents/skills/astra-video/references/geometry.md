# Check shape, fit and motion

Start with the part that could force a rebuild. A wheel can have the right diameter and still miss its rail. A foot can land and leave in the right place while sliding in between. Check the dimension, placement and timing separately. A prompt or discussion stays at the requested stage.

[Wheel targets](../assets/measurements/wheel/parts.json) · [Measured bounds](../assets/measurements/wheel/measured.json) · [Rig targets](../assets/measurements/stance/joints.json) · [Measured points](../assets/measurements/stance/measured.json)

## Two checks you can try immediately

Run these in the DipperPol checkout with Python 3.11+. On Windows use `py -3`. For a copied skill, run `python3 -IB "<path-to-astra-video>/scripts"` in place of `python3 astra.py` from your workspace. Both demos use local JSON. They leave the workspace unchanged and need no Blender or network.

```sh
python3 astra.py preflight demo
python3 astra.py preflight demo --rig
```

| Controlled change | What should be detected |
|---|---|
| Increase the radius from 420 to 430 mm at a fixed axle height of 420 mm | The diameter grows 20 mm. The lower bound crosses the rail top by 10 mm. The proportion changes by 2.38%. |
| Move a planted ankle out and back over three frames | Frame 2 deviates by 3 mm. Checking only the first and last frame would miss it. |

Each demo succeeds only when the baseline passes and the expected failure is detected. The numbers are illustrative. Pick tolerances for the real subject.

## Before modeling

1. **Register the views.** Start with front and side elevations, adding a top view where it resolves depth. Match origin, axes, baseline and scale. Use an independently known dimension. Record the source, marked points, confidence and any assumption. Don't extract absolute lengths from an uncalibrated perspective view.
2. **Choose three to five identifying proportions** for a complex subject. For a locomotive these might include the wheelbase relative to body length, cab height and wheel diameter. Measure each pair in the same aligned orthographic view. With unknown scale use ratios alone. Preserve deliberate stylization.
3. **Map connections.** Separate fixed joins, moving clearances and contacts. Specify the allowed interval and frames for each critical pair. Do not force a moving joint to a zero gap. Keep a diagram or a sentence for which surfaces meet and where the pivot belongs.
4. **Plan a failure.** Ask what change the test must detect. Use a single dimension for construction and related motion, then get the actual values from the evaluated scene or an independent measurement. Copying targets into a second file proves nothing.

For a new project, create only the relevant starter files. Skip `init` if a plan exists. Empty templates deliberately fail validation until filled.

```sh
python3 astra.py preflight init work/rail --frame 1
python3 astra.py preflight plan work/rail
```

Fill in `parts.json` between those commands, using the [complete wheel example](../assets/measurements/wheel/parts.json). Keep plans and readings beside that revision of the project. A rig can have just `joints.json`. If both files exist they share one reference frame.

### Parts and clearances

Use version 1. Coordinates are Blender world axes, Z up, in **millimetres**. Each part ID maps to an exact mesh object name and a `source` describing its basis. Optional `parent` is a logical assembly ID. The tool checks references and cycles, not Blender parenting. Choose one or more tests per ID.

| Test | Example | What gets measured |
|---|---|---|
| `size_mm` and `tolerance_mm` | `{"x":840,"z":840}` and `0.5` | World-axis extents at the reference frame, within ±0.5 mm. |
| `fits` | `{"a":"rail","b":"wheel","axis":"z","gap_mm":[-0.1,0.1],"frames":[1,8,15]}` | Lower bound of B minus upper bound of A on Z. Both other axes must overlap. Omit `frames` to test only the reference frame. |
| `ratios` | `wheel.z` over `rail.z`, `reference_px` of `[420,50]` | Signed percentage error against the ratio 8.4. Set `tolerance_pct` to the allowed error. Each pair needs its own `source` and `view`. |

Use X/Z for `front`, Y/Z for `side` and X/Y for `top`. A ratio needs no absolute scale. Compare the same physical spans in the drawing and object. A side-on width is rarely a valid match for a three-quarter view.

A positive gap means separation. A negative gap means the projected bounds have crossed. **These are axis-aligned bounds.** A flange can extend below a tread, two curved surfaces can miss and a rotated box can grow wider. Bind a separate tread mesh, use a calibrated view or supply direct measurements for the relevant feature. Use a surface or collision test for curved, nested or angled contacts. Check general shape and the silhouette at the same camera separately.

## Bones and planted intervals

Register the front and side grids before assigning bones. Mark shoulder, elbow, wrist, pelvis, knee and ankle where relevant. Match shared heights and document hidden or inferred points. A rig check with real-world lengths needs a scale. If scale is unknown, keep provisional ratios in the brief.

```sh
python3 astra.py preflight init work/walk --rig --frame 1
```

Fill the [joint plan](../assets/measurements/stance/joints.json) with the exact armature object, bone and `head` or `tail` for each landmark. `rest_mm` gives the world XYZ target for the rest bone using the armature transform at the reference frame. The tolerance applies to the 3D distance.

For `holds` choose only points meant to stay planted in world space. Use inclusive integer frames. The check finds the largest distance from the first **posed** point, even when both ends agree. For a rolling heel, moving platform or shifting grip choose a suitable fixed contact or a separate relative-motion test. A stable bone cannot prove the sole, sleeve or fingers stayed in contact. Inspect those surfaces at the extreme pose and on release during an authorized visual review.

## Compare a revision

Choose **one** source of measurements. The first command reads a trusted local working copy in background Blender. The second rechecks the saved numbers without opening Blender. Use fresh paths and mark the scene revision in the filename.

```sh
python3 astra.py preflight check work/rail --blend work/rail/take-03.blend --save-data work/rail/take-03.json
python3 astra.py preflight check work/rail --measurements work/rail/take-03.json --json
```

The Blender reader uses factory settings, disables auto-execution, requests offline mode and leaves the file unsaved. Set `BLENDER` to the executable if needed. No bridge or external Python packages are required. The reader receives only names and sample times. It samples evaluated mesh vertices with world transforms, viewport modifiers and the scene unit scale, plus the requested bone endpoints. Use realized geometry in the active scene and view layer. Check missing drivers, render-only modifiers, linked dependencies, simulations and subframes separately. A production render may differ.

For independent measurements use version 1, `frame` and `samples` keyed by integer frame strings. Supply `bounds_mm` per mesh as `[min_xyz, max_xyz]`, posed `points_mm` per held joint at every requested frame and top-level `rest_mm` for all landmarks. Blender also records `bindings`. Changed names or endpoints then require a fresh capture. For manual data verify the bindings, units and revision yourself. Recapture after a scene change.

- `plan` validates the targets without measuring anything. `check` prints failures first. `--json` gives the full comparison including observed and reference ratios.
- Exit `0` means all requested checks passed, `1` means at least one measured deviation and `2` means invalid or missing input or a tooling error. A failed check is a useful result. Never loosen a tolerance just to pass.
- Report the part, frame, observed value, allowed interval, likely cause, smallest intervention and retest. Check the isolated component first, then its attachments at the extremes. In a commissioned shot, compare the same view in isolation and in the assembly, then inspect a difficult angle and the action at speed. A detail score or percentage of dark pixels cannot establish likeness.
