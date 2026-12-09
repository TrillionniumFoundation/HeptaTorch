#!/usr/bin/env python3
"""Replay the complete Threshold tail with the actual C8 coordinator process contract."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COMPONENT=HERE.parent/"canonical972_extensions"
ORIGINAL=HERE.parent/"empty_saved_view_lifetime/validation/threshold_tail_readback_v2.py"
ORIGINAL_SHA="27ed2235939e27eb4d85a39a89f4c4c00ea6342e8599b633b8c073a67ac9f23d"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
PROCESS_BEFORE="    process = lib.jsonfile(a.metadata / \"process.json\")\n    need(process[\"exit_code\"] == 0 and process[\"timed_out\"] is False\n         and process[\"stdout_EOF\"] and process[\"stderr_EOF\"] and process[\"source_unchanged\"]\n         and process[\"python_unchanged\"] and process[\"child_timeout_seconds\"] in (900,5400),\n         \"actual locked reference/native child completed with both EOF\")\n    for channel in (\"stdout\",\"stderr\"):\n        raw = read(a.metadata / (\"child.\" + channel), process[channel + \"_sha256\"])\n        need(len(raw) == process[channel + \"_bytes\"], \"full child stream bytes\")\n    need(process[\"stderr_bytes\"] == 0, \"no child stderr\")\n"
PROCESS_AFTER="    process = _current_stage_admission(a, lib)\n"
PARSER_BEFORE='    p.add_argument("--expected-job-id",required=True)\n'
PARSER_AFTER=('    p.add_argument("--integration-directory",required=True,type=lambda x:Path(x).absolute())\n'
              '    p.add_argument("--expected-integration-report-sha256",required=True)\n'
              '    p.add_argument("--expected-ci-sha256",required=True)\n'
              '    p.add_argument("--expected-source-contract-sha256",required=True)\n'+PARSER_BEFORE)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise AssertionError(message)
def dump(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def definitions(raw):
    return {n.name:ast.get_source_segment(raw.decode(),n).encode()
            for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def derive(original):
    need(sha(original)==ORIGINAL_SHA,"the full frozen independent tail reader")
    adapted=original
    changes=[(PROCESS_BEFORE,PROCESS_AFTER),(PARSER_BEFORE,PARSER_AFTER)]
    for before,after in changes:
        need(adapted.count(before.encode())==1 and after.encode() not in adapted,
             "one explicit process-role adaptation site")
        adapted=adapted.replace(before.encode(),after.encode(),1)
    inverse=adapted
    for before,after in reversed(changes):
        need(inverse.count(after.encode())==1,"one complete process-role inverse site")
        inverse=inverse.replace(after.encode(),before.encode(),1)
    need(inverse==original,"every original physical tail reader byte restored")
    a,b=definitions(original),definitions(adapted)
    need(list(a)==list(b) and [n for n in a if a[n]!=b[n]]==["run","main"],
         "only actual process metadata and its explicit CLI change")
    need(a["Owners"]==b["Owners"] and a["command_words"]==b["command_words"]
         and a["verify_boundary_prewarm"]==b["verify_boundary_prewarm"],
         "all owner decoding, wire parsing, and boundary replay unchanged")
    wanted=a["run"].replace(PROCESS_BEFORE.encode(),PROCESS_AFTER.encode(),1)
    need(wanted==b["run"],"every tail numerical and owner predicate is byte-identical")
    proof=dict(schema="heptatorch.canonical972.extensions-tail-reader-derivation.v1",
        original_sha256=ORIGINAL_SHA,derived_sha256=sha(adapted),
        replacements=[dict(before=x,after=y,expected_count=1) for x,y in changes],
        whole_file_inverse_exact=True,changed_definitions=["run","main"],
        unchanged_definition_sha256={n:sha(a[n]) for n in a if a[n]==b[n]},
        original_outer_authority_EOF_and_log_predicates_byte_identical=True,
        all_original_tail_native_wire_owner_prefix_and_rejection_predicates_byte_identical=True,
        actual_process_schema_explicitly_adapted_not_forged=True,
        native_execution_performed=False,Torch_execution_performed=False)
    return adapted,proof

def stage_admission(a,lib):
    need(a.integration_directory.resolve(strict=True)==a.integration_directory
         and a.directory.resolve(strict=True)==a.directory
         and a.build_directory.resolve(strict=True)==a.build_directory,
         "physical absolute actual C8 directories")
    run=lib.jsonfile(a.integration_directory/"run.json",a.expected_integration_report_sha256)
    need(run["status"]=="SCOPED_PASS" and run["phase"]=="complete"
         and run["full_candidate_qualified"] is True and run["inputs_unchanged"] is True
         and run["functions"]==972 and run["units"]==21
         and run["source_sha256"]==SOURCE and run["native_sha256"]==IMAGE
         and run["all_suites_same_image"] is run["all_additional_qualifications_same_image"] is True
         and len(run["suites"])==len({r["suite"] for r in run["suites"]})==33
         and {r["name"]:r["cases"] for r in run["additional_qualifications"]}==
              {"parameterized-leaky-broadcast-phase":216,"strided-view-grad-accumulation":582,
               "half-view-owner-geometry":140},
         "the complete actual33 finite gate and all216/582/140 supplements must already have passed")
    source_contract=lib.jsonfile(COMPONENT/"source-contract.json",a.expected_source_contract_sha256)
    need(source_contract["source_sha256"]==SOURCE and source_contract["native_sha256"]==IMAGE
         and source_contract["functions"]==972 and source_contract["objects"]==21
         and source_contract["own_inputs"]["ci.py"]==a.expected_ci_sha256,
         "the explicit unchanged current C8 source contract and complete CI identity")
    lib.read(COMPONENT/"ci.py",a.expected_ci_sha256)
    need(run["source_inputs"][str(COMPONENT/"ci.py")]==a.expected_ci_sha256
         and run["source_inputs"][str(COMPONENT/"source-contract.json")]==a.expected_source_contract_sha256,
         "the actual numerical run bound both complete current source identities")
    snapshot=lib.jsonfile(a.integration_directory/"source-input-snapshots.json",
                          run["source_snapshot"]["manifest_sha256"])
    need(len(snapshot)==run["source_snapshot"]["items"]==len(run["source_inputs"])
         and run["source_snapshot"]["all_original_bytes_saved"] is True
         and len({r["path"] for r in snapshot})==len(snapshot),
         "all complete outer972 input snapshots, without duplicate path roles")
    for item in snapshot:
        need(run["source_inputs"][item["path"]]==item["sha256"],"every actual source snapshot binds the actual watch")
        raw=lib.read(lib.inside(a.integration_directory,item["snapshot"]),item["sha256"])
        need(len(raw)==item["bytes"],"complete source snapshot bytes")
        need(lib.read(Path(item["path"]),item["sha256"])==raw,"every physical executed input unchanged")
    stagepath=a.integration_directory/"logs/observe-parameterized-threshold-f32.process.json"
    process=lib.jsonfile(stagepath)
    need([row for row in run["processes"] if row["name"]=="observe-parameterized-threshold-f32"]==[process],
         "the same actual stage receipt is carried by the final coordinator report")
    need(process["exit_code"]==0 and process["timed_out"] is False
         and process["stdout_EOF"] is process["stderr_EOF"] is True
         and process["oracle_lock_used"] is True and process["timeout_seconds"]==5400
         and process["lock_wait_seconds"]>=0 and process["execution_seconds"]>=0,
         "the original locked5400-second actual numeric stage completed with both EOF")
    first=a.integration_directory/"first/native"
    second=a.integration_directory/"second/native"
    need(a.build_directory==first,"this tail belongs to the actual first complete cold build")
    argv=process["argv"]
    interpreter=Path(argv[0]).resolve(strict=True)
    need(str(interpreter) in run["source_inputs"],"the actual observer interpreter was frozen by the numerical run")
    lib.read(interpreter,run["source_inputs"][str(interpreter)])
    expected=[argv[0],"-I","-B",str(COMPONENT/"threshold_replay.py"),
              "--repository",str(ROOT),"--parent-source",str(ROOT.parent/"fixed858/candidate/aggregate.hepta"),
              "--build",str(first),"--second-build",str(second),
              "--predecessor-build",str(a.integration_directory/"threshold-predecessor933/native"),
              "--install-report",str(ROOT.parent/"pytorch-install.json"),"--output",str(a.directory)]
    need(argv==expected,"every original actual Threshold child argument and output role")
    streams={}
    for channel in ("stdout","stderr"):
        path=a.integration_directory/"logs"/("observe-parameterized-threshold-f32."+channel)
        raw=lib.read(path,process[channel+"_sha256"])
        streams[channel]=dict(path=str(path),bytes=len(raw),sha256=sha(raw))
        if channel=="stderr":need(raw==b"","the actual child stderr is empty")
    coldpath=a.integration_directory/"two-cold-admission.json"
    cold=lib.jsonfile(coldpath,run["two_cold_complete_physical_admission_sha256"])
    need(cold["status"]=="PASS_TWO_FRESH_EXTENSION_COLD_BUILDS"
         and cold["source_sha256"]==SOURCE and cold["native_sha256"]==IMAGE
         and cold["functions"]==972 and cold["units"]==21 and cold["native_tool_processes"]==44
         and cold["objects_reused"] is False and len(cold["full_byte_comparisons"])==44,
         "both genuine complete21-object cold builds precede these matrices")
    need(lib.jsonfile(a.directory/"successor-report.json",a.expected_report_sha256)["phase"]=="full",
         "the current972 complete9680 result, never the old short-tail witness")
    proof=dict(schema="heptatorch.canonical972.extensions-actual-stage-readback.v1",
        status="PASS_ACTUAL_C8_STAGE_METADATA_ONLY",
        integration_report_sha256=a.expected_integration_report_sha256,
        current_ci_sha256=a.expected_ci_sha256,source_contract_sha256=a.expected_source_contract_sha256,
        actual_stage_process_path=str(stagepath),actual_stage_process_sha256=sha(lib.read(stagepath)),
        actual_stage_argv=argv,actual_stage_streams=streams,
        actual_interpreter=str(interpreter),actual_interpreter_sha256=run["source_inputs"][str(interpreter)],
        complete_source_snapshots=len(snapshot),all_actual_inputs_rechecked=True,
        original_standalone_supervisor_schema_claimed=False,
        actual_current_coordinator_schema_checked=True,native_execution_performed=False)
    dump(a.output/"actual-c8-stage-admission.json",proof)
    return process

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("directory","metadata","build-directory","integration-directory","output"):
        parser.add_argument("--"+name,required=True,type=lambda x:Path(x).absolute())
    for name in ("expected-job-id","expected-report-sha256","expected-integration-report-sha256",
                 "expected-ci-sha256","expected-source-contract-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated,"unchanged assertions in isolated Python")
    args.output.mkdir(parents=True,exist_ok=False)
    try:
        original=ORIGINAL.read_bytes();adapted,proof=derive(original)
        target=args.output/"executed-tail-reader.py"
        target.write_bytes(adapted);dump(args.output/"reader-source-derivation.json",proof)
        module=types.ModuleType("canonical972_exact_original_tail_reader")
        module.__file__=str(ORIGINAL)
        module._current_stage_admission=stage_admission
        sys.modules[module.__name__]=module
        exec(compile(adapted,str(target),"exec",dont_inherit=True,optimize=0),module.__dict__)
        module.lib.read(Path(__file__).resolve())
        module.lib.read(ORIGINAL,ORIGINAL_SHA)
        module.lib.read(target,proof["derived_sha256"])
        module.lib.read(args.output/"reader-source-derivation.json")
        module.run(args)
        report=json.loads((args.output/"report.json").read_bytes())
        need(report["status"]=="PASS_ALL_SAVED_EMPTY_TAIL_FRAMES_AND_PHYSICAL_OWNERS"
             and report["source_sha256"]==SOURCE and report["native_sha256"]==IMAGE
             and report["counters"]==dict(control_slots=2,threshold_forwards=19,successful_backwards=27,
                 saved_version_refusals=2,stale_handle_refusals=8,successful_output_releases=19)
             and report["native_executed_by_reader"] is report["Torch_executed_by_reader"] is False
             and report["page_boundary_prewarm"] is None
             and report["complete_original9680_predicate_replay_claimed"] is False,
             "the original complete tail physical replay retains its precise independent scope")
        result=dict(status="PASS_C8_FULL9680_TAIL_PHYSICAL_READBACK",
            report_sha256=sha((args.output/"report.json").read_bytes()),
            actual_stage_admission_sha256=sha((args.output/"actual-c8-stage-admission.json").read_bytes()),
            source_derivation_sha256=sha((args.output/"reader-source-derivation.json").read_bytes()),
            source_sha256=SOURCE,native_sha256=IMAGE,original_tail_physical_predicates_byte_identical=True,
            current_complete9680_run_required=True,old3508_full_failure_reclassified=False,
            whole33_numeric_predicate_replay_claimed=False,complete_archive_verified=False)
        dump(args.output/"integration-tail-reader.json",result)
        print(json.dumps(result,sort_keys=True),flush=True)
    except BaseException:
        if not (args.output/"failure.json").exists():
            dump(args.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
                 native_executed=False,Torch_executed=False,old_failure_reclassified=False))
        raise
if __name__=="__main__":main()
