"""Install the upstream engine outside the project. Only setup uses the network."""

import importlib
import importlib.metadata
import os
import shutil
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

UPSTREAM = "https://github.com/0xCodez/Astra-3D-chrome.git"
REVISION = "7ade88ba39ca9f9f170683e70a325131e2a54ff3"
HOME = (
    Path(os.environ.get("ASTRA_CHROME_HOME", "~/.local/share/dipperpol/astra-chrome"))
    .expanduser()
    .resolve()
    / REVISION[:12]
)
ENTRY = Path(__file__).resolve().parent
FLAGS = ["-I", "-B", "-X", "utf8"]


def python_at(folder):
    return folder / ("venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python")


def current():
    marker = HOME / "active"
    if marker.is_file():
        name = marker.read_text(encoding="utf-8").strip()
        folder = HOME / name
        if (
            name.startswith("env-")
            and folder.resolve() == folder
            and folder.parent == HOME
            and python_at(folder).is_file()
            and (folder / "engine/chrome.py").is_file()
            and (folder / "revision").is_file()
            and (folder / "revision").read_text(encoding="utf-8").strip() == REVISION
        ):
            return folder
    return None


def fetch(engine):
    """Fetch only the pinned code and text tree. No study images or videos."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_TERMINAL_PROMPT"] = "0"

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(engine), *args], env=env, text=True
        ).strip()

    engine.mkdir()
    git("init", "--quiet")
    git("remote", "add", "origin", UPSTREAM)
    git("config", "remote.origin.promisor", "true")
    git("config", "remote.origin.partialclonefilter", "blob:none")
    git("fetch", "--quiet", "--depth=1", "--filter=blob:none", "--no-tags", "origin", REVISION)
    if git("rev-parse", "FETCH_HEAD") != REVISION:
        raise ValueError("Chrome revision did not match the requested commit.")
    git(
        "sparse-checkout", "set", "--cone", "docs", "kit", "examples", "styles", "subjects", "tests"
    )
    git("checkout", "--quiet", "--detach", REVISION)


def setup(reinstall=False):
    if not reinstall and (folder := current()):
        print(f"Chrome {REVISION[:12]} already installed at {folder}")
        return
    if not shutil.which("git"):
        raise ValueError("Install Git with sparse checkout support, then run setup again.")
    HOME.mkdir(parents=True, exist_ok=True)
    # A venv cannot be moved after creation. Publish a pointer only after import checks.
    folder = Path(tempfile.mkdtemp(prefix="env-", dir=HOME))
    try:
        engine = folder / "engine"
        print(f"Installing {UPSTREAM} at {REVISION}", flush=True)
        fetch(engine)
        venv.EnvBuilder(with_pip=True).create(folder / "venv")
        py = [str(python_at(folder)), *FLAGS]
        subprocess.run(
            [
                *py,
                "-m",
                "pip",
                "install",
                "--no-input",
                "--disable-pip-version-check",
                "--only-binary=:all:",
                "-r",
                str(engine / "requirements.txt"),
            ],
            check=True,
        )
        subprocess.run([*py, "-c", "import numpy, scipy, OpenEXR, PIL.ImageCms"], check=True)
        (folder / "revision").write_text(REVISION, encoding="utf-8")
        pointer = folder / "active.tmp"
        pointer.write_text(folder.name, encoding="utf-8")
        pointer.replace(HOME / "active")
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    print(f"Installed in {folder}\nNext, run doctor --deep to check Blender and the sky compiler.")


def load():
    folder = current()
    if not folder:
        raise ValueError("Chrome is not installed. Run setup with Python 3.11+ and Git first.")
    if Path(sys.prefix).resolve() != (folder / "venv").resolve() or not sys.flags.isolated:
        sys.exit(subprocess.call([str(python_at(folder)), *FLAGS, str(ENTRY), *sys.argv[1:]]))
    sys.path.insert(0, str(folder / "engine"))
    import chrome

    if os.name == "nt" and "BLENDER" not in os.environ and not shutil.which("blender"):
        base = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
        options = sorted(base.glob("Blender 5.*/blender.exe"))
        if options:
            os.environ["BLENDER"] = str(options[-1])
    if not chrome.binary("c++") and "CXX" not in os.environ:
        for name in ("clang++", "g++"):
            if path := shutil.which(name):
                os.environ["CXX"] = path
                break
    return chrome


def output(*args):
    result = subprocess.run(
        args,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
        timeout=90,
    )
    return result.stdout


def check_movie(engine):
    encoder, probe = engine.binary("ffmpeg"), engine.binary("ffprobe")
    if not encoder or not probe or " libx264 " not in output(encoder, "-hide_banner", "-encoders"):
        raise ValueError("Install FFmpeg with libx264 and ffprobe for --movie.")
    output(probe, "-version")


def check_blender(engine):
    blender = engine.binary("blender")
    if blender:
        for line in output(blender, "--version").splitlines():
            if line.startswith("Blender 5."):
                return blender, line
    raise ValueError("Set BLENDER to a Blender 5.x executable. Planning still works.")


def doctor(engine, deep):
    print(f"Chrome {REVISION[:12]} · {engine.KIT.parent}")
    for dependency in ("numpy", "scipy", "OpenEXR", "PIL.ImageCms", "kit.develop"):
        importlib.import_module(dependency)
    print(
        "Python",
        sys.version.split()[0],
        "·",
        " · ".join(
            f"{name} {importlib.metadata.version(name)}"
            for name in ("numpy", "scipy", "OpenEXR", "Pillow")
        ),
    )
    blender, version = check_blender(engine)
    if deep:
        result = output(
            blender,
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            "1",
            "--python-expr",
            "import bpy, sys; sys.path.insert(0,sys.argv[-1]); "
            "import studio, silver, inspection, flight, atmosphere; "
            "s=bpy.context.scene; s.render.engine='CYCLES'; "
            "s.cycles.denoiser='OPENIMAGEDENOISE'; print('ASTRA_CYCLES_OK')",
            "--",
            str(engine.KIT),
        )
        if "ASTRA_CYCLES_OK" not in result:
            raise ValueError("Blender did not confirm Cycles and OpenImageDenoise.")
    print(
        version,
        "· Chrome modules, Cycles and OpenImageDenoise loaded" if deep else "",
        "·",
        blender,
    )
    try:
        if not engine.binary("c++"):
            raise ValueError("Compiler missing")
        if deep:
            with tempfile.TemporaryDirectory() as tmp:
                engine.compile_sky(Path(tmp))
        print("Sky ·", "C++17 compile passed" if deep else engine.binary("c++"))
    except (ValueError, OSError, subprocess.SubprocessError):
        print("Optional sky compiler unavailable. Use --plain-sky or set CXX.")
    try:
        check_movie(engine)
        print("Movie · FFmpeg, libx264 and ffprobe available")
    except (ValueError, OSError, subprocess.SubprocessError):
        print("Optional movie export unavailable. Check FFMPEG, libx264 and FFPROBE.")
    print("No frames rendered.")
