#!/usr/bin/env python3
"""Read every original stage, raw replay, private file and cold build after the complete unary run."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/nested_options_int32_unary_v1/binding.py"
BINDING_SHA = "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"
CHECK_SHA = "12e8fdd265d9cb853c0111f12c6f7999e096e0ff0fbf7b353f55875591e83b27"
UNARY_EXECUTE_SHA = "7c708530c7dca0a09e115b321dc61e94f2ea9a9a766808714cf2597e237e101e"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path,name,pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin,"entire fixed final-reader dependency")
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw,"entire dependency stable during import")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application","prefix","manifest","execution","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete pure final reader")
    application,prefix,manifest,execution = (
        path.resolve(strict=True) for path in
        (args.application,args.prefix,args.manifest,args.execution))
    need(not args.output.exists(),"fresh independent final verdict")
    binding = load(BINDING,"unary2371_final_complete_binding",BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(Path(__file__))
    checker = load(HERE / "check.py","unary2371_final_source_checker",CHECK_SHA)
    preflight = inputs.json(args.preflight)
    need(checker.check() == preflight,"all original/derived source and live-code preflights identical after execution")
    for path,fact in preflight["sources"].items():
        inputs.read(path,fact)
    constructor = load(HERE / "derive.py","unary2371_final_coordinator")
    original,derived,proof = constructor.derive()
    coordinator,actual_proof = constructor.module(HERE / "run.py")
    need(actual_proof == proof == preflight["driver_source_inverse"],"entire actual coordinator source inverse")
    for name,expected in (("original-coordinator.py",original),("derived-coordinator.py",derived),
                          ("coordinator-wrapper.py",(HERE / "run.py").read_bytes()),
                          ("coordinator-constructor.py",(HERE / "derive.py").read_bytes())):
        need(inputs.read(execution / name) == expected,"complete executed coordinator producer retained: "+name)
    need(inputs.json(execution / "coordinator-source-inverse.json") == proof,"original full driver proof retained")
    current,inverse,binary,cold = binding.admit_application(application,inputs)
    report = inputs.json(execution / "report.json")
    unary = load(ROOT / "tests/rankn_int32_unary_v1/execute.py",
                 "unary2371_final_complete_populations",UNARY_EXECUTE_SHA)
    required = {"private-before","private-after"} | unary.REQUIRED
    need(len(unary.REQUIRED) == 8 and len(required) == 10
         and report["schema"] == "heptatorch.complete-unary2371.independent-execution.v1"
         and report["status"] == "PASS_COMPLETE_UNARY2371_WITH_PRIVATE_AND_COLD_CUSTODY"
         and report["profile"] == "nestedint32unary_2371"
         and report["functions"] == current["functions"] == 2371
         and report["application"] == str(application)
         and report["qualification_scope"] == "complete_original_I64_and_Int32_unary_only"
         and report["complete_current_build"] == current
         and report["source_and_reader_inverse"] == inverse and report["cold_pair"] == cold
         and report["whole_driver_derivation"] == proof
         and report["source_sha256"] == current["source_sha256"]
         and report["native_sha256"] == current["native_sha256"]
         and report["native_executed"] and report["native_execution_attempted"]
         and report["all_required_gates_completed"] and not report["failures"]
         and report["required_gate_count"] == 10 and report["required_unary_stage_count"] == 8
         and set(report["gates"]) == set(report["processes"]) == required
         and report["native_gate_processes_started"] == report["native_gates_admitted"] ==
             ["native-int32-unary","native-i64-unary"]
         and not report["runtime_qualified"] and not report["general_autograd_qualified"]
         and not report["old_parent_numerical_qualification_transferred"]
         and not report["complete_69_stage_qualification_executed_here"]
         and not report["full_pytorch_rewrite_complete"],
         "complete independent eight-stage numerical scope with both full private gates")
    need(report["complete_private_reference_custody_before_and_after"]
         and report["complete_builds_and_source_inverses_unchanged"]
         and inputs.json(execution / "cold-pair-before.json") ==
             inputs.json(execution / "cold-pair-after.json") == cold,
         "both original cold-custody endpoints equal the complete actual readback")
    for path,fact in report["complete_inputs"].items():
        inputs.read(path,fact)
    expected = {}
    for label in ("private-before","private-after"):
        expected[label] = (
            [str(prefix / "bin/python3.12"),"-I","-B",
             str(ROOT / "tests/common2019_base270_v1/reference.py"),
             "--prefix",str(prefix),"--manifest",str(manifest),
             "--output",str(execution / (label+".json"))],
            execution / (label+".json"),"PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION")
    for dtype,tag in (("int32","INT32"),("i64","I64")):
        folder = ROOT / ("tests/rankn_i64_unary" if dtype == "i64" else "tests/rankn_int32_unary_v1")
        label = dtype+"-unary"
        ref,target = execution / "references" / label,execution / "native" / label
        host = [sys.executable,"-I","-S","-B"]
        expected["reference-"+label] = (
            [*host,str(folder / "collect_reference.py"),"--python",str(prefix / "bin/python3.12"),
             "--output",str(ref)],ref / "report.json",
            "PASS_RANKN_"+tag+"_UNARY_PINNED_TORCH_REFERENCE")
        common = ["--dtype",dtype,"--binary",str(binary),
                  "--build-report",str(application / "native/build.json"),"--reference",str(ref)]
        entry_path = str(ROOT / "tests/rankn_int32_unary_v1/entry.py")
        for entry,report_status in (
            ("native","PASS_RANKN_"+tag+"_UNARY_NATIVE"),
            ("replay","PASS_INDEPENDENT_RANKN_"+tag+"_UNARY_REPLAY"),
            ("reader-controls","PASS_UNARY_SEMANTIC_READER_CONTROLS")):
            directory = (target if entry == "native" else execution / (
                label+"-readback" if entry == "replay" else label+"-reader-controls"))
            arguments = ["--entry",entry,*common]
            if entry != "native":
                arguments += ["--native",str(target)]
            arguments += ["--output",str(directory)]
            expected[entry+"-"+label] = ([*host,entry_path,*arguments],directory / "report.json",report_status)
    process_facts = {}
    for label,(argv,result_path,status) in expected.items():
        directory = execution / "processes" / label
        receipt = inputs.json(directory / "runner.json")
        need(receipt == report["processes"][label] and receipt["argv"] == argv
             and receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
             and receipt["stderr_bytes"] == 0 and receipt["stdout_bytes"] > 0
             and receipt["stderr_mirrored"] is False
             and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals"
             and type(receipt["pid"]) is int and receipt["pid"] > 0,
             "whole original clean supervised process and exact complete command: "+label)
        for channel in ("stdout","stderr"):
            inputs.read(directory / ("runner."+channel),
                dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
        result = inputs.json(result_path,report["gates"][label]["report"])
        need(result["status"] == report["gates"][label]["status"] == status
             and report["gates"][label]["report_path"] == str(result_path)
             and report["gates"][label]["same_image_verified"] == label.startswith("native-"),
             "every complete original stage result matches its process and exact source scope")
        process_facts[label] = dict(pid=receipt["pid"],argv=argv,
            receipt=identity((directory / "runner.json").read_bytes()),
            original_result=identity(result_path.read_bytes()))
    need(set(process_facts) == required,"all ten original stage processes consumed")
    copied = inputs.json(manifest)
    before = inputs.json(execution / "private-census-before.json")
    after = inputs.json(execution / "private-census-after.json")
    actual_private = coordinator.private_census(prefix,copied)
    need(before == after == actual_private and len(actual_private) == report["private_reference_files"]
         and len(actual_private) > 12567,
         "every actual private Python/dependency/Torch file, byte, mode and physical identity still matches")
    for label in ("private-before","private-after"):
        private = inputs.json(execution / (label+".json"))
        need(private["installation_files"] == len(actual_private)
             and private["wheel_members"] == 12567
             and private["complete_wheel_member_bytes_and_modes_verified"]
             and private["all_regular_files"] and private["all_single_link"]
             and private["all_private_inodes_unique"] and private["public_installation_not_reused"],
             "both complete original private-reference admission gates")
    for relative,fact in actual_private.items():
        inputs.read(prefix / relative,{key:fact[key] for key in ("bytes","sha256")})
    integration = report["unary_integration"]
    numerical = unary.source_check(inputs)
    need(integration["status"] == "PASS_COMPLETE_INT32_AND_ORIGINAL_I64_UNARY_ON_2371"
         and set(integration["required"]) == unary.REQUIRED
         and integration["functions"] == 2371
         and integration["native"] == current["artifacts"]["heptatorch"]
         and integration["source_sha256"] == current["source_sha256"]
         and integration["complete_source_preflight"] == numerical
         and integration["native_unary_input_cases"] == integration["fresh_unary_input_cases"] == 2590
         and integration["native_unary_matrix_calls"] == 10360
         and integration["native_processes"] == 86
         and integration["actual_allocation_failures"] == integration["same_process_recovery_results"] == 8
         and integration["semantic_reader_controls"] == 22
         and integration["all_original_I64_predicates_and_populations_preserved"]
         and integration["complete_original_Int32_source_inverses_rechecked"]
         and integration["original_reference_core_file_identity_scope"] == 3
         and integration["complete_private_installation_custody_required"]
         and not integration["old_numerical_qualification_transferred"],
         "all complete actual I64/Int32 unary populations and accurately scoped reference custody")
    raw_replays = {}
    entry_receipts = {}
    for dtype in ("int32","i64"):
        label = dtype+"-unary"
        folder = ROOT / ("tests/rankn_i64_unary" if dtype == "i64" else "tests/rankn_int32_unary_v1")
        ref,target = execution / "references" / label,execution / "native" / label
        readback,controls = execution / (label+"-readback"),execution / (label+"-reader-controls")
        population = integration["populations"][dtype]
        actual = inputs.json(target / "report.json")
        reference = inputs.json(ref / "report.json")
        saved_replay = inputs.json(readback / "report.json")
        control = inputs.json(controls / "report.json")
        reader = load(folder / "replay.py","unary2371_full_final_raw_"+dtype)
        replayed = reader.replay(target,ref)
        need(replayed == saved_replay == population["raw_replay"]
             and actual == population["native"] and reference == population["actual_reference"]
             and control == population["reader_controls"]
             and actual["identity"]["build"] == integration["build"]
             and actual["cases"] == reference["cases"] == 1295
             and actual["unary_calls"] == reference["calls"] == 5180
             and actual["native_processes"] == 43
             and actual["actual_allocation_failures"] == actual["recovery_results"] == 4
             and actual["address_limit_bytes"] == 48 << 20
             and control["rejected"] == len(control["mutations"]) == 11
             and set(control["mutations"]) == unary.CONTROL_NAMES
             and control["original_record_accepted"] and not control["runtime_executed_here"],
             "the final pure reader replays the entire same-image original matrix and actual OOM evidence")
        for key,wanted in population["reference_driven_exact_native_and_replay_totals"].items():
            need(replayed[key] == wanted,"every actual reference-driven whole replay count: "+key)
        if dtype == "i64":
            need(reference["successes"] == 5148 and reference["errors"] == 32
                 and replayed["frames"] == 4006 and replayed["successful_operations"] == 5157
                 and replayed["logical_reads"] == 7745 and replayed["rejected_transactions"] == 102,
                 "every original I64 success, refusal, frame and logical-read total")
        for entry,directory in (("native",target),("replay",readback),("reader-controls",controls)):
            admitted = inputs.json(directory / "unary-entry-admission.json")
            need(admitted["status"] == "PASS_COMPLETE_UNARY_ENTRY_ON_2371"
                 and admitted["entry"] == entry and admitted["dtype"] == dtype
                 and admitted["build"] == integration["build"]
                 and admitted["full_receiving_build"] == current
                 and admitted["complete_receiving_source_and_cold_admission"] == inverse
                 and admitted["cold_pair"] == cold
                 and admitted["complete_original_source_proof"] == numerical["complete_source_proof"]
                 and admitted["original_output_report"] == identity((directory / "report.json").read_bytes())
                 and admitted["native_executed"] == (entry == "native")
                 and not admitted["actual_Torch_executed"] and not admitted["old_image_evidence_transferred"],
                 "each actual producer and pure reader retained its full source/image/cold admission")
            for path,fact in admitted["complete_inputs"].items():
                inputs.read(path,fact)
            if entry != "native":
                rows = inputs.json(directory / "input-inventory.json",admitted["input_inventory"])
                found = {path.relative_to(target).as_posix() for path in target.rglob("*") if path.is_file()}
                need(len(rows) == admitted["complete_original_native_files_read"]
                     and len({row["path"] for row in rows}) == len(rows)
                     and {row["path"] for row in rows} == found
                     and not any(path.is_symlink() for path in target.rglob("*")),
                     "each pure entry read every immutable original native evidence file")
                for row in rows:
                    path = (target / row["path"]).resolve(strict=True)
                    need(path.is_relative_to(target),"bounded complete native evidence")
                    inputs.read(path,{key:row[key] for key in ("bytes","sha256")})
            entry_receipts[dtype+":"+entry] = identity((directory / "unary-entry-admission.json").read_bytes())
        raw_replays[dtype] = replayed
    final,inverse_after,_,cold_after = binding.admit_application(application,inputs)
    need(final == current and inverse_after == inverse and cold_after == cold
         and coordinator.private_census(prefix,copied) == actual_private
         and checker.check() == preflight,
         "all complete sources, both cold builds and every private file unchanged through final raw replay")
    result = dict(schema="heptatorch.unary2371.independent-final-readback.v1",
        status="PASS_COMPLETE_UNARY2371_ORIGINAL_I64_AND_INT32_WITH_ALL_CUSTODY",
        profile="nestedint32unary_2371",functions=2371,
        source_sha256=current["source_sha256"],native=current["artifacts"]["heptatorch"],
        qualification_scope="complete_original_I64_and_Int32_unary_only",
        finite_unary_populations_qualified=True,runtime_qualified=False,
        original_execution_report=identity((execution / "report.json").read_bytes()),
        full_receiving_build=current,complete_source_and_cold_admission=inverse,cold_pair=cold,
        driver_source_inverse=proof,complete_source_preflight=preflight,
        supervised_processes=process_facts,supervised_process_count=10,complete_unary_stage_count=8,
        actual_native_stage_count=2,complete_private_reference_gates=2,
        private_reference_files=len(actual_private),whole_private_census_unchanged=True,
        complete_final_raw_replays=raw_replays,complete_entry_receipts=entry_receipts,
        native_input_cases=2590,fresh_reference_input_cases=2590,unary_matrix_calls=10360,
        actual_native_child_processes=86,actual_allocation_failures=8,same_process_recovery_results=8,
        original_semantic_reader_controls=22,complete_inputs=inputs.recheck(),
        original_I64_population_and_predicates_preserved=True,
        every_original_frame_and_archived_Owner_replayed=True,
        old_parent_numerical_qualification_transferred=False,
        complete_69_stage_qualification_executed_here=False,
        native_executed_in_this_reader=False,actual_Torch_executed_in_this_reader=False,
        general_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:result[key] for key in
        ("status","profile","functions","source_sha256","native","supervised_process_count",
         "complete_unary_stage_count","native_input_cases","fresh_reference_input_cases",
         "actual_allocation_failures","original_semantic_reader_controls")},sort_keys=True))


if __name__ == "__main__":
    main()
