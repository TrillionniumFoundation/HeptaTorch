#!/usr/bin/env python3
"""Build final3485 after the complete original ancestry and all FE/rank source gates."""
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
CUSTODY_SHA256 = 'de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45'
SUCCESSOR_COMMON = {'bytes': 10039, 'sha256': 'c35c6604d64b7dba39ce801f806e9ff729179e43d610e8c02353243eb8cfc414'}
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
    D=K.load(HERE/"derivation.py","final3485_complete_cold_derivations")
    original_custody=K.read(paths["parent_consumer"]/"custody.py",D.PREVIOUS_CUSTODY,0o644)[0]
    derived_custody,custody_inverse=D.derive_custody(original_custody)
    K.need(K.read(HERE/"custody.py")[0]==derived_custody and K.same(K.parse_json(K.read(HERE/"custody-inverse.json")[0]),custody_inverse),"whole a7/e891/factory/final custody inverse")
    outer_inverses=D.verify_outer(K,HERE)
    raw,report_record=K.read(paths["successor_prepared"]/"report.json",mode=0o644)
    K.need(type(successor_report_sha256) is str and len(successor_report_sha256)==64 and K.pin(raw)["sha256"]==successor_report_sha256,"caller-pinned actual complete final3485 source report")
    report=K.parse_json(raw)
    K.read(paths["successor_consumer"]/"common.py",SUCCESSOR_COMMON,0o644)
    C=K.load(paths["successor_consumer"]/"common.py","final3485_fixed_source_common")
    K.need(report["schema"]==C.SCHEMA and report["status"]==C.STATUS and report["profile"]==C.PROFILE and report["successor_cold_profile"]==K.PROFILE,"complete actual final3485 source profile")
    for name,want in (("source",K.SOURCE),("entry_source",K.ENTRY_SOURCE),("argument_source",K.ARGUMENT_SOURCE),("fe_source",K.FE_SOURCE),("factory_source",K.FACTORY_SOURCE),("parent_source",K.E891_SOURCE),("base_source",K.PARENT_SOURCE)):
        K.need(K.same(report[name],want),"all seven independent whole-source roles: "+name)
    for name,want in (("functions",3485),("units",30),("complete_base_source_input_count",77),("original_direct_source_roles",33),("inherited_admission_callees",193),("complete_factory_source_gates",5),("fixed_factory_producer_files",9),("original_writer_files",4),("complete_final_source_stages",11),("complete_final_cli_readbacks_required",10),("fixed_added_source_files",88)):
        K.need(type(report[name]) is int and report[name]==want,"complete original and added source population "+name)
    for name in C.FALSE_FLAGS:K.need(report[name] is False,"no source-to-native qualification transfer")
    for name,p in (("parent_consumer",paths["parent_consumer"]),("parent_source_package",paths["source_package"]),("parent_prepared",paths["prepared"]),("successor_module",paths["successor_module"]),("consumer_package",paths["successor_consumer"])):
        K.need(report[name]==str(p),"exact caller source role "+name)
    K.need(report["expected_parent_report_sha256"]==parent_report_sha256 and report["consumer_lock_sha256"]==K.SUCCESSOR_SOURCE_LOCK,"actual original and successor source locks")
    for name in ("e891_consumer","e891_prepared","e891_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","compatibility_module","entry_module","noalias_module"):
        paths[name]=canonical(K,Path(report[name]))
    paths["argument_controls"]=Path(report["argument_controls"])
    K.read(paths["argument_controls"],mode=0o644)
    parent_K,F,original_source,source_consumers=C.bootstrap(paths["parent_consumer"],paths["factory_consumer"],K.SUCCESSOR_SOURCE_LOCK)
    S=K.load(paths["successor_consumer"]/"source.py","final3485_fixed_complete_source_interface")
    e891_report_sha256=report["expected_e891_report_sha256"]
    namespace={n:paths[n] for n in ("parent_consumer","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","argument_controls","compatibility_module","entry_module","noalias_module")}
    source_args=types.SimpleNamespace(**namespace,parent_source_package=paths["source_package"],parent_prepared=paths["prepared"],expected_parent_report_sha256=parent_report_sha256,expected_e891_report_sha256=e891_report_sha256,expected_inputs_sha256=K.SUCCESSOR_SOURCE_LOCK,expected_report_sha256=successor_report_sha256,output=paths["successor_prepared"],verify=True,result_output=None)
    complete_inputs,e891_report=S.snapshots(C,parent_K,F,original_source,source_args,source_consumers)
    K.need(K.same(complete_inputs,report["inputs_before"]) and K.same(complete_inputs,report["inputs_after"]),"all77 base inputs, e89118, factory9, writers4 and all88 final source inputs")
    copied=S.copied_inputs(C,parent_K,F,paths["successor_prepared"])
    K.need(K.same(copied,report["copied_inputs"]),"all original and added physical source copies")
    factory,factory_record=S.original_result(C,parent_K,F,original_source,source_args)
    K.need(K.same(factory,report["complete_original_factory_result"]) and K.same(factory_record,report["original_factory_report"]),"complete original factory admission unchanged inside final source profile")
    output_census=K.census(paths["successor_prepared"])
    K.need(set(output_census)==set(report["output_census_before_report"])|{"report.json"} and K.same({n:r for n,r in output_census.items() if n!="report.json"},report["output_census_before_report"]),"entire final source output population and original physical identities")
    original_path=paths["prepared"]/"source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    original_raw=K.read(original_path,D.ORIGINAL_BUILDER,0o644)[0]
    adapter_raw=K.read(paths["parent_consumer"]/"builder_adapter.py",D.PREVIOUS_ADAPTER,0o644)[0]
    derived,inverse=D.derive_backend(original_raw,adapter_raw)
    _,artifact_inverse=D.derive_artifact_reader(K.read(paths["parent_consumer"]/"binding.py",D.PREVIOUS_BINDING,0o644)[0])
    return {"paths":{n:str(p) for n,p in paths.items()},"parent_report_sha256":parent_report_sha256,"e891_report_sha256":e891_report_sha256,"successor_report_sha256":successor_report_sha256,"consumer_lock_sha256":expected_lock_sha256,"consumer_inputs":own,"source_consumers":source_consumers,"complete_source_inputs":complete_inputs,"complete_e891_report":e891_report,"complete_original_factory_report":factory,"copied_source_inputs":copied,"successor_report_record":report_record,"successor_report":report,"successor_output_census":output_census,"whole_builder_inverse":inverse,"whole_custody_inverse":custody_inverse,"whole_artifact_reader_inverse":artifact_inverse,"whole_outer_producer_inverses":outer_inverses},derived,original_raw


def source_namespace(context):
    p=context["paths"]
    values={name:Path(p[name]) for name in ("parent_consumer","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","argument_controls","compatibility_module","entry_module","noalias_module")}
    return types.SimpleNamespace(**values,parent_source_package=Path(p["source_package"]),parent_prepared=Path(p["prepared"]),expected_parent_report_sha256=context["parent_report_sha256"],expected_e891_report_sha256=context["e891_report_sha256"],expected_inputs_sha256=custody().SUCCESSOR_SOURCE_LOCK,expected_report_sha256=context["successor_report_sha256"],output=Path(p["successor_prepared"]),verify=True,result_output=None)


def source_command(context, python, result_path):
    a=source_namespace(context)
    argv=[python,"-I","-S","-B",str(Path(context["paths"]["successor_consumer"])/"source.py")]
    for name in ("parent_consumer","parent_source_package","parent_prepared","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","argument_controls","compatibility_module","entry_module","noalias_module","expected_parent_report_sha256","expected_e891_report_sha256","expected_inputs_sha256","expected_report_sha256","output"):
        argv.extend(["--"+name.replace("_","-"),str(getattr(a,name))])
    return argv+["--verify","--result-output",str(result_path)]


def command_plan(context, output, python):
    K=custody();p=context["paths"]
    old=K.load(Path(p["parent_consumer"])/"build.py","factory3485_unchanged_a7_command_plan")
    result=old.command_plan(Path(p["prepared"]),Path(p["source_package"]),Path(output),context["parent_report_sha256"],K.PARENT_CONSUMER_LOCK,python)
    partition=result["commands"]["partition"]["argv"]
    K.need(partition.count("typed-leaf-overlap3478-v1")==1 and partition.count("hiaoverlap3478")==1,"exact original partition profile arguments")
    partition[partition.index("typed-leaf-overlap3478-v1")]="f64-autograd-factory3485-noalias-v1"
    partition[partition.index("hiaoverlap3478")]="hiafactory3485noalias"
    for phase in ("before","after"):
        result["commands"]["source-"+phase]={"argv":source_command(context,python,Path(output)/"source-replays"/phase/"result.json"),"timeout_seconds":1200}
    return result


def source_check(K, context, value):
    K.need(value["schema"]=="heptatorch.noalias3485.complete-source-replay.v1" and value["status"]=="PASS_COMPLETE_NOALIAS3485_SOURCE_REPLAY_ONLY" and value["profile"]=="SOURCE_DERIVED3485_NOALIAS_AND_COMPLETE_ANCESTRY_SOURCE_ONLY","actual complete independent final source replay")
    for name,want in (("source",K.SOURCE),("entry_source",K.ENTRY_SOURCE),("argument_source",K.ARGUMENT_SOURCE),("fe_source",K.FE_SOURCE),("factory_source",K.FACTORY_SOURCE),("parent_source",K.E891_SOURCE),("base_source",K.PARENT_SOURCE)):
        K.need(K.same(value[name],want),"all complete seven-source boundaries: "+name)
    K.need(value["all_original_fields_and_physical_identities_equal"] is True and K.same(value["complete_original_result"],context["successor_report"]),"every actual source-admission field independently recomputed")
    for name in ("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete"):
        K.need(value[name] is False,"source replay scope "+name)
    original=value["complete_original_factory_replay"]
    K.need(original["status"]=="PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY" and original["all_original_fields_and_physical_identities_equal"] is True and K.same(original["complete_original_result"],context["complete_original_factory_report"]),"entire original factory and ancestor replay retained")
    K.need(set(original["all_five_original_cli_readbacks"])=={"source","writer-routes","source-relations","writer-controls","dispatch-domain"},"all five original factory CLI readbacks")
    final=value["all_final_source_cli_readbacks"]
    K.need(set(final["original_cli_readbacks"])=={"fe-source","fe-relations","fe-domain","fe-controls","argument-source","argument-controls","entry-source","noalias-source","noalias-controls","final-fe-domain"},"all ten complete final original CLI readbacks")
    K.need(final["complete_version_inverse"]["status"]=="PASS_COMPLETE_ARGUMENT_VERSION_DERIVATION_REPLAY_ONLY","full original version compatibility readback")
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
    plan = {"schema": "heptatorch.noalias3485.cold-plan.v1", "status": "SOURCE_PLAN_ONLY_NATIVE_NOT_STARTED", "profile": K.PROFILE, "source": K.SOURCE, "parent_source": K.E891_SOURCE, "base_source": K.PARENT_SOURCE, "context": context, "creation_policy": CREATION_POLICY, "python_argv0": sys.executable, "python_executable": python_record, **command_plan(context, output, sys.executable), "units": 30, "planned_native_compile_and_link_processes": 31, "original_native_tool_timeout_seconds": 120, "original_disk_floor_bytes": DISK_FLOOR_BYTES, "initial_work_reserve_bytes": WORK_RESERVE_BYTES, "required_initial_free_bytes": INITIAL_FREE_BYTES, "current_disk_admission": disk_result(shutil.disk_usage(output.parent).free, True), "full_source_replay_performed_by_this_plan": False, "compiler_executed": False, "native_application_executed": False, "Torch_executed": False, "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False}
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
        S = K.load(Path(p["factory_consumer"]) / "source.py", "final3485_original_factory_composition_interface")
        C = K.load(Path(p["factory_consumer"]) / "common.py", "final3485_original_factory_composition_common")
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
        K.need(K.same(ending, context) and ending_derived == derived and ending_original == original_raw, "all current consumers, original77, e89118, factory9, writers4 and additional88 complete source results unchanged")
        K.need(native_binding is not None and set(source_processes) == set(support_results) == {"before", "after"} and K.same(source_results["before"], source_results["after"]) and K.same(support_results["before"], support_results["after"]), "all complete before/after predicates actually consumed")
        K.save(out / "provenance/closure-after.json", ending)
        record = lambda path: K.read(path)[1]
        return {"profile": K.PROFILE, "creation_policy": CREATION_POLICY, "consumer_package": str(HERE), "consumer_lock_sha256": context["consumer_lock_sha256"], "consumer_inputs_before": context["consumer_inputs"], "consumer_inputs_after": ending["consumer_inputs"], "source_package": p["source_package"], "source_lock_sha256": K.SOURCE_LOCK, "source_report_sha256": context["parent_report_sha256"], "prepared_source_root": p["prepared"], "parent_consumer_package": p["parent_consumer"], "successor_consumer_package": p["successor_consumer"], "successor_source_root": p["successor_prepared"], "successor_module_root": p["successor_module"], "e891_consumer_package": p["e891_consumer"], "e891_source_root": p["e891_prepared"], "e891_module_root": p["e891_module"], "original_writer_basis_root": p["writer_basis"], 'original_factory_consumer_package': p['factory_consumer'], 'fe_module_root': p['fe_module'], 'fe_basis_root': p['fe_basis'], 'argument_module_root': p['argument_module'], 'argument_controls_source': p['argument_controls'], 'compatibility_module_root': p['compatibility_module'], 'entry_module_root': p['entry_module'], 'noalias_module_root': p['noalias_module'], "e891_source_report_sha256": context["e891_report_sha256"], "successor_source_report_sha256": context["successor_report_sha256"], "successor_source_lock_sha256": K.SUCCESSOR_SOURCE_LOCK, "complete_source_closure_files": 77, "complete_successor_producer_files": 9, "original_writer_files": 4, "complete_e891_producer_files": 18, "complete_factory_source_gates": 5, "actual_successor_admission_callees": 193, "complete_final_source_stages": 11, "complete_final_cli_readbacks": 10, "additional_final_source_files": 88, "factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE, "argument_source": K.ARGUMENT_SOURCE, "entry_source": K.ENTRY_SOURCE, "source_replay_processes": source_processes, "disk_observations": observations, "complete_artifact_binding": record(out / "native-artifact-binding.json"), "executed_builder": record(out / "provenance/derived-builder.py"), "builder_derivation": record(out / "provenance/builder-inverse.json"), "artifact_reader_derivation": record(out / "provenance/artifact-reader-inverse.json"), "outer_producer_derivation": record(out / "provenance/outer-producer-inverses.json"), "original_builder_context": record(original_path), "parent_aggregate": record(out / "parent-aggregate.hepta"), "e891_parent_aggregate": record(out / "e891-parent-aggregate.hepta"), "successor_source_admission": record(Path(p["successor_prepared"]) / "report.json"), "successor_support_before": record(out / "factory3485-support-before.json"), "successor_support_after": record(out / "factory3485-support-after.json"), "closure_before": record(out / "provenance/closure-before.json"), "closure_after": record(out / "provenance/closure-after.json"), "historical_parent_native_binding": "NOT_EXECUTED_NOT_TRANSFERRED", "historical_parent_binding_executed": False, "historical_parent_receipts_used_as_current_physical_evidence": False, "retained_compiler_or_linker_rebuilt": False, "native_compile_and_link_processes_executed": 31, "native_application_executed": False, "double_cold_qualified": False, "original876_35_F64_qualified": False, "full_argument_domain_qualification": False}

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
            K.save(failure, {"schema": "heptatorch.noalias3485.cold-attempt-failure.v1", "status": "FAIL_SOURCE_DERIVED_NOALIAS3485_COLD_ATTEMPT", "profile": K.PROFILE, "traceback": traceback.format_exc(), "output": str(args.output), "source_only_plan_requested": args.check_only, "historical_parent_binding_executed": False, "historical_qualification_transferred": False})
        raise


if __name__ == "__main__":
    main()
