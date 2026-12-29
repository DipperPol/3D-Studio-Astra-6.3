"""Independent measurements, schema failures and the CLI. No Blender or media."""

import importlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/astra-video"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.import_module("checks.spec")
compare = importlib.import_module("checks.measure").compare
cli = importlib.import_module("checks.preflight")


def fixture(name):
    return json.loads(
        (SKILL / "assets/measurements" / (name + ".json")).read_text(encoding="utf-8")
    )


class Geometry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "example shot"
        self.folder.mkdir()
        self.parts = fixture("wheel/parts")
        self.joints = fixture("stance/joints")

    def plan(self, parts=None, joints=None):
        for name, value in (("parts", parts), ("joints", joints)):
            if value is not None:
                (self.folder / (name + ".json")).write_text(json.dumps(value), encoding="utf-8")
        return spec.load(self.folder)

    def invoke(self, *args, code=0):
        p = subprocess.run(
            [sys.executable, "-IB", str(SCRIPTS), "preflight", *args],
            env=dict(os.environ, ASTRA_VIDEO_HOME=str(self.folder / "data")),
            cwd=self.folder,
            text=True,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        return p

    def test_demos_write_nothing(self):
        for mode, issue in (([], "gap"), (["--rig"], "hold")):
            data = json.loads(self.invoke("demo", *mode, "--json").stdout)
            self.assertTrue(data["ok"] and data["baseline"]["ok"])
            self.assertIn(
                issue, [row["kind"] for row in data["changed"]["checks"] if not row["ok"]]
            )
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_cli_wont_replace_existing_plan_or_treat_empty_plan_as_valid(self):
        self.invoke("init", ".", "--frame", "15")
        self.invoke("init", ".", "--frame", "15", "--rig")
        self.invoke("init", ".", "--frame", "16", code=2)
        for name in ("parts.json", "joints.json"):
            self.assertEqual(json.loads((self.folder / name).read_text())["frame"], 15)
        self.invoke("plan", ".", code=2)

    def test_cli_separates_inputs_from_failed_checks(self):
        self.plan(self.parts)
        sample = SKILL / "assets/measurements/wheel/oversize.json"
        data = json.loads(
            self.invoke("check", ".", "--measurements", sample, "--json", code=1).stdout
        )
        self.assertEqual(data["failed"], 4)
        self.invoke("check", ".", "--measurements", sample, "--save-data", "new.json", code=2)
        self.invoke("check", ".", "--blend", "absent.blend", code=2)
        self.assertFalse((self.folder / "new.json").exists())

    def test_sampler_receives_only_bindings_and_required_frames(self):
        self.parts["fits"][0]["frames"] = [1, 5]
        request = self.plan(self.parts, self.joints).request()
        self.assertEqual(request["frames"], [1, 2, 3, 5])
        self.assertEqual(request["mesh_frames"], {"1": ["rail", "wheel"], "5": ["rail", "wheel"]})
        self.assertEqual(request["joints"], {"ankle": ["Shin.L", "tail"]})
        self.assertNotIn("_mm", json.dumps(request))
        self.assertNotIn("source", json.dumps(request))

    def test_real_measurement_contract_rejects_rebinding(self):
        plan = self.plan(self.parts)
        m = fixture("wheel/measured")
        m["bindings"] = {k: plan.request()[k] for k in ("objects", "armature", "joints")}
        self.assertTrue(compare(plan, m)["ok"])
        plan.parts["wheel"]["object"] = "OtherMesh"
        with self.assertRaisesRegex(ValueError, "bindings"):
            compare(plan, m)

    def test_geometry_only_change_is_visible(self):
        p = self.plan(self.parts)
        self.assertTrue(compare(p, fixture("wheel/measured"))["ok"])
        failure = compare(p, fixture("wheel/oversize"))
        by_kind = {row["kind"]: row for row in failure["checks"]}
        self.assertEqual(by_kind["gap"]["value"], -10)
        self.assertAlmostEqual(by_kind["ratio"]["value"], 100 * (860 / 840 - 1))
        self.assertFalse(by_kind["gap"]["ok"])

    def test_deliberate_moving_clearance_and_only_one_failed_frame(self):
        self.parts["fits"][0].update(frames=[2, 3], gap_mm=[2, 4])
        plan = self.plan(self.parts)
        m = fixture("wheel/measured")
        for frame, gap in (("2", 2), ("3", 1.5)):
            sample = deepcopy(m["samples"]["1"])
            for point in sample["bounds_mm"]["wheel"]:
                point[2] += gap
            m["samples"][frame] = sample
        result = compare(plan, m)
        self.assertEqual(
            [(r["frame"], r["value"]) for r in result["checks"] if not r["ok"]], [(3, 1.5)]
        )
        del m["samples"]["2"]
        with self.assertRaisesRegex(ValueError, "frame 2"):
            compare(plan, m)

    def test_separated_projections_are_not_contact(self):
        m = fixture("wheel/measured")
        for v in m["samples"]["1"]["bounds_mm"]["wheel"]:
            v[1] += 500
        report = compare(self.plan(self.parts), m)
        self.assertEqual(report["failed"], 1)
        self.assertIn("overlap", next(r for r in report["checks"] if not r["ok"])["reason"])

    def test_scale_free_ratio_and_plane(self):
        for obj in self.parts["parts"].values():
            del obj["size_mm"], obj["tolerance_mm"]
        self.parts.pop("fits")
        m = fixture("wheel/measured")
        for pair in m["samples"]["1"]["bounds_mm"].values():
            for xyz in pair:
                xyz[:] = [v * 7 for v in xyz]
        result = compare(self.plan(self.parts), m)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["checks"]), 1)
        self.parts["ratios"][0]["view"] = "top"
        with self.assertRaisesRegex(ValueError, "view"):
            self.plan(self.parts)

    def test_invalid_bounds_and_missing_samples(self):
        plan = self.plan(self.parts)
        for pair in ([[0, 0, 0], [1, 1, -1]], [[0, 0, 0], [1, 1, 0]], [[1, 1], [1, 1]], None):
            m = fixture("wheel/measured")
            m["samples"]["1"]["bounds_mm"]["rail"] = pair
            with self.assertRaises(ValueError):
                compare(plan, m)

    def test_ankle_fails_even_if_both_ends_match(self):
        p = self.plan(joints=self.joints)
        result = compare(p, fixture("stance/drift"))
        self.assertEqual(result["failed"], 1)
        self.assertEqual(result["checks"][1]["value"], 3)
        self.assertEqual(result["checks"][1]["frame"], 2)
        bad = fixture("stance/measured")
        del bad["samples"]["2"]
        with self.assertRaisesRegex(ValueError, "frame 2"):
            compare(p, bad)

    def test_rest_position_and_animated_pose_are_distinct(self):
        data = fixture("stance/measured")
        data["rest_mm"]["ankle"] = [53, 4, 85]
        result = compare(self.plan(joints=self.joints), data)
        self.assertEqual(result["checks"][0]["value"], 5)
        self.assertFalse(result["checks"][0]["ok"])
        self.assertTrue(result["checks"][1]["ok"])

    def test_different_reference_frames_rejected(self):
        self.joints["frame"] = 10
        with self.assertRaisesRegex(ValueError, "same reference frame"):
            self.plan(self.parts, self.joints)

    def test_bad_targets_do_not_start_a_check(self):
        for key, value in (
            ("tolerance_mm", -1),
            ("size_mm", {"z": 0}),
            ("source", ""),
            ("object", "Rail"),
            ("parent", "missing"),
            ("parent", "wheel"),
            ("tolerance_mm", True),
            ("tolerance_mm", 10**401),
            ("tolerance_mm", float("nan")),
            ("dimension", 1),
        ):
            plan = deepcopy(self.parts)
            plan["parts"]["wheel"][key] = value
            with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                self.plan(plan)
        for bad in ({"frames": [0, 0]}, {"gap_mm": [2, 1]}, {"frames": []}, {"axis": "xy"}):
            plan = deepcopy(self.parts)
            plan["fits"][0].update(bad)
            with self.subTest(fields=bad), self.assertRaises(ValueError):
                self.plan(plan)

    def test_duplicate_fields_and_invalid_json_fail_cleanly(self):
        for raw in ('{"version":1,"version":2}', "[]", "{"):
            (self.folder / "parts.json").write_text(raw)
            self.invoke("plan", ".", code=2)

    def test_blender_command_only_reads_a_working_copy(self):
        scene = self.folder / "trusted.blend"
        scene.write_text("test stub")

        def fake(cmd, **options):
            self.assertIn("--disable-autoexec", cmd)
            self.assertIn("--offline-mode", cmd)
            self.assertNotIn("--render-frame", cmd)
            self.assertIn(str(scene.resolve()), cmd)
            self.assertNotIn("size_mm", Path(cmd[-2]).read_text())
            Path(cmd[-1]).write_text(json.dumps(fixture("wheel/measured")))
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        with (
            patch.object(cli, "blender", return_value="blender"),
            patch.object(subprocess, "run", side_effect=fake),
        ):
            self.assertEqual(cli.capture(self.plan(self.parts), scene), fixture("wheel/measured"))
        self.assertEqual(scene.read_text(), "test stub")
