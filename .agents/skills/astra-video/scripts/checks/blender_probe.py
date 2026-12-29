"""Read evaluated vertices and bone endpoints in a disposable Blender process."""

import json
import sys
from pathlib import Path


def world_bounds(obj, graph, scale):
    import numpy as np

    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        if not mesh or not mesh.vertices:
            raise ValueError(f"{obj.name} has no evaluated mesh vertices.")
        # Project actual vertices, keeping memory bounded on dense imports.
        matrix = np.asarray(evaluated.matrix_world, dtype=np.float64)
        vertices = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", vertices)
        vertices = vertices.reshape((-1, 3))
        low, high = [], []
        for axis in matrix[:3]:
            projected = vertices @ axis[:3].astype(np.float32)
            origin = float(axis[3])
            low.append((float(projected.min()) + origin) * scale)
            high.append((float(projected.max()) + origin) * scale)
        return [low, high]
    finally:
        evaluated.to_mesh_clear()


def sample(request):
    import bpy

    scene = bpy.context.scene
    scale = scene.unit_settings.scale_length * 1000
    layer = bpy.context.view_layer

    def obj(name, kind):
        ob = layer.objects.get(name)
        if ob is None or ob.type != kind:
            raise ValueError(f"Expected {kind} object {name!r} in the active view layer.")
        return ob

    objects = {key: obj(name, "MESH") for key, name in request["objects"].items()}
    rig = obj(request["armature"], "ARMATURE") if request["joints"] else None
    samples, rest = {}, {}
    for at in request["frames"]:
        scene.frame_set(at)
        graph = bpy.context.evaluated_depsgraph_get()
        boxes = {
            key: world_bounds(objects[key], graph, scale)
            for key in request["mesh_frames"].get(str(at), [])
        }
        points = {}
        if rig:
            arm = rig.evaluated_get(graph)
            for key, (bone, end) in request["joints"].items():
                if bone not in arm.pose.bones:
                    raise ValueError(f"Missing bone {bone!r} in {rig.name}.")
                pose_point = getattr(arm.pose.bones[bone], end)
                points[key] = list((arm.matrix_world @ pose_point) * scale)
                if at == request["frame"]:
                    rest_point = getattr(arm.data.bones[bone], end + "_local")
                    rest[key] = list((arm.matrix_world @ rest_point) * scale)
        samples[str(at)] = {"bounds_mm": boxes, "points_mm": points}
    return {
        "version": 1,
        "frame": request["frame"],
        "rest_mm": rest,
        "samples": samples,
        "bindings": {k: request[k] for k in ("objects", "armature", "joints")},
    }


if __name__ == "__main__":
    src, dst = sys.argv[sys.argv.index("--") + 1 :]
    measured = sample(json.loads(Path(src).read_text(encoding="utf-8")))
    with Path(dst).open("x", encoding="utf-8") as file:
        json.dump(measured, file, allow_nan=False)
