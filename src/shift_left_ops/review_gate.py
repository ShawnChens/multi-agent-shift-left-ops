"""Bind an independent decision to the exact bytes under review."""

import hashlib
import re
import unicodedata


def _identity(value):
    if not isinstance(value, str):
        return None
    name = unicodedata.normalize("NFKC", value).strip().lower()
    return name if re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", name) else None


def approved(change: bytes, record: dict) -> bool:
    if not isinstance(change, bytes) or not change.strip() or type(record) is not dict:
        return False
    if record.keys() != {"author", "reviewer", "decision", "findings", "sha256"}:
        return False
    author, reviewer = map(_identity, (record["author"], record["reviewer"]))
    if not author or not reviewer or author == reviewer:
        return False
    findings = record["findings"]
    return (
        record["decision"] == "approve"
        and type(findings) is list
        and all(level in ("P1", "P2", "P3") for level in findings)
        and record["sha256"] == hashlib.sha256(change).hexdigest()
    )
