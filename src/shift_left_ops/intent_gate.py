"""Rate uncertainty and consequences independently."""

import re


def decide(ambiguity: int, impact: int, *, confirmed=False, reference="") -> str:
    if any(type(v) is not int or v not in range(3) for v in (ambiguity, impact)):
        raise ValueError("Scores must be integers from 0 to 2")
    if type(confirmed) is not bool or not isinstance(reference, str):
        raise ValueError("Invalid confirmation")
    score = ambiguity + impact
    if score == 0:
        return "allow"
    if score == 1:
        return "state-assumption"
    if not confirmed:
        return "confirm"
    if impact == 2 and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", reference):
        return "require-reference"
    return "allow"
