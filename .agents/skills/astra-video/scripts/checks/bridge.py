"""Opt-in Blender Lab connector. No changes to normal Blender or agent settings."""

import os
import shutil
import socket
import subprocess
import tempfile
import venv
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from pathlib import Path

from .common import HOME, blender, require

ORIGIN = "https://projects.blender.org/lab/blender_mcp.git"
TAG = "v1.0.3"
PIN = "2cea8d566dde07fbac28a61d698909d69724e853"
ROOT = HOME / "blender-mcp" / PIN[:12]
LOCAL = "127.0.0.1"
FLAGS = ["-IB", "-X", "utf8"]


def register(commands):
    group = commands.add_parser("bridge", help="optional Blender Lab MCP connector")
    group.set_defaults(run=run)
    modes = group.add_subparsers(dest="action", required=True)
    setup = modes.add_parser(
        "setup", help="install the pinned server and add-on outside your project"
    )
    setup.add_argument("--reinstall", action="store_true")
    doctor = modes.add_parser("doctor", help="negotiate MCP without opening a scene")
    doctor.add_argument(
        "--deep", action="store_true", help="also query a temporary local factory session"
    )
    for action, description in (
        ("open", "open a separate Blender instance with a local code-execution bridge"),
        ("inspect", "read the active bridge's scene summary"),
        ("serve", "start the official MCP server over stdio for a trusted client"),
    ):
        mode = modes.add_parser(action, help=description, allow_abbrev=False)
        mode.add_argument("--port", type=int, default=9876)
        if action == "inspect":
            mode.add_argument("--object", help="inspect one named object instead of the scene")
        if action == "open":
            mode.add_argument("--blend", type=Path, help="trusted working copy to open")


def python_at(folder):
    return folder / ("venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python")


def installed():
    pointer = ROOT / "active"
    if pointer.is_file():
        name = pointer.read_text(encoding="utf-8").strip()
        folder = ROOT / name
        if (
            name.startswith("env-")
            and folder.resolve() == folder
            and folder.parent == ROOT
            and python_at(folder).is_file()
            and (folder / "lab/addon/blender_mcp_addon/__init__.py").is_file()
            and (folder / "pin").is_file()
            and (folder / "pin").read_text().strip() == PIN
        ):
            return folder
    return None


def setup(reinstall):
    if not reinstall and installed():
        return print(f"Blender Lab {TAG} is already installed. No session started.")
    require(shutil.which("git"), "Install Git first.")
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix="env-", dir=ROOT))
    try:
        lab = dest / "lab"
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["GIT_TERMINAL_PROMPT"] = "0"
        print(f"Installing Blender Lab {TAG} from {ORIGIN}", flush=True)
        subprocess.run(
            [
                "git",
                "-c",
                "advice.detachedHead=false",
                "clone",
                "-q",
                "--depth=1",
                "--branch",
                TAG,
                ORIGIN,
                str(lab),
            ],
            check=True,
            env=env,
        )
        rev = subprocess.check_output(
            ["git", "-C", str(lab), "rev-parse", "HEAD"], env=env, text=True
        )
        require(rev.strip() == PIN, "Unexpected Blender Lab release. Installation stopped.")
        venv.EnvBuilder(with_pip=True).create(dest / "venv")
        py = [str(python_at(dest)), *FLAGS]
        subprocess.run(
            [
                *py,
                "-m",
                "pip",
                "install",
                "--no-input",
                "--disable-pip-version-check",
                "--only-binary=:all:",
                str(lab / "mcp"),
            ],
            check=True,
        )
        subprocess.run([*py, "-m", "blmcp", "--help"], check=True, stdout=subprocess.DEVNULL)
        (dest / "pin").write_text(PIN, encoding="utf-8")
        pointer = dest / "active.tmp"
        pointer.write_text(dest.name, encoding="utf-8")
        pointer.replace(ROOT / "active")
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    print("Installed. No client settings changed and no bridge left running.")


def session_command(folder, port, *, background, scene=None):
    cmd = [blender(), "--factory-startup", "--disable-autoexec", "--online-mode"]
    if background:
        cmd.append("--background")
    if scene:
        require(
            scene.is_file() and scene.suffix.lower() == ".blend", "Choose a trusted .blend copy."
        )
        cmd.append(str(scene.resolve()))
    bootstrap = (
        "import sys, bpy, addon_utils; "
        "sys.stdout.reconfigure(line_buffering=True); "
        f"sys.path.insert(0,{str(folder / 'lab/addon')!r}); "
        "m=addon_utils.enable('blender_mcp_addon',default_set=True); "
        "prefs=bpy.context.preferences.addons['blender_mcp_addon'].preferences; "
        f"prefs.host='{LOCAL}'; prefs.port={port}; prefs.use_autostart=False"
    )
    if not background:
        bootstrap += (
            "; bpy.app.timers.is_registered(m._autostart_timer) and "
            "bpy.app.timers.unregister(m._autostart_timer); "
            "result=bpy.ops.blmcp.server_start(); "
            "'FINISHED' in result or sys.exit('Could not start the local bridge')"
        )
    cmd += ["--python-exit-code", "1", "--python-expr", bootstrap]
    if background:
        cmd += ["--command", "blender_mcp", "--host", LOCAL, "--port", str(port)]
    return cmd


def session_env(tmp):
    return dict(
        os.environ, BLENDER_USER_RESOURCES=tmp, BLENDER_USER_CONFIG=str(Path(tmp) / "config")
    )


def client(folder, port, action, *options):
    subprocess.run(
        [
            str(python_at(folder)),
            *FLAGS,
            str(Path(__file__).with_name("bridge_client.py")),
            str(port),
            action,
            *options,
        ],
        check=True,
        timeout=60,
    )


def wait_ready(stream, port):
    from collections import deque

    log = deque(maxlen=6)
    for line in stream:
        if f"MCP server started on {LOCAL}:{port}" in line:
            return
        log.append(line)
    raise ValueError(f"Factory bridge did not start. {''.join(log)}")


def deep_check(folder):
    # This process owns a fresh factory scene and an ephemeral local port.
    with socket.socket() as sock:
        sock.bind((LOCAL, 0))
        port = sock.getsockname()[1]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=1) as pool:
        cmd = session_command(folder, port, background=True)
        with subprocess.Popen(
            cmd,
            cwd=tmp,
            env=session_env(tmp),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        ) as proc:
            try:
                pool.submit(wait_ready, proc.stdout, port).result(timeout=40)
                client(folder, port, "factory")
            except FutureTimeout as error:
                raise ValueError("Timed out starting the factory bridge.") from error
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
    with socket.socket() as probe:
        probe.settimeout(1)
        require(probe.connect_ex((LOCAL, port)) != 0, "Factory port still in use.")
    print("Temporary Blender session stopped. Local bridge closed.")


def run(args):
    if args.action == "setup":
        return setup(args.reinstall)
    folder = installed()
    require(folder, "Run bridge setup first. No additional tools are required for preflight demo.")
    if args.action == "doctor":
        if args.deep:
            return deep_check(folder)
        return client(folder, 9876, "doctor")
    require(1024 <= args.port <= 65535, "Use a port from 1024 through 65535.")
    if args.action == "inspect":
        if args.object is not None:
            require(args.object.strip() and args.object.isprintable(), "Supply an object name.")
            return client(folder, args.port, "inspect", args.object)
        return client(folder, args.port, "inspect")
    if args.action == "open":
        print(
            f"Blender Lab permits Python execution on {LOCAL}:{args.port}. Close this Blender to stop.",
            flush=True,
        )
        with tempfile.TemporaryDirectory() as tmp:
            cmd = session_command(folder, args.port, background=False, scene=args.blend)
            return subprocess.call(cmd, cwd=tmp, env=session_env(tmp))
    command = [str(python_at(folder)), *FLAGS, "-m", "blmcp", "--transport", "stdio"]
    env = dict(
        os.environ, BLENDER_MCP_HOST=LOCAL, BLENDER_MCP_PORT=str(args.port), BLENDER_PATH=blender()
    )
    return subprocess.call(command, env=env)
