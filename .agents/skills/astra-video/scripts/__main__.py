"""Astra Video · tools for one local workspace."""

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = ("setup", "doctor", "new", "plan", "render", "review", "finish")


def main():
    if sys.version_info < (3, 11):
        raise ValueError("Use Python 3.11 or newer.")
    if sys.argv[1:2] and sys.argv[1] in CHROME:
        return subprocess.call(
            [sys.executable, "-IB", "-X", "utf8", str(HERE / "chrome"), *sys.argv[1:]]
        )
    from checks import bridge, lessons, preflight

    parser = argparse.ArgumentParser(
        prog="astra.py",
        description=__doc__,
        epilog="Chrome commands: " + ", ".join(CHROME) + ". Use COMMAND --help for options.",
        allow_abbrev=False,
    )
    commands = parser.add_subparsers(dest="command")
    for module in (preflight, lessons, bridge):
        module.register(commands)
    args = parser.parse_args()
    if not args.command:
        return parser.print_help()
    return args.run(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OverflowError, OSError, subprocess.SubprocessError) as error:
        print(f"Astra · {error}", file=sys.stderr)
        sys.exit(2)
