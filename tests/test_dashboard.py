"""Dashboard launch behaviour without a network connection or a real browser."""

from contextlib import redirect_stderr, redirect_stdout
import errno
from io import StringIO
import unittest
from unittest.mock import patch

from stocksml import dashboard


class LaunchTests(unittest.TestCase):
    def setUp(self):
        def mock(name):
            change = patch.object(dashboard, name)
            self.addCleanup(change.stop)
            return change.start()

        self.server = mock("server")
        self.server.side_effect = OSError(errno.EADDRINUSE, "Address already in use")
        self.client = mock("HTTPConnection")
        self.response = self.client.return_value.getresponse.return_value
        self.response.status = 200
        self.response.read.return_value = dashboard.FILES["/"][0].read_bytes()
        self.browser = mock("webbrowser")
        self.tracker = mock("_tracker")
        self.output = StringIO()

    def launch(self, *args):
        with patch("sys.argv", ["stocksml.dashboard", *args]), \
                redirect_stdout(self.output), redirect_stderr(self.output):
            return dashboard.main()

    def test_reopens_existing_session_without_another_monitor(self):
        self.assertEqual(self.launch(), 0)
        self.browser.open.assert_called_once_with("http://127.0.0.1:8765")
        self.tracker.assert_not_called()
        self.assertIn("already running", self.output.getvalue())
        self.client.return_value.close.assert_called_once()

    def test_no_browser_and_custom_port(self):
        self.assertEqual(self.launch("--no-browser", "--port", "9123"), 0)
        self.assertIn("http://127.0.0.1:9123", self.output.getvalue())
        self.client.assert_called_once_with("127.0.0.1", 9123, timeout=2)
        self.browser.open.assert_not_called()

    def test_unknown_listener_or_timeout_gives_free_port_command(self):
        self.response.read.return_value = b"another service"
        for failure in (None, TimeoutError()):
            self.client.return_value.request.side_effect = failure
            with self.assertRaises(SystemExit) as error:
                self.launch()
            self.assertEqual(error.exception.code, 2)
        self.assertIn("--port 0", self.output.getvalue())
        self.browser.open.assert_not_called()
        self.tracker.assert_not_called()

    def test_key_change_requires_a_fresh_server(self):
        with self.assertRaises(SystemExit):
            self.launch("--ask-key")
        self.tracker.assert_not_called()
        self.assertIn("results key", self.output.getvalue())

    def test_results_check_does_not_bind(self):
        self.tracker.return_value.maintain.return_value = {"warnings": []}
        self.assertEqual(self.launch("--check"), 0)
        self.server.assert_not_called()

    def test_pilot_matching_is_explicit_and_requires_a_fresh_process(self):
        self.tracker.return_value.maintain.return_value = {"warnings": []}
        self.assertEqual(self.launch("--trial", "--check"), 0)
        self.tracker.assert_called_once_with(False, True)
        with self.assertRaises(SystemExit):
            self.launch("--trial")
        self.assertIn("pilot tracking", self.output.getvalue())

    def test_other_bind_errors_do_not_probe_a_port(self):
        self.server.side_effect = PermissionError(errno.EACCES, "Permission denied")
        with self.assertRaises(PermissionError):
            self.launch()
        self.client.assert_not_called()
