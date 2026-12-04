#!/usr/bin/env python3
"""Check the exact rank-one extension and preserve the #129 inverse review."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PARENT = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PINS = ('a4b6437ed432afbb4e345e9b3ff575ff5429e3c308bc6abaa841bc7c18236c87', '0f327a1f9bf1698e8a7b3cd86cb9c7a575255487c4a755ffafad4e8e22528bac', 'e392e754d15475b379312ec33860946819401cb4b509c5e97a4f21829c10736c', 'db563e63da27c2039b2ac1e8741b2cb621a40ec6b673b15c5c540227e80cbae0', 'c06eaa2986bd25bf0cd4b8dfdaf49cdba4be31baf25122d711795dc156f59824', 'ee9edac0507a1d676a5769bb20b2e6ab6144b16f5d7685e817f86b9ee8b5cd18')
OLD = b'block bool_sign_layout(bsl_s:mutbuf,bsl_x:u64)\n  bsl_dense:u64 = call(bsl_s,bsl_x) {"function":"is_contiguous"}\n  bsl_one:u64 = const() {"value":1}\n  bsl_contiguous:bool = compare.eq(bsl_dense,bsl_one)\n  branch bsl_contiguous bool_sign_copy(bsl_s,bsl_x) bool_sign_refuse(bsl_s)\n'
NEW = b'block bool_sign_layout(bsl_s:mutbuf,bsl_x:u64)\n  bsl_dense:u64 = call(bsl_s,bsl_x) {"function":"is_contiguous"}\n  bsl_one:u64 = const() {"value":1}\n  bsl_contiguous:bool = compare.eq(bsl_dense,bsl_one)\n  branch bsl_contiguous bool_sign_copy(bsl_s,bsl_x) bool_sign_rank(bsl_s,bsl_x)\nblock bool_sign_rank(bsrk_s:mutbuf,bsrk_x:u64)\n  bsrk_p:u64 = call(bsrk_s,bsrk_x) {"function":"dptr"}\n  bsrk_rank:u64 = call(bsrk_s,bsrk_p) {"function":"getw"}\n  bsrk_one:u64 = const() {"value":1}\n  bsrk_vector:bool = compare.eq(bsrk_rank,bsrk_one)\n  branch bsrk_vector bool_sign_copy(bsrk_s,bsrk_x) bool_sign_refuse(bsrk_s)\n'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "candidate", "project", "qualifier", "previous_review", "native"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    previous, candidate, project, qualifier, review, native = (
        getattr(args, name).read_bytes() for name in
        ("previous", "candidate", "project", "qualifier", "previous_review", "native")
    )
    assert tuple(map(sha, (previous, candidate, project, qualifier, review, native))) == PINS
    assert json.loads(review)["source_sha256"] == PINS[0]
    assert previous.count(OLD) == candidate.count(NEW) == 1
    assert candidate.replace(NEW, OLD, 1) == previous
    assert candidate.count(b"\nfn ") == 860
    print(json.dumps({
        "schema": "heptatorch.bool-sign-vector-source-review.v1",
        "status": "PASS_SOURCE_REVIEW",
        "parent_source_sha256": PARENT,
        "predecessor_source_sha256": PINS[0],
        "source_sha256": PINS[1],
        "project_sha256": PINS[2],
        "qualifier_sha256": PINS[3],
        "predecessor_review_sha256": PINS[4],
        "expected_native_sha256": PINS[5],
        "predecessor_byte_inverse_verified": True,
        "function_count": 860,
        "native_execution_performed_here": False,
        "canonical_credit": False,
    }, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
