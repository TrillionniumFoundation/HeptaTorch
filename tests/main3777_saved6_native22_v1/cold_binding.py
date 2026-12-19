#!/usr/bin/env python3
"""Pure complete same-execution binding to the original source and cold gates."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "48134495f79d2e4c40b616616de06949de91334aee4179423fdd6ffddf1ab89d"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import stat

import types

GATE = "tools/current_runtime/main3777_matrix_native_v1"
FIXED_SOURCE = dict(bytes=12194906, sha256="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42")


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
        module, proof = G.load(producer_root / path, "Int64original94_gate_" + name.replace(".", "_"),
                               value["producer_inputs"][path])
        code[name] = proof
        return module

    C, source, controller = gate("common.py"), gate("source.py"), gate("run.py")
    contract = C.decode(reads.bind(producer_root / GATE / "contract.json",
                                   value["producer_inputs"][GATE + "/contract.json"]))
    G.need(contract["candidate"] == FIXED_SOURCE == value["source"]
           and contract["functions"] == 3777 and contract["units"] == 63
           and contract["cold_builds"] == 2 and contract["expected_application_compiler_linker_children"] == 128
           and contract["baseline_commit"] == value["native_gate"]["baseline_commit"]
           and contract["upstream_commit"] == value["native_gate"]["upstream_commit"],
           "entire fixed combined3439 native gate; separate native and reference baselines")
    fixed = C.bind_inputs(native_baseline, contract)
    old, supervisor = source.originals(fixed, native_baseline, contract)
    old_code = G.verify_actual(old, native_baseline / source.ORIGINAL_COLD,
                               contract["base_inputs"][source.ORIGINAL_COLD])
    supervisor_code = G.verify_actual(supervisor, native_baseline / source.SUPERVISOR,
                                      contract["base_inputs"][source.SUPERVISOR])
    registry_raw = reads.bind(root / "run.json")
    registry = C.decode(registry_raw)
    G.need(registry["schema"] == "heptatorch.main3777.qualified-streamed-linker.actual-native-build-run.v1"
           and registry["source"] == FIXED_SOURCE
           and registry["status"] == "PASS_COMPLETE_MAIN3777_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"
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
    G.need(value["application_execution_enabled"] is True
           and type(value["required_runtime_identity"]) is dict
           and original["native"] == value["required_runtime_identity"],
           "exact current3777 runtime accepted by the complete independent prior gate evidence")
    G.need(original["status"] == "PASS_EXACT_MAIN3777_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"
           and original["source"] == FIXED_SOURCE and original["functions"] == 3777
           and original["units_per_cold"] == 63 and original["independently_produced_objects"] == 126
           and original["application_compiler_linker_children"] == 128
           and original["separately_recorded_fresh_linker_children"] == 8
           and len(original["complete_compared_files"]) == 130,
           "complete combined3439 double-cold population")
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
    reader = types.ModuleType("Int64original94_derived_combined3439_cold_reader")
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
    rebuilt = reader.execute(cold_root, native_baseline, upstream, contract,
                             root / "streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler",
                             {side: root / "streamed-linker" / ("cold-" + side) / "generator-session-linker-object-stream"
                              for side in ("a", "b")}, seed)
    G.need(rebuilt == original, "every field of the complete actual cold report reconstructed by the unchanged gates")
    proof, source_binding = source.bind(source_root, native_baseline, contract)
    admitted = phase_reports["source"]["complete_report"]
    G.need(admitted["complete_source_proof"] == proof and admitted["complete_source_binding"] == source_binding,
           "entire actual combined3439 source proof rechecked")
    G.need(proof["source"] == FIXED_SOURCE and proof["Owner_source"] == value["required_Owner"]
           and proof["actual_source_result"]["complete_result"]["Owner_source"] == value["required_Owner"]
           and len(proof["actual_source_result"]["complete_result"]["complete_support_import_ABIs"]["owners"]) == 21,
           "complete actual current3777 literal and all21 Owner imports")
    actual_owner = reads.bind(source_root / "frozen63/units/owners.hepta", value["required_Owner"])
    owner_files = {"admission/frozen63/units/owners.hepta": G.identity(actual_owner)}
    candidate = source_root / "complete-source/composed.hepta"
    core = reads.bind(candidate, FIXED_SOURCE)
    decoder = G.original_observer_source(core)
    bridge, bridge_code = G.local("source_binding.py")
    bridge_raw = reads.bind(HERE / "source-binding.json", value["local_inputs"]["source-binding.json"])
    bridge_data = bridge.parse(bridge_raw)
    donor_files = []
    for row in bridge_data["donor_source_parts"]["parts"]:
        pin = {key: row[key] for key in ("bytes", "sha256")}
        path = producer_root / row["path"]
        G.need(value["producer_inputs"][row["path"]] == pin,
               "every original donor part is a fixed complete current producer input")
        reads.bind(path, pin)
        donor_files.append(dict(ordinal=row["ordinal"], source_path=row["path"],
                                path=str(path), identity=pin))
    historical_parent, full_bridge = bridge.bind_received(core, bridge_raw, donor_files, reads.bind)
    G.need(bridge.OWNER == value["required_Owner"] and bridge.SOURCE == FIXED_SOURCE,
           "complete current bridge uses exact Owner and source")
    profile = value["profile_name"]
    G.need(profile in ("original94", "bool25", "saved6_22"), "one fixed application profile")
    fields = {}
    if profile == "original94":
        view_raw = reads.bind(HERE / "original-view-contracts.json",
                              value["local_inputs"]["original-view-contracts.json"])
        views = G.parse(view_raw)
        definitions = bridge.functions(core)
        G.need(len(views) == 10 and all(definitions[name] == body.encode("ascii")
                                      for name, body in views.items()),
               "all ten complete original94 create/view/release contracts")
        fields.update(complete_original94_creation_view_release_contracts={
                         name: dict(identity=G.identity(body.encode("ascii")), complete_source=body)
                         for name, body in views.items()},
                      original94_fixture=value["original94_fixture"],
                      original_actual_Torch_reference_received=False, Torch_executed_this_run=False)
    else:
        memory, memory_code = G.local("observer.py")
        abi = memory.validate_source(core)
        cases, cases_code = G.local("cases.py")
        G.need(abi["complete_functions"] == full_bridge["complete_current_owner_ABI"]["complete_functions"],
               "current full69 observer bodies agree with the complete source bridge")
        fields.update(complete_owner_source_abi=abi, complete_observer_code=memory_code,
                      complete_case_code=cases_code)
        if profile == "bool25":
            contract_raw = reads.bind(HERE / "source-contract.json", cases.SOURCE_CONTRACT)
            normal = cases.validate_source(core, contract_raw)
            G.need(normal == full_bridge["complete_current_Bool_source"],
                   "same full current256 Bool/I64 source dependencies")
            fields.update(complete_current_source_binding=normal,
                          complete_bool_not25_contract_source=normal)
        else:
            legacy = G.parse(reads.bind(HERE / "legacy-protocol-evidence.json",
                                        value["local_inputs"]["legacy-protocol-evidence.json"]))
            created = G.parse(reads.bind(HERE / "created-leaf-protocol-evidence.json",
                                         value["local_inputs"]["created-leaf-protocol-evidence.json"]))
            fields.update(complete_current_source_binding=full_bridge,
                          complete_legacy_inline_contract_source=cases.validate_legacy_protocol_source(historical_parent, legacy),
                          complete_original147_created_leaf_contract_source=cases.validate_created_leaf_protocol_source(historical_parent, created))
    images = {}
    for side in ("a", "b"):
        directory = cold_root / side / "native"
        for relative in ("source/units/owners.hepta", "native/owners.hepta"):
            path = cold_root / side / relative
            G.need(reads.bind(path, value["required_Owner"]) == actual_owner,
                   "same full26483 Owner in the actual partition and native side")
            owner_files["cold/" + side + "/" + relative] = G.identity(actual_owner)
        G.need(reads.bind(directory / "runtime.hepta", FIXED_SOURCE) == core,
               "complete original native core, no substituted source")
        image = reads.bind(directory / "heptatorch", original["native"])
        images[side] = dict(source_path=str(directory / "runtime.hepta"), source=FIXED_SOURCE,
                            runtime_path=str(directory / "heptatorch"), native=G.identity(image),
                            role="independent cold build of the same exact-main3777 source")
    G.need(reads.bind(root / "run.json") == registry_raw, "entire actual original registry unchanged")
    return dict(schema="heptatorch.main3777.three-application.actual-cold-binding.v1",
                status="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING",
                application_profile=value["profile_name"],
                source_only_reader=True, compiler_executed_by_reader=False, native_executed_by_reader=False,
                Torch_executed_by_reader=False, native_application_qualified=False, qualification="HOLD",
                source=FIXED_SOURCE, Owner_source=value["required_Owner"],
                complete_actual_Owner_files=owner_files,
                complete_source_admission=admitted, complete_cold_admission=original,
                complete_original_decoder_bodies=decoder,
                complete_all_application_source_binding=full_bridge,
                complete_current_source_binding_code=bridge_code,
                complete_donor_source_files=donor_files,
                complete_actual_gate_code=code, complete_actual_original_native_gate_code=old_code,
                complete_original_supervisor_code=supervisor_code,
                complete_cold_reader_derivation=ledger, complete_actual_cold_reader_code=reader_code,
                complete_original_registry=registry, complete_phase_reports=phase_reports,
                native_gate_fixed_inputs=fixed.finish(), images=images,
                original_complete_native_image_checks_replayed=True,
                runtime_compiler_linker_children=128, separately_qualified_fresh_linker_children=8,
                application_source_custody=reads.unchanged(), **fields)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root", "native-baseline", "upstream", "source", "cold", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.main3777.three-application.actual-cold-binding.v1",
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
