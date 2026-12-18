#!/usr/bin/env python3
"""Build factory3485 after isolated complete77, e891 and five original factory source gates."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
CUSTODY_SHA256 = "c770e95c36b5a021f65716a9e27b50e80fbf3aad0d6c3f22241f7777a1a39b58"
SUCCESSOR_COMMON = {"bytes": 9765, "sha256": "dd4d6f6143ce06b35de0f8661c4714a5e05a0ac505ce86daf242f94d89b84c15"}
DISK_FLOOR_BYTES = 20 * (1 << 30)
WORK_RESERVE_BYTES = 1 << 30
INITIAL_FREE_BYTES = DISK_FLOOR_BYTES + WORK_RESERVE_BYTES
CREATION_POLICY = {"file_creation_umask": 0o022, "scope": "dedicated_cold_backend_process", "restore_original_in_finally": True}


def custody():
    path = HERE / "custody.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CUSTODY_SHA256:
        raise AssertionError("whole fixed successor custody helper")
    spec = importlib.util.spec_from_file_location("e891_cold_custody", path)
    K = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)
    return K


def disk_result(free_bytes, initial):
    K = custody()
    K.need(type(free_bytes) is int and free_bytes >= 0 and type(initial) is bool, "strict actual disk measurement")
    required = INITIAL_FREE_BYTES if initial else DISK_FLOOR_BYTES
    return {"free_bytes": free_bytes, "original_floor_bytes": DISK_FLOOR_BYTES, "work_reserve_bytes": WORK_RESERVE_BYTES if initial else 0, "required_free_bytes": required, "passed": free_bytes >= required}


def canonical(K, path):
    path = Path(path)
    K.need(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir(), "canonical existing input directory")
    return path


def sources(parent_consumer, source_package, prepared, successor_consumer, successor_prepared, successor_module, parent_report_sha256, successor_report_sha256, expected_lock_sha256):
    """Read all fixed source ancestry without executing a permanent audit hook."""
    K=custody()
    paths={n:canonical(K,p) for n,p in (("parent_consumer",parent_consumer),("source_package",source_package),("prepared",prepared),("successor_consumer",successor_consumer),("successor_prepared",successor_prepared),("successor_module",successor_module))}
    _,own=K.bootstrap(HERE,expected_lock_sha256)
    K.read(paths["successor_consumer"]/"common.py",SUCCESSOR_COMMON,0o644)
    C=K.load(paths["successor_consumer"]/"common.py","factory3485_fixed_source_common")
    parent_K,source_consumers=C.bootstrap(paths["parent_consumer"],K.SUCCESSOR_SOURCE_LOCK)
    D=K.load(HERE/"derivation.py","factory3485_complete_cold_derivations")
    original_custody=K.read(paths["parent_consumer"]/"custody.py",D.PREVIOUS_CUSTODY,0o644)[0]
    derived_custody,custody_inverse=D.derive_custody(original_custody)
    K.need(K.read(HERE/"custody.py")[0]==derived_custody and K.same(K.parse_json(K.read(HERE/"custody-inverse.json")[0]),custody_inverse),"whole a7/e891/factory custody inverse")
    outer_inverses=D.verify_outer(K,HERE)
    S=K.load(paths["successor_consumer"]/"source.py","factory3485_fixed_complete_source_interface")
    raw,report_record=K.read(paths["successor_prepared"]/"report.json",mode=0o644)
    K.need(type(successor_report_sha256) is str and len(successor_report_sha256)==64 and K.pin(raw)["sha256"]==successor_report_sha256,"caller-pinned actual complete3485 source report")
    report=K.parse_json(raw)
    K.need(report["schema"]=="heptatorch.portable3485-factory.complete-source-admission.v1" and report["status"]==C.STATUS and report["profile"]==C.PROFILE and report["successor_cold_profile"]==K.PROFILE,"complete actual3485 source profile")
    K.need(K.same(report["source"],K.SOURCE) and K.same(report["parent_source"],K.E891_SOURCE) and K.same(report["base_source"],K.PARENT_SOURCE),"all three independent whole-source roles")
    for name,want in (("functions",3485),("units",30),("complete_base_source_input_count",77),("original_direct_source_roles",33),("inherited_admission_callees",193),("complete_factory_source_gates",5),("fixed_factory_producer_files",9),("original_writer_files",4)):
        K.need(type(report[name]) is int and report[name]==want,"complete original source population "+name)
    for name in C.FALSE_FLAGS:K.need(report[name] is False,"no source-to-native qualification transfer")
    for name,p in (("parent_consumer",paths["parent_consumer"]),("parent_source_package",paths["source_package"]),("parent_prepared",paths["prepared"]),("successor_module",paths["successor_module"]),("consumer_package",paths["successor_consumer"])):
        K.need(report[name]==str(p),"exact caller source role "+name)
    K.need(report["expected_parent_report_sha256"]==parent_report_sha256 and report["consumer_lock_sha256"]==K.SUCCESSOR_SOURCE_LOCK,"actual original and successor source locks")
    for name in ("e891_consumer","e891_prepared","e891_module","writer_basis"):paths[name]=canonical(K,Path(report[name]))
    e891_report_sha256=report["expected_e891_report_sha256"]
    source_args=types.SimpleNamespace(parent_consumer=paths["parent_consumer"],parent_source_package=paths["source_package"],parent_prepared=paths["prepared"],e891_consumer=paths["e891_consumer"],e891_prepared=paths["e891_prepared"],e891_module=paths["e891_module"],successor_module=paths["successor_module"],writer_basis=paths["writer_basis"],expected_parent_report_sha256=parent_report_sha256,expected_e891_report_sha256=e891_report_sha256,expected_inputs_sha256=K.SUCCESSOR_SOURCE_LOCK,output=paths["successor_prepared"])
    complete_inputs,e891_report=S.snapshots(C,parent_K,source_args,source_consumers)
    K.need(K.same(complete_inputs,report["inputs_before"]) and K.same(complete_inputs,report["inputs_after"]),"all77 base inputs, eighteen e891 producer inputs, actual consumers and complete factory inputs")
    copied={"producer":C.files(parent_K,paths["successor_prepared"]/"producer","producer",True),"writers":C.files(parent_K,paths["successor_prepared"]/"writer-basis","writers",True)}
    K.need(K.same(copied,report["copied_inputs"]),"all nine and four physically copied source inputs")
    output_census=K.census(paths["successor_prepared"])
    K.need(set(output_census)==set(report["output_census_before_report"])|{"report.json"} and K.same({n:r for n,r in output_census.items() if n!="report.json"},report["output_census_before_report"]),"entire current3485 source output population and original physical identities")
    original_path=paths["prepared"]/"source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    original_raw=K.read(original_path,D.ORIGINAL_BUILDER,0o644)[0]
    adapter_raw=K.read(paths["parent_consumer"]/"builder_adapter.py",D.PREVIOUS_ADAPTER,0o644)[0]
    derived,inverse=D.derive_backend(original_raw,adapter_raw)
    _,artifact_inverse=D.derive_artifact_reader(K.read(paths["parent_consumer"]/"binding.py",D.PREVIOUS_BINDING,0o644)[0])
    return {"paths":{n:str(p) for n,p in paths.items()},"parent_report_sha256":parent_report_sha256,"e891_report_sha256":e891_report_sha256,"successor_report_sha256":successor_report_sha256,"consumer_lock_sha256":expected_lock_sha256,"consumer_inputs":own,"source_consumers":source_consumers,"complete_source_inputs":complete_inputs,"complete_e891_report":e891_report,"copied_source_inputs":copied,"successor_report_record":report_record,"successor_report":report,"successor_output_census":output_census,"whole_builder_inverse":inverse,"whole_custody_inverse":custody_inverse,"whole_artifact_reader_inverse":artifact_inverse,"whole_outer_producer_inverses":outer_inverses},derived,original_raw


def source_namespace(context):
    p=context["paths"]
    return types.SimpleNamespace(parent_consumer=Path(p["parent_consumer"]),parent_source_package=Path(p["source_package"]),parent_prepared=Path(p["prepared"]),e891_consumer=Path(p["e891_consumer"]),e891_prepared=Path(p["e891_prepared"]),e891_module=Path(p["e891_module"]),successor_module=Path(p["successor_module"]),writer_basis=Path(p["writer_basis"]),expected_parent_report_sha256=context["parent_report_sha256"],expected_e891_report_sha256=context["e891_report_sha256"],expected_inputs_sha256=custody().SUCCESSOR_SOURCE_LOCK,output=Path(p["successor_prepared"]))


def source_command(context, python, result_path):
    a=source_namespace(context)
    argv=[python,"-I","-S","-B",str(Path(context["paths"]["successor_consumer"])/"source.py")]
    for name in ("parent_consumer","parent_source_package","parent_prepared","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","expected_parent_report_sha256","expected_e891_report_sha256","expected_inputs_sha256","output"):
        argv.extend(["--"+name.replace("_","-"),str(getattr(a,name))])
    return argv+["--verify","--result-output",str(result_path)]


def command_plan(context, output, python):
    K=custody();p=context["paths"]
    old=K.load(Path(p["parent_consumer"])/"build.py","factory3485_unchanged_a7_command_plan")
    result=old.command_plan(Path(p["prepared"]),Path(p["source_package"]),Path(output),context["parent_report_sha256"],K.PARENT_CONSUMER_LOCK,python)
    partition=result["commands"]["partition"]["argv"]
    K.need(partition.count("typed-leaf-overlap3478-v1")==1 and partition.count("hiaoverlap3478")==1,"exact original partition profile arguments")
    partition[partition.index("typed-leaf-overlap3478-v1")]="f64-autograd-factory3485-v1"
    partition[partition.index("hiaoverlap3478")]="hiafactory3485"
    for phase in ("before","after"):
        result["commands"]["source-"+phase]={"argv":source_command(context,python,Path(output)/"source-replays"/phase/"result.json"),"timeout_seconds":1200}
    return result


def source_check(K, context, value):
    K.need(value["schema"]=="heptatorch.portable3485-factory.complete-source-replay.v1" and value["status"]=="PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY","actual complete independent factory source replay")
    K.need(K.same(value["source"],K.SOURCE) and K.same(value["parent_source"],K.E891_SOURCE) and K.same(value["base_source"],K.PARENT_SOURCE) and value["all_original_fields_and_physical_identities_equal"] is True,"all complete a7/e891/factory boundaries")
    K.need(K.same(value["complete_original_result"],context["successor_report"]),"every actual source-admission field independently recomputed")
    for name in ("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete"):
        K.need(value[name] is False,"source replay scope "+name)
    K.need(set(value["all_five_original_cli_readbacks"])=={"source","writer-routes","source-relations","writer-controls","dispatch-domain"},"all five original factory CLI readbacks")
    return value


def successor_support(K, context, output):
    p = context["paths"]
    module = K.load(Path(p["successor_consumer"]) / "support.py", "e891_cold_complete_original_support")
    result = module.verify(K, Path(p["prepared"]), Path(p["successor_prepared"]) / "support-producer", Path(output) / "parent-aggregate.hepta", Path(output) / "aggregate.hepta")
    K.need(K.same(result, context["successor_report"]["complete_support"]), "entire support inverse, old and new sources, all unit bodies and signatures independently equal")
    return result


def preflight(args):
    K = custody()
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B and active assertions")
    context, derived, original = sources(args.parent_consumer, args.source_package, args.prepared, args.successor_consumer, args.successor_prepared, args.successor_module, args.expected_source_report_sha256, args.expected_successor_report_sha256, args.expected_lock_sha256)
    output = args.output
    K.need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent and not output.exists() and not output.is_symlink(), "fresh canonical independent cold output")
    for value in context["paths"].values():
        path = Path(value)
        K.need(not output.is_relative_to(path) and not path.is_relative_to(output), "fresh cold is outside every immutable source input")
    _, python_record = K.read(Path(sys.executable).resolve(strict=True))
    plan = {"schema": "heptatorch.factory3485.cold-plan.v1", "status": "SOURCE_PLAN_ONLY_NATIVE_NOT_STARTED", "profile": K.PROFILE, "source": K.SOURCE, "parent_source": K.E891_SOURCE, "base_source": K.PARENT_SOURCE, "context": context, "creation_policy": CREATION_POLICY, "python_argv0": sys.executable, "python_executable": python_record, **command_plan(context, output, sys.executable), "units": 30, "planned_native_compile_and_link_processes": 31, "original_native_tool_timeout_seconds": 120, "original_disk_floor_bytes": DISK_FLOOR_BYTES, "initial_work_reserve_bytes": WORK_RESERVE_BYTES, "required_initial_free_bytes": INITIAL_FREE_BYTES, "current_disk_admission": disk_result(shutil.disk_usage(output.parent).free, True), "full_source_replay_performed_by_this_plan": False, "compiler_executed": False, "native_application_executed": False, "Torch_executed": False, "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False}
    return plan, derived, original


def run_backend(K, backend, argv):
    """Set creation policy only in this dedicated process and restore on all exits."""
    original_argv = sys.argv
    original_umask = os.umask(0o022)
    try:
        sys.argv = argv
        backend.main()
    finally:
        try:
            active_umask = os.umask(original_umask)
        finally:
            sys.argv = original_argv
    observed_restored_umask = os.umask(original_umask)
    K.need(active_umask == 0o022 and observed_restored_umask == original_umask and sys.argv is original_argv,
           "actual dedicated creation policy and original process state restored")
    return {"schema": "heptatorch.e891.cold-creation-mode-receipt.v1", "requested_umask": 0o022,
            "inherited_umask": original_umask, "mask_before_restore": active_umask,
            "observed_restored_umask": observed_restored_umask,
            "original_argv_restored": True, "backend_returned_normally": True}


def execute(args):
    K = custody()
    plan, derived, original_raw = preflight(args)
    context, output = plan["context"], args.output
    p = context["paths"]
    observations, source_processes, source_results, support_results = [], {}, {}, {}
    native_binding = None

    def floor(path, phase, initial):
        row = dict(phase=phase, path=str(path), **disk_result(shutil.disk_usage(path).free, initial))
        observations.append(row)
        K.need(row["passed"] is True, "unchanged20GiB disk floor and1GiB initial work reserve")
        return row

    floor(output.parent, "before-output", True)
    original_path = Path(p["prepared"]) / "source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    backend = types.ModuleType("e891_explicit_source_derived_original_builder")
    backend.__file__ = str(original_path)

    def begin(out):
        K.need(out == output, "exact fresh output before any compilation")
        (out / "provenance").mkdir()
        for name, value in (("old-builder.py", original_raw), ("derived-builder.py", derived), ("builder-inverse.json", context["whole_builder_inverse"]), ("artifact-reader-inverse.json", context["whole_artifact_reader_inverse"]), ("outer-producer-inverses.json", context["whole_outer_producer_inverses"]), ("plan.json", plan), ("closure-before.json", context)):
            K.save(out / "provenance" / name, value)

    def source_binding(out, phase):
        K.need(phase in ("before", "after") and phase not in source_processes, "one complete isolated source replay at each original boundary")
        directory = out / "source-replays" / phase
        directory.mkdir(parents=True, exist_ok=False)
        command = plan["commands"]["source-" + phase]
        source_processes[phase] = backend.run(command["argv"], out / "processes" / ("source-" + phase), command["timeout_seconds"])
        value = source_check(K, context, K.parse_json(K.read(directory / "result.json", mode=0o644)[0]))
        source_results[phase] = value
        return value

    def check_support(out, phase):
        K.need(phase in ("before", "after") and phase not in support_results, "one complete successor support gate per boundary")
        value = successor_support(K, context, out)
        support_results[phase] = value
        K.save(out / ("factory3485-support-" + phase + ".json"), value)
        return value

    def apply_source(out):
        K.need(set(source_results) == {"before"}, "entire isolated source gate precedes the successor handoff")
        S = K.load(Path(p["successor_consumer"]) / "source.py", "e891_cold_composition_interface")
        C = K.load(Path(p["successor_consumer"]) / "common.py", "e891_cold_composition_common")
        S.base_composition(C, K, Path(p["prepared"]), out / "composed")
        raw = K.read(out / "aggregate.hepta", K.PARENT_SOURCE, 0o644)[0]
        K.need(raw == K.read(Path(p["prepared"]) / "generated/aggregate.hepta", K.PARENT_SOURCE, 0o644)[0], "entire actual original a7 construction preserved")
        target = out / "parent-aggregate.hepta"
        K.need(not target.exists() and not target.is_symlink(), "fresh explicit parent source")
        os.rename(out / "aggregate.hepta", target)
        K.need(K.read(target, K.PARENT_SOURCE, 0o644)[0] == raw, "whole original parent bytes retained after rename")
        K.save(out / "e891-parent-aggregate.hepta", K.read(Path(p["successor_prepared"]) / "generated/parent-e891.hepta", K.E891_SOURCE, 0o644)[0])
        K.save(out / "aggregate.hepta", K.read(Path(p["successor_prepared"]) / "generated/aggregate.hepta", K.SOURCE, 0o644)[0])
        check_support(out, "before")
        return K.SOURCE

    def artifact_binding(out):
        nonlocal native_binding
        K.need(native_binding is None, "one initial complete artifact binding")
        reader = K.load(HERE / "binding.py", "e891_current_complete_native_reader")
        native_binding = reader.artifact_bind(out / "native", Path(p["prepared"]), Path(p["successor_prepared"]), Path(p["parent_consumer"]), context["consumer_lock_sha256"])
        K.save(out / "native-artifact-binding.json", native_binding)

    def additional(out):
        ending, ending_derived, ending_original = sources(Path(p["parent_consumer"]), Path(p["source_package"]), Path(p["prepared"]), Path(p["successor_consumer"]), Path(p["successor_prepared"]), Path(p["successor_module"]), context["parent_report_sha256"], context["successor_report_sha256"], context["consumer_lock_sha256"])
        K.need(K.same(ending, context) and ending_derived == derived and ending_original == original_raw, "all current consumers, original77, e89118, factory9, writers4 and complete source results unchanged")
        K.need(native_binding is not None and set(source_processes) == set(support_results) == {"before", "after"} and K.same(source_results["before"], source_results["after"]) and K.same(support_results["before"], support_results["after"]), "all complete before/after predicates actually consumed")
        K.save(out / "provenance/closure-after.json", ending)
        record = lambda path: K.read(path)[1]
        return {"profile": K.PROFILE, "creation_policy": CREATION_POLICY, "consumer_package": str(HERE), "consumer_lock_sha256": context["consumer_lock_sha256"], "consumer_inputs_before": context["consumer_inputs"], "consumer_inputs_after": ending["consumer_inputs"], "source_package": p["source_package"], "source_lock_sha256": K.SOURCE_LOCK, "source_report_sha256": context["parent_report_sha256"], "prepared_source_root": p["prepared"], "parent_consumer_package": p["parent_consumer"], "successor_consumer_package": p["successor_consumer"], "successor_source_root": p["successor_prepared"], "successor_module_root": p["successor_module"], "e891_consumer_package": p["e891_consumer"], "e891_source_root": p["e891_prepared"], "e891_module_root": p["e891_module"], "original_writer_basis_root": p["writer_basis"], "e891_source_report_sha256": context["e891_report_sha256"], "successor_source_report_sha256": context["successor_report_sha256"], "successor_source_lock_sha256": K.SUCCESSOR_SOURCE_LOCK, "complete_source_closure_files": 77, "complete_successor_producer_files": 9, "original_writer_files": 4, "complete_e891_producer_files": 18, "complete_factory_source_gates": 5, "actual_successor_admission_callees": 193, "source_replay_processes": source_processes, "disk_observations": observations, "complete_artifact_binding": record(out / "native-artifact-binding.json"), "executed_builder": record(out / "provenance/derived-builder.py"), "builder_derivation": record(out / "provenance/builder-inverse.json"), "artifact_reader_derivation": record(out / "provenance/artifact-reader-inverse.json"), "outer_producer_derivation": record(out / "provenance/outer-producer-inverses.json"), "original_builder_context": record(original_path), "parent_aggregate": record(out / "parent-aggregate.hepta"), "e891_parent_aggregate": record(out / "e891-parent-aggregate.hepta"), "successor_source_admission": record(Path(p["successor_prepared"]) / "report.json"), "successor_support_before": record(out / "factory3485-support-before.json"), "successor_support_after": record(out / "factory3485-support-after.json"), "closure_before": record(out / "provenance/closure-before.json"), "closure_after": record(out / "provenance/closure-after.json"), "historical_parent_native_binding": "NOT_EXECUTED_NOT_TRANSFERRED", "historical_parent_binding_executed": False, "historical_parent_receipts_used_as_current_physical_evidence": False, "retained_compiler_or_linker_rebuilt": False, "native_compile_and_link_processes_executed": 31, "native_application_executed": False, "double_cold_qualified": False, "original876_35_F64_qualified": False, "full_argument_domain_qualification": False}

    backend.__dict__.update(_PORTABLE_BEGIN=begin, _PORTABLE_SOURCE_BINDING=source_binding, _PORTABLE_FLOOR=floor, _PORTABLE_FULL_NATIVE_CHECK=artifact_binding, _PORTABLE_REPORT=additional, _PORTABLE_BUILDER_PATH=HERE / "build.py", _FACTORY3485_APPLY_SOURCE=apply_source, _FACTORY3485_SUPPORT=check_support)
    exec(compile(derived, str(original_path) + ":explicit-factory3485-fresh-cold", "exec", dont_inherit=True, optimize=0), backend.__dict__)
    creation_receipt = run_backend(K, backend, plan["original_builder_argv"])
    K.save(output / "provenance/creation-policy.json", creation_receipt)
    K.need(K.read(original_path)[0] == original_raw, "complete original builder remains unchanged")
    return K.parse_json(K.read(output / "build.json")[0])


def arguments(parser):
    for name in ("parent-consumer", "source-package", "prepared", "successor-consumer", "successor-prepared", "successor-module"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("expected-source-report-sha256", "expected-successor-report-sha256", "expected-lock-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser


def main():
    K = custody()
    parser = arguments(argparse.ArgumentParser(allow_abbrev=False, description=__doc__))
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    try:
        if args.check_only:
            plan, derived, original = preflight(args)
            args.output.mkdir(exist_ok=False)
            for name, value in (("plan.json", plan), ("old-builder.py", original), ("derived-builder.py", derived), ("builder-inverse.json", plan["context"]["whole_builder_inverse"])):
                K.save(args.output / name, value)
            print(json.dumps({"status": plan["status"], "profile": plan["profile"], "source": plan["source"], "current_disk_admission": plan["current_disk_admission"], "compiler_executed": False}, sort_keys=True), flush=True)
        else:
            execute(args)
    except BaseException:
        failure = args.output.with_name(args.output.name + ".attempt-failure.json")
        if failure.parent.is_dir() and not failure.exists():
            K.save(failure, {"schema": "heptatorch.factory3485.cold-attempt-failure.v1", "status": "FAIL_SOURCE_DERIVED_FACTORY3485_COLD_ATTEMPT", "profile": K.PROFILE, "traceback": traceback.format_exc(), "output": str(args.output), "source_only_plan_requested": args.check_only, "historical_parent_binding_executed": False, "historical_qualification_transferred": False})
        raise


if __name__ == "__main__":
    main()
