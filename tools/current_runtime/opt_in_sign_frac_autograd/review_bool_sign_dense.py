#!/usr/bin/env python3
"""Check the dense-permutation Bool sign delta from #131."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PARENT = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PINS = ('3bee58b7761cd7876c9c5287935b72d37643e74d940d972bcd5046f2070b0b86', '56a7f55165746dc0a6ff4e1dcbb17ed7901386b4c7bf8f83fac414a0517458ac', '065c1db5aab11e626890dc6cf9e7d3f1131d6c6f8579a149dddbc7d10d5e8a73', 'cd67b40028e12036bf87ccdeb8e022a22c28ff66456de29087ceff5950e2c8a0', 'd5b57c04294b974fbf680a6823802137d81fea5b8097de76b0f5746bbd4588c4', '70a28c40ac071ecb63b67a2fcb6d805342d8caaa140d57e5b4a9817f9fbd0d7c')
OLD = b'block bool_sign_rank(bsrk_s:mutbuf,bsrk_x:u64)\n  bsrk_p:u64 = call(bsrk_s,bsrk_x) {"function":"dptr"}\n  bsrk_rank:u64 = call(bsrk_s,bsrk_p) {"function":"getw"}\n  bsrk_one:u64 = const() {"value":1}\n  bsrk_vector:bool = compare.eq(bsrk_rank,bsrk_one)\n  branch bsrk_vector bool_sign_copy(bsrk_s,bsrk_x) bool_sign_refuse(bsrk_s)\n'
NEW = b'block bool_sign_rank(bsrk_s:mutbuf,bsrk_x:u64)\n  bsrk_p:u64 = call(bsrk_s,bsrk_x) {"function":"dptr"}\n  bsrk_rank:u64 = call(bsrk_s,bsrk_p) {"function":"getw"}\n  bsrk_one:u64 = const() {"value":1}\n  bsrk_vector:bool = compare.eq(bsrk_rank,bsrk_one)\n  branch bsrk_vector bool_sign_copy(bsrk_s,bsrk_x) bool_sign_dense(bsrk_s,bsrk_x)\nblock bool_sign_dense(bsd_s:mutbuf,bsd_x:u64)\n  bsd_dense:u64 = call(bsd_s,bsd_x) {"function":"is_dense"}\n  bsd_one:u64 = const() {"value":1}\n  bsd_supported:bool = compare.eq(bsd_dense,bsd_one)\n  branch bsd_supported bool_sign_copy_dense(bsd_s,bsd_x) bool_sign_refuse(bsd_s)\nblock bool_sign_copy_dense(bsd_copy_s:mutbuf,bsd_copy_x:u64)\n  bsd_y:u64 = call(bsd_copy_s,bsd_copy_x) {"function":"typed_clone"}\n  ret(bsd_y)\n'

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
        "schema": "heptatorch.bool-sign-dense-source-review.v1",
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
