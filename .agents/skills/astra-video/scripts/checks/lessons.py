"""Keep transferable tests separate from private project decisions."""

import hashlib
import json
import os
import re

from .common import HOME, read, require

FOLDER = HOME / "lessons"
SENSITIVE = re.compile(
    r"https?://|[/\\](?:Users|home)[/\\]|[A-Z]:\\|[\w.+-]+@[\w.-]+\.\w+|"
    r"\b(?:sk-|ghp_|github_pat_|Bearer\s|api[_-]?key\s*[=:])",
    re.I,
)


def register(commands):
    group = commands.add_parser("lessons", help="recall and maintain reusable local checks")
    group.set_defaults(run=run)
    modes = group.add_subparsers(dest="action", required=True)
    recall = modes.add_parser("list", help="show lessons matching any of the requested tags")
    recall.add_argument("tags", nargs="*")
    recall.add_argument("--archived", action="store_true")
    recall.add_argument("--json", action="store_true")
    add = modes.add_parser("add", help="save a reusable, non-identifying correction")
    add.add_argument("--tags", required=True, help="comma-separated topics")
    for field in ("when", "fix", "test"):
        add.add_argument("--" + field, required=True)
    for action in ("archive", "restore"):
        modes.add_parser(action).add_argument("id")


def normalize(tag):
    tag = tag.strip().casefold()
    require(
        re.fullmatch(r"[\w-]{1,48}", tag) and not SENSITIVE.search(tag),
        "Use short tags separated by commas.",
    )
    return tag


def field(value):
    clean = value.strip()
    require(
        0 < len(clean) <= 400 and clean.isprintable(), "Use a single short line for each field."
    )
    require(
        not SENSITIVE.search(clean), "Remove paths, links, credentials and personal information."
    )
    return clean


def lesson(tags, when, fix, test):
    return {
        "tags": sorted({normalize(tag) for tag in tags}),
        "when": field(when),
        "fix": field(fix),
        "test": field(test),
    }


def identity(record):
    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def load(path):
    data = read(path)
    require(
        set(data) == {"tags", "when", "fix", "test"}
        and isinstance(data["tags"], list)
        and data["tags"]
        and all(
            isinstance(s, str) for s in [*data["tags"], data["when"], data["fix"], data["test"]]
        ),
        f"Invalid lesson {path.name}.",
    )
    item = lesson(**data)
    require(identity(item) == path.stem, f"Unexpected changes to lesson {path.name}.")
    return {"id": path.stem, **item}


def run(args):
    active, archive = FOLDER, FOLDER / "archive"
    require(
        not active.is_symlink() and not archive.is_symlink(),
        "Use a private lessons directory, not a link.",
    )
    if args.action == "list":
        tags = {normalize(tag) for tag in args.tags}
        folder = archive if args.archived else active
        notes = [load(p) for p in sorted(folder.glob("*.json")) if not p.is_symlink()]
        found = [note for note in notes if not tags or tags.intersection(note["tags"])]
        if args.json:
            return print(json.dumps(found, ensure_ascii=False, indent=2))
        if not found:
            return print("No matching lessons.")
        for row in found:
            print(
                f"{row['id']} · {', '.join(row['tags'])}\n  When · {row['when']}\n"
                f"  Fix  · {row['fix']}\n  Test · {row['test']}"
            )
        return
    if args.action == "add":
        record = lesson(args.tags.split(","), args.when, args.fix, args.test)
        key = identity(record)
        name = f"{key}.json"
        active.mkdir(mode=0o700, parents=True, exist_ok=True)
        for folder in (active, archive):
            require(not (folder / name).is_symlink(), "Unexpected link in the lesson store.")
            if (folder / name).exists():
                load(folder / name)
                return print(f"{key} · already {'archived' if folder == archive else 'saved'}")
        with open(active / name, "x", encoding="utf-8", opener=private_open) as out:
            json.dump(record, out, ensure_ascii=False, indent=2)
            out.write("\n")
        return print(f"{key} · saved locally")
    require(re.fullmatch(r"[a-f0-9]{16}", args.id), "Use an ID from lessons list.")
    src, dst = (active, archive) if args.action == "archive" else (archive, active)
    path = src / (args.id + ".json")
    require(path.is_file() and not path.is_symlink(), "Lesson unavailable in this collection.")
    load(path)
    dst.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not (dst / path.name).exists(), "Destination already exists.")
    path.rename(dst / path.name)
    print(f"{args.id} · {args.action}d")


def private_open(name, flags):
    return os.open(name, flags, 0o600)
