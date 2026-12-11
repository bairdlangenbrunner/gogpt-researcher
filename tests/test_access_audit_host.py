"""access_audit.host_of never raises on a malformed address (Minnesota, 2026-12-09)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import access_audit  # noqa: E402


def test_host_of_malformed():
    assert access_audit.host_of("http://[bad.gov/x") == ""
    assert access_audit.host_of("https://WWW.Example.gov/a") == "www.example.gov"
