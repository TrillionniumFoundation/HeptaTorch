#!/usr/bin/env python3
"""Verify the Bool promotion overlay against the exact Int64 square source."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD_GATE = b"  iqs_selected:bool = bool.and(iqs_dtype,iqs_op)\n"
OLD_LAYOUT = b"  branch iql_canonical i64_square_loop(iql_s,iql_x,iql_y,iql_n,iql_zero) i64_square_permute(iql_s,iql_x,iql_y,iql_n)\n"
PREVIOUS = "4e48c14247dbac3dbee90866479a45656a81f9a12073beef7f498f9aed20bb2c"
SOURCE = "1982e0bb372744940a0a5ea8475a628c9f96d811ee0a484b2818f63e371f9fb7"
IMAGE = "92fc2cbe6fa1531e195ded024e03c73a3bed40050669bef231de12b70469df30"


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
    gate = (HERE / "bool_square_gate.hepta").read_bytes()
    layout = (HERE / "bool_square_layout.hepta").read_bytes()
    assert previous.count(OLD_GATE) == previous.count(OLD_LAYOUT) == 1
    assert candidate.count(gate) == candidate.count(layout) == 1
    assert candidate.replace(layout, OLD_LAYOUT, 1).replace(gate, OLD_GATE, 1) == previous
    assert b'iqs_bool_code:u64 = const() {"value":1}' in gate
    assert b'bool.and(iqs_owned_dtype,iqs_op)' in gate
    assert all(fn in layout for fn in (b'"dist_dense_layout"', b'"is_contiguous"',
                                       b'"pointwise_channels_last"', b'"pointwise_write_order"'))
    names = re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", candidate)
    assert len(names) == len(set(names)) == 860
    assert re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", previous) == names
    prior = (HERE / "i64-square-source-review.json").read_bytes()
    prior_record = json.loads(prior)
    assert prior_record["source_sha256"] == PREVIOUS
    assert prior_record["status"] == "PASS_SOURCE_REVIEW"
    result = {
        "schema": "heptatorch.bool-square-source-review.v1", "status": "PASS_SOURCE_REVIEW",
        "source_sha256": SOURCE, "predecessor_source_sha256": PREVIOUS,
        "parent_source_sha256": prior_record["parent_source_sha256"],
        "expected_native_sha256": IMAGE, "function_count": len(names),
        "predecessor_byte_inverse_verified": True, "native_execution_performed_here": False,
        "gate_sha256": sha(gate), "layout_sha256": sha(layout), "predecessor_review_sha256": sha(prior),
        "project_sha256": sha((HERE / "project.py").read_bytes()),
        "qualifier_sha256": sha((HERE / "qualify.py").read_bytes()), "canonical_credit": False,
    }
    with a.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
