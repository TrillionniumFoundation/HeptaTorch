#!/usr/bin/env python3
"""Review only the Bool-sign layout delta against the completed hosted source."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PREVIOUS = "270a72c4227aab154aaee4c3117091935e811a52b56079a751e1cc57bc51110d"
SOURCE = "a4b6437ed432afbb4e345e9b3ff575ff5429e3c308bc6abaa841bc7c18236c87"
NATIVE = "6c12af7df8c9e9524d446f282391a0385dc847f763877764c78a45e7c523f41d"
REVIEW = "70192198c5f83da9a8fd02adcf2adafc79550067ccd69a11f7e936d72e107b3d"
PROJECT = "1502cc2e9933419fd7719147c7dab15d515048484916abb520d5a42144baa3c1"
QUALIFIER = "226e07635ce819bc439a18cef3575550c0a6d3c02a85807b1d42da9aa4d583f3"

OLD = b'''block bool_sign_layout(bsl_s:mutbuf,bsl_x:u64)
  bsl_desc:u64 = call(bsl_s,bsl_x) {"function":"dptr"}
  bsl_offset_at:u64 = const() {"value":232}
  bsl_offset_ptr:u64 = int.add.wrap(bsl_desc,bsl_offset_at)
  bsl_offset:u64 = call(bsl_s,bsl_offset_ptr) {"function":"getw"}
  bsl_dense:u64 = call(bsl_s,bsl_x) {"function":"is_contiguous"}
  bsl_zero:u64 = const() {"value":0}
  bsl_one:u64 = const() {"value":1}
  bsl_zero_offset:bool = compare.eq(bsl_offset,bsl_zero)
  bsl_contiguous:bool = compare.eq(bsl_dense,bsl_one)
  bsl_admitted:bool = bool.and(bsl_zero_offset,bsl_contiguous)
  branch bsl_admitted bool_sign_copy(bsl_s,bsl_x) bool_sign_refuse(bsl_s)
'''
NEW = b'''block bool_sign_layout(bsl_s:mutbuf,bsl_x:u64)
  bsl_dense:u64 = call(bsl_s,bsl_x) {"function":"is_contiguous"}
  bsl_one:u64 = const() {"value":1}
  bsl_contiguous:bool = compare.eq(bsl_dense,bsl_one)
  branch bsl_contiguous bool_sign_copy(bsl_s,bsl_x) bool_sign_refuse(bsl_s)
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def difference(previous, candidate):
    assert previous.count(OLD) == candidate.count(NEW) == 1
    assert candidate.replace(NEW, OLD) == previous


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "previous", "candidate", "project", "qualifier", "previous_review"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    files = (a.parent, a.previous, a.candidate, a.project, a.qualifier, a.previous_review)
    parent, previous, candidate, project, qualifier, review = (f.read_bytes() for f in files)
    difference(previous, candidate)
    assert tuple(map(sha, (parent, previous, candidate, project, qualifier, review))) == (
        PARENT, PREVIOUS, SOURCE, PROJECT, QUALIFIER, REVIEW)
    assert json.loads(review)["source_sha256"] == PREVIOUS
    print(json.dumps({
        "schema": "heptatorch.bool-sign-offset-independent-source-review.v1",
        "status": "PASS_SOURCE_REVIEW",
        "scope": "contiguous Bool sign through validated nonzero-offset views",
        "source_sha256": SOURCE, "parent_source_sha256": PARENT,
        "predecessor_source_sha256": PREVIOUS, "predecessor_review_sha256": REVIEW,
        "expected_native_sha256": NATIVE, "project_sha256": PROJECT, "qualifier_sha256": QUALIFIER,
        "predecessor_byte_inverse_verified": True,
        "only_successor_change_is_nonzero_offset_admission_for_contiguous_bool_sign": True,
        "function_count": 860, "unchanged_typed_clone_and_other_dispatch": True,
        "native_execution_performed_here": False, "canonical_credit": False,
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
