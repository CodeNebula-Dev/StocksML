"""Verify a TejHQ key privately and optionally enable the macOS filing monitor."""

import argparse
from datetime import datetime
from getpass import getpass
import os
from pathlib import Path
import plistlib
import subprocess
import sys
from tempfile import NamedTemporaryFile

from .judgement import IST
from .market import Unavailable
from .outcomes import provider_batch

ROOT = Path(__file__).resolve().parents[1]
SERVICE = "StocksML TejHQ"
LABEL = "dev.codenebula.stocksml.results"
PLIST = Path.home() / "Library" / "LaunchAgents" / (LABEL + ".plist")


def _security():
    try:
        import Security
    except ImportError:
        raise RuntimeError("macOS Keychain support needs pyobjc-framework-Security. "
                           "Use the dashboard --ask-key option for a session.") from None
    return Security


def _query(mac):
    return {mac.kSecClass: mac.kSecClassGenericPassword, mac.kSecAttrService: SERVICE,
            mac.kSecAttrAccount: "results"}


def saved_key():
    if sys.platform != "darwin":
        return ""
    mac = _security()
    query = _query(mac)
    query[mac.kSecReturnData] = True
    status, value = mac.SecItemCopyMatching(query, None)
    if status == mac.errSecItemNotFound:
        return ""
    if status or value is None:
        raise RuntimeError("Keychain unavailable. Check login and access for StocksML TejHQ.")
    return bytes(value).decode("utf-8").strip()


def store_key(key):
    mac = _security()
    query = _query(mac)
    data = {mac.kSecValueData: key.encode("utf-8")}
    status, _ = mac.SecItemAdd({**query, **data}, None)
    if status == mac.errSecDuplicateItem:
        status = mac.SecItemUpdate(query, data)
    if status or saved_key() != key:
        raise RuntimeError("Could not confirm the TejHQ key in macOS Keychain.")


def configured():
    env = os.environ.get("TEJHQ_API_KEY", "").strip()
    if env:
        return env, "Environment"
    if sys.platform == "darwin":
        try:
            key = saved_key()
        except (RuntimeError, ValueError, OSError):
            return "", "Keychain unavailable"
        if key:
            return key, "Keychain"
    return "", "No key"


def verify(key):
    if not key or not key.isascii() or not key.isprintable() or any(c.isspace() for c in key):
        raise ValueError("Enter a valid key privately.")
    result = provider_batch("INFY", datetime.now(IST), key)
    periods = {r.period for group in result for r in group}
    if not periods:
        raise ValueError("The request returned no eligible INFY results. Check coverage and the cutoff.")
    return max(periods)


def agent():
    return dict(Label=LABEL, ProgramArguments=[sys.executable, "-m", "stocksml.connect", "--poll"],
                WorkingDirectory=str(ROOT), StartInterval=21600, RunAtLoad=True)


def schedule(enable):
    if sys.platform != "darwin":
        raise RuntimeError("Background setup uses macOS launchd.")
    domain = f"gui/{os.getuid()}"
    job = agent()
    if PLIST.is_symlink():
        raise ValueError("Refusing a linked job file.")
    if PLIST.exists():
        previous = plistlib.loads(PLIST.read_bytes())
        if previous != job:
            raise ValueError("Existing job settings differ. Inspect the StocksML launch agent.")
    loaded = subprocess.run(["/bin/launchctl", "print", domain + "/" + LABEL],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if not enable:
        if loaded:
            subprocess.run(["/bin/launchctl", "bootout", domain + "/" + LABEL], check=True)
        PLIST.unlink(missing_ok=True)
        return
    if loaded:
        if not PLIST.exists():
            raise RuntimeError("Another job already uses the StocksML label.")
        return
    PLIST.parent.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=PLIST.parent, delete=False) as f:
        plistlib.dump(job, f)
    Path(f.name).replace(PLIST)
    subprocess.run(["/bin/launchctl", "bootstrap", domain, str(PLIST)], check=True)


def poll():
    """One headless pass, with a compact non-secret status file for the dashboard."""
    from .tracker import Tracker
    from .feedback import PRIVATE
    status = dict(checked=datetime.now(IST).isoformat(), successful=0, warnings=1)
    try:
        key = saved_key()
        if not key:
            raise RuntimeError("No saved key. Run python3 -m stocksml.connect --automate first.")
        state = Tracker(key=key).maintain()
        status.update(checked=state["checked"], successful=len(state["results_checked"]),
                      warnings=len(state["warnings"]))
    finally:
        # Never let a failed login leave a stale success visible as the latest run.
        PRIVATE.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=PRIVATE, delete=False) as f:
            plistlib.dump(status, f)
        Path(f.name).replace(PRIVATE / "filing-monitor.plist")
    return int(bool(state["warnings"]))


def monitor_status():
    path = ROOT / "data/private/filing-monitor.plist"
    try:
        if PLIST.is_file() and path.is_file():
            info = plistlib.loads(path.read_bytes())
            return dict(checked=datetime.fromisoformat(info["checked"]).isoformat(),
                        successful=int(info["successful"]), warnings=int(info["warnings"]))
    except (KeyError, TypeError, ValueError, OSError, plistlib.InvalidFileException):
        pass
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--automate", action="store_true", help="Verify a saved or new key and check every six hours")
    actions.add_argument("--status", action="store_true", help="Check credentials and test INFY without saving")
    actions.add_argument("--stop", action="store_true", help="Remove the background job, keeping the Keychain item")
    actions.add_argument("--poll", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.stop:
            schedule(False)
            print("Background filing checks stopped. Dashboard sessions keep their own settings.")
            return 0
        if args.poll:
            return poll()
        existing = saved_key() if args.automate else ""
        if args.status:
            key, source = configured()
            print("Key source ·", source, "· Background job file", "present" if PLIST.is_file() else "absent")
            if not key:
                print("Disconnected. Use python3 -m stocksml.connect --automate to set up.")
                return 1
        elif existing:
            key = existing
        else:
            if not sys.stdin.isatty():
                raise ValueError("Use an interactive terminal for private entry.")
            print("Get your key at https://tejhq.dev/keys. A verified key will be saved in macOS Keychain.")
            key = getpass("TejHQ key (hidden) · ").strip()
        latest = verify(key)
        print("Verified TejHQ · latest eligible INFY quarter", latest)
        if not args.status:
            if not existing:
                store_key(key)
                print("Saved in Keychain. Restart any older dashboard session to load the key.")
            if args.automate:
                schedule(True)
                print("Scheduled filing checks every six hours while logged in.")
        return 0
    except Unavailable as exc:
        print("TejHQ verification failed ·", str(exc), file=sys.stderr)
    except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError, EOFError, KeyboardInterrupt) as exc:
        print("Setup incomplete ·", str(exc) if isinstance(exc, (RuntimeError, ValueError)) else type(exc).__name__,
              file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
