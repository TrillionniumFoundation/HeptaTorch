#!/usr/bin/env python3
"""Check canonical Bool sign allocation and preserve the #130 inverse review."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PARENT = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PINS = ('0f327a1f9bf1698e8a7b3cd86cb9c7a575255487c4a755ffafad4e8e22528bac', '3bee58b7761cd7876c9c5287935b72d37643e74d940d972bcd5046f2070b0b86', 'b310b7a6df39c280acf6b08821580996de05a03e7e88b77d185d2e2c9665466b', 'b3bc654a0e66b0df9bea579d2a86ce10bb49e4fcfe399a66d863affa34a1945f', 'af927454242ee9efb6e2f8a625576c075fe67cf4575f143467e9c719a061cb80', 'deb13a0a8ba1f9f20d72b5b547ef0c31657239d4c18729b4d0c56526345a9b70')
OLD = b'block bool_sign_copy(bsc_s:mutbuf,bsc_x:u64)\n  bsc_y:u64 = call(bsc_s,bsc_x) {"function":"typed_clone"}\n  ret(bsc_y)\n'
NEW = b'block bool_sign_copy(bsc_s:mutbuf,bsc_x:u64)\n  bsc_p:u64 = call(bsc_s,bsc_x) {"function":"dptr"}\n  bsc_rank:u64 = call(bsc_s,bsc_p) {"function":"getw"}\n  bsc_shape_at:u64 = const() {"value":96}\n  bsc_shape:u64 = int.add.wrap(bsc_p,bsc_shape_at)\n  bsc_numel_at:u64 = const() {"value":8}\n  bsc_numel_addr:u64 = int.add.wrap(bsc_p,bsc_numel_at)\n  bsc_numel:u64 = call(bsc_s,bsc_numel_addr) {"function":"getw"}\n  bsc_zero:u64 = const() {"value":0}\n  bsc_one:u64 = const() {"value":1}\n  bsc_y:u64 = call(bsc_s,bsc_rank,bsc_shape,bsc_zero,bsc_one,bsc_one) {"function":"typed_descriptor"}\n  bsc_failed:bool = compare.eq(bsc_y,bsc_zero)\n  branch bsc_failed bool_sign_copy_done(bsc_zero) bool_sign_copy_loop(bsc_s,bsc_x,bsc_y,bsc_numel,bsc_zero)\nblock bool_sign_copy_loop(bcl_s:mutbuf,bcl_x:u64,bcl_y:u64,bcl_n:u64,bcl_i:u64)\n  bcl_more:bool = compare.lt(bcl_i,bcl_n)\n  branch bcl_more bool_sign_copy_value(bcl_s,bcl_x,bcl_y,bcl_n,bcl_i) bool_sign_copy_done(bcl_y)\nblock bool_sign_copy_value(bcv_s:mutbuf,bcv_x:u64,bcv_y:u64,bcv_n:u64,bcv_i:u64)\n  bcv_v:u64 = call(bcv_s,bcv_x,bcv_i) {"function":"tget"}\n  bcv_addr:u64 = call(bcv_s,bcv_y,bcv_i) {"function":"taddr"}\n  bcv_one:u64 = const() {"value":1}\n  bcv_stored:u64 = call(bcv_s,bcv_addr,bcv_one,bcv_v) {"function":"typed_store"}\n  bcv_next:u64 = int.add.wrap(bcv_i,bcv_one)\n  jump bool_sign_copy_loop(bcv_s,bcv_x,bcv_y,bcv_n,bcv_next)\nblock bool_sign_copy_done(bcd_y:u64)\n  ret(bcd_y)\n'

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
        "schema": "heptatorch.bool-sign-canonical-source-review.v1",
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
