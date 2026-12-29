"""Small, dependency-free helpers shared by the standalone skill commands."""

import json
import os
import shutil
from pathlib import Path

HOME = (
    Path(os.environ.get("ASTRA_VIDEO_HOME") or "~/.local/share/dipperpol/astra-video")
    .expanduser()
    .resolve()
)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    def unique(pairs):
        data = {}
        for key, value in pairs:
            require(key not in data, f"{path.name} · duplicate field {key!r}")
            data[key] = value
        return data

    def invalid_number(value):
        raise ValueError(f"{path.name} · non-finite value {value}.")

    try:
        data = json.loads(
            path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=unique,
            parse_constant=invalid_number,
        )
    except json.JSONDecodeError as error:
        raise ValueError(f"{path.name} · {error}") from error
    require(isinstance(data, dict), f"{path.name} must contain a JSON object.")
    return data


def write_new(path, data):
    text = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    with path.open("x", encoding="utf-8") as file:
        file.write(text + "\n")


def blender():
    configured = os.environ.get("BLENDER")
    if configured:
        path = shutil.which(configured)
    else:
        path = shutil.which("blender") or shutil.which(
            "/Applications/Blender.app/Contents/MacOS/Blender"
        )
        if not path and os.name == "nt":
            base = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
            installs = sorted(base.glob("Blender */blender.exe"))
            path = str(installs[-1]) if installs else None
    require(path, "Set BLENDER to the Blender executable.")
    return path
