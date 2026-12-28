"""Text-only contract tests. No render, media processing, downloads or paid calls."""

import argparse
import contextlib
import importlib
import importlib.util
import io
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / ".agents/skills/astra-video/scripts/chrome"
sys.path.insert(0, str(TOOL))
finish = importlib.import_module("finish")
review = importlib.import_module("review")
runtime = importlib.import_module("runtime")

cli = runpy.run_path(str(TOOL / "__main__.py"))


class Installation(unittest.TestCase):
    def test_help_before_setup(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, ASTRA_CHROME_HOME=tmp)
            for args, status in (([], 0), (["plan", "--demo"], 1), (["render"], 2)):
                result = subprocess.run(
                    [sys.executable, "-IB", str(TOOL), *args],
                    env=env,
                    text=True,
                    cwd=tmp,
                    capture_output=True,
                )
                self.assertEqual(result.returncode, status, result.stderr)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_failed_upgrade_keeps_active_environment(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runtime, "HOME", Path(tmp)):
            marker = runtime.HOME / "active"
            marker.write_text("env-old")
            with (
                patch.object(runtime.shutil, "which", return_value="git"),
                patch.object(runtime, "fetch", side_effect=ValueError("offline")),
                self.assertRaisesRegex(ValueError, "offline"),
            ):
                runtime.setup(reinstall=True)
            self.assertEqual(marker.read_text(), "env-old")
            self.assertEqual(list(runtime.HOME.iterdir()), [marker])

    def test_invalid_revision_stops_before_checkout(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(subprocess, "check_output", return_value="different") as git,
            self.assertRaisesRegex(ValueError, "revision"),
        ):
            runtime.fetch(Path(tmp) / "engine")
        self.assertNotIn("checkout", [word for call in git.call_args_list for word in call.args[0]])

    def test_invalid_lens_controls(self):
        for args in ([], ["--grain", "-1"], ["--gain", "nan"], ["--clean", "--strength", "1"]):
            opts = cli["parser"]().parse_args(
                ["finish", "--demo", "--from", "x", "--take", "y", *args]
            )
            with self.subTest(args=args), self.assertRaises(ValueError):
                finish.adjustments(opts)


@unittest.skipUnless(runtime.current(), "Run python3 astra.py setup for the engine contract tests")
class Chrome(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        source = runtime.current() / "engine/chrome.py"
        spec = importlib.util.spec_from_file_location("upstream", source)
        self.engine = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.engine)
        self.target = self.root / "renders/watch/first-light"
        self.project = self.root / "work/watch"

    def run_cli(self, *args):
        buf = io.StringIO()
        with (
            contextlib.chdir(self.root),
            contextlib.redirect_stdout(buf),
            patch.object(sys, "argv", ["astra.py", *args]),
            patch.object(runtime, "load", return_value=self.engine),
        ):
            cli["main"]()
        return buf.getvalue()

    def test_project_and_plan_are_text_only(self):
        self.run_cli("new", "watch", "A polished dial · Диск")
        self.assertIn("Диск", (self.project / "BRIEF.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((self.project / "look.json").read_text())["lens"]["marks"], [])
        report = json.loads(
            self.run_cli(
                "plan",
                "--project",
                "watch",
                "--view",
                "all",
                "--quality",
                "proof",
                "--frames",
                "108:132",
                "--movie",
                "--seconds-per-view",
                "2.5",
                "--json",
            )
        )
        self.assertTrue(report["starter"])
        self.assertEqual(report["resolution"], [700, 990])
        self.assertEqual(report["samples"], {"portrait": 20, "clay": 8, "wire": 8})
        self.assertEqual(report["exposures"], 72)
        self.assertEqual(report["movie_seconds"], 1)
        self.assertEqual(report["estimated_seconds"], 180)
        self.assertFalse((self.root / "renders").exists())

    def test_plan_never_executes_model_or_runs_subprocesses(self):
        self.run_cli("new", "watch", "An object")
        model = self.project / "model.py"
        model.write_text("raise RuntimeError('should never execute')")
        with patch.object(subprocess, "run", side_effect=AssertionError):
            self.run_cli("plan", "--project", "watch")
        model.write_text("def broken syntax")
        with self.assertRaises(SyntaxError):
            self.run_cli("plan", "--project", "watch")

    def test_reject_bad_names_frames_and_movie(self):
        for args in (
            ["--project", "../outside"],
            ["--demo", "--take", "nul"],
            ["--demo", "--frames", "1,1"],
            ["--demo", "--frames", "240"],
            ["--demo", "--frames", "1,3", "--movie"],
            ["--demo", "--frames", "4:6", "--movie", "--view", "wire"],
            ["--demo", "--seconds-per-view", "nan"],
        ):
            with (
                self.subTest(args=args),
                self.assertRaises((ValueError, argparse.ArgumentTypeError)),
            ):
                self.run_cli("plan", *args)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_no_overwrites(self):
        self.run_cli("new", "watch", "Original")
        with self.assertRaises(ValueError):
            self.run_cli("new", "watch", "Replacement")
        self.assertIn("Original", (self.project / "BRIEF.md").read_text())
        self.target.mkdir(parents=True)
        for action in ("plan", "render"):
            with self.assertRaisesRegex(ValueError, "exists"):
                self.run_cli(action, "--project", "watch")

    def test_no_linked_output(self):
        try:
            (self.root / "renders").symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("Links unavailable")
        with self.assertRaisesRegex(ValueError, "without links"):
            self.run_cli("plan", "--demo")

    def test_invalid_look(self):
        self.run_cli("new", "watch", "An object")
        file = self.project / "look.json"
        style = json.loads(file.read_text())
        style["fps"] = 25
        file.write_text(json.dumps(style))
        with self.assertRaisesRegex(ValueError, "24 fps"):
            self.run_cli("plan", "--project", "watch")

    def jobs(self):
        """Let the real driver write job JSON with *all* external work replaced."""
        self.run_cli("new", "watch", "An object")
        module = Mock()
        module.develop.return_value = [{"white_fraction": 0.001}]
        with (
            patch.dict(sys.modules, {"kit.develop": module}),
            patch.object(runtime, "check_blender"),
            patch.object(self.engine, "binary", return_value="unused"),
            patch.object(subprocess, "run") as process,
        ):
            self.run_cli("render", "--project", "watch", "--view", "all", "--plain-sky")
        self.assertEqual(process.call_count, 3)
        self.assertEqual(module.develop.call_count, 3)
        for view in ("portrait", "clay", "wire"):
            folder = self.target / view
            job = review.read(folder, "job.json")
            self.assertEqual(job["model"], str(self.project / "model.py"))
            self.assertEqual(job["output"], str(folder))
            self.assertEqual(job["pass"], view)
            meta = {
                "frame": 120,
                "resolution": [420, 594],
                "camera": [0, -2, 0],
                "rotation": [1, 0, 0, 0],
            }
            (folder / "120.json").write_text(json.dumps(meta))
            row = {"frame": 120, "coverage": 0.2, "white_fraction": 0.005, "glints": []}
            (folder / "measurements.json").write_text(json.dumps([row]))

    @contextlib.contextmanager
    def text_only(self):
        # Stand in for a file-existence check. No EXR, PNG or MP4 is ever created.
        original = review.artifact

        def lookup(folder, name):
            if name.endswith((".exr", ".png")):
                return folder / "120.json"
            return original(folder, name)

        with patch.object(review, "artifact", lookup), patch.object(finish, "artifact", lookup):
            yield

    def test_job_mapping_and_missing_files(self):
        self.jobs()
        with self.assertRaisesRegex(ValueError, "120.exr"):
            self.run_cli("review", "--project", "watch")

    def test_camera_drift_and_equivalent_quaternions(self):
        self.jobs()
        with self.text_only():
            info = json.loads(self.run_cli("review", "--project", "watch", "--json"))
            self.assertEqual(info["passes"]["portrait"]["peak_frame"], 120)
            path = self.target / "clay/120.json"
            meta = json.loads(path.read_text())
            meta["rotation"][0] = -1
            path.write_text(json.dumps(meta))
            self.run_cli("review", "--project", "watch")
            meta["camera"][1] = -3
            path.write_text(json.dumps(meta))
            with self.assertRaisesRegex(ValueError, "camera differs"):
                self.run_cli("review", "--project", "watch")

    def test_finish_preserves_source_and_dry_run_writes_nothing(self):
        self.jobs()
        args = [
            "finish",
            "--project",
            "watch",
            "--from",
            "first-light",
            "--take",
            "clean",
            "--clean",
        ]
        new = self.target.parent / "clean"
        before = (self.target / "portrait/job.json").read_bytes()
        develop = Mock()
        with (
            self.text_only(),
            patch.dict(sys.modules, {"kit.develop": develop}),
            patch.object(subprocess, "run", side_effect=AssertionError),
        ):
            self.run_cli(*args, "--dry-run")
            self.assertFalse(new.exists())
            develop.develop.assert_not_called()
            self.run_cli(*args)
            develop.develop.assert_called_once()
            self.assertEqual(review.read(new, "astra.json")["source_take"], "first-light")
            lens = review.read(new / "portrait", "job.json")["style"]["lens"]
            self.assertEqual([lens[k] for k in ("strength", "screen", "grain")], [0, 0, 0])
            self.assertEqual((self.target / "portrait/job.json").read_bytes(), before)
            with self.assertRaisesRegex(ValueError, "fresh"):
                self.run_cli(*args)


if __name__ == "__main__":
    unittest.main()
