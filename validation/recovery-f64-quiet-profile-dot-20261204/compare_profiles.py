#!/usr/bin/env python3
"""Compare two original strict qualification directories after native execution."""
import argparse
import collections
import json
from pathlib import Path
import struct
import sys

COUNTS = {
    "strided_cases": 640, "strided_elements": 15212,
    "old_dense_cases": 2380, "old_dense_elements": 66264, "controls": 26,
    "preserved_abs_boundary_cases": 320, "actual_resource_controls": 4, "frames": 27454,
}
QUIET_BIT = 1 << 51
EXPONENT = 0x7ff0000000000000
PAYLOAD = (1 << 52) - 1


def words(directory):
    return {path.name: path.read_bytes() for path in (directory / "oracle-words").glob("*.bin")}


def compare(preserve, quiet):
    counts = collections.Counter()
    changed = set()
    for key, raw in preserve.items():
        alternate = quiet[key]
        assert len(alternate) == len(raw) and len(raw) % 8 == 0
        for (p,), (q,) in zip(struct.iter_unpack("<Q", raw), struct.iter_unpack("<Q", alternate), strict=True):
            if p == q:
                continue
            assert "-trunc." in key and p & EXPONENT == EXPONENT and p & PAYLOAD
            assert p & QUIET_BIT == 0 and q == p | QUIET_BIT
            counts[key.split(".")[1]] += 1
            changed.add(key.split(".")[0])
    return dict(counts), len(changed)


def report(directory, preserve):
    r = json.loads((directory / "qualification.json").read_bytes())
    assert r["status"] == "SCOPED_PASS" and r["native_executed"] and r["pytorch_executed"]
    assert r["physical_and_logical_words_checked"] and not r["canonical_credit"]
    for key, count in COUNTS.items():
        assert r[key] == count, key
    s = r["source"]
    if preserve:
        assert "numeric_profile" not in s
    else:
        assert s["numeric_profile"] == "quiet" and s["exact_profile_inverse_verified"]
        assert not s["profile_auto_selected"]
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("preserve", type=Path)
    p.add_argument("quiet", type=Path)
    p.add_argument("repeat_quiet", type=Path)
    p.add_argument("wrong_profile", type=Path)
    args = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    r = report(args.preserve, True)
    q = report(args.quiet, False)
    qr = report(args.repeat_quiet, False)
    assert qr["native_sha256"] == q["native_sha256"] != r["native_sha256"]
    assert qr["transports"] and q["transports"]
    assert {t["directory"]: (t["requests_sha256"], t["responses_sha256"]) for t in q["transports"]} == {
        t["directory"]: (t["requests_sha256"], t["responses_sha256"]) for t in qr["transports"]}
    a, b, c = map(words, (args.preserve, args.quiet, args.repeat_quiet))
    assert a.keys() == b.keys() and b == c and len(a) == 1280
    changes, cases = compare(a, b)
    assert changes == {"logical": 180, "physical": 180} and cases == 52
    failure = json.loads((args.wrong_profile / "qualification.json").read_bytes())
    assert failure["status"] == "FAIL" and failure["error"] == "(4, 'logical words')"
    assert json.loads((args.wrong_profile / "oracle-current-operation.json").read_bytes())["index"] == 4
    print(json.dumps({"preserve_elf": r["native_sha256"], "quiet_elf": q["native_sha256"],
                      "quiet_bit_changes": changes, "affected_strided_cases": cases,
                      "qualification_per_positive": COUNTS, "wrong_profile_refused": True}, sort_keys=True))


if __name__ == "__main__":
    main()
