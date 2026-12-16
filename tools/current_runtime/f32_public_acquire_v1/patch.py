#!/usr/bin/env python3
"""Add one explicit owned-public-reference action after the whole final2440 image; keep all getters unchanged."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = HERE.parents[2]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT_FUNCTIONS = 2440
FUNCTIONS = 2440
CHANGED = ("f32_public_ad_v2_command",)
ADDED = ()
FRAGMENTS = {
    "changes.hepta": {
        "bytes": 15637,
        "sha256": "a361c797664d8f36d868d3212edcc703a7ad56f046ddf2edb982d0be58530e79"
    },
    "source-edits.json": {
        "bytes": 8944,
        "sha256": "95a15958ea1f0eb32cc9d5e6b5f5a366d5eb52539b67bd625ccdd89ee59b8061"
    }
}
MODULES = {
    "nested_options_int32_public_ad_typed_triangle_v1/compose.py": "bd3d5b23687a0af2dd7af3b947f4051931054087e68668f68ddad627d0589578",
    "f32_public_autograd_v2/kernels.hepta": "5cfc7d308901dc8994b9ffd868c2a310af779657e33fd91f164ef94a4ba1f42b",
    "f32_public_autograd_v2/dispatch.hepta": "01c42dc37e5f230f452b76cea3ba8a5c0df2b2d734cb165ab3c6ec94d0217687",
    "typed_triangle60011_v2/gateways.hepta": "f998d173d7f1aa8cacedd9a998bd30c32beb42edf5a684225ac68bdd91a94982",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
}
PRESERVED = [
    "command",
    "tt60011_previous_command",
    "f32_public_ad_v2_select",
    "f32_public_ad_v2_emit_response",
    "f32_public_ad_v2_previous_command",
    "gradient_get_public",
    "publish_tensor",
    "retained_publish_original",
    "native_softmin_protocol_public_count",
    "native_softmin_protocol_public_acquire",
    "drop_tensor",
    "finish_command",
    "public_node",
    "scalar_peek_public",
    "storage_capacity",
    "alloc",
    "clone_state",
    "so_state_migrate",
    "so_extent_release",
    "record",
    "to_view_root_retain",
    "to_view_base_release",
    "graph_release_edge",
    "graph_collect",
    "graph_collect_since",
    "tensor_row_release",
    "dtype_original_graph_node_release",
    "gradient_binding",
    "gradient_unbind",
    "gradient_reference_retain",
    "gradient_reference_release",
    "typed_autograd217_grad_get",
    "typed_autograd217_command",
    "tb220_get_grad",
    "tb220_clear_grad",
    "tb220_drop_gradient",
    "tb220_backward",
    "tb221_backward",
    "tb221_command",
    "cross217220_command",
    "triangle60011_command",
    "tt60011_direct_leaf",
    "tt60011_local",
    "tt60011_tensor",
    "tt60011_vjp",
    "tt60011_backward",
    "tt60011_command217",
    "tt60011_command221",
    "tt60011_forward_command",
    "tt60011_lookup",
    "tt60011_drop_tensor",
    "tt60011_publish",
    "tt60011_retained_publish"
]

def need(ok, reason):
    if not ok:
        raise ValueError("explicit F32 public acquire source: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "complete ordinary single-link source input")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in keys),
         "all source bytes and file identity remain stable throughout read")
    return raw

def once(raw, before, after):
    need(before and after and before != after and raw.count(before) == 1,
         "one explicit complete function source edit")
    return raw.replace(before, after, 1)

def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete pinned input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact,
             "every repeated complete input has the same identity")
        return raw
    return inputs, capture

def load(path, label, capture):
    path = Path(path).resolve(strict=True)
    raw = capture(path)
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "entire imported producer remains unchanged")
    return value

def prepare():
    inputs, capture = capturing()
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parser = load(CURRENT / "dual_autograd_v1/compose.py", "public_acquire_complete_functions", capture)
    ssa = load(CURRENT / "typed_owned_sgd_v1/compose.py", "public_acquire_complete_ssa", capture)
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "public_acquire_complete_calls", capture)
    need({path.name for path in HERE.iterdir() if path.is_file()} ==
         {"patch.py", "changes.hepta", "source-edits.json", "README.md"},
         "all four actual source package files, without an omitted producer")
    raw = capture(HERE / "changes.hepta", FRAGMENTS["changes.hepta"])
    ledger = json.loads(capture(HERE / "source-edits.json", FRAGMENTS["source-edits.json"]))
    replacements = parser.functions(raw)
    need(raw == b"".join(replacements.values()) and tuple(replacements) == CHANGED,
         "one complete actual replacement and no omitted HIA source byte")
    need(ledger["schema"] == "heptatorch.f32-explicit-public-acquire.source-edits.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS and ledger["functions"] == FUNCTIONS
         and ledger["changed_functions"] == list(CHANGED) and ledger["added_functions"] == []
         and [row["function"] for row in ledger["complete_function_inverses"]] == list(CHANGED),
         "whole exact single-function native edit ledger and unchanged2440 function count")
    parent_constructor = ledger["required_complete_parent_constructor"]
    need(parent_constructor == dict(
             path="tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/compose.py",
             bytes=26726, sha256="bd3d5b23687a0af2dd7af3b947f4051931054087e68668f68ddad627d0589578",
             schema="heptatorch.nested-options-int32-public-ad-typed-triangle.source.v2",
             status="PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES")
         and identity(capture(ROOT / parent_constructor["path"])) ==
             {key: parent_constructor[key] for key in ("bytes", "sha256")},
         "entire frozen final2440 constructor, including its complete2439/direct/clone admission chain")
    authored_raw = capture(CURRENT / "f32_public_autograd_v2/kernels.hepta")
    authored = parser.functions(authored_raw)
    need(authored_raw == b"".join(authored.values())
         and tuple(authored) == ("f32_public_ad_v2_select", "f32_public_ad_v2_command"),
         "both complete original authored F32 bodies")
    originals, inverses = {}, {}
    for row in ledger["complete_function_inverses"]:
        name = row["function"]
        inverse = replacements[name]
        need(row["original_producer"] == "tools/current_runtime/f32_public_autograd_v2/kernels.hepta"
             and identity(inverse) == row["after"] and len(row["edits"]) == 2,
             "the exact whole native replacement and exactly two explicit source edits")
        for edit in reversed(row["edits"]):
            need(set(edit) == {"before", "after", "count"}
                 and type(edit["count"]) is int and edit["count"] == 1
                 and edit["before"] != edit["after"],
                 "one unique full inverse at each changed source location")
            inverse = once(inverse, edit["after"].encode(), edit["before"].encode())
        need(inverse == authored[name] and identity(inverse) == row["before"],
             "every complete original F32 dispatcher function byte restored")
        derived = inverse
        for edit in row["edits"]:
            derived = once(derived, edit["before"].encode(), edit["after"].encode())
        need(derived == replacements[name] and parser.abi(derived) == parser.abi(inverse),
             "whole forward derivation and full original callable ABI")
        ssa.check_ssa(name, inverse)
        ssa.check_ssa(name, derived)
        need(len(parser.abi(derived)["parameters"]) <= 16
             and set(parser.direct(derived)) == set(parser.direct(inverse)) |
                 {"native_softmin_protocol_public_acquire"},
             "only one new call edge to the existing complete public acquire implementation")
        tail = inverse[inverse.index(b"block get("):]
        need(derived.endswith(tail) and derived.count(tail) == 1,
             "all original getter, clear, view, drop, query, finish and error tail bytes remain unchanged")
        originals[name] = inverse
        inverses[name] = dict(before=identity(inverse), after=identity(derived),
            explicit_edits=2, complete_function_inverse=True,
            complete_original_get_clear_view_drop_query_finish_error_tail=identity(tail))
    gateways = parser.functions(capture(CURRENT / "typed_triangle60011_v2/gateways.hepta"))
    dispatch = capture(CURRENT / "f32_public_autograd_v2/dispatch.hepta")
    need(tuple(parser.functions(dispatch)) == ("command",), "entire original F32 outer dispatcher")
    required_outer = dict(command=gateways["command"],
        tt60011_previous_command=parser.rename(dispatch, "command", "tt60011_previous_command"))
    need(ledger["complete_dispatcher_derivations"]["command"]["producer"] ==
         "tools/current_runtime/typed_triangle60011_v2/gateways.hepta"
         and ledger["complete_dispatcher_derivations"]["tt60011_previous_command"]["producer"] ==
         "tools/current_runtime/f32_public_autograd_v2/dispatch.hepta",
         "explicit whole final typed dispatcher and preserved F32 predecessor source producers")
    for name, body in required_outer.items():
        need(identity(body) == ledger["complete_public_policy_guards"][name],
             "entire final typed outer or F32 fallback identity")
        ssa.check_ssa(name, body)
    diagnostic = ledger["actual_diagnostic"]
    record = json.loads(capture(ROOT / diagnostic["report_path"], diagnostic["report"]))
    actual = record["actual_readback"]
    reference = actual["public_reference"]
    need(record["status"] == "ACTUAL_EXACT_OWNER_AND_GETTER_SOURCE_READBACK_SUCCESS_ORIGINAL720_FAIL_PRESERVED"
         and record["diagnostic_run"] == 49704851847 and record["diagnostic_job"] == 153110848638
         and actual["status"] == "PASS_EXACT_ORIGINAL720_PUBLIC_REFERENCE_FAILURE_READBACK"
         and actual["retained_frames"] == 11 and actual["actual_completed_native_cases"] == 0
         and reference["actual_public_word"] == reference["actual_public_count"] == 1
         and reference["original_expected_count"] == 3
         and reference["original_exact_three_predicate"] is False
         and reference["exact_compiled_getter_and_count_bodies_equal_fixed_ancestor"] is True
         and reference["actual_publication_preserves_existing_public_word"] is True
         and record["original_failure_preserved"] is True
         and record["native_qualification_granted"] is False,
         "the actual complete original frame/Owner evidence motivates this explicit ownership API")
    for name, fact in ledger["complete_public_policy_guards"].items():
        if name in required_outer:
            continue
        need(actual["complete_current_policy_identities"][name]["current"] == fact,
             "complete getter/public-count/acquire/release policy identity from the actual failed image")
    contract = ledger["contract"]
    need(contract["opcode"] == 221 and contract["version"] == 2 and contract["action"] == 12
         and contract["rank_domain"] == [2, 3, 4] and contract["dtype"] == 0
         and contract["additional_owned_references"] == 1
         and contract["all_other_operand_words_zero"] is True
         and contract["old_action11_refusal_unchanged"] is True
         and contract["public_count_descriptor_word"] == 25
         and contract["public_count_descriptor_byte_offset"] == 200,
         "the one new explicit owning action with original three getter contracts")
    capture(HERE / "README.md")
    capture(HERE / "patch.py")
    return inputs, capture, parser, ssa, calls, replacements, originals, ledger, inverses, required_outer


def check_sources():
    prepared = prepare()
    inputs, capture, parser, ssa, calls, replacements, originals, ledger, inverses, outer = prepared
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs remain unchanged")
    return dict(status="PASS_COMPLETE_F32_EXPLICIT_PUBLIC_ACQUIRE_SOURCE_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        changed_functions=list(CHANGED), added_functions=list(ADDED),
        complete_function_inverses=inverses,
        complete_typed_outer_and_F32_fallback={name: identity(body) for name, body in outer.items()},
        native_contract=ledger["contract"], actual_original_failure=ledger["actual_original_failure"],
        required_complete_parent_constructor=ledger["required_complete_parent_constructor"],
        complete_inputs=inputs, source_only=True, complete_parent_generation_executed=False,
        native_built=False, native_executed=False, actual_Torch_executed=False,
        old_numerical_or_resource_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def apply(parent, whole_parent_identity):
    """The receiver first rebuilds the whole fixed2440 source/admission and passes its exact complete identity."""
    need(type(parent) is bytes and type(whole_parent_identity) is dict
         and set(whole_parent_identity) == {"bytes", "sha256"}
         and type(whole_parent_identity["bytes"]) is int and whole_parent_identity["bytes"] > 0
         and type(whole_parent_identity["sha256"]) is str
         and re.fullmatch(r"[0-9a-f]{64}", whole_parent_identity["sha256"]) is not None
         and identity(parent) == whole_parent_identity,
         "mandatory whole independently reconstructed2440 predecessor identity")
    inputs, capture, parser, ssa, calls, replacements, originals, ledger, inverses, outer = prepare()
    before = parser.functions(parent)
    need(parent.startswith(HEADER) and len(before) == PARENT_FUNCTIONS
         and HEADER + b"".join(before.values()) == parent
         and len(re.findall(rb"^fn ", parent, re.M)) == PARENT_FUNCTIONS
         and all(before[name] == originals[name] for name in CHANGED),
         "every ordered complete2440 source byte and the exact original F32 v2 dispatcher")
    for name, body in outer.items():
        need(before[name] == body, "complete typed-version3 outer and version2 F32 fallback from the current2440 image")
    for name, expected in ledger["complete_public_policy_guards"].items():
        need(name in before and identity(before[name]) == expected,
             "entire current original getter/count/acquire/release public policy: " + name)
    after = {name: replacements.get(name, body) for name, body in before.items()}
    candidate = HEADER + b"".join(after.values())
    need(parser.functions(candidate) == after and len(after) == FUNCTIONS
         and list(after) == list(before)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(after[name] == before[name] for name in before if name not in CHANGED),
         "one exact changed function, zero additions and all2439 other bodies unchanged")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        name, body = row["function"], after[row["function"]]
        for edit in reversed(row["edits"]):
            body = once(body, edit["after"].encode(), edit["before"].encode())
        need(body == before[name], "full actual replacement restores the actual old function")
        restored[name] = body
    inverse = HEADER + b"".join(restored.values())
    need(inverse == parent and identity(inverse) == whole_parent_identity,
         "every byte of the complete original2440 source restored in original order")
    retained = {}
    for name in PRESERVED:
        need(name in before and before[name] == after[name],
             "whole unchanged original getter, version domain, VJP, retained-view, lifecycle or Owner body: " + name)
        retained[name] = identity(after[name])
    need(parser.external(before) == parser.external(after),
         "same complete external dependencies and separately compiled Owner interface")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16, "all actual native callable arities")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    audit = calls.audit(after, calls.functions(rng))
    dependencies = {name: dict(before=identity(before[name]), after=identity(after[name]),
                    same_body=before[name] == after[name],
                    same_ABI=parser.abi(before[name]) == parser.abi(after[name]))
                    for name in sorted(set(parser.direct(after[CHANGED[0]]))) if name in before}
    need(all(row["same_body"] and row["same_ABI"] for row in dependencies.values()),
         "every complete callee implementation and ABI remains unchanged")
    need(not any(set(parser.direct(body)) & {"ua_family", "tosgd_family"} for body in after.values())
         and not any(re.search(rb'const\(\) \{"value":4088\}', body) for body in after.values()),
         "the complete per-node image gains no session-family selector")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    proof = dict(schema="heptatorch.f32-explicit-public-acquire.source.v1",
        status="PASS_COMPLETE_F32_EXPLICIT_PUBLIC_ACQUIRE_PARENT_AND_FUNCTION_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        parent=whole_parent_identity, complete_parent_identity_bound=True,
        required_complete_parent_constructor=ledger["required_complete_parent_constructor"],
        complete_parent_generation_is_receiving_constructor_responsibility=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        complete_function_inverses=inverses, complete_native_call_audit=audit,
        complete_direct_dependencies=dependencies, retained_complete_native_policies=retained,
        complete_typed_outer_and_F32_fallback={name: identity(body) for name, body in outer.items()},
        typed_version3_command_and_F32_version2_fallback_unchanged=True,
        original_all_getters_and_existing_acquire_and_drop_bodies_unchanged=True,
        original_arithmetic_VJP_binding_views_clone_migrate_and_release_bodies_unchanged=True,
        original_action11_refusal_and_existing_other_domains_unchanged=True,
        full_parent_external_ABI_unchanged=True, complete_inputs=inputs,
        native_contract=ledger["contract"], actual_original_failure=ledger["actual_original_failure"],
        actual_original_artifact_diagnostic=ledger["actual_diagnostic"],
        required_same_image_tests=ledger["required_same_image_tests"],
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_numerical_or_resource_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    need(__debug__, "all source assertions enabled")
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--check-sources", action="store_true", required=True)
    arguments.parse_args()
    proof = check_sources()
    print(json.dumps({key: proof[key] for key in
        ("status", "functions", "parent_functions", "changed_functions", "added_functions",
         "source_only", "complete_parent_generation_executed", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
