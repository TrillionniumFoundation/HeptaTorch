#!/usr/bin/env python3
"""Use the unchanged original splitter with only its capacity raised from 8 to 64."""
import hashlib
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parents[1] / "split_evidence_v1.py"
ORIGINAL_SHA256 = "ba1fa2e0b41956b5938aa587d9e8c856fd5fc43a7de7b306dec45a7894cd3299"


def derive():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("entire original eight-part splitter identity")
    changes = (
        (b"MAX_PARTS = 8\n", b"MAX_PARTS = 64\n"),
        (b"the complete archive must fit at most eight raw parts",
         b"the complete archive must fit at most sixty-four raw parts"),
    )
    derived = raw
    for before, after in changes:
        if derived.count(before) != 1 or after in derived:
            raise ValueError("unique exact capacity-only splitter edit")
        derived = derived.replace(before, after)
    inverse = derived
    for before, after in reversed(changes):
        if inverse.count(after) != 1:
            raise ValueError("unique exact inverse of every capacity edit")
        inverse = inverse.replace(after, before)
    if inverse != raw or ORIGINAL.read_bytes() != raw:
        raise ValueError("complete original splitter bytes and whole inverse")
    return derived


if __name__ == "__main__":
    exec(compile(derive(), str(Path(__file__).resolve()) + ":original64",
                 "exec", dont_inherit=True, optimize=0), globals())
