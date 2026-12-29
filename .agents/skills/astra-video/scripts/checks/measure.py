"""Compare independent measurements to the design. Positive clearance is separation."""

import math

from .common import require
from .spec import fields, vector


def bounds(samples, key, frame):
    sample = samples.get(str(frame))
    require(isinstance(sample, dict), f"Missing sample at frame {frame}.")
    data = sample.get("bounds_mm")
    require(isinstance(data, dict) and key in data, f"Missing bounds for {key} at frame {frame}.")
    pair = data[key]
    require(isinstance(pair, list) and len(pair) == 2, f"{key} needs [min_xyz, max_xyz].")
    low, high = [vector(v, 3, key) for v in pair]
    require(all(a <= b for a, b in zip(low, high, strict=True)), f"{key} · inverted bounds.")
    return low, high


def point(data, key, where):
    require(isinstance(data, dict) and key in data, f"Missing {key} at {where}.")
    return vector(data[key], 3, key)


def compare(plan, measurements):
    fields(measurements, "version frame samples", "rest_mm bindings", "measurements")
    if "bindings" in measurements:
        req = plan.request()
        require(
            measurements["bindings"] == {k: req[k] for k in ("objects", "armature", "joints")},
            "Part or bone bindings changed. Capture fresh measurements.",
        )
    require(
        type(measurements["version"]) is int and measurements["version"] == 1,
        "Measurements need version 1.",
    )
    require(
        type(measurements["frame"]) is int and measurements["frame"] == plan.at,
        "The measured reference frame differs from the plan.",
    )
    samples = measurements["samples"]
    require(isinstance(samples, dict), "Samples must be keyed by frame number.")
    rows = []

    def result(kind, label, frame, value, low, high, unit, reason=""):
        require(all(math.isfinite(v) for v in (value, low, high)), "Non-finite measurement.")
        ok = not reason and low - 1e-7 <= value <= high + 1e-7
        rows.append(
            {
                "kind": kind,
                "label": label,
                "frame": frame,
                "value": value,
                "min": low,
                "max": high,
                "unit": unit,
                "reason": reason,
                "ok": ok,
            }
        )

    extents = {}
    for key, part in plan.parts.items():
        low, high = bounds(samples, key, plan.at)
        for i, axis in enumerate("xyz"):
            value = high[i] - low[i]
            name = f"{key}.{axis}"
            extents[name] = value
            if axis in part.get("size_mm", {}):
                target, tol = part["size_mm"][axis], part["tolerance_mm"]
                result("size", name, plan.at, value, target - tol, target + tol, "mm")
    for fit in plan.fits:
        a, b, axis = fit["a"], fit["b"], fit["axis"]
        i = "xyz".index(axis)
        for at in fit.get("frames", [plan.at]):
            a0, a1 = bounds(samples, a, at)
            b0, b1 = bounds(samples, b, at)
            overlap = all(min(a1[j], b1[j]) >= max(a0[j], b0[j]) for j in range(3) if j != i)
            result(
                "gap",
                f"{a} → {b} ({axis})",
                at,
                b0[i] - a1[i],
                *fit["gap_mm"],
                "mm",
                "" if overlap else "No overlap on the other axes",
            )
    for ratio in plan.ratios:
        a, b = ratio["numerator"], ratio["denominator"]
        require(extents[b] > 0, f"{b} has zero extent.")
        p, q = ratio["reference_px"]
        actual, expected = extents[a] / extents[b], p / q
        require(expected > 0 and math.isfinite(expected), "Invalid reference ratio.")
        pct, tol = (actual / expected - 1) * 100, ratio["tolerance_pct"]
        result("ratio", f"{ratio['view']} {a}/{b}", plan.at, pct, -tol, tol, "%")
        rows[-1].update(reference=expected, observed=actual)
    for key, joint in plan.joints.items():
        rest = point(measurements.get("rest_mm"), key, "rest")
        error = math.dist(rest, joint["rest_mm"])
        result("rest", key, plan.at, error, 0, joint["tolerance_mm"], "mm")
    for hold in plan.holds:
        key, start, end = hold["joint"], hold["start"], hold["end"]
        worst, peak = start, 0.0
        for at in range(start, end + 1):
            sample = samples.get(str(at))
            require(isinstance(sample, dict), f"Missing sample at frame {at}.")
            position = point(sample.get("points_mm"), key, f"frame {at}")
            if at == start:
                planted = position
            offset = math.dist(planted, position)
            if offset > peak:
                worst, peak = at, offset
        result("hold", f"{key} [{start}–{end}]", worst, peak, 0, hold["max_drift_mm"], "mm")
    require(rows, "No measurements to compare.")
    failed = sum(not r["ok"] for r in rows)
    return {"ok": not failed, "failed": failed, "checks": rows}
