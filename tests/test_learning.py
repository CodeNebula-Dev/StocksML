import csv
from datetime import date, datetime, timezone
from decimal import Decimal as D
from itertools import product
import json
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory

from stocksml.adaptive import INITIAL, blend, metrics, replay, update
from stocksml.data import FIELDS, FILINGS, ordered_versions, read_filings, shift_quarter, validate
from stocksml.impact import episode_bounds, support, track
from stocksml.learn import last_cutoff, report, snapshots
from stocksml.ledger import encode, run


END = date(2026, 4, 24)
ROWS = list(read_filings(FILINGS, END))
INFY = [r for r in ROWS if r["symbol"] == "INFY"]


def batch(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def pick(events, kind, target):
    return next(e for e in events if e["kind"] == kind and e["target"] == target)


class DataTests(unittest.TestCase):
    def test_reference_archive_reconciles(self):
        self.assertEqual(len(ROWS), 31)
        by_period = {(r["symbol"], r["quarter_end"]): r for r in ROWS}
        self.assertEqual(len(by_period), len(ROWS))
        for (symbol, end), row in by_period.items():
            for lag, prefix in ((-1, "prev_"), (-4, "year_ago_")):
                earlier = by_period.get((symbol, shift_quarter(end, lag)))
                if earlier:
                    self.assertEqual(row[prefix + "profit"], earlier["owner_profit"])
                    self.assertEqual(row[prefix + "revenue"], earlier["revenue"])

    def test_invalid_rows_and_loss(self):
        validate(dict(INFY[0], owner_profit="-10"))
        for key, value in [("symbol", "a|b"), ("scope", "standalone"), ("unit", "USD"),
                           ("owner_profit", "NaN"), ("prev_profit", "inf"), ("revenue", "0"),
                           ("quarter_end", "2023-03-30"), ("eligible_on", "2023-04-13"),
                           ("eligible_on", "2023-04-16"), ("published_on", "2023-03-25"),
                           ("source", "ftp://not-a-filing")]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate(dict(INFY[0], **{key: value}))

    def test_duplicate_and_conflicting_versions(self):
        row = INFY[0]
        self.assertEqual(ordered_versions([row, row]), [row])
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            ordered_versions([row, dict(row, revenue="42")])
        with self.assertRaisesRegex(ValueError, "Earlier publication"):
            ordered_versions([row, dict(row, published_on="2023-04-10", eligible_on="2023-05-03")])

    def test_duplicate_and_missing_headers(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "broken.csv"
            for header in [(*FIELDS, "source"), FIELDS[:-1]]:
                path.write_text(",".join(header))
                with self.assertRaisesRegex(ValueError, "headers"):
                    list(read_filings(path, END))

    def test_cutoff_is_1800_ist(self):
        self.assertEqual(last_cutoff(datetime(2024, 7, 19, 12, 29, tzinfo=timezone.utc)),
                         date(2024, 7, 18))
        self.assertEqual(last_cutoff(datetime(2024, 7, 19, 12, 30, tzinfo=timezone.utc)),
                         date(2024, 7, 19))


class MathematicsTests(unittest.TestCase):
    def test_interval_and_tracker_agree_including_ties(self):
        checked = 0
        values = list(map(D, ("-0.60", "-0.30", "0", "0.30", "0.60")))
        for n in range(1, 6):
            for gaps in product(values, repeat=n):
                lo, hi = episode_bounds(gaps)
                for band in map(D, ("0", "0.15", "0.30", "0.45", "0.60", "0.75")):
                    expected = abs(gaps[0]) > band and all(
                        r.status not in ("Reversed", "Fade confirmed") for r in track(gaps, band))
                    self.assertEqual(lo <= band < hi, expected, (gaps, band))
                    checked += 1
        self.assertEqual(checked, 23430)

    def test_support_and_missing_paths(self):
        # First improvement 1, then -0.3, then 0.4. Only [0.3,0.4) survives.
        path = list(map(D, ("1", "-0.3", "0.4")))
        self.assertEqual(episode_bounds(path), (D("0.3"), D("0.4")))
        self.assertEqual(support(path, D("0.2"), D("0.5")), D(1) / 3)
        for gaps in ([], [None], [D(1), None], [D("NaN")]):
            with self.assertRaises(ValueError):
                episode_bounds(gaps)
        with self.assertRaises(ValueError):
            support(path, D(1), D(1))

    def test_update_by_hand_and_recovery(self):
        # For errors 0, 1 and 3 pp the factors are exp(0), exp(-0.5), exp(-1).
        w = update(INITIAL, (D(10), D(11), D(13)), D(10))
        self.assertAlmostEqual(float(w[0]), 0.9 / (1 + 0.60653066 + 0.36787944) + 0.1/3)
        self.assertEqual(blend(w, (D(7),) * 3), D(7))
        for _ in range(40):
            w = update(w, (D(10), D(11), D(13)), D(13))
            self.assertLess(abs(sum(w) - 1), D("1e-25"))
            self.assertGreaterEqual(min(w), D("0.10") / 3)
        self.assertGreater(w[2], w[0])

    def test_frozen_settings_and_example(self):
        events = replay(INFY)
        example = pick(events, "forecast", "2025-12-31")
        self.assertEqual(f"{example['support']:.2%}", "18.57%")
        self.assertEqual(f"{example['estimates']['adaptive']:.4f}", "16.4787")
        first = pick(events, "score", "2024-03-31")
        self.assertTrue(first["direction_correct"])
        self.assertEqual(first["weights_after"], INITIAL)
        self.assertGreater(first["absolute_error"], 5)  # metric was not capped
        next_score = pick(events, "score", "2024-06-30")
        self.assertEqual([f"{x:.2%}" for x in next_score["weights_after"]],
                         ["21.90%", "35.70%", "42.40%"])
        self.assertEqual(next_score["weights_after"],
                         pick(events, "forecast", "2024-09-30")["weights"])

    def test_attribution_sums_to_forecast_difference(self):
        for e in replay(ROWS):
            if e["kind"] != "forecast":
                continue
            delta = e["estimates"]["adaptive"] - e["estimates"]["adaptive_seasonal"]
            self.assertLess(abs(delta - e["current_effect_pp"] - e["weight_history_effect_pp"]),
                            D("1e-24"))
            analytic = e["weights"][2] * e["support"] * (e["margins"][-1] - e["margins"][0])
            self.assertLess(abs(analytic - e["current_effect_pp"]), D("1e-24"))
            z = [e["estimates"][key] for key in ("last", "mean", "seasonal")]
            distance = sum(abs(w - v) for w, v in zip(e["weights"], e["control_weights"]))
            bound = abs(analytic) + (max(z) - min(z)) * distance / 2
            self.assertLessEqual(abs(delta), bound + D("1e-24"))


class ReplayTests(unittest.TestCase):
    def test_pending_and_no_future_leakage(self):
        for day in sorted({r["eligible_on"] for r in ROWS}):
            prefix = [e for e in replay(ROWS) if e["date"] <= day]
            self.assertEqual(run(date.fromisoformat(day))["events"], prefix)
        before = run(date(2024, 4, 18))
        self.assertEqual(before["metrics"]["INFY"]["mae"], {})
        self.assertEqual(before["metrics"]["INFY"]["pending"], 1)
        self.assertNotIn("21.0136", encode(before))
        changed = [dict(r, owner_profit="-100") if i == 4 else r for i, r in enumerate(INFY)]
        self.assertEqual(pick(replay(changed), "forecast", "2024-03-31"),
                         pick(replay(INFY), "forecast", "2024-03-31"))
        self.assertNotEqual(pick(replay(changed), "score", "2024-03-31")["actual"],
                            pick(replay(INFY), "score", "2024-03-31")["actual"])

    def test_missing_target_never_graded_against_next_available(self):
        events = replay(INFY[:4] + INFY[5:])
        self.assertNotIn("2024-03-31", [e["target"] for e in events if e["kind"] == "score"])
        self.assertEqual(pick(events, "skip", "2024-09-30")["missing"], ["2024-03-31"])
        self.assertEqual(metrics(events)["pending"], 2)

    def test_late_and_simultaneous_disclosure(self):
        late = dict(INFY[3], eligible_on=INFY[4]["eligible_on"])
        events = replay([*INFY[:3], late, *INFY[4:6]])
        self.assertEqual(pick(events, "skip", "2024-03-31")["reason"], "target period already ended")
        self.assertEqual(metrics(events)["scored"], 1)

    def test_revision_affects_only_later_inputs(self):
        correction = dict(INFY[4], owner_profit="1", published_on="2024-04-22", eligible_on="2024-04-23")
        before, after = replay(INFY), replay([correction, *INFY])
        self.assertEqual(pick(after, "score", "2024-03-31"), pick(before, "score", "2024-03-31"))
        self.assertEqual(pick(after, "forecast", "2024-06-30"), pick(before, "forecast", "2024-06-30"))
        self.assertNotEqual(pick(after, "forecast", "2024-09-30"), pick(before, "forecast", "2024-09-30"))
        self.assertEqual(len(before), len(after))

    def test_company_isolation_order_and_metrics(self):
        self.assertEqual(replay(INFY), [e for e in replay(reversed(ROWS)) if e["symbol"] == "INFY"])
        result = run(END)
        m = result["metrics"]
        self.assertEqual([m[k]["scored"] for k in ("INFY", "TCS", "HCLTECH")], [9, 5, 5])
        self.assertEqual(m["INFY"]["direction_hits"], 7)
        for group in m.values():
            self.assertLess(group["mae"]["mean"], group["mae"]["adaptive"])
            self.assertEqual(group["pending"], 1)
        self.assertEqual(json.loads(encode(result))["config"]["version"], "owner-margin-v1")
        self.assertIn("No eligible", report(run(date(2022, 1, 1))))
        self.assertIn("insufficient history", report(run(date(2023, 4, 21))))

    def test_reported_comparisons_use_identical_scored_rows(self):
        result = run(END)
        pooled = result["pooled"]
        self.assertEqual((pooled["scored"], pooled["direction_hits"], pooled["pending"],
                          pooled["skipped"]), (19, 16, 3, 9))
        for name, expected in (("adaptive", "1.1219"), ("equal", "1.1245"),
                               ("equal_seasonal", "1.0523"), ("adaptive_seasonal", "1.0839"),
                               ("mean", "0.9610")):
            self.assertEqual(f"{pooled['mae'][name]:.4f}", expected)
        saved = FILINGS.parent.parent / "reports" / "Adaptive-2026-04-24.md"
        self.assertEqual(report(result), saved.read_text(encoding="utf-8").rstrip())


class LedgerTests(unittest.TestCase):
    def test_restart_idempotent_matches_one_pass(self):
        with TemporaryDirectory() as root:
            db = Path(root) / "runs.sqlite"
            run(date(2024, 4, 19), db=db)
            later = run(END, db=db)
            self.assertEqual(later, run(END))
            self.assertEqual(later, run(END, db=db))
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM runs").fetchone()[0], 2)
                self.assertEqual(conn.execute("SELECT count(*) FROM records WHERE version='score'").fetchone()[0], 19)

    def test_ledger_rejects_history_changes_and_rolls_back(self):
        with TemporaryDirectory() as root:
            db, path = Path(root) / "runs.sqlite", Path(root) / "batch.csv"
            original = run(date(2024, 4, 19), db=db)
            with self.assertRaisesRegex(ValueError, "Earlier cutoff"):
                run(date(2024, 4, 18), db=db)
            for row in [dict(INFY[0], symbol="NEW"), dict(INFY[0], revenue="5000")]:
                with self.assertRaises(ValueError):
                    run(END, [FILINGS, batch(path, [row])], db)
                self.assertEqual(original, run(date(2024, 4, 19), db=db))

    @patch("stocksml.learn.time.sleep", return_value=None)
    @patch("stocksml.learn.last_cutoff", return_value=END)
    def test_inbox_resolves_and_preserves_batches(self, cutoff, sleep):
        with TemporaryDirectory() as root:
            db, folder = Path(root) / "runs.db", Path(root) / "inbox"
            folder.mkdir()
            seed = batch(Path(root) / "seed.csv", INFY[:4])
            watcher = snapshots(folder, seed, db)
            self.assertEqual(next(watcher)["metrics"]["INFY"]["scored"], 0)
            batch(folder / "next.csv", INFY[4:6])
            latest = next(watcher)
            self.assertEqual(latest["metrics"]["INFY"]["scored"], 2)
            self.assertEqual(latest["events"], replay(INFY[:6]))
            self.assertEqual(run(END, [seed], db)["events"], latest["events"])
            watcher.close()


if __name__ == "__main__":
    unittest.main()
