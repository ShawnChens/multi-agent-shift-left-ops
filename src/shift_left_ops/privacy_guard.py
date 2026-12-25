"""Return categories only. Never include excerpts in diagnostics."""

import re
import unicodedata as ud

_BLANK = frozenset("\u115f\u1160\u3164\uffa0\u2800")


def _prefixes(*names):
    # Keep word boundaries in prose while allowing spaces inside a prefix.
    return r"(?<![A-Za-z0-9_])(?:" + "|".join(
        " *".join(map(re.escape, name)) for name in names
    ) + ")"


_KEY = re.compile(
    _prefixes("sk-", "sk_", "pk-", "pk_", "ghp_", "gho_", "ghu_", "ghs_", "ghr_",
              "github_pat_", "xoxb-", "xoxa-", "xoxp-", "xoxr-", "xoxs-", "akia",
              "asia", "aiza", "glpat-", "rk_live_", "bearer")
    + r"(?: *[a-z0-9_+/=-]){16}"
    + "|" + _prefixes("apikey", "api-key", "api_key", "accesstoken", "access-token",
                       "access_token", "secret", "password", "authorization")
    + r""" *["']? *[:=] *["']?(?: *[a-z0-9_+/.-]){6}"""
)
_MAIL = re.compile(r"[\w.+-]@[\w-]+(?:\.[\w-]+)+")
_PHONE = re.compile(
    r"(?<![\d.,])(?![0-9]{1,3}(?: [0-9]{3}){2,}(?![0-9]))"
    r"(?:\+?[0-9]{1,3}[ .-]?)?\(?[0-9]{2,4}(?:\)[ .-]*|[ .-]+)"
    r"[0-9]{3,4}[ .-]+[0-9]{3,4}(?![0-9]|[.,][0-9])"
    r"|(?<![\d.,])[0-9](?:[ .-]+[0-9]){9,10}(?![0-9]|[.,][0-9])"
    r"|\+[0-9]{10,15}(?![0-9])"
    r"|(?<![\d.,])1[3-9][0-9]{9}(?![0-9]|[.,][0-9]| *usd\b)"
)


def _normalize(text):
    chars, grouped = [], []
    for ch in ud.normalize("NFD", text):
        if ch in _BLANK or ud.category(ch)[0] in "CM":
            # Preserve possible phone separators in a separate view.
            grouped.append(" ")
            continue
        chars.append(ch)
        grouped.append(ch)

    def fold(parts):
        return "".join(str(ud.decimal(ch)) if ch.isdecimal() else
                       " " if ch.isspace() else ch
                       for ch in ud.normalize("NFKC", "".join(parts))).casefold()

    return fold(chars), fold(grouped)


def _phone_text(text):
    # Preserve decimal and thousands separators for numeric exclusions.
    return "".join("-" if ch in "∕⁄" or (
        ud.category(ch).startswith("P") and ch not in "().,"
    ) else ch for ch in text)


def scan(text: str) -> list[str]:
    visible, grouped = _normalize(text)
    compact = visible.replace(" ", "")
    hits = []
    if _KEY.search(visible) or _KEY.search(grouped):
        hits.append("credential")
    if re.search(r"-----begin[a-z0-9-]*privatekey-----", compact):
        hits.append("private-key")
    if _MAIL.search(compact):
        hits.append("email")
    if any(_PHONE.search(_phone_text(" ".join(form.split())))
           for form in (visible, compact, grouped)):
        hits.append("contact")
    return hits
