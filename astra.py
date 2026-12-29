#!/usr/bin/env python3
"""Run Astra Video tools in this checkout, keeping work and renders here."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    tool = root / ".agents/skills/astra-video/scripts"
    sys.exit(
        subprocess.call(
            [sys.executable, "-I", "-B", "-X", "utf8", str(tool), *sys.argv[1:]], cwd=root
        )
    )
