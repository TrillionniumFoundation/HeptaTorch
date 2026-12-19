#!/usr/bin/env python3
"""Pure complete same-execution binding to the original source and cold gates."""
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
import json
import stat

import types

GATE = "tools/current_runtime/saved6_prefix_native3445_v1"
FIXED_SOURCE = dict(bytes=11342766, sha256="79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932")


def bind(producer_root, native_baseline, upstream, source_root, cold_root, output):
    value, reads = G.contract(), G.Reads()
    G.source_inventory(reads)
    G.need(source_root.name == "admission" and cold_root.name == "cold"
           and source_root.parent == cold_root.parent, "same original native gate evidence root")
    root = cold_root.parent
    code = {}
    for relative, expected in value["producer_inputs"].items():
        reads.bind(producer_root / relative, expected)

    def gate(name):
        path = GATE + "/" + name
        module, proof = G.load(producer_root / path, "native22_gate_" + name.replace(".", "_"),
                               value["producer_inputs"][path])
        code[name] = proof
        return module

    C, source, controller = gate("common.py"), gate("source.py"), gate("run.py")
    contract = C.decode(reads.bind(producer_root / GATE / "contract.json",
                                   value["producer_inputs"][GATE + "/contract.json"]))
    G.need(contract["candidate"] == FIXED_SOURCE == value["source"]
           and contract["functions"] == 3445 and contract["units"] == 63
           and contract["Owner_source"] == value["required_Owner"] == {"bytes":26483,"sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}
           and contract["cold_builds"] == 2 and contract["expected_application_compiler_linker_children"] == 128
           and contract["baseline_commit"] == value["native_gate"]["baseline_commit"]
           and contract["upstream_commit"] == value["native_gate"]["upstream_commit"],
           "entire fixed current3424 native gate; separate native and reference baselines")
    fixed = C.bind_inputs(native_baseline, contract)
    old, supervisor = source.originals(fixed, native_baseline, contract)
    old_code = G.verify_actual(old, native_baseline / source.ORIGINAL_COLD,
                               contract["base_inputs"][source.ORIGINAL_COLD])
    supervisor_code = G.verify_actual(supervisor, native_baseline / source.SUPERVISOR,
                                      contract["base_inputs"][source.SUPERVISOR])
    registry_raw = reads.bind(root / "run.json")
    registry = C.decode(registry_raw)
    G.need(registry["schema"] == "heptatorch.saved6_prefix3445.actual-native-build-run.v1"
           and registry["source"] == FIXED_SOURCE
           and registry["status"] == "PASS_COMPLETE_SAVED6_PREFIX3445_DOUBLE_COLD_BUILD_ONLY"
           and registry["failed_phases"] == [] and registry["earlier_failure_conclusions_changed"] is False
           and all(registry[k] is False for k in ("application_executed", "Torch_executed",
                                                 "runtime_qualified", "full_pytorch_rewrite_complete")),
           "whole actual build-only registry; no old runtime conclusion")
    phases = registry["phases"]
    G.need([row["phase"] for row in phases] in
           (list(controller.NORMAL), list(controller.NORMAL) + ["custody"]),
           "all ordered original build phases and only the optional original custody tail")
    workflow_path = producer_root / contract["workflow_path"]
    workflow_raw, workflow_fact = C.read(workflow_path)
    G.need(registry["complete_workflow"] == dict(identity=C.identity(workflow_raw), file=workflow_fact),
           "entire original gate workflow physical file unchanged")
    reads.bind(workflow_path, C.identity(workflow_raw))
    phase_reports = {}
    for row in phases:
        phase = row["phase"]
        report_path, expected = controller.EXPECTED[phase]
        directory = root / "processes" / phase
        argv = controller.command(phase, root, native_baseline, upstream, contract)
        G.need(row["status"] == "PASS" and row["report_path"] == report_path
               and row["output_directory"] == str(directory) and row["argv"] == argv
               and row["cwd"] == str(native_baseline) and row["timeout_seconds"] == 1800
               and row["all_fixed_inputs_unchanged"] is True,
               "actual original argv/cwd/budget and each completed producer")
        old.check_receipt(row["process_receipt"], directory)
        G.need(row["process_receipt"]["argv"] == argv and row["process_receipt"]["timeout_seconds"] == 1800,
               "actual full original supervisor receipt")
        for name in ("runner.json", "runner.stdout", "runner.stderr"):
            reads.bind(directory / name)
        report_raw = reads.bind(root / report_path, row["complete_producer_report"])
        report = C.decode(report_raw)
        G.need(report["status"] == row["producer_status"] == expected, "whole actual producer outcome")
        for path, recorded in row["complete_fixed_inputs"].items():
            raw, fact = C.read(Path(path), {k: recorded[k] for k in ("bytes", "sha256")})
            G.need(fact == recorded, "same complete original physical input")
            reads.bind(Path(path), C.identity(raw))
        phase_reports[phase] = dict(identity=C.identity(report_raw), complete_report=report)

    original = phase_reports["cold"]["complete_report"]
    G.need(original["status"] == "PASS_EXACT_SAVED6_PREFIX3445_DOUBLE_COLD_BUILD_ONLY"
           and original["source"] == FIXED_SOURCE and original["functions"] == 3445
           and original["units_per_cold"] == 63 and original["independently_produced_objects"] == 126
           and original["application_compiler_linker_children"] == 128,
           "complete current3424 double-cold population")
    # Preserve the whole original cold reader and every acceptance predicate.
    # Four explicit edits replace only already-completed execution/mkdir/save
    # actions with complete receipt reads; the producer inputs are not changed.
    cold_raw = reads.bind(producer_root / GATE / "cold.py",
                          value["producer_inputs"][GATE + "/cold.py"])
    ledger = G.parse(reads.bind(HERE / "cold-reader-edits.json", value["local_inputs"]["cold-reader-edits.json"]))
    derived = C.apply_edits(cold_raw, ledger)
    G.need(derived == reads.bind(HERE / "complete-cold-reader.py",
                                value["local_inputs"]["complete-cold-reader.py"]),
           "entire pinned read-only derivative and both full source inverses")
    reader = types.ModuleType("native22_derived_current3424_cold_reader")
    reader.__file__ = str(producer_root / GATE / "cold.py") + ":native22-readonly"
    compiled = compile(derived, reader.__file__, "exec", dont_inherit=True, optimize=0)
    exec(compiled, reader.__dict__)
    expected_codes = {x.co_name: x for x in compiled.co_consts if isinstance(x, types.CodeType)}
    actual_functions = {name: f for name, f in vars(reader).items()
                        if isinstance(f, types.FunctionType) and f.__module__ == reader.__name__}
    G.need(set(expected_codes) == set(actual_functions)
           == {"check_native_arguments", "execute", "native_pair"}, "all complete actual derived cold functions")
    reader_code = {}
    for name, fn in actual_functions.items():
        G.need(G.C.code_value(fn.__code__) == G.C.code_value(expected_codes[name]),
               "whole actual derived cold CodeType: " + name)
        reader_code[name] = G.C.code_value(fn.__code__)
    with (output / "complete-cold-reader.py").open("xb") as stream:
        stream.write(derived)
    G.dump(output / "complete-cold-reader-code.json", reader_code)
    seed = dict(schema="heptatorch.public32.original-native-stage.v1", phase="cold", status="IN_PROGRESS",
                supervised_processes=[], application_executed=False, Torch_executed=False,
                runtime_qualified=False, full_pytorch_rewrite_complete=False, qualification="HOLD")
    rebuilt = reader.execute(cold_root, native_baseline, contract,
                             root / "toolchain/hepta-stack-budget/native/stack-module-compiler",
                             root / "linker16/generator-session-linker-image16", seed)
    G.need(rebuilt == original, "every field of the complete actual cold report reconstructed by the unchanged gates")
    proof, source_binding = source.bind(source_root, native_baseline, contract)
    admitted = phase_reports["source"]["complete_report"]
    G.need(admitted["complete_source_proof"] == proof and admitted["complete_source_binding"] == source_binding,
           "entire actual current3424 source proof rechecked")
    G.need(proof["Owner_source"] == value["required_Owner"]
           and proof["complete_strict_source_result"]["Owner_source"] == value["required_Owner"]
           and proof["complete_strict_source_result"]["source"] == FIXED_SOURCE
           and len(proof["complete_strict_source_result"]["complete_Owner_import_ABIs"]) == 21,
           "whole actual3445 original checkers and every new Owner import ABI")
    actual_owner = reads.bind(source_root / "saved6-composition/owners.hepta", value["required_Owner"])
    owner_files = {"admission/saved6-composition/owners.hepta": G.identity(actual_owner)}
    candidate = source_root / "complete-source/composed.hepta"
    core = reads.bind(candidate, FIXED_SOURCE)
    decoder = G.original_observer_source(core)
    memory, memory_code = G.local("observer.py")
    abi = memory.validate_source(core)
    source_binding, source_binding_code = G.local("source_binding.py")
    source_binding_raw = reads.bind(HERE / "source-binding.json", value["local_inputs"]["source-binding.json"])
    historical_parent, current_source_binding = source_binding.bind(core, source_binding_raw)
    G.need(source_binding.OWNER == value["required_Owner"]
           and source_binding.parse(source_binding_raw)["complete_current_Owner"].encode("ascii") == actual_owner,
           "actual Owner is the complete exact26483 source required by this application")
    cases, cases_code = G.local("cases.py")
    legacy_evidence = G.parse(reads.bind(HERE / "legacy-protocol-evidence.json",
                                        value["local_inputs"]["legacy-protocol-evidence.json"]))
    legacy_source = cases.validate_legacy_protocol_source(historical_parent, legacy_evidence)
    created_evidence = G.parse(reads.bind(HERE / "created-leaf-protocol-evidence.json",
                                         value["local_inputs"]["created-leaf-protocol-evidence.json"]))
    created_source = cases.validate_created_leaf_protocol_source(historical_parent, created_evidence)
    images = {}
    for side in ("a", "b"):
        directory = cold_root / side / "native"
        for relative in ("source/units/owners.hepta", "native/owners.hepta"):
            actual_path = cold_root / side / relative
            G.need(reads.bind(actual_path, value["required_Owner"]) == actual_owner,
                   "same full actual Owner in partition and native build for each cold")
            owner_files["cold/" + side + "/" + relative] = G.identity(actual_owner)
        G.need(reads.bind(directory / "runtime.hepta", FIXED_SOURCE) == core,
               "complete original native core, no substituted source")
        image = reads.bind(directory / "heptatorch", original["native"])
        images[side] = dict(source_path=str(directory / "runtime.hepta"), source=FIXED_SOURCE,
                            runtime_path=str(directory / "heptatorch"), native=G.identity(image),
                            role="independent cold build of the same exact3424 source")
    G.need(reads.bind(root / "run.json") == registry_raw, "entire actual original registry unchanged")
    return dict(schema="heptatorch.rankn-f32-dag22-saved6-native3445.actual-cold-binding.v1",
                status="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING",
                source_only_reader=True, compiler_executed_by_reader=False, native_executed_by_reader=False,
                Torch_executed_by_reader=False, native_application_qualified=False, qualification="HOLD",
                source=FIXED_SOURCE, Owner_source=value["required_Owner"],
                complete_actual_Owner_files=owner_files,
                complete_source_admission=admitted, complete_cold_admission=original,
                complete_original_decoder_bodies=decoder, complete_owner_source_abi=abi,
                complete_current_source_binding=current_source_binding,
                complete_current_source_binding_code=source_binding_code,
                complete_legacy_inline_contract_source=legacy_source,
                complete_original147_created_leaf_contract_source=created_source, complete_case_code=cases_code,
                complete_actual_gate_code=code, complete_actual_original_native_gate_code=old_code,
                complete_original_supervisor_code=supervisor_code, complete_observer_code=memory_code,
                complete_cold_reader_derivation=ledger, complete_actual_cold_reader_code=reader_code,
                complete_original_registry=registry, complete_phase_reports=phase_reports,
                native_gate_fixed_inputs=fixed.finish(), images=images,
                application_source_custody=reads.unchanged())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root", "native-baseline", "upstream", "source", "cold", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.rankn-f32-dag22-saved6-native3445.actual-cold-binding.v1",
                  status="FAIL_ACTUAL_SOURCE_AND_COLD_BINDING",
                  native_executed_by_reader=False, Torch_executed_by_reader=False, qualification="HOLD")
    try:
        result = bind(args.producer_root.resolve(strict=True), args.native_baseline.resolve(strict=True),
                      args.upstream.resolve(strict=True), args.source.resolve(strict=True),
                      args.cold.resolve(strict=True), output)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        G.dump(output / "binding.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
