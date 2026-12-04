#!/usr/bin/env python3
"""Verify the new Int64 square splice against the exact Int64 abs image source."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = b"  branch i64p_integral unified_integral(i64p_s,i64p_o,i64p_x,i64p_dtype) unified_float(i64p_s,i64p_o,i64p_x,i64p_dtype)\n"
PREVIOUS = "b903aa20b3f484d1f30cec101b103c0ec14d34d42f12dda9c7f341e36b7711f1"
SOURCE = "4e48c14247dbac3dbee90866479a45656a81f9a12073beef7f498f9aed20bb2c"
IMAGE = "cc083f353b6636a992d0839bf24301dd22eb93f551d175762b61cea3e48618aa"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "candidate", "image", "output"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    previous, candidate, image = (p.read_bytes() for p in (a.previous, a.candidate, a.image))
    assert (sha(previous), sha(candidate), sha(image)) == (PREVIOUS, SOURCE, IMAGE)
    blocks = (HERE / "i64_square_unary.hepta").read_bytes()
    assert previous.count(OLD) == candidate.count(blocks) == 1
    assert candidate.replace(blocks, OLD, 1) == previous
    assert b'iqs_i64:u64 = const() {"value":2}' in blocks
    assert b'iqs_square:u64 = const() {"value":16}' in blocks
    assert b'bool.and(iqs_dtype,iqs_op)' in blocks
    assert b'int.mul.wrap(iqv_v,iqv_v)' in blocks
    names = re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", candidate)
    assert len(names) == len(set(names)) == 860
    assert re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", previous) == names
    prior = (HERE / "i64-abs-source-review.json").read_bytes()
    prior_record = json.loads(prior)
    assert prior_record["source_sha256"] == PREVIOUS
    assert prior_record["status"] == "PASS_SOURCE_REVIEW"
    result = {
        "schema": "heptatorch.i64-square-source-review.v1", "status": "PASS_SOURCE_REVIEW",
        "source_sha256": SOURCE, "predecessor_source_sha256": PREVIOUS,
        "parent_source_sha256": prior_record["parent_source_sha256"],
        "expected_native_sha256": IMAGE, "function_count": len(names),
        "predecessor_byte_inverse_verified": True, "native_execution_performed_here": False,
        "blocks_sha256": sha(blocks), "predecessor_review_sha256": sha(prior),
        "project_sha256": sha((HERE / "project.py").read_bytes()),
        "qualifier_sha256": sha((HERE / "qualify.py").read_bytes()), "canonical_credit": False,
    }
    with a.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
