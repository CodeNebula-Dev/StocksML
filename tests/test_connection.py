"""Offline checks for scheduled filing imports, credentials and news diagnostics."""

from contextlib import redirect_stdout, redirect_stderr
from email.utils import format_datetime
from io import StringIO
import json
from pathlib import Path
import plistlib
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch
from xml.sax.saxutils import escape

from stocksml import connect, news
from stocksml.ledger import encode
from stocksml.market import Unavailable
from stocksml.outcomes import provider_batch
from stocksml.tracker import Tracker
from test_quarterly_forecasts import NOW, view


class ConnectionTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db, self.inbox = self.root/"ledger.db", self.root/"inbox"

    def test_environment_then_keychain_then_inbox(self):
        with patch.object(connect.sys, "platform", "darwin"), patch.object(connect, "saved_key") as saved:
            with patch.dict(connect.os.environ, {"TEJHQ_API_KEY": " test "}):
                self.assertEqual(connect.configured(), ("test", "Environment"))
                saved.assert_not_called()
            with patch.dict(connect.os.environ, {"TEJHQ_API_KEY": ""}):
                saved.return_value = "test"
                self.assertEqual(connect.configured(), ("test", "Keychain"))
                saved.side_effect = RuntimeError("locked")
                self.assertEqual(connect.configured(), ("", "Keychain unavailable"))

    def test_rejected_token_does_not_replace_saved_credential_or_schedule_a_job(self):
        output = StringIO()
        with patch("sys.argv", ["connect", "--automate"]), patch("sys.stdin.isatty", return_value=True), \
                patch.object(connect, "getpass", return_value="private-test-value"), \
                patch.object(connect, "provider_batch", side_effect=Unavailable("HTTP 401 from test.")), \
                patch.object(connect, "saved_key", return_value=""), patch.object(connect, "store_key") as save, \
                patch.object(connect, "schedule") as schedule, redirect_stdout(output), redirect_stderr(output):
            self.assertEqual(connect.main(), 1)
            save.assert_not_called()
            schedule.assert_not_called()
            self.assertNotIn("private-test-value", output.getvalue())

    def test_job_has_no_credentials_and_records_failed_runs(self):
        job = connect.agent()
        self.assertEqual(job["StartInterval"], 6*3600)
        self.assertEqual(job["ProgramArguments"][1:], ["-m", "stocksml.connect", "--poll"])
        self.assertNotIn("EnvironmentVariables", job)
        path = self.root/"filing-monitor.plist"
        with patch("stocksml.feedback.PRIVATE", self.root), patch.object(connect, "saved_key") as saved, \
                patch("stocksml.tracker.Tracker") as tracker:
            saved.return_value = "private-test-value"
            tracker.return_value.maintain.return_value = dict(checked=NOW.isoformat(), results_checked={"A": 1},
                                                             warnings=[])
            self.assertEqual(connect.poll(), 0)
            self.assertEqual(plistlib.loads(path.read_bytes())["successful"], 1)
            self.assertNotIn(b"private-test-value", path.read_bytes())
            saved.return_value = ""
            with self.assertRaises(RuntimeError):
                connect.poll()
            self.assertEqual(plistlib.loads(path.read_bytes())["warnings"], 1)
            self.assertEqual(plistlib.loads(path.read_bytes())["successful"], 0)

    def test_verified_m_and_m_allows_eps_and_profit_only(self):
        row = dict(symbol="M&M", isin="INE101A01026", period_months=3, nature="consolidated",
                   period_end="2026-09-30", format="Ind-AS", is_reporting_period=True,
                   is_revision=False, flags=[], broadcast_at="2026-11-05T12:00:00+05:30",
                   diluted_eps="20", face_value=5, pat_attributable_to_owners=120000000,
                   revenue_from_operations=575531300000)
        batch = provider_batch("M&M", NOW, "test", get=Mock(return_value=json.dumps({"data":[row]})))
        self.assertEqual([len(items) for items in batch], [1, 1, 1, 1])
        source = Mock(return_value=batch)
        tracker = Tracker(self.db, self.inbox, key="private-test-value", clock=lambda:NOW, source=source)
        state, company = tracker.check(view("M&M"))
        self.assertEqual(state["connection"]["status"], "Verified")
        self.assertIn("M&M", state["filing_notes"])
        self.assertNotIn("private-test-value", encode(state))
        self.assertFalse(company["history"][0]["has_base"])
        self.assertIsNone(state["revenue"]["M&M"]["latest"])
        for key in ["owner_profit", "eps"]:
            self.assertEqual(state[key]["M&M"]["latest"]["period"], "2026-09-30")
        tracker.check()
        source.assert_called_once()

    def test_auth_and_quota_warnings_are_safe(self):
        for code, message in [(401,"rejected"),(403,"rejected"),(429,"rate limit")]:
            source = Mock(side_effect=Unavailable(f"HTTP {code} from test. private-test-value"))
            tracker = Tracker(self.db, self.inbox, key="private-test-value", clock=lambda:NOW, source=source)
            state, _ = tracker.check(view("RELIANCE"))
            self.assertEqual(state["connection"]["status"], "Check connection")
            self.assertIn(message, state["warnings"][0])
            self.assertNotIn("private-test-value", encode(state))


class NewsDiagnosticsTests(unittest.TestCase):
    def feed(self, *titles):
        rows = "".join(f"<item><title>{escape(title)}</title><pubDate>{format_datetime(NOW)}</pubDate>"
                       f"<source>Test</source><link>https://news.google.com/rss/articles/{i}</link></item>"
                       for i, title in enumerate(titles))
        return news.parse_feed("<rss><channel>"+rows+"</channel></rss>",
                               ("Mahindra & Mahindra", "M&M"), NOW, "test", "M&M")

    def test_ambiguous_names_and_derivatives_are_excluded(self):
        feed = self.feed("M&M candy sales rise", "M&M opens town fair", "M&M Financial profit grew",
                         "M&M NSE call options above strike price", "M&M secured new contract for vehicles")
        self.assertEqual(feed.excluded, 4)
        audit = news.news_evidence(feed, NOW)
        self.assertEqual((audit["original"], audit["trial"]), (1, 1))
        self.assertEqual(audit["summary"]["rules"], news.HEADLINE_VERSION)

    def test_abstaining_is_different_from_stable_or_missing(self):
        for feed, vote, explanation in [
                (None, None, "unavailable"), (self.feed(), None, "no headlines"),
                (self.feed("M&M candy sales"), None, "None of"),
                (self.feed("M&M releases new SUV"), None, "context only"),
                (self.feed("M&M may win new contracts"), None, "unconfirmed"),
                (self.feed("M&M profit rose", "M&M revenue fell"), 0, "active vote")]:
            audit = news.news_evidence(feed, NOW)
            self.assertEqual(audit["summary"]["rules"], news.HEADLINE_VERSION)
            self.assertEqual(audit["original"], vote)
            self.assertIn(explanation, audit["summary"]["reason"])
