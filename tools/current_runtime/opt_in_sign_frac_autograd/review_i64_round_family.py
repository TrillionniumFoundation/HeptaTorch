#!/usr/bin/env python3
"""Verify the Int64 rounding dispatch against the exact Bool square source."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDGE = b"  branch uc_isprod unified_prod(uc_si,uc_xi) unified_extrema(uc_si,uc_oi,uc_xi,uc_di)\n"
PREVIOUS = "1982e0bb372744940a0a5ea8475a628c9f96d811ee0a484b2818f63e371f9fb7"
SOURCE = "860f17836f8b54522a7f0c5a1677f77998c5bc102b48994241acfaccdc0b68a6"
IMAGE = "7ab7286bb557f281e7cd9bf4c81039e5e6abc3f3f6f6143a4917dc4ec89dba30"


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
    blocks = (HERE / "i64_round_family.hepta").read_bytes()
    assert previous.count(EDGE) == candidate.count(blocks) == 1
    assert candidate.replace(blocks, EDGE, 1) == previous
    assert b'irf_i64:u64 = const() {"value":2}' in blocks
    assert b'irf_low:u64 = const() {"value":19}' in blocks
    assert b'irf_high:u64 = const() {"value":21}' in blocks
    assert b'bool.and(irf_type,irf_range)' in blocks
    assert b'{"function":"opt_in_round_rne"}' in blocks
    for name in (b"opt_in_round_rne", b"opt_in_round_rne_word", b"integer_pointwise_layout"):
        pat = rb"(?ms)^fn " + name + rb"\(.*?^end\n"
        assert re.search(pat, previous)[0] == re.search(pat, candidate)[0]
    names = re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", candidate)
    assert len(names) == len(set(names)) == 860
    assert re.findall(rb"(?m)^fn ([A-Za-z0-9_]+)\(", previous) == names
    prior = (HERE / "bool-square-source-review.json").read_bytes()
    prior_record = json.loads(prior)
    assert prior_record["source_sha256"] == PREVIOUS
    assert prior_record["status"] == "PASS_SOURCE_REVIEW"
    result = {
        "schema": "heptatorch.i64-round-family-source-review.v1", "status": "PASS_SOURCE_REVIEW",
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
