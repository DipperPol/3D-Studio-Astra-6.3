"""Validate design targets before starting Blender. All lengths are in millimetres."""

import math
import re
from dataclasses import dataclass

from .common import read, require

PLANES = {"front": "xz", "side": "yz", "top": "xy"}


def fields(obj, required, optional="", label="record"):
    require(isinstance(obj, dict), f"{label} must be a JSON object.")
    missing = set(required.split()) - obj.keys()
    extra = obj.keys() - set((required + " " + optional).split())
    require(not missing, f"{label} · missing {sorted(missing)}")
    require(not extra, f"{label} · unknown fields {sorted(extra)}")


def number(value, where, minimum=-math.inf):
    try:
        valid = type(value) in (float, int) and math.isfinite(value) and value >= minimum
    except OverflowError:
        valid = False
    suffix = f" ≥ {minimum:g}" if math.isfinite(minimum) else ""
    require(valid, f"{where} · expected a finite number{suffix}.")
    return value


def vector(values, length, where):
    require(isinstance(values, list) and len(values) == length, f"{where} needs {length} numbers.")
    return [number(value, where) for value in values]


def frame(value):
    require(type(value) is int and -1048574 <= value <= 1048574, "Expected a Blender frame number.")
    return value


def text(value, where):
    require(
        isinstance(value, str) and value.strip() and value.isprintable(),
        f"Missing or invalid {where}.",
    )


def records(obj, name):
    rows = obj.get(name, [])
    require(isinstance(rows, list), f"{name} must be a list.")
    return rows


def identifiers(items, label):
    require(isinstance(items, dict) and items, f"Add at least one {label} before checking.")
    for key in items:
        require(
            re.fullmatch(r"[\w-]+", key),
            f"Invalid {label} ID {key!r}. Use letters, numbers, - or _.",
        )


@dataclass
class Plan:
    at: int
    parts: dict
    fits: list
    ratios: list
    armature: str | None
    joints: dict
    holds: list

    def request(self):
        # The sampler gets bindings and times only. It never sees target values.
        mesh_frames = {str(self.at): set(self.parts)}
        for fit in self.fits:
            for at in fit.get("frames", []):
                mesh_frames.setdefault(str(at), set()).update((fit["a"], fit["b"]))
        frames = {int(key) for key in mesh_frames}
        for hold in self.holds:
            frames.update(range(hold["start"], hold["end"] + 1))
        return {
            "frame": self.at,
            "frames": sorted(frames),
            "mesh_frames": {key: sorted(ids) for key, ids in mesh_frames.items()},
            "objects": {key: part["object"] for key, part in self.parts.items()},
            "armature": self.armature,
            "joints": {key: [joint["bone"], joint["end"]] for key, joint in self.joints.items()},
        }


def load(folder):
    parts_file, joints_file = folder / "parts.json", folder / "joints.json"
    files = [p for p in (parts_file, joints_file) if p.is_file()]
    require(
        files, f"No parts.json or joints.json in {folder}. Use preflight init or supply a plan."
    )
    data = {p.name: read(p) for p in files}
    for name, spec in data.items():
        require(
            type(spec.get("version")) is int and spec["version"] == 1, f"{name} needs version 1."
        )
    instants = {frame(spec.get("frame")) for spec in data.values()}
    require(len(instants) == 1, "Use the same reference frame in both plans.")
    at = instants.pop()
    p, j = data.get("parts.json", {}), data.get("joints.json", {})
    if p:
        fields(p, "version frame parts", "fits ratios", "parts.json")
        identifiers(p["parts"], "part")
    if j:
        fields(j, "version frame armature joints", "holds", "joints.json")
        text(j["armature"], "armature")
        identifiers(j["joints"], "joint")
    plan = Plan(
        at,
        p.get("parts", {}),
        records(p, "fits"),
        records(p, "ratios"),
        j.get("armature"),
        j.get("joints", {}),
        records(j, "holds"),
    )
    validate_parts(plan)
    validate_rig(plan)
    return plan


def validate_parts(plan):
    names, checked = set(), set()
    for key, part in plan.parts.items():
        fields(part, "object source", "parent size_mm tolerance_mm", key)
        text(part["object"], "object name")
        text(part["source"], f"source for {key}")
        require(part["object"] not in names, "Give each measured mesh a single ID.")
        names.add(part["object"])
        if "parent" in part:
            text(part["parent"], f"parent for {key}")
        require(
            ("size_mm" in part) == ("tolerance_mm" in part),
            f"{key} · provide both size_mm and tolerance_mm.",
        )
        if "size_mm" in part:
            sizes = part["size_mm"]
            require(
                isinstance(sizes, dict) and sizes and sizes.keys() <= set("xyz"),
                f"{key} · size_mm needs one or more x, y, z values.",
            )
            for axis, value in sizes.items():
                require(number(value, key) > 0, f"{key}.{axis} must be positive.")
            number(part["tolerance_mm"], key, 0)
            checked.add(key)
    for key in plan.parts:
        current, seen = key, set()
        while current is not None:
            require(current in plan.parts, f"{key} · unknown parent {current}")
            require(current not in seen, f"{key} · cycle in part hierarchy.")
            seen.add(current)
            current = plan.parts[current].get("parent")
    for fit in plan.fits:
        fields(fit, "a b axis gap_mm", "frames", "fit")
        a, b = fit["a"], fit["b"]
        require(
            all(isinstance(k, str) and k in plan.parts for k in (a, b)) and a != b,
            "A fit needs two different known part IDs.",
        )
        require(fit["axis"] in ("x", "y", "z"), "Fit axis must be x, y or z.")
        low, high = vector(fit["gap_mm"], 2, "gap_mm")
        require(low <= high, "A gap range is [minimum, maximum].")
        frames = fit.get("frames", [plan.at])
        require(
            isinstance(frames, list) and frames and len({frame(v) for v in frames}) == len(frames),
            "A fit needs one or more distinct frame numbers.",
        )
        checked.update((a, b))
    for ratio in plan.ratios:
        fields(ratio, "view source numerator denominator reference_px tolerance_pct", label="ratio")
        text(ratio["source"], "ratio source")
        view = ratio["view"]
        require(
            isinstance(view, str) and view in PLANES, "Use a front, side or top orthographic view."
        )
        require(ratio["numerator"] != ratio["denominator"], "Choose two different extents.")
        for item in ("numerator", "denominator"):
            text(ratio[item], item)
            key, _, axis = ratio[item].partition(".")
            require(
                key in plan.parts and axis in set(PLANES[view]),
                f"{ratio[item]} is not a measured extent in the {view} view.",
            )
            checked.add(key)
        require(
            min(vector(ratio["reference_px"], 2, "reference_px")) > 0,
            "Reference lengths must be positive.",
        )
        number(ratio["tolerance_pct"], "tolerance_pct", 0)
    missing = plan.parts.keys() - checked
    require(not missing, f"Add a size, fit or ratio for {sorted(missing)}.")


def validate_rig(plan):
    bindings = set()
    for key, joint in plan.joints.items():
        fields(joint, "bone end source rest_mm tolerance_mm", label=key)
        text(joint["bone"], f"bone for {key}")
        text(joint["source"], f"source for {key}")
        require(joint["end"] in ("head", "tail"), "Choose a bone head or tail.")
        binding = (joint["bone"], joint["end"])
        require(binding not in bindings, f"{key} · duplicate bone endpoint.")
        bindings.add(binding)
        vector(joint["rest_mm"], 3, f"{key}.rest_mm")
        number(joint["tolerance_mm"], key, 0)
    for hold in plan.holds:
        fields(hold, "joint start end max_drift_mm", label="hold")
        text(hold["joint"], "held joint")
        require(hold["joint"] in plan.joints, "Unknown joint in hold.")
        require(frame(hold["start"]) < frame(hold["end"]), "A hold needs at least two frames.")
        number(hold["max_drift_mm"], "max_drift_mm", 0)
