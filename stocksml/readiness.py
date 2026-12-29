"""Preview local grading on a temporary copy. Never launch a server or contact a provider."""

from contextlib import closing
from datetime import datetime
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path

from .feedback import DATABASE, INBOX, advance, direction
from .judgement import IST
from .outcomes import reviewed


def preview(db=DATABASE, inbox=INBOX, now=None):
    now = now or datetime.now(IST)
    db = Path(db)
    if not db.exists():
        return {}
    with TemporaryDirectory() as folder:
        copy = Path(folder) / "preview.sqlite3"
        with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as source, \
                closing(sqlite3.connect(copy)) as destination:
            source.backup(destination)
        return advance(copy, now, reviewed(Path(inbox), now))


def report(companies):
    calls = [(company["symbol"], p) for company in companies.values() for p in company["history"]]
    graded = [p for _, p in calls if p["score"]]
    pending = [(s, p) for s, p in calls if not p["score"]]
    ready = sum(p["has_base"] for _, p in pending)
    hits = sum(p["score"]["correct"] for p in graded)
    lines = ["Local preview including eligible files · no database changes or network requests",
             f"{len(pending)} pending · {ready} with reference · {len(graded)} graded",
             f"{hits} correct out of {len(graded)}" if graded else "Accuracy unavailable until graded."]
    for symbol, p in pending:
        missing = [day for flag, day in (("has_base", p["base"]), ("has_result", p["target"]))
                   if not p[flag]]
        lines.append(f"{symbol} · {direction(p['call'])} for {p['target']} · "
                     f"Awaiting owner margin for {', '.join(missing)}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(preview()))
