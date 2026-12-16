#!/usr/bin/env python3
"""Add real direct-leaf layout handling after the complete frozen acquire2440 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = CURRENT.parents[1]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT_FUNCTIONS = 2440
FUNCTIONS = 2461
PARENT_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
CHANGED = tuple([
    "tt60011_legacy_leaf",
    "tt60011_identity",
    "tt60011_direct_leaf",
    "tt60011_backward",
    "tt60011_command217",
    "tt60011_command221",
    "tb220_private_gradient",
    "u1542_rankn_adview_admit",
    "u1542_rankn_adview_or_original_descriptor_valid"
])
ADDED = tuple([
    "tdl60011_layout_bounds",
    "tdl60011_dense",
    "tdl60011_same_layout",
    "tdl60011_layout_obeys",
    "tdl60011_contains",
    "tdl60011_descriptor_valid",
    "tdl60011_copy_dense",
    "tdl60011_prepare_direct",
    "tdl60011_first_valid",
    "tdl60011_leaf_valid",
    "tdl60011_chain_leaf",
    "tdl60011_source_leaf",
    "tdl60011_leaf_lookup",
    "tdl60011_grad_valid",
    "tdl60011_gradient_valid",
    "tdl60011_gradient_lookup",
    "tdl60011_drop_gradient",
    "tdl60011_retained_publish",
    "tdl60011_publish_gradient",
    "tdl60011_get_grad",
    "tdl60011_output_like"
])
AUTHORED = tuple([
    "tdl60011_layout_bounds",
    "tdl60011_dense",
    "tdl60011_same_layout",
    "tdl60011_layout_obeys",
    "tdl60011_contains",
    "tdl60011_descriptor_valid",
    "tdl60011_copy_dense",
    "tdl60011_prepare_direct",
    "tdl60011_first_valid"
])
CLONED = tuple([
    "tdl60011_leaf_valid",
    "tdl60011_chain_leaf",
    "tdl60011_source_leaf",
    "tdl60011_leaf_lookup",
    "tdl60011_grad_valid",
    "tdl60011_gradient_valid",
    "tdl60011_gradient_lookup",
    "tdl60011_drop_gradient",
    "tdl60011_retained_publish",
    "tdl60011_publish_gradient",
    "tdl60011_get_grad",
    "tdl60011_output_like"
])
FRAGMENTS = {
    "kernels.hepta": {
        "bytes": 44353,
        "sha256": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95"
    },
    "changes.hepta": {
        "bytes": 43686,
        "sha256": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57"
    },
    "source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    }
}
MODULES = {
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py": {
        "bytes": 20844,
        "sha256": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303"
    },
    "tools/current_runtime/typed_triangle60011_v2/kernels.hepta": {
        "bytes": 37456,
        "sha256": "6fb91b8175bceb14fd15651678d20f1d63d74409c4e95d7d625823d4bd356f7e"
    },
    "tools/current_runtime/typed_triangle60011_v2/gateways.hepta": {
        "bytes": 4624,
        "sha256": "f998d173d7f1aa8cacedd9a998bd30c32beb42edf5a684225ac68bdd91a94982"
    },
    "tools/current_runtime/typed_triangle60011_v2/source-edits.json": {
        "bytes": 11710,
        "sha256": "2a5f2781c68083a5a1299a4505ad4d6cb1bb75dc78d201fec6676a47af26bb2a"
    },
    "tools/current_runtime/typed_triangle60011_direct_v1/changes.hepta": {
        "bytes": 34762,
        "sha256": "9c21f609e57f2f2384db0c3ea285927ac342dab2bb2939199fa72d4f9b0548a4"
    },
    "tools/current_runtime/typed_triangle60011_direct_v1/patch.py": {
        "bytes": 18580,
        "sha256": "f90459b793fb3c97d4a6616b39e136e81c7ae0dcd446bd44a8a68ec3a1551d5a"
    },
    "tools/current_runtime/typed_triangle60011_direct_v1/source-edits.json": {
        "bytes": 10865,
        "sha256": "1210d86b42dbee195a64441e14db3b4059f29ef7a4e69070197e64be0e0e1a8b"
    },
    "tools/current_runtime/typed_backward_chain_v1/kernels.hepta": {
        "bytes": 36962,
        "sha256": "545cebfb6ed342ed4f4b0216f79a4d376031c1ee47689cd227c15998b8c87c4a"
    },
    "tools/current_runtime/typed_backward_leaf_v1/kernels.hepta": {
        "bytes": 30966,
        "sha256": "358e6534cab37d1d4a5eedf8c8f64e673a96d6af79c477b0d8df94111e844a1a"
    },
    "tools/current_runtime/typed_empty_backward_v1/changes.hepta": {
        "bytes": 18193,
        "sha256": "7da82ec883ac214ddf166cab49994df33e3a391761d143d7d64b7b1253b5428a"
    },
    "tools/current_runtime/typed_empty_backward_v1/kernels.hepta": {
        "bytes": 14985,
        "sha256": "af685155c27d23927321922fbc6796a5070ea465248383fc484a2ed187215fed"
    },
    "tools/current_runtime/typed_empty_backward_v1/derive.py": {
        "bytes": 8146,
        "sha256": "1261ba334427f9b62320f0b3acce5a673d5508e459b04728f401541b3a6b6a75"
    },
    "tools/current_runtime/rankn_adview_common_v1/original1542/rankn_adview_drop_tensor.hepta": {
        "bytes": 1335,
        "sha256": "2de860084183629a4fd73887507d37eec848dd37c614fddfa4ccbbddc31f3527"
    },
    "tools/current_runtime/dual_autograd_v1/compose.py": {
        "bytes": 12855,
        "sha256": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3"
    },
    "tools/current_runtime/typed_owned_sgd_v1/compose.py": {
        "bytes": 8651,
        "sha256": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
    },
    "tools/current_runtime/rankn_roll_actual_v1/compose.py": {
        "bytes": 9006,
        "sha256": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/tensor_unified_leaf_where1524_v1/runtime-inactive.hepta": {
        "bytes": 4991576,
        "sha256": "9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"
    }
}
PRESERVED = tuple([
    "entry",
    "state_header",
    "init_state",
    "clone_state",
    "object_size",
    "storage_capacity",
    "so_state_size",
    "so_state_migrate",
    "so_extent_release",
    "alloc",
    "private_hold",
    "record",
    "to_view_root_retain",
    "to_view_base_release",
    "to_view_base_node",
    "graph_release_edge",
    "graph_collect",
    "graph_collect_since",
    "tensor_row_release",
    "dtype_original_graph_node_release",
    "tb221_graph_node_release_ordered",
    "u1542_rankn_adview_base_valid",
    "tosgd_unbound_layout",
    "tb220_bound_base_layout",
    "tb220_bound_base_valid",
    "tb220_grad_valid",
    "tb220_shape_matches",
    "gradient_binding",
    "gradient_unbind",
    "gradient_reference_retain",
    "gradient_reference_release",
    "dtype_original_gradient_audit",
    "tb220_get_grad",
    "tb220_clear_grad",
    "tb220_drop_gradient",
    "tb220_backward",
    "tb221_backward",
    "tb221_leaf_valid",
    "tb221_contiguous",
    "tb221_source_leaf",
    "tb221_chain_leaf",
    "tb221_metadata",
    "tb221_create",
    "tb221_alias_from_wire",
    "cross217220_leaf_contract",
    "cross217220_source_leaf",
    "cross217220_chain_leaf",
    "tad218_chain_leaf",
    "tad218_chain_current",
    "u1555_rankn_typed_view_vjp_fill",
    "u1555_rankn_typed_view_vjp_output",
    "tb_ieee_accumulation_pass",
    "tb_ieee_seed_readable",
    "rankn_half_arithmetic_inner_extent",
    "rankn_half_arithmetic_value",
    "rankn_half_arithmetic_priority",
    "te_output",
    "bump_version",
    "version_can_bump",
    "rankn_triangle60010_tensor",
    "rankn_triangle60010_fill",
    "rankn_triangle60010_mask",
    "rankn_make_descriptor",
    "rankn_checked_linear_offset",
    "typed_load",
    "typed_store",
    "tt60011_local",
    "tt60011_tensor",
    "tt60011_vjp",
    "tt60011_leaf",
    "tt60011_admit",
    "tt60011_forward_command",
    "tt60011_lookup",
    "tt60011_drop_tensor",
    "tt60011_publish",
    "tt60011_retained_publish",
    "tb221_command",
    "typed_autograd217_command",
    "tad218_command",
    "tb220_command",
    "cross217220_command",
    "triangle60011_command",
    "f32_public_ad_v2_command",
    "command",
    "tosgd_parameter_valid",
    "tosgd_occurrence",
    "tosgd_step",
    "tosgd_zero_values",
    "tosgd_zero_none"
])


def need(ok, reason):
    if not ok:
        raise ValueError("typed direct-leaf layout source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "every source byte and identity remains stable during read")
    return raw


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[k] == v for k, v in expected.items()),
             "fixed complete source: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "one identity per complete input")
        return raw
    return inputs, capture


def load(path, label, capture):
    path = Path(path).resolve(strict=True)
    raw = capture(path)
    spec = importlib.util.spec_from_file_location(label, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(read(path) == raw, "complete imported producer unchanged")
    return result


def replace(raw, before, after, count=1):
    need(type(before) is bytes and type(after) is bytes and before and after
         and before != after and type(count) is int and count > 0
         and raw.count(before) == count, "exact complete literal replacement census")
    return raw.replace(before, after)


def edited(raw, edits, inverse=False):
    for item in reversed(edits) if inverse else edits:
        need(set(item) == {"before", "after", "count"}, "explicit complete inverse item")
        before, after = item["before"].encode(), item["after"].encode()
        raw = replace(raw, after if inverse else before, before if inverse else after, item["count"])
    return raw


def rename(raw, old, new):
    return replace(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


def frozen_functions(raw, relative, parser, layouts):
    """Recover exact frozen bodies while retaining every original framing byte."""
    need(type(raw) is bytes and type(relative) is str and relative in layouts,
         "one declared whole frozen HIA input")
    declared = layouts[relative]
    fact = identity(raw)
    pin = MODULES["tools/current_runtime/" + relative]
    need(fact == declared["whole"] and all(fact[k] == v for k, v in pin.items()),
         "whole frozen input and original module identity: " + relative)
    if declared["mode"] == "strict_original_parser":
        need(set(declared) == {"mode", "whole", "functions", "canonical", "prefix", "suffix"},
             "complete strict-parser framing record")
        bodies = parser.functions(raw)
        canonical = b"".join(bodies.values())
        prefix, suffix = declared["prefix"].encode(), declared["suffix"].encode()
        need(prefix + canonical + suffix == raw,
             "complete original strict input including exact original header")
        framing_bytes = len(prefix) + len(suffix)
    else:
        need(declared["mode"] == "exact_frozen_ranges"
             and set(declared) == {"mode", "whole", "functions", "canonical",
                                  "function_ranges", "separators"}
             and type(declared["function_ranges"]) is list
             and type(declared["separators"]) is list
             and len(declared["function_ranges"]) == declared["functions"]
             and len(declared["separators"]) == declared["functions"] + 1,
             "complete fixed function ranges and every intervening byte")
        bodies, pieces, position, framing_bytes = {}, [], 0, 0
        for index, row in enumerate(declared["function_ranges"]):
            gap = declared["separators"][index]
            need(set(gap) == {"begin", "end", "text"}
                 and type(gap["begin"]) is int and type(gap["end"]) is int
                 and type(gap["text"]) is str
                 and gap["begin"] == position and gap["end"] == row["begin"]
                 and position <= gap["end"] <= len(raw),
                 "exact original framing interval")
            separator = gap["text"].encode()
            need(raw[position:gap["end"]] == separator
                 and len(separator) == gap["end"] - position,
                 "all original header, exports, external declarations or separators retained")
            pieces.append(separator)
            framing_bytes += len(separator)
            need(set(row) == {"name", "begin", "end", "bytes", "sha256"}
                 and type(row["name"]) is str and row["name"] not in bodies
                 and type(row["begin"]) is int and type(row["end"]) is int
                 and 0 <= row["begin"] < row["end"] <= len(raw)
                 and row["bytes"] == row["end"] - row["begin"],
                 "ordered complete frozen function interval")
            body = raw[row["begin"]:row["end"]]
            need(identity(body) == {key: row[key] for key in ("bytes", "sha256")},
                 "every byte of each complete frozen function")
            one = parser.functions(body)
            need(list(one) == [row["name"]] and one[row["name"]] == body,
                 "unchanged strict parser admits exactly one complete original function")
            bodies[row["name"]] = body
            pieces.append(body)
            position = row["end"]
        tail = declared["separators"][-1]
        need(set(tail) == {"begin", "end", "text"}
             and type(tail["begin"]) is int and type(tail["end"]) is int
             and type(tail["text"]) is str
             and tail["begin"] == position and tail["end"] == len(raw)
             and raw[position:] == tail["text"].encode(),
             "complete final source extent and original suffix")
        pieces.append(tail["text"].encode())
        framing_bytes += len(pieces[-1])
        need(b"".join(pieces) == raw,
             "complete byte-for-byte frozen input inverse with no skipped source bytes")
        canonical = b"".join(bodies.values())
        need(parser.functions(canonical) == bodies,
             "original strict parser admits the complete ordered canonical function stream")
    need(len(bodies) == declared["functions"]
         and identity(canonical) == declared["canonical"]
         and len(canonical) + framing_bytes == len(raw),
         "every complete original function and exact source-framing census")
    return bodies, dict(mode=declared["mode"], whole=fact,
        functions=len(bodies), canonical=identity(canonical), framing_bytes=framing_bytes,
        whole_source_inverse=True, original_strict_parser_unchanged=True,
        all_original_function_bytes_unchanged=True)


def fixed_originals(raws, parser, framed):
    """Recover whole actual borrowed bodies from complete pinned original producers."""
    bodies = dict(framed["typed_backward_leaf_v1/kernels.hepta"])
    bodies.update(framed["typed_backward_chain_v1/kernels.hepta"])
    bodies.update(framed["typed_empty_backward_v1/changes.hepta"])
    bodies.update(framed["typed_triangle60011_v2/kernels.hepta"])
    bodies.update(framed["typed_triangle60011_v2/gateways.hepta"])
    bodies.update(framed["typed_triangle60011_direct_v1/changes.hepta"])
    prior_ledger = json.loads(raws["typed_triangle60011_v2/source-edits.json"])
    for target in ("tt60011_command217", "tt60011_command221"):
        rows = [row for row in prior_ledger["complete_parent_clones"] if row["destination"] == target]
        need(len(rows) == 1, "one complete original version3 command derivation")
        row = rows[0]
        original = bodies[row["original"]]
        need(identity(original) == row["exact_original"], "whole actual original221 command")
        current = edited(rename(original, row["original"], target), row["edits"])
        inverse = rename(edited(current, row["edits"], True), target, row["original"])
        need(inverse == original and identity(current) == row["exact_derived"],
             "complete fixed original version3 command inverse")
        bodies[target] = current

    base = framed["tensor_unified_leaf_where1524_v1/runtime-inactive.hepta"]
    need(len(base) == 1524, "all frozen original1524 functions present")
    retained = rename(base["retained_publish_original"], "retained_publish_original", "tb220_retained_publish")
    retained = replace(retained, b'"function":"valid"', b'"function":"tb220_gradient_valid"')
    publish = rename(base["publish_tensor"], "publish_tensor", "tb220_publish_gradient")
    publish = replace(publish, b'"function":"valid"', b'"function":"tb220_gradient_valid"')
    publish = replace(publish, b'"function":"retained_publish_original"', b'"function":"tb220_retained_publish"')
    need(rename(replace(retained, b'"function":"tb220_gradient_valid"', b'"function":"valid"'),
                "tb220_retained_publish", "retained_publish_original") == base["retained_publish_original"],
         "whole original public reference encoding and idempotent publication retained")
    inverse_publish = replace(publish, b'"function":"tb220_retained_publish"', b'"function":"retained_publish_original"')
    inverse_publish = replace(inverse_publish, b'"function":"tb220_gradient_valid"', b'"function":"valid"')
    need(rename(inverse_publish, "tb220_publish_gradient", "publish_tensor") == base["publish_tensor"],
         "whole original publication and public lifetime inverse")
    bodies["tb220_retained_publish"], bodies["tb220_publish_gradient"] = retained, publish

    drop = raws["rankn_adview_common_v1/original1542/rankn_adview_drop_tensor.hepta"]
    current_drop = rename(drop, "rankn_adview_drop_tensor", "tb220_drop_gradient")
    current_drop = replace(current_drop, b'"function":"rankn_adview_lookup"', b'"function":"tb220_gradient_lookup"')
    need(rename(replace(current_drop, b'"function":"tb220_gradient_lookup"', b'"function":"rankn_adview_lookup"'),
                "tb220_drop_gradient", "rankn_adview_drop_tensor") == drop,
         "whole original public-count decrement and final graph collection retained")
    bodies["tb220_drop_gradient"] = current_drop

    empty = framed["typed_empty_backward_v1/kernels.hepta"]["te_empty_output"]
    expanded = (b'  te_zero:u64 = const() {"value":0}\n'
                b'  te_is_zero:bool = compare.eq(av74,te_zero)\n'
                b'  te_factor:u64 = select(te_is_zero,av67,av74)\n'
                b'  av75:u64 = int.mul.wrap(av66,te_factor)\n')
    plain = b"  av75:u64 = int.mul.wrap(av66,av74)\n"
    need(raws["typed_empty_backward_v1/derive.py"].count(plain.rstrip(b"\n")) == 1,
         "fixed whole empty-output derivation retains one original multiplication")
    output = rename(replace(empty, expanded, plain), "te_empty_output", "u1555_rankn_typed_view_vjp_output")
    need(rename(replace(output, plain, expanded), "u1555_rankn_typed_view_vjp_output", "te_empty_output") == empty,
         "entire actual output producer, including u1524 copy-helper namespace, recovered")
    bodies["u1555_rankn_typed_view_vjp_output"] = output
    return bodies


def prepare():
    inputs, capture = capturing()
    raws = {}
    for path, pin in MODULES.items():
        raw = capture(ROOT / path, pin)
        prefix = "tools/current_runtime/"
        need(path.startswith(prefix), "native complete source ancestry location")
        raws[path[len(prefix):]] = raw
    parser = load(CURRENT / "dual_autograd_v1/compose.py", "tdl_complete_native_parser", capture)
    ssa = load(CURRENT / "typed_owned_sgd_v1/compose.py", "tdl_complete_native_ssa", capture)
    audit = load(CURRENT / "rankn_roll_actual_v1/compose.py", "tdl_complete_native_calls", capture)
    need({p.name for p in HERE.glob("*.hepta")} == {"kernels.hepta", "changes.hepta"},
         "complete two-file native source census")
    fragments = {name: capture(HERE / name, pin) for name, pin in FRAGMENTS.items()}
    additions = parser.functions(fragments["kernels.hepta"])
    changed = parser.functions(fragments["changes.hepta"])
    ledger = json.loads(fragments["source-edits.json"])
    need(fragments["kernels.hepta"] == b"".join(additions.values())
         and fragments["changes.hepta"] == b"".join(changed.values())
         and tuple(additions) == ADDED and tuple(changed) == CHANGED
         and len(additions) == 21 and len(changed) == 9,
         "all21 complete additions and exactly9 complete replacements without omitted bytes")
    need(ledger["schema"] == "heptatorch.typed-triangle60011-direct-layout.source-edits.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS and ledger["functions"] == FUNCTIONS
         and ledger["parent_source_sha256"] == PARENT_SHA
         and ledger["changed_functions"] == list(CHANGED) and ledger["added_functions"] == list(ADDED)
         and ledger["authored_functions"] == list(AUTHORED) and ledger["cloned_functions"] == list(CLONED)
         and ledger["native_sources"] == {k: FRAGMENTS[k] for k in ("kernels.hepta", "changes.hepta")}
         and ledger["preserved_complete_functions"] == list(PRESERVED),
         "fixed complete native source roster, scopes and whole parent identity")
    parent_path = "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py"
    need(ledger["required_complete_parent_constructor"] == dict(path=parent_path, **MODULES[parent_path]),
         "complete fixed acquire2440 constructor identity")
    framing = ledger["complete_frozen_HIA_source_framing"]
    parser_path = "tools/current_runtime/dual_autograd_v1/compose.py"
    need(framing["schema"] == "heptatorch.typed-direct-layout.frozen-source-framing.v1"
         and framing["complete_pinned_inputs"] == len(raws) == 19
         and framing["HIA_inputs"] == 11 and framing["other_complete_inputs"] == 8
         and framing["exact_frozen_range_inputs"] == 4
         and framing["original_strict_parser"] == dict(path=parser_path, **MODULES[parser_path])
         and framing["original_strict_aggregate_parser_unchanged"] is True
         and framing["original_function_bytes_changed"] is False
         and set(framing["sources"]) == {name for name in raws if name.endswith(".hepta")},
         "all19 complete inputs and all11 exact frozen HIA source layouts")
    framed, framing_proofs = {}, {}
    for relative, layout in framing["sources"].items():
        framed[relative], framing_proofs[relative] = frozen_functions(
            raws[relative], relative, parser, framing["sources"])
    need(sum(row["mode"] == "exact_frozen_ranges" for row in framing_proofs.values()) == 4
         and sum(row["mode"] == "strict_original_parser" for row in framing_proofs.values()) == 7,
         "four explicit frozen fragment layouts and seven unchanged strict-parser inputs")
    framing_proof = dict(schema=framing["schema"],
        complete_pinned_inputs=19, HIA_inputs=11, other_complete_inputs=8,
        exact_frozen_range_inputs=4, strict_original_parser_inputs=7,
        original_strict_parser=framing["original_strict_parser"], sources=framing_proofs,
        whole_source_inverses=True, original_strict_aggregate_parser_unchanged=True,
        original_function_bytes_changed=False)
    originals = fixed_originals(raws, parser, framed)
    inverse_proofs, clone_proofs = {}, {}
    need([row["name"] for row in ledger["complete_function_inverses"]] == list(CHANGED),
         "each changed body has one ordered whole-source inverse")
    for row in ledger["complete_function_inverses"]:
        name = row["name"]
        original, derived = originals[name], changed[name]
        need(row["whole_inverse"] and identity(original) == row["before"] and identity(derived) == row["after"],
             "whole exact predecessor/replacement identities: " + name)
        need(edited(original, row["edits"]) == derived and edited(derived, row["edits"], True) == original
             and parser.abi(original) == parser.abi(derived),
             "every changed function fully recovers its original bytes and ABI: " + name)
        inverse_proofs[name] = dict(before=identity(original), after=identity(derived),
                                   explicit_edits=len(row["edits"]), whole_inverse=True)
    need([row["destination"] for row in ledger["complete_parent_clones"]] == list(CLONED),
         "all12 complete borrowed functions have one inverse")
    for row in ledger["complete_parent_clones"]:
        original, derived = originals[row["original"]], additions[row["destination"]]
        need(row["whole_inverse"] and identity(original) == row["original_identity"]
             and identity(derived) == row["derived_identity"]
             and edited(original, row["edits"]) == derived
             and edited(derived, row["edits"], True) == original
             and parser.abi(original) == parser.abi(derived),
             "every complete borrowed function is recovered exactly: " + row["destination"])
        clone_proofs[row["destination"]] = dict(original=row["original"], before=identity(original),
            after=identity(derived), explicit_edits=len(row["edits"]), whole_inverse=True)
    need(ledger["authored_bodies"] == {name: identity(additions[name]) for name in AUTHORED},
         "every entire newly authored native helper")
    for name, body in {**changed, **additions}.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16
             and all(not sig or len(sig.split(b",")) <= 16
                     for sig in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)),
             "complete callable and block argument bound")

    old_backward, new_backward = originals["tt60011_backward"], changed["tt60011_backward"]
    boundaries = (
        ("complete_original_user_view_first_binding",
         old_backward.index(b"block first(lg0"), old_backward.index(b"block ok68(")),
        ("complete_original_gradient_retain_and_binding",
         old_backward.index(b"block ok68("), old_backward.index(b"block accumulate(")),
        ("complete_original_accumulation_and_error_tail",
         old_backward.index(b"block accumulate("), len(old_backward)),
    )
    regions = []
    for name, begin, end in boundaries:
        body = old_backward[begin:end]
        need(new_backward.count(body) == 1, "entire original backward region unchanged: " + name)
        regions.append(dict(name=name, **identity(body)))
    need(regions == ledger["preserved_original_backward_regions"],
         "all original user-view Version1, reference/binding and IEEE accumulation bytes retained")
    contract = ledger["contract"]
    need(contract["leaf_enable_opcode"] == 202 and contract["leaf_enable_version"] == 1
         and contract["forward_opcode"] == 60011 and contract["forward_version"] == 2
         and contract["backward_opcodes"] == [217, 221] and contract["backward_version"] == 3
         and contract["dtypes"] == [5, 6] and contract["rank_domain"] == [5, 64]
         and contract["nonzero_logical_elements"] == [1, 262144]
         and contract["max_triangle_depth"] == 64
         and contract["new_public_noncontiguous_as_strided_views"] is False
         and contract["gradient_version_reset"] is False
         and contract["synthetic_tensor_identity"] is False
         and contract["old_global_tb220_grad_valid_unchanged"] is True
         and contract["old_optimizer_domain_unchanged"] is True,
         "explicit direct-only extension preserves public view and optimizer scope")
    need(ledger["actual_private_Torch_probe"]["run"] == 49719827201
         and ledger["actual_private_Torch_probe"]["graphs"] == 192
         and ledger["actual_private_Torch_probe"]["backwards"] == 1536
         and ledger["actual_private_Torch_probe"]["direct_first_gradient_versions"] == dict(
             contiguous_exact=0, contiguous_offset=0, dense_permuted=1, dense_permuted_offset=1,
             positive_holes=0, zero_row=0, zero_all=0, positive_overlap=0),
         "actual locked Torch layout observations are distinct from new native qualification")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    return inputs, capture, parser, ssa, audit, changed, additions, originals, ledger, inverse_proofs, clone_proofs, framing_proof


def check_sources():
    inputs, capture, parser, ssa, audit, changed, added, originals, ledger, inverse_proofs, clone_proofs, framing_proof = prepare()
    capture(HERE / "patch.py")
    return dict(schema="heptatorch.typed-triangle60011-direct-layout.source-preflight.v1",
        status="PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        changed_functions=list(CHANGED), added_functions=list(ADDED),
        complete_function_inverses=inverse_proofs, complete_parent_clones=clone_proofs,
        complete_frozen_HIA_source_framing=framing_proof,
        complete_original_backward_regions=ledger["preserved_original_backward_regions"],
        complete_inputs=inputs, contract=ledger["contract"], whole_final_parent_and_call_audit_executed=False,
        source_only=True, Python_source_preflight_executed=True,
        native_built=False, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def owner_support(before, after, raw, parser):
    ledger_raw = read(HERE / "source-edits.json")
    need(identity(ledger_raw) == FRAGMENTS["source-edits.json"],
         "complete fixed source-framing ledger for original Owner unit")
    layouts = json.loads(ledger_raw)["complete_frozen_HIA_source_framing"]["sources"]
    definitions, framing = frozen_functions(raw,
        "integrated_is_set_to1317_v1/owners.hepta", parser, layouts)
    imports = list(re.finditer(rb"^fn (\w+)\([^\n]* external\(\)$", raw, re.M))
    need(len(definitions) == 10 and len(imports) == 19,
         "all10 frozen Owner bodies and all19 real aggregate imports")
    imported = {}
    for match in imports:
        name = match[1].decode()
        declaration = match[0].replace(b" external()", b" entry(start)")
        need(name in before and after[name] == before[name]
             and parser.abi(declaration) == parser.abi(before[name]),
             "whole real Owner import body and ABI retained: " + name)
        imported[name] = identity(after[name])
    return dict(unit=identity(raw), definitions={name: identity(body) for name, body in definitions.items()},
                aggregate_imports=imported, complete_source_framing=framing,
                whole_transaction_unit_unchanged=True)


def apply(parent, whole_parent_identity):
    """Only a completely regenerated fixed acquire2440 source is an admitted parent."""
    need(type(parent) is bytes and type(whole_parent_identity) is dict
         and set(whole_parent_identity) == {"bytes", "sha256"}
         and type(whole_parent_identity["bytes"]) is int
         and whole_parent_identity["bytes"] > 0
         and whole_parent_identity["sha256"] == PARENT_SHA
         and identity(parent) == whole_parent_identity,
         "exact actual complete acquire2440 parent required")
    inputs, capture, parser, ssa, audit, changed, added, originals, ledger, inverse_proofs, clone_proofs, framing_proof = prepare()
    before = parser.functions(parent)
    need(len(before) == PARENT_FUNCTIONS and HEADER + b"".join(before.values()) == parent
         and not set(ADDED).intersection(before)
         and all(before[name] == originals[name] for name in CHANGED)
         and all(before[row["original"]] == originals[row["original"]]
                 for row in ledger["complete_parent_clones"]),
         "all exact2440 ordered parent functions, all9 original replacement bodies and all12 actual clone origins")
    after = {name: changed.get(name, body) for name, body in before.items()}
    after.update(added)
    candidate = HEADER + b"".join(after.values())
    need(len(after) == FUNCTIONS and parser.functions(candidate) == after
         and list(after) == list(before) + list(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(before[name] == after[name] for name in before if name not in CHANGED),
         "all2431 untouched complete parent bodies and the exact new2461 function population")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        restored[row["name"]] = edited(restored[row["name"]], row["edits"], True)
        need(restored[row["name"]] == before[row["name"]], "whole actual changed function inverse")
    for row in ledger["complete_parent_clones"]:
        need(edited(after[row["destination"]], row["edits"], True) == before[row["original"]],
             "actual new clone fully restores actual complete parent function")
    for name in ADDED:
        del restored[name]
    inverse = HEADER + b"".join(restored.values())
    need(inverse == parent and identity(inverse) == whole_parent_identity,
         "complete unchanged acquire2440 image recovered byte for byte in original order")
    retained = {}
    for name in PRESERVED:
        need(name in before and before[name] == after[name],
             "entire existing Owner, old public domain, numerical, optimizer or lifecycle function: " + name)
        retained[name] = identity(after[name])
    need(parser.external(before) == parser.external(after),
         "no new runtime, host arithmetic or external native dependency")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16, "full actual candidate callable arity")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    calls = audit.audit(after, audit.functions(rng))
    owners = owner_support(before, after,
        capture(CURRENT / "integrated_is_set_to1317_v1/owners.hepta"), parser)
    dependencies = {name: dict(before=identity(before[name]), after=identity(after[name]),
            same_body=before[name] == after[name], same_ABI=parser.abi(before[name]) == parser.abi(after[name]))
        for name in sorted({callee for function in CHANGED + ADDED
                            for callee in parser.direct(after[function]) if callee in before})}
    need(not any(set(parser.direct(body)) & {"ua_family", "tosgd_family"} for body in after.values())
         and not any(re.search(rb'const\(\) \{"value":4088\}', body) for body in after.values()),
         "full per-node source remains free of a session family selector")
    capture(HERE / "patch.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all original and new source inputs remain unchanged")
    proof = dict(schema="heptatorch.typed-triangle60011-direct-layout.source.v1",
        status="PASS_COMPLETE2461_DIRECT_LAYOUT_PARENT_AND_FUNCTION_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], parent=whole_parent_identity,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        complete_parent_generation_is_receiving_constructor_responsibility=True,
        required_complete_parent_constructor=ledger["required_complete_parent_constructor"],
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        complete_function_inverses=inverse_proofs, complete_parent_clones=clone_proofs,
        complete_frozen_HIA_source_framing=framing_proof,
        complete_original_backward_regions=ledger["preserved_original_backward_regions"],
        retained_complete_native_policies=retained, complete_Owner_support=owners,
        complete_native_call_audit=calls, complete_direct_dependencies=dependencies,
        complete_inputs=inputs, native_contract=ledger["contract"],
        actual_private_Torch_probe=ledger["actual_private_Torch_probe"],
        required_same_image_tests=dict(
            original_full_contiguous_typed3104_populations=True,
            original_noncontiguous_refusals_explicitly_migrated_to_new_domain_successes=True,
            fresh_noncontiguous_direct_layout_gradient_Versions_and_values=True,
            complete_original_user_view_domains_and_Versions=True,
            original_shared_leaf_both_engine_orders_and_clear_rebind=True,
            real_retained_old_gradient_after_clear_and_root_release=True,
            explicit_new_noncontiguous_public_view_atomic_refusals=True,
            all_strides_offsets_Storage_and_Version_physical_Owner_replay=True,
            unchanged_original_resource_limits_and_complete_error_rollback=True),
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_numerical_or_resource_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    need(__debug__, "all native source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true", required=True)
    parser.parse_args()
    proof = check_sources()
    print(json.dumps({k: proof[k] for k in
        ("status", "functions", "parent_functions", "changed_functions", "added_functions",
         "source_only", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
