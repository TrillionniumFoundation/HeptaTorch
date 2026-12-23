#!/usr/bin/env python3
"""Join five complete stopped qualifications on one current source and two cold builds."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

GATE = json.loads(r'''{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/native-workflow-v1/verify_native.py","blob_sha":"544e8e22cbe1a8200822b4ae0bc0fe254de41633","bytes":42183,"sha256":"3abf71e560351ee153aeb82f98846b7c369edc0428a828c99bbcaa9e2c73743d"}''')
OPERATIONS = ("isnan", "isinf", "isposinf", "isneginf", "signbit")
OPCODES = (120, 121, 123, 124, 126)

def need(value, message):
    if not value:
        raise ValueError("five predicate complete join: " + message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def complete_error(error):
    return dict(type_module=type(error).__module__, type=type(error).__name__,
        message=str(error), traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error, "__notes__", [])))

def load_gate(root):
    path = root / GATE["path"]
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical exact stopped-gate source")
    raw = path.read_bytes()
    need(identity(raw) == {key:GATE[key] for key in ("bytes", "sha256", "blob_sha")},
         "whole caller-bound stopped-gate identity")
    value = types.ModuleType("predicate_five_complete_stopped_gate")
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "unchanged whole stopped-gate source")
    return value

def one(G, root, common, operation, opcode, D, initial, S, P, base, custody, env, W):
    selected = G.FIXED["fixture_" + operation]
    I, pin, current_source = D.load(root, types.SimpleNamespace(
        fixture_sha256=selected["sha256"], operation=operation))
    need(pin == selected and I["operation"] == operation and I["opcode"] == opcode
         and current_source == S and I["files"] == initial["files"],
         "one exact operation with the same complete current fixed input population")
    env["inputs"].read(root / selected["path"], selected)
    scope = common / operation
    need(scope.resolve(strict=True) == scope and scope.is_dir() and not scope.is_symlink(),
         "complete actual separate operation directory")
    joined, joined_fact, unused = G.read_value(base, env, scope / "joint/report.json")
    need(joined["schema"] == "heptatorch.public-predicate-extension.complete-finite-native-joint.v1"
         and joined["status"] == "PASS_COMPLETE_FINITE_PREDICATE316_158COLD_318EMPTY_1582CHECKPOINTS"
         and joined["fixture"] == pin and joined["public_source_fixture"] == D.SOURCE
         and joined["outer_input"] == G.selected_outer_input(scope)
         and joined["predicate_operation"] == operation and joined["predicate_opcode"] == opcode
         and joined["primary_present"] is False and joined["complete_retention_errors"] == [],
         "whole independently executed current per-operation stopped result")
    for field in ("actual_native_execution_by_join", "actual_Torch_execution_by_join",
                  "source_predictions_used_as_oracle", "original485_qualification_transferred",
                  "full_domain_qualification", "canonical_installation_modified"):
        need(joined[field] is False, "unchanged stopped-join boundary " + field)
    custody.recorded_inputs(env, joined["complete_original_inputs_after"])
    source = G.verify_source_results(root, scope, D, I, pin, S, base, custody, env)
    need(source == joined["complete_current_source_gates"],
         "complete fresh SOURCE and original Owner source readbacks remain identical")
    outer = G.verify_outer(root, scope, W, base, env)
    need(outer == joined["complete_original_outer_readback"],
         "complete current outer supervision and streams remain identical")
    collected, collected_fact, unused = G.read_value(
        base, env, scope / "qualification/collection-report.json", joined["complete_collection"])
    need(collected["status"] == "PASS_FINITE_PREDICATE316_AND158_COLD_WITH_ALL_ORIGINAL_CUSTODY"
         and collected["fixture"] == pin and collected["public_source_fixture"] == D.SOURCE
         and collected["predicate_operation"] == operation and collected["predicate_opcode"] == opcode
         and collected["primary_present"] is False and collected["errors"] == []
         and collected["complete_retention_errors"] == [],
         "whole original collector remains successful")
    custody.recorded_inputs(env, collected["complete_original_inputs_after"])
    modules, plan, originals = D.helpers(root, I, base, custody, env)
    children = joined["complete_child_readbacks"]
    expected = (("torch", "torch", None), ("native-a", "native", "a"), ("native-b", "native", "b"))
    need(type(children) is list and [row["name"] for row in children] == [row[0] for row in expected],
         "all three actual children exactly once")
    accepted, bindings, retained_children, stopped_rows = {}, [], [], []
    for row, (name, backend, side) in zip(children, expected):
        need(row["independently_replayed"] is True, "original complete child replay returned")
        replay_path = scope / "qualification" / ("complete-child-readback-" + name + ".json")
        need(row["child"]["path"] == str(replay_path), "exact complete original child readback path")
        replay, replay_fact, unused = G.read_value(base, env, replay_path, row["child"])
        child_root = scope / "qualification/children" / name
        child, child_fact, unused = G.read_value(base, env, child_root / "child-report.json", replay["child"])
        observed, suite_fact, unused = G.read_value(base, env, child_root / "suite-report.json", replay["suite"])
        need(child["schema"] == "heptatorch.public-predicate-extension.actual-finite-child.v1"
             and child["status"] == "PASS_COMPLETE_ACTUAL_FINITE_PREDICATE_CHILD"
             and child["fixture"] == pin and child["public_source_fixture"] == D.SOURCE
             and child["predicate_operation"] == operation and child["predicate_opcode"] == opcode
             and child["backend"] == backend and child["side"] == side
             and child["complete_suite_report"] == suite_fact
             and child["primary_present"] is False and child["complete_retention_errors"] == [],
             "complete original child and suite remain bound to their exact physical facts")
        modules["suite"].validate_operation(observed, plan, originals)
        modules["suite"].validate_suite(observed, plan, backend == "native")
        data = child_root / ("reference-adapter" if backend == "torch" else "native-adapter")
        for case in observed["paired"]:
            for field in ("input", "output", "output_after_input_release"):
                modules["suite"].read_observation(base, data, case[field])
        custody.recorded_inputs(env, child["complete_original_inputs_after"])
        if backend == "native":
            binding = replay["complete_actual_binding"]
            need(binding == child["complete_actual_binding"] and binding["cold_side"] == side
                 and binding["public_source_fixture"] == D.SOURCE
                 and binding["build_fixture"] == S["common_build_fixture"]
                 and binding["source_construction"] == S["source_construction"]
                 and binding["union_source_inputs"] == S["union_source_inputs"]
                 and binding["public_runtime_component"] == S["runtime_loading_component"],
                 "same whole current source construction and exact cold-side binding")
            stopped = replay["complete_stopped_native_replay"]
            need(stopped["predicate_operation"] == operation and stopped["predicate_opcode"] == opcode
                 and stopped["actual_predicate_frame_count"] ==
                     len(stopped["complete_predicate_frame_checks"]) == 158
                 and all(item["operation"] == operation and item["opcode"] == opcode
                         for item in stopped["complete_predicate_frame_checks"]),
                 "all original158 full request-frame proofs retained for this actual child")
            need(stopped["status"] == "PASS_COMPLETE_ORIGINAL_NATIVE_FILES_JOURNAL_FRAMES_OWNER_AND_BYTES"
                 and stopped["native_child_side"] == side and stopped["new_native_execution"] is False
                 and stopped["original_Runtime_or_Session_overridden"] is False
                 and stopped["complete_checkpoint_count"] == 791
                 and stopped["complete_empty_Owner_count"] == len(observed["complete_empty_Owner_checks"]) == 159
                 and len(stopped["complete_original_tensor_replays"]) == 4 * len(observed["paired"]) == 632
                 and all(item["all84_words_equal"] is True
                         and item["all_complete_public_fields_and_bytes_equal"] is True
                         for item in stopped["complete_original_tensor_replays"])
                 and stopped["complete_checkpoint_count"] ==
                     len(stopped["complete_original_tensor_replays"]) + stopped["complete_empty_Owner_count"],
                 "every original complete metadata and empty Owner replay backs the checkpoint population")
            stopped_rows.append(stopped)
            bindings.append(binding)
        accepted[name] = dict(suite=observed, data=data)
        retained_children.append(dict(name=name, replay=replay_fact, child=child_fact, suite=suite_fact))
    comparisons = joined["complete_comparison_readbacks"]
    pairs = (("native-a-reference", "native-a", "torch", False),
             ("native-b-reference", "native-b", "torch", False),
             ("native-cold-consistency", "native-a", "native-b", True))
    need(type(comparisons) is list and [row["name"] for row in comparisons] == [row[0] for row in pairs],
         "all three complete reference and cold pairs exactly once")
    retained_pairs = []
    for row, (name, left, right, cold) in zip(comparisons, pairs):
        current = modules["suite"].compare_operation(
            base, accepted[left]["suite"], accepted[right]["suite"],
            accepted[left]["data"], accepted[right]["data"], plan, cold=cold)
        saved, physical, raw = G.read_value(base, env,
            scope / "qualification" / ("comparison-" + name + ".json"), row["file"])
        need(raw == base.encode(current)
             and current["status"] == "PASS_ALL158_COMPLETE_STRICT_PUBLIC_ISFINITE_COMPARISONS"
             and current["comparison_count"] == len(current["complete_comparisons"]) == 158
             and all(item["equal"] is True for item in current["complete_comparisons"])
             and current["predicate_operation"] == operation and current["predicate_opcode"] == opcode
             and current["original_strict_comparator_unchanged"] is True
             and row["complete_compared_rows"] == 158 and row["full_saved_body_equal"] is True,
             "entire original raw-byte strict comparator replay without any tolerance")
        retained_pairs.append(dict(name=name, file=physical, whole_original_comparator_replayed=True,
                                   complete_equal_rows=len(current["complete_comparisons"])))
    need(bindings == joined["complete_actual_bindings"] == collected["complete_actual_bindings"],
         "all original child admission bindings agree byte-for-byte")
    counts = dict(actual_native_reference_comparisons=sum(row["complete_equal_rows"]
                      for row in retained_pairs[:2]),
                  actual_native_cold_consistency_checks=retained_pairs[2]["complete_equal_rows"],
                  actual_complete_empty_Owner_checks=sum(len(accepted[name]["suite"]["complete_empty_Owner_checks"])
                      for name in ("native-a", "native-b")),
                  actual_complete_native_checkpoint_replays=sum(row["complete_checkpoint_count"] for row in stopped_rows),
                  actual_complete_predicate_frames=sum(len(row["complete_predicate_frame_checks"]) for row in stopped_rows),
                  actual_native_children=2, actual_fixed_Torch_children=1)
    for key, expected in counts.items():
        need(joined[key] == expected, "complete independently backed operation population " + key)
    need(counts == dict(actual_native_reference_comparisons=316,
         actual_native_cold_consistency_checks=158, actual_complete_empty_Owner_checks=318,
         actual_complete_native_checkpoint_replays=1582, actual_complete_predicate_frames=316,
         actual_native_children=2, actual_fixed_Torch_children=1),
         "original complete finite operation population")
    return dict(operation=operation, opcode=opcode, fixture=pin, joint=joined_fact,
                collection=collected_fact, complete_source_gates=source,
                complete_outer_readback=outer, complete_child_readbacks=retained_children,
                complete_comparison_readbacks=retained_pairs, complete_actual_bindings=bindings,
                counts=counts, status="PASS_COMPLETE_OPERATION_REPLAY")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--program-sha256", required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual unchanged isolated CPython3.12")
    root, common = args.repository.absolute(), args.scope.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and common.resolve(strict=True) == common and common.is_dir()
         and not common.is_relative_to(root), "exact checkout and same-job output scope")
    need(identity(Path(__file__).resolve(strict=True).read_bytes())["sha256"] == args.program_sha256,
         "whole caller-bound join program")
    output = common / "five-operation-joint"
    need(not output.exists(), "fresh complete five-operation join directory")
    output.mkdir()
    report = dict(schema="heptatorch.public-predicate-extension.complete-five-operation-joint.v1",
        status="ENTERED", operations=[], complete_primary=None, complete_retention_errors=[],
        new_native_execution=False, new_Torch_execution=False, new_HIA_compiler_execution=False,
        source_predictions_used_as_oracle=False, full_domain_qualification=False,
        original_isfinite_qualification_transferred=False, original485_qualification_transferred=False)
    primary, base, env = None, None, None
    try:
        G = load_gate(root)
        first = types.SimpleNamespace(repository=root, scope=common / OPERATIONS[0],
            operation=OPERATIONS[0], program_sha256=GATE["sha256"])
        unused, unused_scope, D, initial, initial_pin, S, P, base, custody, env, private, W = G.context(first)
        env["inputs"].read(Path(__file__).resolve(strict=True))
        env["inputs"].read(root / GATE["path"], GATE)
        for operation, opcode in zip(OPERATIONS, OPCODES):
            try:
                result = one(G, root, common, operation, opcode, D, initial, S, P, base, custody, env, W)
                report["operations"].append(result)
            except BaseException as error:
                report["operations"].append(dict(operation=operation, opcode=opcode,
                    status="FAIL_COMPLETE_OPERATION_REPLAY", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("another complete operation failed: " + operation + ": " + repr(error))
        need(primary is None and len(report["operations"]) == 5
             and all(row["status"] == "PASS_COMPLETE_OPERATION_REPLAY" for row in report["operations"]),
             "all five complete current operations succeeded")
        bindings = [binding for row in report["operations"] for binding in row["complete_actual_bindings"]]
        need(len(bindings) == 10 and [row["cold_side"] for row in bindings] == ["a", "b"] * 5,
             "ten actual independently closed native children")
        shared_fields = ("source", "native", "public_source_fixture", "build_fixture",
                         "source_construction", "union_source_inputs", "public_runtime_component")
        shared = {key:bindings[0][key] for key in shared_fields}
        need(all({key:binding[key] for key in shared_fields} == shared for binding in bindings),
             "all five operations use the same complete source, canonical admission and two-cold-build image")
        report["complete_common_native_binding"] = shared
        report["counts"] = {key:sum(row["counts"][key] for row in report["operations"])
                            for key in report["operations"][0]["counts"]}
        need(report["counts"] == dict(actual_native_reference_comparisons=1580,
             actual_native_cold_consistency_checks=790, actual_complete_empty_Owner_checks=1590,
             actual_complete_native_checkpoint_replays=7910, actual_complete_predicate_frames=1580,
             actual_native_children=10, actual_fixed_Torch_children=5),
             "all five entire finite populations")
        report["status"] = "PASS_COMPLETE_FIVE_PREDICATES1580_REFERENCE_790COLD_1590EMPTY_7910CHECKPOINTS"
    except BaseException as error:
        if primary is None:
            primary = error
        elif error is not primary:
            primary.add_note("five-operation join also failed: " + repr(error))
    finally:
        if env is not None:
            try:
                report["complete_original_inputs_after"] = env["inputs"].finish()
            except BaseException as error:
                report["complete_retention_errors"].append(complete_error(error))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("whole final custody also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None:
            report["status"] = "FAIL_COMPLETE_FIVE_PREDICATE_JOINT"
            report["complete_primary"] = complete_error(primary)
        try:
            if base is None:
                raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
                with (output / "report.json").open("xb") as stream:
                    stream.write(raw)
                need((output / "report.json").read_bytes() == raw, "complete early failure retained")
            else:
                fact = base.write(output / "report.json", report)
                need(base.whole(fact["path"])[1] == fact, "complete final report readback")
                base.write(output / "gate.json", dict(status=report["status"], report=fact,
                    counts=report.get("counts"), primary_present=primary is not None,
                    new_native_execution=False, new_Torch_execution=False,
                    full_domain_qualification=False, original_isfinite_qualification_transferred=False))
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete final report retention failed: " + repr(error))
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], counts=report["counts"],
                          new_native_execution=False, new_Torch_execution=False), sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
