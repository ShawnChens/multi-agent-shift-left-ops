import hashlib
import unittest

from src.shift_left_ops.intent_gate import decide
from src.shift_left_ops.privacy_guard import scan
from src.shift_left_ops.readonly_guard import allowed
from src.shift_left_ops.review_gate import approved


class Intent(unittest.TestCase):
    def test_matrix(self):
        for a in range(3):
            for i in range(3):
                with self.subTest(ambiguity=a, impact=i):
                    expected = ("allow", "state-assumption", "confirm")[min(a+i, 2)]
                    self.assertEqual(decide(a, i), expected)

    def test_range(self):
        for value in (-1, 3, True, 1.0, "1"):
            with self.assertRaises(ValueError):
                decide(value, 0)

    def test_high_requires_both(self):
        self.assertEqual(decide(0, 2, reference="case-1"), "confirm")
        self.assertEqual(decide(0, 2, confirmed=True), "require-reference")
        self.assertEqual(decide(0, 2, confirmed=True, reference=" "), "require-reference")
        self.assertEqual(decide(2, 2, confirmed=True, reference="case-1"), "allow")

    def test_normal_confirmation(self):
        self.assertEqual(decide(1, 1, confirmed=True), "allow")

    def test_truthy_string(self):
        with self.assertRaises(ValueError):
            decide(2, 1, confirmed="false")


class ReadOnly(unittest.TestCase):
    url = "https://example.invalid/v1/prices"

    def reject(self, *variants):
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(allowed("GET", variant, [variant]))

    def test_reads(self):
        for method in ("GET", "HEAD"):
            self.assertTrue(allowed(method, self.url, [self.url]))

    def test_methods(self):
        for method in ("POST", "PUT", "DELETE", "PATCH", "TRACE", "get", "GET "):
            self.assertFalse(allowed(method, self.url, [self.url]))

    def test_exact(self):
        self.assertFalse(allowed("GET", self.url, [self.url+"2"]))
        self.assertFalse(allowed("GET", self.url, self.url))

    def test_redirect(self):
        self.assertFalse(allowed("GET", self.url, [self.url], redirected=True))

    def test_paths(self):
        self.reject(*(self.url+s for s in ("/../x", "/./x", "//x", "/%2e%2e", "/%252f", "\\x")))

    def test_nulls(self):
        self.reject(*(self.url+s for s in ("%00", "%2500", "\x00", "\n")))

    def test_authority(self):
        self.reject(self.url.replace("https", "http"), self.url.replace("example", "a@example"),
                    self.url.replace("invalid", "invalid:443"))

    def test_parameters(self):
        self.reject(self.url+"?view=1", self.url+"#part", self.url+";x")

    def test_writes(self):
        self.reject(*(self.url+"/"+s for s in ("deleteAll", "up_date", "withdraw", "place-order",
                                                "transfer", "re-set", "submit", "execute")))


class Privacy(unittest.TestCase):
    def test_financial(self):
        for text in ("Volume 1,234,567,890.00 USD", "2026-01-05 +2.31%", "EPS 3.45",
                     "12.4B USD / 650M shares", "Price 80 000 USD", "USD 123 456 789"):
            self.assertEqual(scan(text), [], text)

    def test_email(self):
        self.assertIn("email", scan("alice" + "@" + "example.invalid"))

    def test_width(self):
        self.assertIn("email", scan("ａ " + "＠" + " ｂ ． ｃ ｏ"))

    def test_invisible(self):
        for sep in ("\u200b", "\u2060", "\ufe0f", "\U000e0100", "\u034f",
                    "\u2800", "\u3164", "\x00", "\t", "\n", "\u00a0"):
            self.assertIn("credential", scan(sep.join("sk" + "-" + "z"*24)))

    def test_keys(self):
        for prefix in ("ghp_", "AKIA", "sk-", "github_pat_", "Bearer "):
            self.assertIn("credential", scan(prefix + "a"*24))

    def test_label(self):
        self.assertIn("credential", scan("api" + "_key = " + "x"*10))

    def test_pem(self):
        for kind in ("", "RSA ", "OPENSSH ", "EC "):
            self.assertIn("private-key", scan("-"*5 + "BEGIN " + kind + "PRIVATE KEY" + "-"*5))

    def test_grouped(self):
        for sep in (" ", "-", ".", "\u200b "):
            self.assertIn("contact", scan(sep.join(("202", "555", "0100"))))

    def test_hidden_grouping(self):
        for sep in ("\u200b", "\ufe0f", "\u2060"):
            self.assertIn("contact", scan(sep.join(("202", "555", "0100"))))

    def test_international(self):
        self.assertIn("contact", scan("+" + " ".join("1" + "202" + "555" + "0100")))


class Review(unittest.TestCase):
    def setUp(self):
        self.data = b"change\n"
        self.record = dict(author="alice", reviewer="bob", decision="approve",
                           findings=["P2"], sha256=hashlib.sha256(self.data).hexdigest())

    def test_valid(self):
        self.assertTrue(approved(self.data, self.record))

    def test_aliases(self):
        for name in ("ALICE", " alice ", "ａｌｉｃｅ", "ali\u200bce", "", None):
            self.assertFalse(approved(self.data, dict(self.record, reviewer=name)))

    def test_blockers(self):
        for findings in (["P0"], ["P1", "P0"], ["p0"], "P2", None, ["unknown"]):
            self.assertFalse(approved(self.data, dict(self.record, findings=findings)))

    def test_rejected(self):
        self.assertFalse(approved(self.data, dict(self.record, decision="reject")))

    def test_changed_bytes(self):
        self.assertFalse(approved(self.data.strip(), self.record))

    def test_missing(self):
        for field in self.record:
            self.assertFalse(approved(self.data, {k:v for k,v in self.record.items() if k != field}))

    def test_empty(self):
        self.assertFalse(approved(b"", dict(self.record, sha256=hashlib.sha256(b"").hexdigest())))


class PrivacyVariants(unittest.TestCase):
    groups = ("202", "555", "0100")

    def test_parenthesized(self):
        area, exchange, line = self.groups
        self.assertEqual(scan(f"({area}){exchange}-{line}"), ["contact"])

    def test_phone_separators(self):
        for sep in ("‑", "・", "。", "∕", ".", "/", "—", "\u2009"):
            self.assertEqual(scan(sep.join(self.groups)), ["contact"], sep)

    def test_split_digits(self):
        for digits in ("".join(self.groups), "1" + "38" + "0"*8):
            for sep in (" ", "\u200b", "\u2060", "\ufe0f"):
                self.assertEqual(scan(sep.join(digits)), ["contact"])

    def test_combining_marks(self):
        for mark in ("\u0301", "\u093e", "\ud800", "\u2800"):
            self.assertEqual(scan("s" + mark + "k-" + "z"*24), ["credential"])

    def test_prefix_boundaries(self):
        for prefix in ("sk_", "pk_", "ghp_", "gho_", "xoxb-"):
            sample = prefix + "z"*24
            self.assertEqual(scan("text " + sample), ["credential"])
            for left in ("a", "0", "_"):
                self.assertEqual(scan(left + sample), [])

    def test_amounts_and_dates(self):
        for value in ("USD 123 456 789", "Quarterly revenue 2.4B USD",
                      "138" + "0"*8 + " USD", "0.138" + "0"*8, "2026/12/25"):
            self.assertEqual(scan(value), [])
        self.assertEqual(scan("138" + "0"*8), ["contact"])
