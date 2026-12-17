#!/usr/bin/env python3
"""Supervise a complete native/pure session group or the four unchanged auxiliary processes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

FIX_HERE = Path(__file__).resolve().parent
HERE = FIX_HERE
ORIGINAL_FIX_HERE = FIX_HERE.parent / "typed_triangle_launch_v2"
ROOT = HERE.parents[1]
BASE = HERE.parent / "typed_triangle_scoped_complete2487_v1"
_PATH = HERE / "native_admission.py"
_RAW = _PATH.read_bytes()
if hashlib.sha256(_RAW).hexdigest() != "4fabb42b5586bf5266d3ac14b5dedd66c694c72ffd83eda895f689d4341184fb":
    raise ValueError("whole typed2440 source and process admission")
_SPEC = importlib.util.spec_from_file_location("typed3104_complete_supervision_admission", _PATH)
admission = importlib.util.module_from_spec(_SPEC)
exec(compile(_RAW, str(_PATH), "exec", dont_inherit=True, optimize=0), admission.__dict__)
if _PATH.read_bytes() != _RAW:
    raise ValueError("whole supervision admission changed during import")
need = admission.need
fix_source = admission.load(ORIGINAL_FIX_HERE / "source.py", "typed3104_complete_receipt_directory_source",
    "db4468abaa33084d191220a2a81fcdc1ce4cad64735de061765402e533923ffc")
fix_predicates = admission.load(BASE / "predicates.py", "typed3104_complete_actual_launcher_CodeTypes",
    "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2")
page_source = admission.load(BASE / "source.py", "typed3104_complete_canonical_leaf_receiver_source",
    "66f152b7c8e401f4ce64641576e02cb6ccf87e685286fc8813445ba419c77933")
plan = admission.load(HERE / "plan.py", "typed3104_actual_complete_session_partition",
    "998b3b01eaf684b37de9fc69893f4af0ec2bf5fb7c9835668d2df04f1fde95e4")
binding = admission.load(HERE / "binding.py", "typed3104_actual_whole_build_content",
    "49af2dea28bed88d41f0843a10642b976a9edccf2c395d75716f0a493e926184")
custody = admission.load(HERE / "custody.py", "typed3104_actual_restored_private_custody",
    "eec93ab5ec393f4f6e86158876189d2c5954da3b61837eb408a32d5ad590e19c")


def stages(binary, candidate, reference, output, domain_reference, mode, group=None):
    common = ["--binary", str(binary), "--candidate", str(candidate)]
    rows = [
        ("native", "native.py", [*common, "--reference", str(reference), "--output", str(output / "native")], 7200),
        ("replay", "replay.py", [*common, "--reference", str(reference), "--native", str(output / "native"),
                                "--output", str(output / "replay")], 7200),
        ("negative-native", "negative.py", ["--mode", "native", *common, "--reference", str(domain_reference),
                                           "--output", str(output / "negative-native")], 600),
        ("negative-replay", "negative.py", ["--mode", "replay", *common, "--reference", str(domain_reference),
                                           "--native", str(output / "negative-native"),
                                           "--output", str(output / "negative-replay")], 600),
        ("resources-native", "resources.py", ["--mode", "native", *common, "--reference", str(reference),
                                              "--output", str(output / "resources-native")], 1800),
        ("resources-replay", "resources.py", ["--mode", "replay", *common, "--reference", str(reference),
                                              "--native", str(output / "resources-native"),
                                              "--output", str(output / "resources-replay")], 1800),
    ]
    need(mode in ("group","auxiliary"), "one explicit real process group")
    if mode == "group":
        plan.select(plan.fixtures.cases(),group)
        return [(name,HERE / file,[*argv,"--group-index",str(group)],timeout)
                for name,file,argv,timeout in rows[:2]]
    need(group is None, "auxiliary stages are not a selected main session group")
    return [(name,HERE / file,argv,timeout) for name,file,argv,timeout in rows[2:]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "candidate", "reference", "domain-reference", "output",
                 "restoration", "private-prefix", "evidence"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--mode", choices=("group","auxiliary"), required=True)
    parser.add_argument("--group-index", type=int)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "host Python -I -S -B")
    binary, candidate, reference = [getattr(args, name).resolve(strict=True)
                                    for name in ("binary", "candidate", "reference")]
    domain_reference = args.domain_reference.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = admission.reference.Inputs()
    build = admission.bind(binary, candidate)
    sources = admission.source_inventory(inputs)
    source_fix = fix_source.bind(inputs)
    page_fix = page_source.check(inputs)
    actual_page_guard = fix_predicates.assert_actual_module(page_source)
    actual_launcher = fix_predicates.assert_actual_module(sys.modules[__name__])
    actual_source_guard = fix_predicates.assert_actual_module(fix_source)
    own_ledger = inputs.json(HERE / "source-edits.json")
    own_source = admission.load(HERE / "check.py", "typed2877_complete_session_receiving_guard",
        own_ledger["current_files"]["check.py"]["sha256"])
    own_proof = own_source.source_check(own_source)
    need(own_proof["native_execution_activation"]["enabled"] is True,
         "full3104 native execution is held until a reviewed repaired exact-image first16 success")
    own_code = fix_predicates.assert_actual_module(own_source)
    actual_receiving_modules = {name:fix_predicates.assert_actual_module(value)
        for name,value in (("plan",plan),("binding",binding),("custody",custody),("admission",admission))}
    purpose = "session-group-production" if args.mode == "group" else "auxiliary-production"
    restored, restoration_identity = custody.restoration(args.restoration,purpose)
    inputs.read(args.restoration,restoration_identity)
    current_manifest = output / "current-private-manifest.json"
    custody.prepare_manifest(args.private_prefix, args.evidence / "private-copy-manifest.json", current_manifest)
    private_before = custody.bind(args.private_prefix,args.evidence,args.restoration,purpose,current_manifest)
    process_path = ROOT / "tests/current_runtime_process.py"
    supervisor = admission.load(process_path, "typed3104_unchanged_complete_process_supervisor",
        admission.reference.ORIGINAL_PINS[process_path.relative_to(ROOT).as_posix()])
    planned = stages(binary, candidate, reference, output, domain_reference, args.mode, args.group_index)
    selection = plan.select(plan.fixtures.cases(),args.group_index) if args.mode == "group" else None
    report = dict(schema="heptatorch.scoped-main-typed-triangle.groups-supervised.v1",
        status="RUNNING", build=build, sources=sources, planned_stages=len(planned), stages=[],
        mode=args.mode, group=args.group_index, complete_session_partition=selection,
        complete_receiving_source=own_proof, actual_receiving_guard_CodeTypes=own_code,
        actual_receiving_modules=actual_receiving_modules,
        complete_build_content=binding.content_build(build), build_content_projection_scope=binding.scope(),
        complete_restoration=restored, restoration_path=str(args.restoration.resolve(strict=True)),
        restoration_identity=restoration_identity,
        private_prefix=str(args.private_prefix.resolve(strict=True)), evidence_root=str(args.evidence.resolve(strict=True)),
        current_private_manifest=str(current_manifest.resolve(strict=True)),
        complete_restored_private_custody_before=private_before,
        whole3104_execution_claimed_by_this_process=False,
        production_functions=2877,production_source=admission.SOURCE,
        historical2492_prestate_identity_claimed=False,
        frozen_first16_native_qualification_transferred=False,
        frozen_auxiliary_native_qualification_transferred=False,
        activation_record=list(plan.ACTIVATION),
        main_session_activation_frames=selection["selected"]["selected_sessions"] if selection is not None else 0,
        separate_resource_activation_frames=12 if args.mode == "auxiliary" else 0,
        noncontiguous_v2_activation_frames=0,
        activation_frames_in_original_numerical_counters=False,
        original_current2487_failed_run=49995519702,original_current2487_failure_reclassified=False,
        current_domain_actual_reference=str(domain_reference),
        original_supported_forward_requests_required=8,original_direct_refusals_required=16,
        companion_forward_requests_required=8,companion_refusals_required=16,
        historical24_refusal_qualification_transferred=False,
        launcher_source_fix=source_fix, actual_launcher_entry=actual_launcher,
        actual_launcher_source_guard=actual_source_guard,
        initial_page_source_fix=page_fix["complete_original_initial_page_source"],
        actual_initial_page_source_guard=page_fix["complete_original_initial_page_guard_CodeTypes"],
        canonical_leaf_source_fix=page_fix["complete_original_canonical_source"],
        actual_canonical_leaf_source_guard=page_fix["complete_original_canonical_guard_CodeTypes"],
        scoped_positive64_source_fix=page_fix["complete_original_scoped_source"],
        actual_scoped_positive64_source_guard=page_fix["complete_original_scoped_guard_CodeTypes"],
        scoped_complete2487_source_fix=page_fix, actual_scoped_complete2487_source_guard=actual_page_guard,
        latest_original_positive64_failed_run=49957146730, latest_original_positive64_failure_reclassified=False,
        scoped_positive64_failed_run=49912204253, scoped_positive64_failure_reclassified=False,
        separate_parent88_and_boundary_controls_required=True,
        initial_page_failed_run=49744537836, initial_page_failure_reclassified=False,
        native_HIA_changed=True,
        canonical_leaf_failed_run=49804650246, canonical_leaf_diagnostic_run=49854344872,
        canonical_leaf_failure_reclassified=False, public_qualification="HOLD",
        original_failed_run=49723453428, original_failure_reclassified=False,
        full_pytorch_rewrite_complete=False, old_native_qualification_transferred=False,
        private_reference_and_final_qualification_required=True)
    try:
        for name, file, argv, timeout in planned:
            full = [sys.executable, "-I", "-S", "-B", str(HERE / file), *argv]
            directory = output / "processes" / name
            directory.mkdir(parents=True, exist_ok=False)
            receipt = supervisor.execute(full, directory, timeout, cwd=ROOT)
            complete = admission.reference.completed(receipt, directory, inputs)
            need(receipt["argv"] == full, "actual supervised complete original entry and exact arguments")
            result_path = output / name / "report.json"
            result = inputs.json(result_path)
            wanted_activations = (selection["selected"]["selected_sessions"] if args.mode == "group"
                                  else 12 if name.startswith("resources-") else 0)
            need(result["explicit_activation_frames"] == wanted_activations,
                 "exact separate real activation population for this physical native/pure entry")
            report["stages"].append(dict(name=name, argv=full, timeout_seconds=timeout,
                receipt=complete, result=admission.reference.byte_identity(inputs.read(result_path)),
                actual_status=result["status"], actual_pid=receipt["pid"]))
            print(admission.canonical(dict(stage=name, status=result["status"], completed=len(report["stages"]),
                                            planned=len(planned))), flush=True)
        report["post_execution_build"] = admission.bind(binary, candidate)
        need(report["post_execution_build"] == build and admission.source_inventory(inputs) == sources,
             "entire actual current source/cold/ELF and all producers unchanged")
        need(fix_source.bind(inputs) == source_fix
             and fix_predicates.assert_actual_module(sys.modules[__name__]) == actual_launcher
             and fix_predicates.assert_actual_module(fix_source) == actual_source_guard,
             "entire actual corrected launcher, source inverses and live CodeTypes unchanged")
        need(page_source.check(inputs) == page_fix
             and fix_predicates.assert_actual_module(page_source) == actual_page_guard,
             "complete unused-first-page source, method controls and actual full CodeTypes unchanged")
        need(own_source.source_check(own_source) == own_proof
             and fix_predicates.assert_actual_module(own_source) == own_code
             and {name:fix_predicates.assert_actual_module(value)
                  for name,value in (("plan",plan),("binding",binding),("custody",custody),("admission",admission))} == actual_receiving_modules,
             "whole receiving source, group plan, explicit projection and actual CodeTypes remain unchanged")
        private_after = custody.bind(args.private_prefix,args.evidence,args.restoration,purpose,current_manifest)
        need(private_after == private_before, "every restored current private physical file remains unchanged locally")
        binding.require_local(build,report["post_execution_build"])
        report.update(status=("PASS_SUPERVISED_COMPLETE_TYPED2877_SESSION_GROUP" if args.mode == "group" else
                              "PASS_SUPERVISED_COMPLETE_TYPED2877_ORIGINAL_AUXILIARIES"),
                      complete_restored_private_custody_after=private_after,
                      all_inputs_unchanged=True, complete_inputs=inputs.recheck())
    except BaseException as exc:
        report.update(status="FAIL_SUPERVISED_TYPED2877_SESSION_GROUP_OR_AUXILIARIES",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        admission.reference.dump(output / "report.json", report)
    print(admission.canonical(dict(status=report["status"], stages=len(report["stages"]),
                                    private_reference_and_final_qualification_required=True)))


if __name__ == "__main__":
    main()
