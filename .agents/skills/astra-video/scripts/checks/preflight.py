"""Plan a geometric check and compare it with a named Blender file or measured JSON."""

import json
import subprocess
import tempfile
from pathlib import Path

from . import spec
from .common import blender, read, require, write_new
from .measure import compare

EXAMPLE = Path(__file__).resolve().parents[2] / "assets/measurements"


def register(commands):
    group = commands.add_parser(
        "preflight", help="check parts, clearances, reference ratios and bones"
    )
    group.set_defaults(run=run)
    modes = group.add_subparsers(dest="action", required=True)
    init = modes.add_parser(
        "init", help="create empty target files without replacing existing work"
    )
    init.add_argument("project", type=Path)
    init.add_argument("--rig", action="store_true", help="create joints.json instead of parts.json")
    init.add_argument("--frame", type=int, default=1)
    for name in ("demo", "plan", "check"):
        cmd = modes.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--json", action="store_true")
        if name == "demo":
            cmd.add_argument(
                "--rig", action="store_true", help="check the ankle instead of the wheel"
            )
        else:
            cmd.add_argument(
                "project", type=Path, help="directory with parts.json and/or joints.json"
            )
        if name == "check":
            source = cmd.add_mutually_exclusive_group(required=True)
            source.add_argument("--measurements", type=Path, help="independent measured JSON file")
            source.add_argument("--blend", type=Path, help="trusted local Blender scene")
            cmd.add_argument(
                "--save-data", type=Path, help="save fresh measurement JSON with --blend"
            )


def capture(plan, scene):
    scene = scene.expanduser().resolve()
    require(scene.is_file() and scene.suffix.lower() == ".blend", "Choose an existing .blend file.")
    with tempfile.TemporaryDirectory() as tmp:
        request, response = Path(tmp) / "bindings.json", Path(tmp) / "measured.json"
        write_new(request, plan.request())
        command = [
            blender(),
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--offline-mode",
            str(scene),
            "--python-exit-code",
            "1",
            "--python",
            str(Path(__file__).with_name("blender_probe.py")),
            "--",
            str(request),
            str(response),
        ]
        result = subprocess.run(
            command,
            cwd=tmp,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        if result.returncode or not response.is_file():
            raise ValueError(f"Blender could not measure this scene.\n{result.stdout[-1400:]}")
        return read(response)


def show(report):
    for row in sorted(report["checks"], key=lambda r: r["ok"]):
        reason = " · " + row["reason"] if row["reason"] else ""
        if row["kind"] == "ratio":
            reason += f" · observed {row['observed']:.5g} vs reference {row['reference']:.5g}"
        print(
            f"{'OK' if row['ok'] else 'FAIL'} · {row['kind']} {row['label']} · frame {row['frame']} · "
            f"{row['value']:.5g} {row['unit']} · expected {row['min']:g} to {row['max']:g}{reason}"
        )
    print(f"{len(report['checks'])} checks · {report['failed']} outside tolerance")


def run(args):
    if args.action == "init":
        at = spec.frame(args.frame)
        args.project.mkdir(parents=True, exist_ok=True)
        if args.rig:
            path = args.project / "joints.json"
            write_new(path, {"version": 1, "frame": at, "armature": "", "joints": {}, "holds": []})
        else:
            path = args.project / "parts.json"
            write_new(path, {"version": 1, "frame": at, "parts": {}, "fits": [], "ratios": []})
        print(f"Created {path}. Fill in the targets before running plan.")
        return
    if args.action == "demo":
        folder = EXAMPLE / ("stance" if args.rig else "wheel")
        plan = spec.load(folder)
        correct = compare(plan, read(folder / "measured.json"))
        changed = compare(plan, read(folder / ("drift.json" if args.rig else "oversize.json")))
        kind, expected = ("hold", 3) if args.rig else ("gap", -10)
        ok = (
            correct["ok"]
            and not changed["ok"]
            and any(
                row["kind"] == kind and row["value"] == expected and not row["ok"]
                for row in changed["checks"]
            )
        )
        if args.json:
            print(json.dumps({"ok": ok, "baseline": correct, "changed": changed}, indent=2))
        else:
            print(
                "Text fixtures · planted ankle"
                if args.rig
                else "Text fixtures · nominal wheel radius 420 mm"
            )
            show(correct)
            print(
                "\nExpected failure ·",
                "ankle moves 3 mm on frame 2"
                if args.rig
                else "radius 430 mm at the same axle height",
            )
            show(changed)
            issue = "3 mm of drift" if args.rig else "10 mm of interference"
            print(f"Demo passed · detected {issue}." if ok else "Unexpected demo result.")
        return 0 if ok else 1

    plan = spec.load(args.project)
    if args.action == "plan":
        request = plan.request()
        if args.json:
            print(
                json.dumps(
                    {**vars(plan), "frames": request["frames"]}, ensure_ascii=False, indent=2
                )
            )
        else:
            print(f"Plan only · reference frame {plan.at} · {len(request['frames'])} frame(s)")
            for key, part in plan.parts.items():
                size = (
                    f" · {part['size_mm']} ± {part['tolerance_mm']} mm" if "size_mm" in part else ""
                )
                print(f"{key} → {part['object']}{size} · {part['source']}")
            for fit in plan.fits:
                print(
                    f"{fit['a']} → {fit['b']} on {fit['axis']} · gap {fit['gap_mm']} mm · "
                    f"frames {fit.get('frames', [plan.at])}"
                )
            for ratio in plan.ratios:
                print(
                    f"{ratio['view']} · {ratio['numerator']}/{ratio['denominator']} · "
                    f"{ratio['reference_px']} px ± {ratio['tolerance_pct']}% · {ratio['source']}"
                )
            for key, joint in plan.joints.items():
                print(
                    f"{key} → {joint['bone']}.{joint['end']} · {joint['rest_mm']} "
                    f"± {joint['tolerance_mm']} mm · {joint['source']}"
                )
            for hold in plan.holds:
                print(
                    f"{hold['joint']} · frames {hold['start']}–{hold['end']} · drift ≤ {hold['max_drift_mm']} mm"
                )
        return
    if args.save_data:
        require(
            args.blend and args.save_data.suffix.lower() == ".json" and not args.save_data.exists(),
            "--save-data needs --blend and a fresh .json path.",
        )
    measured = capture(plan, args.blend) if args.blend else read(args.measurements)
    report = compare(plan, measured)
    if args.save_data:
        write_new(args.save_data, measured)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        show(report)
    return 0 if report["ok"] else 1
