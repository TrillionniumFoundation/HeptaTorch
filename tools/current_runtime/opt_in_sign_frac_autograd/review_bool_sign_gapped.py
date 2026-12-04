#!/usr/bin/env python3
"""Check Bool sign layout admission beyond dense permutation on #132."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PARENT = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PINS = ('56a7f55165746dc0a6ff4e1dcbb17ed7901386b4c7bf8f83fac414a0517458ac', '7cf02074a543bcab91fb190f79397b4a17393b9fffd8a67f9e9aa449b38be02d', '36aba8abec4df6798d8aaa0fc1b4ef8ad8fb81328500d1d1fe6a74ecd488aa5a', '2838f5f4a6e6f8d0b3b1a6b7c6a160e4d11edee7edcfb0b1e2bbf990c09b4e3f', 'ed4aa62f351b6e098fa57e0b46f18c1a7f947174e55a29b100a60c0c01241aa5', 'c65994c95d4455ecb0515270f10a3f0e97638cf9e7bb58717e3af13044d021d0')
OLD = b'block bool_sign_rank(bsrk_s:mutbuf,bsrk_x:u64)\n  bsrk_p:u64 = call(bsrk_s,bsrk_x) {"function":"dptr"}\n  bsrk_rank:u64 = call(bsrk_s,bsrk_p) {"function":"getw"}\n  bsrk_one:u64 = const() {"value":1}\n  bsrk_vector:bool = compare.eq(bsrk_rank,bsrk_one)\n  branch bsrk_vector bool_sign_copy(bsrk_s,bsrk_x) bool_sign_dense(bsrk_s,bsrk_x)\nblock bool_sign_dense(bsd_s:mutbuf,bsd_x:u64)\n  bsd_dense:u64 = call(bsd_s,bsd_x) {"function":"is_dense"}\n  bsd_one:u64 = const() {"value":1}\n  bsd_supported:bool = compare.eq(bsd_dense,bsd_one)\n  branch bsd_supported bool_sign_copy_dense(bsd_s,bsd_x) bool_sign_refuse(bsd_s)\n'
NEW = b'block bool_sign_rank(bsrk_s:mutbuf,bsrk_x:u64)\n  bsrk_p:u64 = call(bsrk_s,bsrk_x) {"function":"dptr"}\n  bsrk_rank:u64 = call(bsrk_s,bsrk_p) {"function":"getw"}\n  bsrk_one:u64 = const() {"value":1}\n  bsrk_vector:bool = compare.eq(bsrk_rank,bsrk_one)\n  bsrk_four:u64 = const() {"value":4}\n  bsrk_bounded:bool = compare.le(bsrk_rank,bsrk_four)\n  branch bsrk_vector bool_sign_copy(bsrk_s,bsrk_x) bool_sign_checked_layout(bsrk_s,bsrk_x,bsrk_bounded)\nblock bool_sign_checked_layout(bslm_s:mutbuf,bslm_x:u64,bslm_bounded:bool)\n  branch bslm_bounded bool_sign_copy_dense(bslm_s,bslm_x) bool_sign_refuse(bslm_s)\n'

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
        "schema": "heptatorch.bool-sign-gapped-source-review.v1",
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
