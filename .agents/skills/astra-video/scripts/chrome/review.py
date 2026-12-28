"""Audit Chrome's on-disk records. No Blender, pixel reads or creative verdicts."""

import json
import math

import runtime


def artifact(folder, name):
    path = folder / name
    if path.resolve() != path or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Expected a local, nonempty file at {path}")
    return path


def read(folder, name):
    return json.loads(artifact(folder, name).read_text(encoding="utf-8"))


def require(condition, where, reason):
    if not condition:
        raise ValueError(f"{where} · {reason}")


def camera(record, path):
    xyz, rotation = record["camera"], record["rotation"]
    require(
        len(xyz) == 3 and len(rotation) == 4 and all(math.isfinite(x) for x in xyz + rotation),
        path,
        "invalid camera",
    )
    return xyz + rotation


def same_camera(left, right):
    # q and -q denote the same orientation.
    def close(a, b):
        return all(math.isclose(x, y, abs_tol=1e-6) for x, y in zip(a, b, strict=True))

    return close(left[:3], right[:3]) and (
        close(left[3:], right[3:]) or close(left[3:], [-x for x in right[3:]])
    )


def audit(engine, target):
    manifest = read(target, "astra.json")
    frames, size = manifest["frames"], manifest["resolution"]
    require(
        manifest["engine"] == runtime.REVISION
        and manifest["take"] == target.name
        and manifest["project"] == target.parent.name,
        target,
        "wrong revision or take",
    )
    require(
        frames
        and len(frames) <= 240
        and frames == sorted(set(frames))
        and all(type(i) is int and 0 <= i < 240 for i in frames),
        target,
        "invalid frame list",
    )
    views = manifest["samples"]
    require(
        views
        and set(views) <= {"portrait", "clay", "wire"}
        and (not manifest["movie"] or "portrait" in views)
        and len(views) * len(frames) == manifest["exposures"],
        target,
        "invalid pass list",
    )
    width, full_samples, _, _ = engine.QUALITY[manifest["quality"]]
    require(
        size == [width, width * 99 // 70] and manifest["fps"] == 24,
        target,
        "unexpected size or frame rate",
    )
    cameras, summaries = {}, {}
    for view, samples in views.items():
        folder = target / view
        job = read(folder, "job.json")
        expected = full_samples if view == "portrait" else min(full_samples, 8)
        require(samples == expected, folder, "unexpected sample count")
        require(
            job["pass"] == view
            and job["frames"] == frames
            and job["samples"] == samples
            and job["width"] == size[0]
            and job["style"]["fps"] == manifest["fps"],
            folder,
            "job differs from the plan",
        )
        rows = read(folder, "measurements.json")
        require(
            [row["frame"] for row in rows] == frames, folder, "missing or reordered measurements"
        )
        for row in rows:
            frame = row["frame"]
            stem = f"{frame:03d}"
            for ext in (".exr", ".png"):
                artifact(folder, stem + ext)
            record = read(folder, stem + ".json")
            require(
                record["frame"] == frame and record["resolution"] == size,
                folder / stem,
                "frame or size mismatch",
            )
            current = camera(record, folder / stem)
            require(
                same_camera(cameras.setdefault(frame, current), current),
                folder / stem,
                "camera differs across passes",
            )
            require(
                0 < row["coverage"] <= 1 and 0 <= row["white_fraction"] <= 1,
                folder / stem,
                "invalid subject coverage or near-white fraction",
            )
        peak = max(rows, key=lambda row: row["white_fraction"])
        summaries[view] = {
            "min_coverage": min(row["coverage"] for row in rows),
            "peak_white": peak["white_fraction"],
            "peak_frame": peak["frame"],
            "glints": sum(len(row["glints"]) for row in rows),
        }
        if view == "portrait" and manifest["movie"]:
            artifact(folder, "preview.mp4")
            engine.validate_movie(read(folder, "probe.json")["streams"][0], job)
    return {"frames": len(frames), "passes": summaries, "movie": manifest["movie"]}


def review(engine, target, as_json):
    try:
        report = audit(engine, target)
    except (TypeError, KeyError, IndexError, AttributeError, OverflowError) as error:
        raise ValueError(f"Incomplete or invalid metadata in {target}: {error}") from error
    if as_json:
        return print(json.dumps(report, indent=2))
    print(f"{target.name} · {report['frames']} frame(s) · files and metadata checked")
    if len(report["passes"]) > 1:
        print("Camera position and orientation match across passes.")
    for name, view in report["passes"].items():
        print(
            f"{name} · minimum coverage {view['min_coverage']:.2%} · "
            f"most near-white pixels {view['peak_white']:.3%} at frame {view['peak_frame']} · "
            f"{view['glints']} glint candidates"
        )
    print("Inspect silhouette, highlight detail and movement by eye.")
