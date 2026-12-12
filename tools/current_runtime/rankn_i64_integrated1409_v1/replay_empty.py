#!/usr/bin/env python3
"""Preserve the full empty-layout reader with exact successor identity pins."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_i64_empty_layout_v1/replay.py"
ORIGINAL_SHA = "f0f87aa79bb3171e7dea8496325de83fd8da59b835f045f3cdfe9875007a0302"
IDENTITIES = {
    b"ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8":
        b"5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c",
    b"480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b":
        b"c686ea5a2f809145c913dbbacd25f2a2c96edd39c9ccd5ac666ddb6f7e3b42a5",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    raw = ORIGINAL.read_bytes()
    adapter = Path(__file__).read_bytes()
    if sys.flags.optimize or sha(raw) != ORIGINAL_SHA:
        raise RuntimeError("exact original complete reader and unoptimized Python required")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    if args.output.exists():
        raise RuntimeError("fresh output path required")
    native = json.loads((args.native / "report.json").read_bytes())
    if native["parent_control"] is not False:
        raise RuntimeError("this explicit reader admits only the corrected 1409 candidate")
    derived = raw
    for before, after in IDENTITIES.items():
        if derived.count(before) != 1 or derived.count(after) != 0:
            raise RuntimeError("one exact former candidate identity required")
        derived = derived.replace(before, after, 1)
    inverse = derived
    for before, after in reversed(list(IDENTITIES.items())):
        inverse = inverse.replace(after, before, 1)
    if inverse != raw:
        raise RuntimeError("complete unchanged reader inverse required")
    scope = dict(__file__=str(ORIGINAL), __name__="explicit1409_empty_reader")
    exec(compile(derived, str(ORIGINAL) + "[explicit1409-identities]", "exec"), scope)
    scope["main"]()
    if ORIGINAL.read_bytes() != raw or Path(__file__).read_bytes() != adapter:
        raise RuntimeError("reader or identity adapter changed during readback")
    report = json.loads(args.output.read_bytes())
    if report["status"] != "PASS_COMPLETE_HUGE_EMPTY_NATIVE_REPLAY":
        raise RuntimeError("complete original reader failed")
    receipt = dict(status="PASS_EXPLICIT_1409_COMPLETE_EMPTY_READER", adapter_sha256=sha(adapter),
                   original_reader_sha256=ORIGINAL_SHA, derived_reader_sha256=sha(derived),
                   complete_reader_inverse=True, original_assertions_unchanged=True,
                   alteration="only exact complete source and native image identity literals",
                   report_sha256=sha(args.output.read_bytes()), runtime_executed_here=False)
    with args.output.with_suffix(".adapter.json").open("x") as stream:
        stream.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
