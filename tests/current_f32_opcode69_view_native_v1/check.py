#!/usr/bin/env python3
"""Complete physical source admission and bounded transport/comparison rejection controls."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "ba85b7dd3769b5b4ea1b6057149e5b41e248010646243a85d5c57a528e9c9873"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import ast
import copy
import json
import struct


def positions(raw, part):
    result, at = [], 0
    while True:
        at = raw.find(part, at)
        if at < 0:
            return result
        result.append(at)
        at += len(part)


def invert(original, current, edits):
    forward = original
    for edit in edits:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(G.identity(forward) == edit["input"] and positions(forward, before) == edit["positions_before"]
               and len(edit["positions_before"]) == edit["count"], "whole original source edit and all occurrence positions")
        forward = forward.replace(before, after)
        G.need(G.identity(forward) == edit["output"] and positions(forward, after) == edit["positions_after"],
               "whole current source edit and all occurrence positions")
    G.need(forward == current, "entire exact original-to-current source reconstruction")
    global_inverse = current
    positional_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(positions(global_inverse, after) == edit["positions_after"], "whole inverse unique receiving contexts")
        global_inverse = global_inverse.replace(after, before)
        for offset in reversed(edit["positions_after"]):
            G.need(positional_inverse[offset:offset + len(after)] == after, "full positional inverse source bytes")
            positional_inverse = positional_inverse[:offset] + before + positional_inverse[offset + len(after):]
        G.need(G.identity(global_inverse) == G.identity(positional_inverse) == edit["input"],
               "independent global and positional entire source inverses")
    G.need(global_inverse == positional_inverse == original, "entire original source restored twice")


def qualified(raw):
    tree = ast.parse(raw)
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(nodes, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + node.name
                first = min([node.lineno] + [item.lineno for item in node.decorator_list])
                body = b"".join(lines[first - 1:node.end_lineno])
                G.need(name not in result, "unique entire qualified definition")
                result[name] = body
                visit(node.body, name + ".")
            else:
                for field in ("body", "orelse", "finalbody"):
                    visit(getattr(node, field, []), prefix)
                for handler in getattr(node, "handlers", []):
                    visit(handler.body, prefix)
    visit(tree.body)
    return result


def controls(qualify):
    positive, rejected = [], []
    frame = b"HTOWNR01" + struct.pack("<Q", 32) + b"HTORCH03" + struct.pack("<3Q", 0, 32, 0)
    G.need(G.raw_transport(frame, b"HTOWNR01") == [frame[16:]], "whole original empty initializer frame")
    positive.append("complete-original-empty-initializer")
    for label, value in (("missing-final-byte", frame[:-1]), ("trailing-byte", frame + b"\0"),
                         ("wrong-outer-magic", b"X" + frame[1:]),
                         ("declared-oversized-body", frame[:8] + struct.pack("<Q", (1 << 20) + 1) + frame[16:])):
        try:
            G.raw_transport(value, b"HTOWNR01")
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("invalid complete transport was admitted: " + label)
    actual = dict(dtype="torch.float32", element_size=4, shape=[1], strides=[1], numel=1,
                  storage_bytes=4, storage_offset_elements=0, version=0, requires_grad=False,
                  is_leaf=True, is_view=False, logical_bytes=4, logical_bytes_hex="00000000",
                  storage_bytes_hex="00000000", grad_fn=None)
    reference = dict(actual, device="cpu")
    qualify.tensor_equal(actual, reference)
    positive.append("equal-complete-f32-storage-layout")
    changed = dict(actual, logical_bytes_hex="00000080", storage_bytes_hex="00000080")
    try:
        qualify.tensor_equal(changed, reference)
    except ValueError:
        rejected.append("negative-zero-word-is-not-positive-zero")
    else:
        raise ValueError("a differing exact F32 sign bit was ignored")
    changed = dict(actual, storage_bytes_hex="00000001")
    try:
        qualify.tensor_equal(changed, reference)
    except ValueError:
        rejected.append("full-storage-byte-corruption")
    else:
        raise ValueError("whole physical storage corruption was ignored")
    return dict(positive=positive, rejected=rejected, host_controls_only=True,
                original_recipe_population_changed=False, native_executed=False, Torch_executed=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    baseline = args.baseline.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    value = G.contract()
    reads = G.Reads()
    G.need({path.name for path in HERE.iterdir()} == set(value["local_inputs"]) | {"contract.json"},
           "entire current physical application namespace")
    for name, fact in value["local_inputs"].items():
        reads.bind(HERE / name, fact)
    reads.bind(HERE / "contract.json")
    for relative, fact in value["original_stage_inputs"].items():
        reads.bind(baseline / relative, fact)
    for relative, fact in value["producer_inputs"].items():
        reads.bind(G.ROOT / relative, fact)
    provenance = G.parse(reads.bind(HERE / "source-provenance.json"))
    G.need(provenance["schema"] == "heptatorch.current-f32-small-reduce.native-source-provenance.v1",
           "complete explicit source provenance")
    for row in provenance["original_complete_bodies"]:
        original = reads.bind(baseline / row["origin"], row["original_file"])
        body = row["complete_body"].encode("ascii")
        current = reads.bind(HERE / row["receiving_file"])
        G.need(G.identity(body) == row["identity"] and original.count(body) == current.count(body) == 1
               and qualified(original)[row["definition"]].rstrip(b"\n") == body.rstrip(b"\n")
               == qualified(current)[row["definition"]].rstrip(b"\n"),
               "whole original protected body remains in its exact AST definition")
    observer, _ = G.local("observer.py")
    expected_abi = {}
    for row in provenance["complete_owner_abi_source_witnesses"]:
        source = reads.bind(baseline / row["path"], row["identity"])
        for name, text in row["definitions"].items():
            body = text.encode("ascii")
            G.need(name not in expected_abi and source.count(body) == 1
                   and source.count(b"\nfn " + name.encode("ascii") + b"(") + int(source.startswith(b"fn " + name.encode("ascii") + b"(")) == 1,
                   "one whole original physical-layout definition in a complete fixed source")
            expected_abi[name] = text
    G.need(len(expected_abi) == 68, "original61 complete witnesses plus seven constructor dependencies")
    bridge = provenance["complete_actual_owner_descriptor_bridge"]
    G.need(bridge["status"] == "PASS_COMPLETE_ACTUAL_DESCRIPTOR_ALIAS_AND_TRANSITIVE_ABI_BRIDGE"
           and bridge["old_layout_functions"] == 61 and bridge["new_runtime_abi_functions"] == 69
           and bridge["complete_constructor_functions"] == 28
           and bridge["actual_native_retry_passed"] is False,
           "strict actual source bridge without inherited native qualification")
    historical = expected_abi["typed_descriptor"]
    alias = "unifiedhalf2876_previous_typed_descriptor"
    before, after = "fn typed_descriptor(", "fn " + alias + "("
    retained = bridge["complete_retained_typed_descriptor_alias"]
    G.need(historical == bridge["complete_original_typed_descriptor"]
           and historical.startswith(before) and historical.count(before) == 1
           and retained.startswith(after) and retained.count(after) == 1
           and historical.replace(before, after, 1) == retained
           and retained.replace(after, before, 1) == historical
           and alias not in expected_abi,
           "entire original descriptor retained with only its unique declaration renamed")
    expected_abi[alias] = retained
    expected_abi["typed_descriptor"] = bridge["complete_actual_typed_descriptor_wrapper"]
    G.need(len(expected_abi) == 69 and observer.SOURCE_ABI == expected_abi,
           "all exact69 runtime ABI functions with complete original fallback retained")
    historical_sources = [bridge["parent_source"], bridge["candidate_source"]]
    G.need(historical_sources == [{key: value["parent_source"][key] for key in ("bytes", "sha256")},
                                 dict(bytes=10447236, sha256="60141d498b3ec6d5f986e880650be525093235726c9530891cca2473d437f743")],
           "both received historical whole source identities retained")
    view = provenance["complete_opcode69_view_source_bridge"]
    expected_sources = [bridge["parent_source"], view["candidate"]]
    G.need(view["construction_parent"] == bridge["candidate_source"]
           and view["candidate"] == value["fixed_candidate_source"]
               == dict(bytes=10450036, sha256="592b1b9fbe6a29170742b2850fb494fd0a79696d851a4ec1d69f5c8b7ea6c802")
           and view["changed_functions"] == ["rng_command"]
           and view["added_functions"] == ["owner69_f32_strided_view"]
           and view["original69_abi_bodies_changed"] is False
           and view["original14_comparison_fields_changed"] is False
           and view["native_success_inherited"] is False
           and observer.SOURCE_ABI_SOURCE_IDENTITIES == expected_sources,
           "exact original3204 and fixed3206 whitelist without replacing historical source custody")
    G.need(len(view["source_component_inputs"]) == 10
           and all(value["producer_inputs"]["tools/current_runtime/current_f32_opcode69_view_v1/" + name] == fact
                   for name, fact in view["source_component_inputs"].items()),
           "entire exact new source component bound before the original case population")
    for relative, row in bridge["original_stage_sources"].items():
        source = reads.bind(baseline / relative, {key: row[key] for key in ("bytes", "sha256")})
        G.need(source == row["whole_original_source"].encode("ascii"),
               "entire fixed2876 snapshot index, profile, composer and original2908 graft")
    index = G.parse(bridge["original_stage_sources"]["tools/current_runtime/typed_training2908_v1/source-index.json"]["whole_original_source"].encode("ascii"))
    G.need(index["functions"] == 2876 and index["snapshot_subject"] == "complete2876_parent"
           and index["source"] == bridge["source_stage_relation"]["witness_source"],
           "historical witness snapshot is the entire2876 parent, not the directory's2908 output")
    closure = bridge["entire_constructor_closure"]
    G.need(len(closure) == 28 and set(closure) <= set(expected_abi),
           "all actual constructor dependencies are present in the runtime gate")
    for name, row in closure.items():
        G.need(row["complete_body"] == expected_abi[name]
               and G.identity(row["complete_body"].encode("ascii")) == {key: row[key] for key in ("bytes", "sha256")}
               and set(row["direct_callees"]) <= set(closure),
               "complete constructor closure body, identity and no external call")
    layout = provenance["complete_owner_reader_writer_layout_audit"]
    for group in layout["reader_fields"]:
        for name in group["writers"] + group.get("validators", []) + group.get("constructor_dependency_closure", []) + group.get("entrypoint_or_protocol_dependencies", []):
            G.need(name in expected_abi, "every exact reader field writer and constructor dependency is gated")
    donor = provenance["complete_actual_owner_descriptor_donor_lineage"]
    G.need(donor["status"] == "PASS_COMPLETE_ORIGINAL_EMITTER_WRAPPER_AND_EXACT_GRAFT_REDIRECT_STATIC_ONLY"
           and donor["complete_actual_current_wrapper"] == expected_abi["typed_descriptor"]
           and donor["original_Python_generator_executed_here"] is False
           and donor["actual_native_retry_passed"] is False,
           "complete original donor emission and exact graft source bridge only")
    for relative, row in donor["full_original_source_files"].items():
        source = reads.bind(baseline / relative, {key: row[key] for key in ("bytes", "sha256")})
        G.need(source == row["whole_original_source"].encode("ascii"),
               "entire original donor producer and emitter source")
    original_donor = donor["complete_original_Half_wrapper"].encode("ascii")
    current_donor = donor["complete_actual_current_wrapper"].encode("ascii")
    redirect = donor["original_graft_redirect"]
    before_call = b'"function":"halfad2774_previous_typed_descriptor"'
    after_call = b'"function":"unifiedhalf2876_previous_typed_descriptor"'
    G.need(redirect["before"].encode("ascii") == before_call
           and redirect["after"].encode("ascii") == after_call and redirect["count"] == 2
           and G.identity(original_donor) == redirect["original"]
           and G.identity(current_donor) == redirect["current"]
           and positions(original_donor, before_call) == redirect["positions_before"]
           and positions(current_donor, after_call) == redirect["positions_after"]
           and original_donor.count(before_call) == current_donor.count(after_call) == 2
           and not original_donor.count(after_call) and not current_donor.count(before_call)
           and original_donor.replace(before_call, after_call) == current_donor
           and current_donor.replace(after_call, before_call) == original_donor,
           "complete donor-to-current two-call graft and whole global inverse")
    positional_donor = current_donor
    for offset in reversed(redirect["positions_after"]):
        G.need(positional_donor[offset:offset + len(after_call)] == after_call,
               "exact complete donor redirect position")
        positional_donor = positional_donor[:offset] + before_call + positional_donor[offset + len(after_call):]
    G.need(positional_donor == original_donor, "whole independent donor coordinate inverse")
    for row in provenance["whole_source_derivations"]:
        original, current = row["original_text"].encode("ascii"), row["current_text"].encode("ascii")
        G.need(G.identity(original) == row["original"] and G.identity(current) == row["current"]
               and current == reads.bind(HERE / row["receiving_file"]), "whole source derivation identity")
        if "origin" in row:
            G.need(original == reads.bind(G.ROOT / row["origin"]), "entire physical original source producer")
        invert(original, current, row["edits"])
    for relative, row in provenance["complete_original_native_interfaces"].items():
        G.need(row["complete_source"].encode("ascii") ==
               reads.bind(baseline / relative, {key: row[key] for key in ("bytes", "sha256")}),
               "entire immutable original execution/interface source")
    module_code = {}
    for name in sorted(value["local_inputs"]):
        if name.endswith(".py"):
            module, proof = G.load(HERE / name, "smallreduce_preflight_" + name.replace(".", "_"), value["local_inputs"][name])
            module_code[name] = proof
    fixture = G.parse(reads.bind(HERE / "fixtures.json"))
    cases, _ = G.local("cases.py")
    G.need(fixture["cases"] == provenance["original_thirteen_recipes"] and len(fixture["cases"]) == 13
           and sum(cases.command_count(item["recipe"]) for item in fixture["cases"]) == 103
           and 2 * (103 + 13) == 232 and 232 + 2 * 6 == 244,
           "all original thirteen recipes and exact complete native/Owner populations")
    G.need(sum(bool(item["selected"]) for item in fixture["cases"]) == 5
           and [item["recipe"]["expected_status"] for item in fixture["cases"] if "refusal" in item["recipe"]] == [2, 7, 4],
           "original finite domain and unchanged protocol refusal statuses")
    original, runner_code = G.load(baseline / G.RUNNER, "smallreduce_preflight_original_runner",
                                   value["original_stage_inputs"][G.RUNNER])
    protocol_code = G.verify_actual(original.wire, baseline / G.PROTOCOL,
                                   value["original_stage_inputs"][G.PROTOCOL],
                                   {"Session": (original.wire.transport.OwnerSession,)})
    owner_code = G.verify_actual(original.wire.transport, baseline / G.OWNER, value["original_stage_inputs"][G.OWNER])
    qualify, _ = G.local("qualify.py")
    bounded_controls = controls(qualify)
    result = dict(schema="heptatorch.current-f32-small-reduce.native-source-check.v1",
                  status="PASS_COMPLETE_NATIVE_REFERENCE_SOURCE_ONLY",
                  original_recipe_count=13, planned_native_processes=26,
                  complete_source_inverses=len(provenance["whole_source_derivations"]),
                  complete_protected_bodies=len(provenance["original_complete_bodies"]),
                  complete_actual_module_code=module_code,
                  complete_actual_original_code=dict(runner=runner_code, protocol=protocol_code, owner=owner_code),
                  controls=bounded_controls, complete_source_reads=reads.unchanged(),
                  native_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    G.dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
