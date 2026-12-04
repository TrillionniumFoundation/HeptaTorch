#!/usr/bin/env python3
"""Review the frozen Bool-sign source delta without importing its projector."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PREDECESSOR = "5fa0a4b40b0a3ea75c30c1b6bfb4e86e687286f95b494324e4fd9ee32e8ae268"
SOURCE = "270a72c4227aab154aaee4c3117091935e811a52b56079a751e1cc57bc51110d"
NATIVE = "ac05adb93a41f1ba5cd1db51e2a4d589956221e031cd8e8169164dd8295208a0"
HIST_REVIEW = "a5c4df6272d69b4dd23dc31abf8fa1f5ea124a46013094e9365b5a3d1d7041b2"
PROJECT = "0ebba55ae5e4ad9d2b384ba6d793167448f003a3a1897af838f0cad839d7b85b"
QUALIFIER = "4e7334730f7143c27b7460acafa1e6407d888bd910676baa6a9e8fc696711d7e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    items = {m[1].decode(): raw[m.start():raw.index(b"\nend\n", m.start()) + 5] for m in matches}
    assert len(items) == len(matches)
    return items


def compare(parent, previous, candidate):
    ps, hs, cs = map(functions, (parent, previous, candidate))
    assert len(ps) == 858 and len(hs) == len(cs) == 860 and list(hs) == list(cs)
    assert [name for name in hs if hs[name] != cs[name]] == ["unary"]
    added = sorted(cs.keys() - ps.keys())
    assert added == ["opt_in_frac_f32_backward", "opt_in_sign_f32_backward"]
    assert not ps.keys() - cs.keys()
    changed = sorted(name for name in ps if ps[name] != cs[name])
    assert changed == ["gradient_direct", "opt_in_round_f32", "opt_in_sign_f32",
                       "partial_apply_node", "to_original_incoming_describe", "unary"]
    assert ps["unary"] == hs["unary"]
    old = hs["unary"]
    new = cs["unary"]
    old_edge = b"  branch uc_integralu unified_integral(uc_su,uc_ou,uc_xu,uc_du) unified_float(uc_su,uc_ou,uc_xu,uc_du)\n"
    fence = b"block unified_integral("
    prefix, original_tail = old.split(old_edge)
    body, new_tail = new[len(prefix):].split(fence, 1)
    assert new.startswith(prefix) and fence + new_tail == original_tail
    # A single inserted region is the entire delta; no other source bytes move.
    assert candidate.count(new) == 1
    assert candidate.replace(new, old, 1) == previous
    assert body.count(b'{"function":"typed_clone"}') == 1
    assert body.count(b'{"function":"terror"}') == 1
    for term in (
        b'bool_sign_code:u64 = const() {"value":18}',
        b"bool_sign_selected:bool = bool.and(uc_boolu,bool_sign_op)",
        b"branch bool_sign_selected bool_sign_layout(uc_su,uc_xu) bool_sign_previous",
        b"branch bsp_integral unified_integral(bsp_s,bsp_o,bsp_x,bsp_dtype) unified_float(bsp_s,bsp_o,bsp_x,bsp_dtype)",
        b'bsl_dense:u64 = call(bsl_s,bsl_x) {"function":"is_contiguous"}',
        b'bsl_offset_at:u64 = const() {"value":232}',
        b"bsl_zero_offset:bool = compare.eq(bsl_offset,bsl_zero)",
        b"bsl_admitted:bool = bool.and(bsl_zero_offset,bsl_contiguous)",
        b"branch bsl_admitted bool_sign_copy(bsl_s,bsl_x) bool_sign_refuse(bsl_s)",
        b'bsr_code:u64 = const() {"value":7}',
    ):
        assert term in body
    assert ps["typed_clone"] == cs["typed_clone"]
    return changed, added, len(cs)


def review(parent, previous, candidate, project, qualifier, old_review):
    changed, added, count = compare(parent, previous, candidate)
    assert tuple(map(sha, (parent, previous, candidate, project, qualifier, old_review))) == (
        PARENT, PREDECESSOR, SOURCE, PROJECT, QUALIFIER, HIST_REVIEW)
    old = json.loads(old_review)
    assert old["status"] == "PASS_SOURCE_REVIEW" and old["source_sha256"] == PREDECESSOR
    return {
        "schema": "heptatorch.bool-sign-independent-source-review.v1",
        "status": "PASS_SOURCE_REVIEW",
        "scope": "frozen F32 sign/frac derivatives with contiguous zero-offset Bool sign forward",
        "source_sha256": SOURCE, "parent_source_sha256": PARENT,
        "predecessor_source_sha256": PREDECESSOR, "predecessor_review_sha256": HIST_REVIEW,
        "project_sha256": PROJECT, "qualifier_sha256": QUALIFIER, "expected_native_sha256": NATIVE,
        "function_count": count, "changed_functions": changed, "added_functions": added,
        "only_successor_change_to_predecessor_is_unary": True, "predecessor_byte_inverse_verified": True,
        "preserves_integral_whole_product_and_floating_dispatch": True,
        "native_execution_performed_here": False, "canonical_credit": False,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "previous", "candidate", "project", "qualifier", "old-review"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    files = (a.parent, a.previous, a.candidate, a.project, a.qualifier, getattr(a, "old-review"))
    print(json.dumps(review(*(f.read_bytes() for f in files)), indent=2, sort_keys=True))
