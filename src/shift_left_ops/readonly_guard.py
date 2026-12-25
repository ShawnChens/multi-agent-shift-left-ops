"""Match the entire wire URL against a trusted collection of literal endpoints."""

import re

_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
_URL = re.compile(rf"https://(?:{_LABEL}\.)+[a-z]{{2,63}}(?:/[a-zA-Z0-9_-]+)+")
_WRITE = re.compile(
    r"create|update|delete|remove|write|mutate|transfer|withdraw|deposit|"
    r"cancel|execute|submit|publish|revoke|reset|disable|enable|logout|"
    r"send|trade|order|buy|sell|approve|grant|upload|destroy|modify|insert|"
    r"replace|patch|purge|commit|trigger|redeem|payment|payout|sign|post|put|add"
)


def allowed(method: str, url: str, endpoints, *, redirected=False) -> bool:
    if redirected is not False or method not in ("GET", "HEAD"):
        return False
    if not isinstance(url, str) or not _URL.fullmatch(url):
        return False
    if not isinstance(endpoints, (tuple, list, set, frozenset)) or url not in endpoints:
        return False
    path = url.split("/", 3)[3].lower().replace("-", "").replace("_", "")
    return not _WRITE.search(path)
