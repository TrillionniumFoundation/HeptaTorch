#!/usr/bin/env python3
"""Complete current3434 declared22 source admission; no compiler, native, HIA or Torch execution."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "92d487b5a44f47ac00a58bcd78616711ef3fd2be9fef7488bcceb8b451d76acf"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import ast
import json
import struct
import sys
import types


def replay_derivation(row, actual):
    original = row["complete_original"].encode("ascii")
    ledger = row["ledger"]
    G.need(G.identity(original) == ledger["original"], "whole original derivation source")
    current = original
    for edit in ledger["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(before and after and current.count(before) == 1 and current.find(before) == edit["at"]
               and G.identity(current) == edit["original"], "unique complete source transaction")
        current = current.replace(before, after, 1)
        G.need(G.identity(current) == edit["current"], "whole intermediate source identity")
    G.need(current == actual and G.identity(current) == ledger["current"], "entire produced receiving file")
    global_inverse = positional_inverse = current
    for edit in reversed(ledger["edits"]):
        before, after, at = edit["before"].encode("ascii"), edit["after"].encode("ascii"), edit["at"]
        G.need(global_inverse.count(after) == 1 and positional_inverse[at:at + len(after)] == after,
               "both complete source inverse contexts")
        global_inverse = global_inverse.replace(after, before, 1)
        positional_inverse = positional_inverse[:at] + before + positional_inverse[at + len(after):]
        G.need(G.identity(global_inverse) == G.identity(positional_inverse) == edit["original"],
               "both entire intermediate inverse identities")
    G.need(global_inverse == positional_inverse == original, "independent complete original source restoration")
    return dict(file=row["file"], original=G.identity(original), current=G.identity(actual),
                edits=len(ledger["edits"]), whole_global_inverse_equal=True, whole_positional_inverse_equal=True)


def derived_cold_code(raw, producer_root, producer_inputs, reads):
    origin = producer_root / "tools/current_runtime/saved6_prefix_native3445_v1/cold.py"
    row = G.parse(reads.bind(HERE / "cold-reader-edits.json"))
    original = reads.bind(origin, producer_inputs[origin.relative_to(producer_root).as_posix()])
    normalized = dict(original=row["original"], current=row["current"],
                      edits=[dict(at=e["at"], before=e["before"], after=e["after"],
                                  original=e["before_source"], current=e["after_source"]) for e in row["edits"]])
    replay_derivation(dict(file="complete-cold-reader.py", complete_original=original.decode("ascii"), ledger=normalized), raw)
    module = types.ModuleType("native22_source_only_complete_cold_reader")
    module.__file__ = str(origin) + ":source-only"
    compiled = compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0)
    exec(compiled, module.__dict__)
    expected = {c.co_name: c for c in compiled.co_consts if isinstance(c, types.CodeType)}
    functions = {k: f for k, f in vars(module).items()
                 if isinstance(f, types.FunctionType) and f.__module__ == module.__name__}
    G.need(set(expected) == set(functions) == {"check_native_arguments", "execute", "native_pair"},
           "all actual read-only cold derived functions")
    proof = {}
    for name, function in functions.items():
        G.need(G.C.code_value(function.__code__) == G.C.code_value(expected[name]),
               "complete actual cold reader CodeType")
        proof[name] = G.C.code_value(function.__code__)
    return proof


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



def replay_saved6_source(row, previous, actual):
    """Every exact new source edit, both inverses and the complete old source."""
    G.need(G.identity(previous) == row["original"] and G.identity(actual) == row["current"],
           "whole previous/current Saved6 source")
    current = previous
    for edit in row["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(G.identity(current) == edit["before_whole"]
               and current.count(before) == edit["count"]
               and [at for at in range(len(current)) if current.startswith(before, at)]
                   == edit["source_offsets"], "all exact immutable source contexts")
        current = current.replace(before, after)
        G.need(G.identity(current) == edit["after_whole"], "entire source intermediate")
    G.need(current == actual, "complete current source is the actual exact derivation")
    global_inverse = positional = current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        G.need(global_inverse.count(after) == edit["count"], "entire inverse source context population")
        global_inverse = global_inverse.replace(after, before)
        for at in reversed(edit["target_offsets"]):
            G.need(positional[at:at + len(after)] == after, "complete coordinate inverse span")
            positional = positional[:at] + before + positional[at + len(after):]
        G.need(global_inverse == positional and G.identity(positional) == edit["before_whole"],
               "both whole intermediate source inverses")
    G.need(global_inverse == positional == previous, "entire previous source restored")
    return dict(file=row["file"], original=G.identity(previous), current=G.identity(actual),
                edits=len(row["edits"]), whole_forward=True,
                whole_global_inverse=True, whole_coordinate_inverse=True)


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "exact isolated CPython3.12 source-only gate")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("baseline", "producer-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    baseline, producer_root = args.baseline.resolve(strict=True), args.producer_root.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    value = G.source_inventory(reads)
    G.need({path.name for path in HERE.iterdir()} == set(value["local_inputs"]) | {"contract.json"},
           "entire ordinary local application namespace without hidden code")
    for relative, pin in value["original_stage_inputs"].items():
        G.need(reads.bind(baseline / relative, pin) == reads.bind(G.ROOT / relative, pin),
               "every full original immutable reference and transport source")
    for relative, pin in value["producer_inputs"].items():
        reads.bind(producer_root / relative, pin)
    current_adaptation = G.parse(reads.bind(HERE / "source-provenance.json"))
    G.need(current_adaptation["schema"] == "heptatorch.saved6-prefix3445.complete22-source-provenance.v1"
           and current_adaptation["source"] == value["source"]
           and current_adaptation["original_application_commit"] == "665af54df3d146bd48b41fa6cb0774b9f5b0d05e",
           "complete new source provenance and unchanged old22 origin")
    previous_contract = G.parse(current_adaptation["complete_previous_contract"].encode("ascii"))
    adaptation = G.parse(current_adaptation["complete_previous_source_provenance"].encode("ascii"))
    def current_file(name):
        if name == "source-provenance.json":
            raw = current_adaptation["complete_previous_source_provenance"].encode("ascii")
        elif name == "contract.json":
            raw = current_adaptation["complete_previous_contract"].encode("ascii")
        elif name in current_adaptation["complete_previous_files"]:
            raw = current_adaptation["complete_previous_files"][name].encode("ascii")
        else:
            raw = reads.bind(HERE / name)
        pin = (current_adaptation["previous_contract_identity"] if name == "contract.json"
               else previous_contract["local_inputs"][name])
        G.need(G.identity(raw) == pin, "entire actual immutable previous22 file: " + name)
        return raw
    G.need(G.identity(current_file("source-provenance.json")) == previous_contract["local_inputs"]["source-provenance.json"],
           "whole original3435 source provenance")
    saved6_inverses = [replay_saved6_source(row, current_file(row["file"]), reads.bind(HERE / row["file"]))
                      for row in current_adaptation["complete_source_derivations"]]
    saved6_protected = []
    for row in current_adaptation["complete_unchanged_definitions"]:
        old, new = qualified(current_file(row["file"])), qualified(reads.bind(HERE / row["file"]))
        for name in row["names"]:
            G.need(old[name] == new[name], "entire original application definition: " + row["file"] + ":" + name)
            saved6_protected.append(dict(file=row["file"], name=name, identity=G.identity(old[name])))
    for name, pin in current_adaptation["complete_authored_file_pins"].items():
        G.need(G.identity(reads.bind(HERE / name)) == pin == value["local_inputs"][name],
               "complete separately authored current binder/contract source")
    provenance = G.parse(reads.bind(HERE / "historical-source-provenance.json"))
    historical_contract = G.parse(reads.bind(HERE / "historical-contract.json"))
    G.need(adaptation["schema"] == "heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435.complete-source-provenance.v1"
           and adaptation["source"] == previous_contract["source"]
           and adaptation["historical_fixture_source"] == value["historical_fixture_source"]
           and adaptation["qualification"] == "HOLD", "complete current source adaptation")
    G.need(provenance["schema"] == "heptatorch.rankn-f32-dag22.complete-source-provenance.v1"
           and provenance["source"] == historical_contract["source"] == value["historical_fixture_source"]
           and provenance["qualification"] == "HOLD", "complete fixed historical source provenance")
    for key in ("planned_population", "original69_ABI", "reference", "supervision_seconds",
                "source_gate_timeout_seconds", "archive", "original_stage_inputs"):
        G.need(previous_contract[key] == historical_contract[key], "unchanged entire historical application predicate: " + key)
        if key != "planned_population":
            G.need(value[key] == previous_contract[key], "entire current original application predicate: " + key)
    for key in ("original_limits", "source_partition_limits", "native_tool_timeout_seconds",
                "outer_phase_timeout_seconds", "original_toolchain_phase_timeout_seconds",
                "units", "cold_builds", "compiler_linker_children"):
        G.need(previous_contract["native_gate"][key] == historical_contract["native_gate"][key],
               "unchanged original native budget or census: " + key)
        if key not in ("units", "compiler_linker_children"):
            G.need(value["native_gate"][key] == previous_contract["native_gate"][key],
                   "all original current native budgets preserved: " + key)
    G.need(value["native_gate"]["units"] == 63 and value["native_gate"]["compiler_linker_children"] == 128
           and value["native_gate"]["cold_builds"] == 2, "exact new actual build source plan population")
    def previous_file(name):
        if name == "source-provenance.json":
            raw = reads.bind(HERE / "historical-source-provenance.json")
        elif name == "contract.json":
            raw = reads.bind(HERE / "historical-contract.json")
        elif name in adaptation["complete_previous_files"]:
            row = adaptation["whole_source_derivations"][adaptation["complete_previous_files"][name]]
            G.need(row["file"] == name, "indexed complete preceding source filename")
            raw = row["complete_original"].encode("ascii")
        else:
            raw = current_file(name)
        G.need(G.identity(raw) == adaptation["previous_file_pins"][name],
               "entire fixed preceding application source: " + name)
        return raw
    current_inverses = []
    for row in adaptation["whole_source_derivations"]:
        G.need(row["complete_original"].encode("ascii") == previous_file(row["file"]),
               "every current derivation starts at the fixed published complete source")
        current_inverses.append(replay_derivation(row, current_file(row["file"])))
    inverses = [replay_derivation(row, previous_file(row["file"]))
                for row in provenance["whole_source_derivations"]]
    current_protected = []
    for row in adaptation["current_unchanged_definitions"]:
        old = qualified(previous_file(row["file"]))
        new = qualified(current_file(row["file"]))
        for name in row["names"]:
            G.need(old[name] == new[name], "whole unchanged current definition: " + row["file"] + ":" + name)
            current_protected.append(dict(file=row["file"], name=name, identity=G.identity(old[name])))
    for name in adaptation["unchanged_entire_previous_files"]:
        G.need(current_file(name) == previous_file(name), "whole unchanged preceding application file")
    for name, pin in adaptation["authored_source_files"].items():
        G.need(G.identity(current_file(name)) == pin == previous_contract["local_inputs"][name],
               "complete separately authored original source binder or source map")
    source_binding, source_binding_code = G.local("source_binding.py")
    source_binding_raw = reads.bind(HERE / "source-binding.json")
    source_binding_data = source_binding.parse(source_binding_raw)
    G.need(source_binding.SOURCE == value["source"]
           and source_binding.PARENT == value["historical_fixture_source"]
           and source_binding.OWNER == value["required_Owner"] == source_binding_data["Owner"]
           and source_binding.BINDING == G.identity(source_binding_raw)
           and source_binding_data["current"] == value["source"]
           and source_binding_data["parent"] == value["historical_fixture_source"],
           "both complete source identities remain distinct before actual cold admission")
    created_lineage = provenance["created_leaf_protocol"]
    inverses.append(replay_derivation(
        dict(file="fixtures.json", complete_original=created_lineage["complete_previous_fixture_text"],
             ledger=created_lineage["complete_fixture_ledger"]),
        current_file("fixtures.json"))) 
    protected = []
    for row in provenance["protected_original_definitions"]:
        original = provenance["complete_original_native_sources"][row["original_file"]].encode("ascii")
        current = previous_file(row["file"])
        old, new = qualified(original), qualified(current)
        for name in row["names"]:
            G.need(old[name] == new[name], "whole unchanged original definition: " + row["file"] + ":" + name)
            protected.append(dict(file=row["file"], name=name, identity=G.identity(old[name])))
    for name in provenance["unchanged_entire_original_files"]:
        G.need(previous_file(name) == provenance["complete_original_native_sources"][name].encode("ascii"),
               "whole original failure or archival implementation")
    observer_raw = reads.bind(HERE / "observer.py")
    values = [node.value for node in ast.parse(observer_raw).body if isinstance(node, ast.Assign)
              and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id == "SOURCE_ABI"]
    G.need(len(values) == 1, "entire unique original69 source ABI map")
    abi = ast.literal_eval(values[0])
    canonical = json.dumps(abi, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    G.need(abi == provenance["complete_original69_ABI"] and G.identity(canonical) == value["original69_ABI"],
           "every original owner/geometry/storage/version ABI body is preserved, not a widened whitelist")
    module_code = {}
    for name, pin in sorted(value["local_inputs"].items()):
        if not name.endswith(".py"):
            continue
        raw = reads.bind(HERE / name, pin)
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        if name == "complete-cold-reader.py":
            module_code[name] = derived_cold_code(raw, producer_root, value["producer_inputs"], reads)
        else:
            module, _ = G.local(name)
            module_code[name] = G.verify_actual(module, HERE / name, pin)
    cases, _ = G.local("cases.py")
    plan, _ = G.local("plan.py")
    fixture = cases.load()
    previous_fixture = G.parse(current_file("fixtures.json"))
    G.need(previous_fixture["native_target"] == value["historical_fixture_source"]
           and previous_fixture["source_case_constructor"]["original17"]["packet"] == provenance["source_case_packet"]["blob"]
           and previous_fixture["source_case_constructor"]["original17"]["original_runner"] ==
           G.identity(provenance["complete_source_model_runner"].encode("ascii"))
           and previous_fixture["source_case_constructor"] == provenance["native22_fixture_lineage"]["source_case_constructor"],
           "entire fixed original17/new-positive/coverage constructor lineage; no qualification transfer")
    lineage, lineage_code = G.local("fixture_lineage.py")
    fixture_raw = reads.bind(HERE / "fixtures.json", value["local_inputs"]["fixtures.json"])
    fixture_review = lineage.verify_saved6(fixture_raw, fixture, current_file("fixtures.json"), provenance, plan, cases.P)
    plans, totals = fixture_review["complete_static_plans"], fixture_review["per_cold"]
    G.need(totals == value["planned_population"]["per_cold"]
           and fixture_review["planned_semantic_reference_exceptions"] == 29
           and fixture_review["planned_wire_reference_refusals"] == 0,
           "complete22 static census and every declared negative; not actual native evidence")
    original, runner_code = G.load(baseline / G.RUNNER, "native22_original_runner_source_gate",
                                  value["original_stage_inputs"][G.RUNNER])
    protocol_code = G.verify_actual(original.wire, baseline / G.PROTOCOL,
                                   value["original_stage_inputs"][G.PROTOCOL],
                                   {"Session": (original.wire.transport.OwnerSession,)})
    owner_code = G.verify_actual(original.wire.transport, baseline / G.OWNER,
                                value["original_stage_inputs"][G.OWNER])
    qualify, _ = G.local("qualify.py")
    bounded_controls = controls(qualify)
    legacy_evidence = G.parse(reads.bind(HERE / "legacy-protocol-evidence.json",
                                        value["local_inputs"]["legacy-protocol-evidence.json"]))
    legacy_declaration = cases.validate_legacy_error_declaration(legacy_evidence)
    declared = G.parse(legacy_evidence["complete_new_legacy_fixture_packet_text"].encode("ascii"))
    G.need(fixture["cases"][20]["recipe"] == declared["complete_case"]
           and fixture["cases"][20]["reference"] == declared["complete_reference"],
           "whole separately frozen original-contract case20 and unchanged mathematical reference")
    memory, _ = G.local("observer.py")
    legacy_controls = cases.legacy_inline_reader_controls(legacy_evidence, memory.Memory)
    created_evidence = G.parse(reads.bind(HERE / "created-leaf-protocol-evidence.json",
                                         value["local_inputs"]["created-leaf-protocol-evidence.json"]))
    created_declaration = cases.validate_created_leaf_declaration(created_evidence)
    created_controls = cases.created_leaf_reader_controls(created_evidence, memory.Memory)
    G.need((created_controls["positives"], created_controls["unselected"], created_controls["refusals"])
           == (3, 1, 7), "all existing complete created-leaf data controls run exactly once in source admission")
    result = dict(schema="heptatorch.rankn-f32-dag22-saved6-native3445.native-source-check.v1",
                  status="PASS_COMPLETE_DECLARED22_APPLICATION_SOURCE_ONLY",
                  source=value["source"], declared_recipes=22, complete_fixture_lineage=fixture_review,
                  planned_native_processes=44, complete_static_plans=plans, per_cold_planned_totals=totals,
                  plans_are_not_native_execution=True, complete_source_inverses=inverses,
                  complete_unchanged_original_definitions=protected,
                  complete_current_source_inverses=current_inverses,
                  complete_Saved6_source_inverses=saved6_inverses,
                  complete_Saved6_unchanged_definitions=saved6_protected,
                  complete_unchanged_current_definitions=current_protected,
                  complete_current_source_binding_code=source_binding_code,
                  complete_current_source_binding_input=G.identity(source_binding_raw),
                  historical_fixture_source=value["historical_fixture_source"],
                  complete_original69_ABI={name: G.identity(body.encode("ascii")) for name, body in abi.items()},
                  whole_current3445_ABI_checked_only_by_future_cold_binding=True,
                  complete_actual_module_code=module_code,
                  complete_actual_original_code=dict(runner=runner_code, protocol=protocol_code, owner=owner_code),
                  unchanged_original_source_controls=bounded_controls,
                  complete_original_legacy_inline_reader_controls=legacy_controls,
                  complete_original_legacy_error_declaration=legacy_declaration,
                  complete_created_leaf_original_contract=created_declaration,
                  complete_created_leaf_reader_controls=created_controls,
                  complete_source_reads=reads.unchanged(), HIA_executed=False,
                  compiler_executed=False, native_executed=False, Torch_executed=False,
                  runtime_qualified=False, qualification="HOLD")
    G.dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
