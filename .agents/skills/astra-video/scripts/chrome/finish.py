"""Develop a fresh portrait take from saved radiance, without invoking Cycles."""

import json
import math
import shutil

from review import artifact, audit, read


def adjustments(args):
    changes = {
        key: getattr(args, key)
        for key in ("gain", "strength", "grain", "screen")
        if getattr(args, key) is not None
    }
    if args.clean:
        if changes.keys() - {"gain"}:
            raise ValueError("Use --clean on its own or with --gain.")
        changes.update(strength=0, grain=0, screen=0)
    if not changes:
        raise ValueError("Choose --clean or set a lens value to change.")
    for name, value in changes.items():
        if not math.isfinite(value) or (value < 0 and name != "gain"):
            raise ValueError(f"Invalid value for {name}.")
    return changes


def finish(engine, args, source, target):
    changes = adjustments(args)
    if target.exists():
        raise ValueError("Use a fresh --take. The source remains intact.")
    if "portrait" not in audit(engine, source)["passes"]:
        raise ValueError("Finishing needs a portrait pass with linear EXRs.")
    original = source / "portrait"
    folder = target / "portrait"
    report = read(source, "astra.json")
    job = read(original, "job.json")
    job["style"]["lens"].update(changes)
    engine.validate_style(job["style"])
    job.update(output=str(folder), sky_binary=None)
    report.update(
        take=target.name,
        output=f"renders/{source.parent.name}/{target.name}",
        samples={"portrait": job["samples"]},
        exposures=len(job["frames"]),
        movie=False,
        source_take=source.name,
        lens_changes=changes,
    )
    report.pop("movie_seconds", None)

    files = [
        artifact(original, f"{frame:03d}.{ext}")
        for frame in job["frames"]
        for ext in ("exr", "json")
    ]
    total = sum(path.stat().st_size for path in files)
    print(
        f"{source.name} → {target.name} · {len(job['frames'])} portrait frame(s) · "
        f"{total / 1024**2:.2f} MiB of inputs plus new PNGs"
    )
    print("Lens ·", json.dumps(changes))
    if args.dry_run:
        return print("No files written.")
    if shutil.disk_usage(source).free < total:
        raise ValueError("Insufficient space for an independent copy of the inputs.")
    from kit.develop import develop

    folder.mkdir(parents=True)
    for path in files:
        shutil.copyfile(path, folder / path.name)
    (folder / "job.json").write_text(json.dumps(job, indent=2), encoding="utf-8")
    develop(job)
    (target / "astra.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Developed {folder} from saved EXRs. No Blender run.")
