#!/usr/bin/env python3
"""Complete rank-N complex fill admission without changing mutation mechanics.

The C32 plain tracked leaf now takes the existing bounded rank-N graph and
Owner validator before the existing full-address preflight. Complex64/128
rank-N cast outputs select native kind 43, while inline outputs retain kind
64162. Both routes retain no-grad, full graph, Owner, version and address
checks. No client code, aggregate ABI, source population or limits change.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

ASSEMBLER_SHA = "541110990f78ad847baea8279940e896c60b47cbe6caa5dc597c1f1175ca3e50"
PARENT_SHA = "028d4596ad5ff06bad1ca1aaeee69ac0f4f1ca0c469f560039cfae1848d8d3d1"


def replacement(body, before, after):
    a, b = before.encode(), after.encode()
    assert body.count(a) == 1, "unique complete edit: " + before
    at = body.index(a)
    result = body[:at] + b + body[at + len(a):]
    assert result[:at] + a + result[at + len(b):] == body
    return result


def native_edits(definitions):
    changes = {}

    def edit(name, before, after):
        changes[name] = replacement(changes.get(name, definitions[name]), before, after)

    # hf_typed is exactly {float16, bfloat16, complex32}. The enclosing gate
    # requires rank 5..64, requires_grad=1, no view, and native kind 0 or 43.
    # It then validates the complete graph (leaf=1, cast=2) and full Owner.
    edit("native_f32_nograd_fill_admit_v1",
         "  hf_half_leaf:bool = bool.and(hf_half,hf_leaf)\n",
         "  hf_half_leaf:bool = bool.and(hf_typed,hf_leaf)\n")

    # Selecting the kind by rank preserves all inline acceptance and rejects
    # cross-rank kind mismatches. The existing writer already uses generic
    # rank-N address validation for every lane before making any write.
    edit("complex_fill_v1",
         "  cc_copy:bool = compare.eq(cc_kind,cc_copy_kind)\n",
         "  cc_rankn_kind:u64 = const() {\"value\":43}\n"
         "  cc_rank_limit:u64 = const() {\"value\":64}\n"
         "  cc_bounded:bool = compare.le(cc_rank,cc_rank_limit)\n"
         "  cc_expected_kind:u64 = select(cc_inline,cc_copy_kind,cc_rankn_kind)\n"
         "  cc_copy:bool = compare.eq(cc_kind,cc_expected_kind)\n")
    edit("complex_fill_v1",
         "  cc_a:bool = bool.and(cc_typed,cc_inline)\n",
         "  cc_a:bool = bool.and(cc_typed,cc_bounded)\n")
    # Whole-Owner dtype audit must recognize the same validated high-rank
    # C32 leaf. It still calls the complete normalization graph; existing
    # half named views and all cast routes keep their original predicates.
    edit("native_half_cast_fill_audit_r47_v1",
         "  ht_half_node:bool = bool.and(ht_half,ht_leaf_view)\n",
         "  c32_fill_audit_previous:bool = bool.and(ht_half,ht_leaf_view)\n"
         "  c32_fill_audit_type:u64 = const() {\"value\":13}\n"
         "  c32_fill_audit_selected:bool = compare.eq(htd,c32_fill_audit_type)\n"
         "  c32_fill_audit_leaf:bool = bool.and(c32_fill_audit_selected,ht_leaf)\n"
         "  ht_half_node:bool = bool.or(c32_fill_audit_previous,c32_fill_audit_leaf)\n")
    assert set(changes) == {"native_f32_nograd_fill_admit_v1", "complex_fill_v1",
                            "native_half_cast_fill_audit_r47_v1"}
    return changes


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--assembler", required=True, type=Path)
    args, rest = parser.parse_known_args()
    raw = args.assembler.read_bytes()
    assert len(raw) == 17870 and hashlib.sha256(raw).hexdigest() == ASSEMBLER_SHA
    text = raw.decode()
    for before, after in (
        ('(4461, 44278, 211471), "exact source-v3"',
         '(4461, 44286, 211652), "exact immutable combined source-v3"'),
        ('"complex32_complete_native_routes_r47_v1"', '"complex_rankn_fill_r47_v1"'),
        ('"r47.complex32-native-integration.index.v3"', '"r47.complex-rankn-fill.index.v1"'),
        ('"exact seven function changes"', '"exact three complex fill admission and Owner audit changes"'),
        ('"PASS_C32_COMPLETE110_ROUTES_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY"',
         '"PASS_COMPLEX_RANKN_FILL_COMPLETE110_ORIGINAL64_14_SSA2047_DECLARATIONS_CFG_STRUCTURE_ONLY"'),
    ):
        assert text.count(before) == 1, before
        text = text.replace(before, after, 1)
    driver = types.ModuleType("complete_original_complex_rankn_fill_driver")
    driver.__file__ = str(args.assembler)
    exec(compile(text, str(args.assembler), "exec"), driver.__dict__)
    driver.PARENT_SHA = PARENT_SHA
    driver.native_edits = native_edits
    driver.client_edit = lambda value: (value, {"unchanged_tensor_client": True})
    sys.argv = [sys.argv[0]] + rest
    driver.main()
    output = Path(rest[rest.index("--output") + 1])
    generator = Path(__file__).read_bytes()
    binding = {
        "assembler": {"path": str(args.assembler), "bytes": len(raw), "sha256": ASSEMBLER_SHA},
        "generator": {"path": str(Path(__file__).absolute()), "bytes": len(generator),
                      "sha256": hashlib.sha256(generator).hexdigest()},
        "parent_index_sha256": PARENT_SHA,
        "original_failed_cases": [2874, 2875, 2876, 2877],
        "native_qualification": None,
    }
    with (output / "INTEGRATION_BINDING.json").open("x") as stream:
        json.dump(binding, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
