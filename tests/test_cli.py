import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CLI(unittest.TestCase):
    def check(self, expected, *args, data=b""):
        result = subprocess.run([sys.executable, "-B", "-m", "src.shift_left_ops.cli", *args],
                                input=data, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stdout + result.stderr

    def test_intent(self):
        self.assertEqual(self.check(0, "intent-check", "1", "0"), b"state-assumption\n")
        self.check(1, "intent-check", "0", "2", "--confirmed")
        self.check(0, "intent-check", "0", "2", "--confirmed", "--reference", "case-2")

    def test_bad_score(self):
        self.check(2, "intent-check", "4", "2")

    def test_abbreviation(self):
        self.check(2, "intent-check", "1", "1", "--conf")

    def test_read(self):
        url = "https://example.invalid/quotes"
        args = ("check-readonly", "GET", url, "--allow", url)
        self.check(0, *args)
        self.check(1, *args, "--redirected")

    def test_private_stdin(self):
        self.assertEqual(self.check(1, "scan-privacy", data=b"a"+b"@"+b"example.invalid"), b"email\n")
        self.check(0, "scan-privacy", data=b"Volume 2.3B")

    def test_bad_encoding(self):
        self.check(2, "scan-privacy", data=b"\xff")

    def test_review(self):
        with tempfile.TemporaryDirectory(dir=".") as folder:
            change = Path(folder, "change")
            record = Path(folder, "review")
            change.write_bytes(b"proposal")
            body = json.dumps(dict(author="a", reviewer="b", decision="approve", findings=[],
                                   sha256=hashlib.sha256(change.read_bytes()).hexdigest()))
            args = ("verify-review", change, record)
            record.write_text(body, encoding="utf-8")
            self.check(0, *args)
            change.write_bytes(b"revision")
            self.check(1, *args)
            record.write_text('{"findings":["P0"],'+body[1:], encoding="utf-8")
            self.check(2, *args)

    def test_help_is_never_permission(self):
        for args in (("--help",), ("-h",), ("intent-check", "0", "2", "--help"),
                     ("check-readonly", "POST", "--help"), ("verify-review", "-h", "record"),
                     ("scan-privacy", "--help")):
            with self.subTest(args=args):
                self.assertIn(b"usage:", self.check(2, *args))

    def test_duplicate_reference(self):
        for first in ("case-1", ""):
            self.assertIn(b"Invalid arguments", self.check(
                2, "intent-check", "0", "2", "--confirmed",
                "--reference", first, "--reference=case-2"))

    def test_financial_field(self):
        self.assertEqual(self.check(0, "scan-privacy", data=b"bid_ask_spread_percentage"),
                         b"clear\n")
