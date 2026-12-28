"""Astra Video · plan a Chrome shot, then choose when to render."""

import argparse
import contextlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import runtime

DEMO = "jet-demo"
VIEWS = ("portrait", "clay", "wire")


def parser():
    cli = argparse.ArgumentParser(description=__doc__, prog="astra.py", allow_abbrev=False)
    commands = cli.add_subparsers(dest="action", required=True)
    setup = commands.add_parser("setup", help="install the pinned Chrome engine and Python wheels")
    setup.add_argument("--reinstall", action="store_true", help="build a new isolated runtime")
    doctor = commands.add_parser("doctor", help="check the local installation without rendering")
    doctor.add_argument(
        "--deep", action="store_true", help="load Cycles and compile the sky helper"
    )
    new = commands.add_parser("new", help="create editable text files in work/SLUG")
    new.add_argument("slug")
    new.add_argument("brief")
    for action, description in (
        ("plan", "inspect a shot without executing its model or opening Blender"),
        ("render", "run Blender on a trusted project in a fresh take"),
        ("finish", "adjust lens effects on a saved portrait pass without Blender"),
        ("review", "check a completed take and compare pass metadata"),
    ):
        cmd = commands.add_parser(action, help=description, allow_abbrev=False)
        source = cmd.add_mutually_exclusive_group(required=True)
        source.add_argument("--project", help="name in work/")
        source.add_argument("--demo", action="store_true", help="select the upstream Blue Hour jet")
        if action == "finish":
            cmd.add_argument("--from", dest="source", required=True, help="existing take name")
            cmd.add_argument("--take", required=True, help="fresh take name")
            cmd.add_argument("--dry-run", action="store_true", help="report changes and space only")
            cmd.add_argument(
                "--clean", action="store_true", help="turn off diffraction, screen and grain"
            )
            cmd.add_argument("--gain", type=float, help="exposure in stops")
            cmd.add_argument("--grain", type=float, help="grain amplitude")
            cmd.add_argument("--strength", type=float, help="diffraction strength")
            cmd.add_argument("--screen", type=float, help="print screen amplitude")
            continue
        cmd.add_argument("--take", default="first-light", help="take name (default first-light)")
        if action != "render":
            cmd.add_argument("--json", action="store_true", help="print a machine-readable report")
        if action == "review":
            continue
        if action == "plan":
            cmd.add_argument(
                "--seconds-per-view",
                type=float,
                help="measured average time for one frame of one pass",
            )
        cmd.add_argument("--quality", choices=("draft", "proof", "print"), default="draft")
        cmd.add_argument("--frames", default="120", help="0,120,239 or 108:132 (end excluded)")
        cmd.add_argument("--view", choices=(*VIEWS, "all"), default="portrait")
        cmd.add_argument("--movie", action="store_true", help="also export a silent portrait MP4")
        cmd.add_argument("--plain-sky", action="store_true", help="skip the C++ atmosphere")
        cmd.add_argument(
            "--device",
            default="auto",
            choices=("auto", "metal", "optix", "cuda", "hip", "oneapi", "cpu"),
        )
        cmd.add_argument(
            "--threads",
            type=int,
            choices=range(1, 65),
            metavar="1..64",
            default=min(6, os.cpu_count() or 1),
        )
    return cli


def slug(engine, name):
    name = engine.slug(name)
    if (
        name == DEMO
        or name in {"aux", "con", "nul", "prn"}
        or (len(name) == 4 and name[:3] in ("com", "lpt") and name[3] in "123456789")
    ):
        raise ValueError(f"{name} is reserved. Choose another name.")
    return name


def local(root, *parts):
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Use a local path without links: {path}")
    return path


def create(engine, args, root):
    dest = local(root, "work", slug(engine, args.slug))
    if dest.exists() or not args.brief.strip():
        raise ValueError("Choose an unused project name and provide a non-empty brief.")
    # Keep upstream's scratch root and next-step instructions out of the user's project.
    with tempfile.TemporaryDirectory() as tmp:
        engine.HERE = Path(tmp)
        (engine.HERE / "examples").mkdir()
        shutil.copyfile(engine.KIT.parent / "examples/orbit.py", engine.HERE / "examples/orbit.py")
        with contextlib.redirect_stdout(io.StringIO()):
            engine.new(args)
        shutil.copytree(engine.HERE / "work" / args.slug, dest)
    print(f"Created {dest}\nEdit model.py and look.json. The starter ring only tests lighting.")
    print(f"Next, use plan --project {args.slug} --view all. No frames rendered.")


def plan(engine, args, root, target):
    if target.exists():
        raise ValueError(f"Take exists at {target}. Choose a fresh --take or use review.")
    args.frames = engine.sequence(args.frames)
    if args.movie and (
        args.view not in ("portrait", "all")
        or len(args.frames) < 2
        or args.frames[-1] - args.frames[0] + 1 != len(args.frames)
    ):
        raise ValueError("--movie needs consecutive frames and --view portrait or all.")
    source = engine.DEFAULT
    starter = False
    if args.project:
        folder = local(root, "work", args.project)
        source = local(folder, "look.json")
        model = local(folder, "model.py")
        if not source.is_file() or not model.is_file():
            raise ValueError(
                f"Expected look.json and model.py in {folder}. Use new for a fresh project."
            )
        code = model.read_bytes()
        compile(code, str(model), "exec")  # Syntax check only. Never import project code here.
        starter = code == (engine.KIT.parent / "examples/orbit.py").read_bytes()
    style = json.loads(source.read_text(encoding="utf-8"))
    engine.validate_style(style)
    width, samples, _, _ = engine.QUALITY[args.quality]
    views = VIEWS if args.view == "all" else (args.view,)
    count = len(views) * len(args.frames)
    report = {
        "engine": runtime.REVISION,
        "project": args.project or DEMO,
        "take": args.take,
        "output": target.relative_to(root).as_posix(),
        "quality": args.quality,
        "resolution": [width, width * 99 // 70],
        "device": args.device,
        "threads": args.threads,
        "fps": style["fps"],
        "frames": args.frames,
        "exposures": count,
        "samples": {v: samples if v == "portrait" else min(samples, 8) for v in views},
        "sky": ("off" if "portrait" not in views else "plain" if args.plain_sky else "volumetric"),
        "marks": len(style["lens"]["marks"]),
        "starter": starter,
        "movie": args.movie,
    }
    if args.movie:
        report["movie_seconds"] = len(args.frames) / style["fps"]
    seconds = getattr(args, "seconds_per_view", None)
    if seconds is not None:
        if seconds <= 0 or not math.isfinite(seconds * count):
            raise ValueError("--seconds-per-view needs a positive, finite measurement.")
        report["estimated_seconds"] = round(seconds * count, 3)
    return report


def print_plan(report):
    frames = report["frames"]
    summary = ", ".join(map(str, frames)) if len(frames) <= 6 else f"{frames[0]} … {frames[-1]}"
    print(f"Plan · {report['output']} · {report['quality']} · {report['device']}")
    print(" × ".join(map(str, report["resolution"])), f"· {report['fps']} fps · frames {summary}")
    print(
        f"{len(frames)} frame(s) × {len(report['samples'])} pass(es) = {report['exposures']} exposures"
    )
    print("Samples ·", " · ".join(f"{v} {n}" for v, n in report["samples"].items()))
    if report["sky"] != "off":
        print(f"Sky · {report['sky']} · {report['marks']} lens mark(s)")
        if not report["marks"] and len(frames) > 1:
            print("No tracked stars in this sequence. Natural highlights remain.")
    if report["starter"]:
        print("Starter ring detected. Replace model.py before judging the intended subject.")
    if report["movie"]:
        print(f"Silent portrait MP4 · {report['movie_seconds']:.3f} s")
    if "estimated_seconds" in report:
        print(
            f"Estimated exposure time · {report['estimated_seconds']:g} s, excluding setup and export"
        )
    print("No frames rendered.")


def main():
    if sys.version_info < (3, 11):
        raise ValueError("Use Python 3.11 or newer.")
    cli = parser()
    if not sys.argv[1:]:
        return cli.print_help()
    args = cli.parse_args()
    if args.action == "setup":
        return runtime.setup(args.reinstall)
    engine = runtime.load()
    root = Path.cwd().resolve()
    if args.action == "doctor":
        return runtime.doctor(engine, args.deep)
    if args.action == "new":
        return create(engine, args, root)

    project = DEMO if args.demo else slug(engine, args.project)
    target = local(root, "renders", project, slug(engine, args.take))
    if args.action == "finish":
        from finish import finish

        source = local(root, "renders", project, slug(engine, args.source))
        return finish(engine, args, source, target)
    if args.action == "review":
        from review import review

        return review(engine, target, args.json)

    report = plan(engine, args, root, target)
    if args.action == "plan":
        return print(json.dumps(report, indent=2)) if args.json else print_plan(report)

    runtime.check_blender(engine)
    if report["sky"] == "volumetric" and not engine.binary("c++"):
        raise ValueError("Set CXX to a C++17 compiler or choose --plain-sky.")
    if args.movie:
        runtime.check_movie(engine)
    engine.HERE = root  # KIT and DEFAULT stay in the pinned upstream tree.
    args.take = str(target.relative_to(root / "renders"))
    engine.render(args)
    with (target / "astra.json").open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    print(f"Saved {target}. Use review to compare the recorded passes.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, IndexError, TypeError, AttributeError, OverflowError) as error:
        sys.exit(f"Astra · Invalid project or take data. {error}")
    except (
        ValueError,
        SyntaxError,
        OSError,
        ImportError,
        argparse.ArgumentTypeError,
        subprocess.SubprocessError,
    ) as error:
        sys.exit(f"Astra · {error}")
