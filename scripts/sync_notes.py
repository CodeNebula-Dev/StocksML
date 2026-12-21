"""Copy project Markdown to Obsidian while protecting independently edited notes."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = Path.home() / "Obsidian" / "StocksML"
SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache"}


def notes(root):
    for folder, dirs, files in os.walk(root, onerror=raise_error):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(files):
            path = Path(folder) / name
            if path.suffix.lower() == ".md" and not path.is_symlink() and path.is_file():
                yield path.relative_to(root)


def raise_error(error):
    raise error


def write_atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        try:
            temporary.write(content)
            temporary.close()
            os.replace(temporary.name, path)
        finally:
            Path(temporary.name).unlink(missing_ok=True)


def sync(root, destination, check=False):
    state = root / ".obsidian-sync.json"
    previous = json.loads(state.read_text(encoding="utf-8")) if state.exists() else {}
    synced = {}
    issues = 0
    for relative in notes(root):
        key = relative.as_posix()
        target = destination / relative
        data = (root / relative).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        # Avoid following links out of the vault or replacing a linked note.
        if (target.resolve() != target or target.is_symlink()
                or (target.exists() and not target.is_file())):
            print(f"Skipped unsafe destination: {key}", file=sys.stderr)
            issues += 1
            continue
        current = target.read_bytes() if target.exists() else None
        if current != data:
            if current is not None and hashlib.sha256(current).hexdigest() != previous.get(key):
                print(f"Conflict: {key} has edits in Obsidian. Reconcile both copies.", file=sys.stderr)
                issues += 1
                continue
            if check:
                print(f"Out of sync: {key}", file=sys.stderr)
                issues += 1
                continue
            write_atomic(target, data)
            print(f"Copied {key}")
        synced[key] = digest

    if not check and previous != synced:
        write_atomic(state, (json.dumps(synced, indent=2, sort_keys=True) + "\n").encode())
    print(f"{len(synced)} matching notes, {issues} issues.")
    return 1 if issues else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Only compare the project and vault.")
    args = parser.parse_args()
    try:
        sys.exit(sync(ROOT, DESTINATION, check=args.check))
    except (OSError, ValueError) as error:
        sys.exit(f"Sync failed: {error}")
