"""Exercise the local store and connector boundaries without a network or a scene."""

import importlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/astra-video/scripts"
sys.path.insert(0, str(SCRIPTS))
bridge = importlib.import_module("checks.bridge")


class LocalTools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.workspace = Path(tmp.name)
        self.home = self.workspace / "private data"
        self.env = dict(os.environ, ASTRA_VIDEO_HOME=str(self.home))
        self.add = [
            "lessons",
            "add",
            "--tags",
            "Contact,walk",
            "--when",
            "Нога в опоре",
            "--fix",
            "Check the sole",
            "--test",
            "Measure drift",
        ]

    def invoke(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-IB", str(SCRIPTS), *args],
            env=self.env,
            cwd=self.workspace,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout if not code else result.stderr

    def test_listing_a_new_store_creates_nothing(self):
        self.assertEqual(json.loads(self.invoke("lessons", "list", "--json")), [])
        self.assertFalse(self.home.exists())

    def test_private_tagged_recall_and_deduplication(self):
        key = self.invoke(*self.add).split()[0]
        self.add[3] = "WALK,contact,walk"
        self.assertIn("already saved", self.invoke(*self.add))
        matches = json.loads(self.invoke("lessons", "list", "rig", "walk", "--json"))
        self.assertEqual([x["id"] for x in matches], [key])
        self.assertEqual(matches[0]["when"], "Нога в опоре")
        self.assertEqual(json.loads(self.invoke("lessons", "list", "camera", "--json")), [])
        path = self.home / "lessons" / (key + ".json")
        if os.name != "nt":
            self.assertEqual(path.stat().st_mode & 0o077, 0)
        self.assertEqual(list(self.workspace.iterdir()), [self.home])

    def test_archive_survives_repeated_add(self):
        key = self.invoke(*self.add).split()[0]
        self.invoke("lessons", "archive", key)
        self.assertIn("already archived", self.invoke(*self.add))
        self.assertEqual(json.loads(self.invoke("lessons", "list", "--json")), [])
        self.assertIn(key, self.invoke("lessons", "list", "--archived"))
        self.invoke("lessons", "restore", key)
        self.assertIn(key, self.invoke("lessons", "list"))

    def test_common_private_fields_and_invalid_ids_rejected(self):
        for value in (
            "https://example.org/ref",
            "/Users/example/shot",
            "artist@example.org",
            "api_key=example",
            "two\nlines",
            " ",
        ):
            self.invoke(*self.add[:-1], value, code=2)
        self.invoke("lessons", "archive", "../outside", code=2)
        self.assertFalse(self.home.exists())

    def test_modified_entry_cannot_add_instructions_or_authority(self):
        key = self.invoke(*self.add).split()[0]
        path = self.home / "lessons" / (key + ".json")
        record = json.loads(path.read_text(encoding="utf-8"))
        record["approved"] = True
        path.write_text(json.dumps(record))
        self.assertIn("Invalid lesson", self.invoke("lessons", "list", code=2))

    def test_missing_bridge_is_optional(self):
        self.assertIn("bridge setup", self.invoke("bridge", "doctor", code=2))
        self.assertFalse(self.home.exists())
        self.assertIn("Demo passed", self.invoke("preflight", "demo"))

    def test_wrong_release_keeps_previous_installation(self):
        self.home.mkdir()
        pointer = self.home / "active"
        pointer.write_text("env-old")
        with (
            patch.object(bridge, "ROOT", self.home),
            patch.object(bridge.shutil, "which", return_value="git"),
            patch.object(subprocess, "run") as launch,
            patch.object(subprocess, "check_output", return_value="other release"),
            self.assertRaisesRegex(ValueError, "Unexpected Blender Lab"),
        ):
            bridge.setup(True)
        self.assertEqual(pointer.read_text(), "env-old")
        self.assertEqual(list(self.home.iterdir()), [pointer])
        self.assertEqual(launch.call_count, 1)
        self.assertIn(bridge.TAG, launch.call_args.args[0])
        self.assertIn(bridge.ORIGIN, launch.call_args.args[0])

    def test_local_only_ports_and_no_client_configuration(self):
        with (
            patch.object(bridge, "installed", return_value=self.home),
            patch.object(bridge, "client") as inspect,
        ):
            for port in (0, 80, 65536):
                with self.assertRaises(ValueError):
                    bridge.run(Namespace(action="inspect", port=port, object=None))
            inspect.assert_not_called()
            bridge.run(Namespace(action="inspect", port=54321, object="Wheel"))
            inspect.assert_called_once_with(self.home, 54321, "inspect", "Wheel")
        self.assertFalse(self.home.exists())

    def test_factory_command_cannot_open_an_existing_project(self):
        with patch.object(bridge, "blender", return_value="blender"):
            command = bridge.session_command(self.home, 43210, background=True)
            interactive = bridge.session_command(self.home, 43210, background=False)
        self.assertIn("--factory-startup", command)
        self.assertIn("--disable-autoexec", command)
        self.assertIn("--background", command)
        self.assertEqual(command[-4:], ["--host", "127.0.0.1", "--port", "43210"])
        self.assertNotIn("--background", interactive)
        for args in (command, interactive):
            self.assertNotIn("--render-anim", args)
            source = args[args.index("--python-expr") + 1]
            compile(source, "blender-bootstrap", "exec")
            self.assertIn("prefs.use_autostart=False", source)
            self.assertIn("127.0.0.1", source)
