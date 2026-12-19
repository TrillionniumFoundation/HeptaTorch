#!/usr/bin/env python3
"""Join two complete original94 suites; retain exact14 fields and historical92 provenance without processes."""
import sys
AUDIT={"process_attempts":0,"torch_import_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("complete join launches no processes")
    if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
        AUDIT["torch_import_attempts"]+=1
        raise RuntimeError("complete join imports no Torch")
sys.addaudithook(audit)
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback

HERE=Path(__file__).resolve().parent
COMMON_SHA="c752ea98713d4a1218897602a5490493221495a10eafb98dc830dce4219bff46"
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise ValueError("whole fixed application common")
spec=importlib.util.spec_from_file_location("Int64original94_join_common",HERE/"common.py")
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
BUDGETS=(600,600,600,5400,10800,1800,5400)
PHASES=("prepare-source","observer-source","UInt64-factory-control","native94","pure94","strict-source","strict92")


def execute(args,result):
    value,reads=G.contract(),G.Reads();G.source_inventory(reads)
    prepared=args.preparation.resolve(strict=True)
    stage_raw=reads.bind(prepared/"result.json");stage=G.parse(stage_raw)
    G.need(stage["status"]=="PASS_COMBINED3439_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION"
           and stage["source"]==value["source"] and stage["same_producer_workspace_only"] is True
           and stage["compiler_linker_children_started_by_stage"]==0
           and stage["original_actual_Torch_reference_received"] is True
           and stage["original_actual_Torch_reference_admission_complete"] is True
           and stage["Torch_executed_this_run"] is False,"complete actual preparation before both suites")
    roots={"a":args.native_a.resolve(strict=True),"b":args.native_b.resolve(strict=True)}
    reports={};identities={};total_frames=total_owners=0
    for side,directory in roots.items():
        raw=reads.bind(directory/"report.json");r=G.parse(raw)
        expected=stage["images"][side]
        config_raw=reads.bind(Path(expected["path"]),expected["identity"])
        cfg=G.parse(config_raw)
        G.need(cfg==expected["complete_config"]==r["config"] and r["side"]==side
               and r["status"]=="PASS_COMBINED3439_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT"
               and r["error"] is None and r["all_inputs_unchanged"] is True
               and r["original_raw_replay_complete"] is True and r["native_executed"] is True
               and r["same_producer_workspace_only"] is True and r["artifact_relocation_accepted"] is False
               and r["actual_reference_rerun"] is False and r["Torch_executed_this_run"] is False,
               "complete actual original94 side with same admitted image")
        G.need((r["native_cases"],r["normal_forwards"],r["values"],r["matmul_refusals"],
                r["UInt64_factory_only_controls"],r["resource_controls"],r["reference_cases"],r["native_Torch_fields"])
               ==(94,80,351,11,1,2,92,3668)
               and r["observed_native_recipe_processes"]==94 and r["observed_prerequisite_native_processes"]==1
               and r["observed_native_processes"]==95,"all exact original94 categories and original prerequisite")
        G.need(set(r["processes"])==set(PHASES),"all original seven phases")
        for phase,budget in zip(PHASES,BUDGETS,strict=True):
            receipt=r["processes"][phase]
            record=G.parse(reads.bind(directory/"processes"/phase/"runner.json"))
            request=G.parse(reads.bind(directory/"processes"/phase/"request.json"))
            G.need(record==receipt and request["argv"]==receipt["argv"] and request["cwd"]==str(directory)
                   and request["timeout_seconds"]==receipt["timeout_seconds"]==budget
                   and request["controller"]==value["local_inputs"]["run.py"]
                   and request["config"]==expected["identity"]
                   and receipt.get("started") is True and receipt.get("exit_code")==0
                   and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
                   and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False
                   and not any(receipt.get(k) for k in ("timed_out","execution_error","resource_violation",
                       "cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
                   "all original actual child process identities, budgets and cleanup")
            for channel in ("stdout","stderr"):
                stream=reads.bind(directory/"processes"/phase/("runner."+channel))
                G.need(G.identity(stream)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
                       "whole successful child stdout/stderr EOF")
        children={}
        for name,path in (("source",directory/"prepared/source-admission.json"),
                          ("UInt64-factory-control",directory/"UInt64-factory-control/report.json"),
                          ("native94",directory/"native94/report.json"),
                          ("pure94",directory/"pure94/report.json"),
                          ("strict92",directory/"strict92/report.json")):
            row=r["reports"][name];body=reads.bind(path,{key:row[key] for key in ("bytes","sha256")})
            G.need(row["path"]==str(path),"exact completed original child report path")
            children[name]=G.parse(body)
            G.need(children[name]["status"]==row["status"],"whole original child outcome")
        native,pure,strict=children["native94"],children["pure94"],children["strict92"]
        G.need(native["native_executed"] is True and native["Torch_executed"] is False
               and native["cases"]==len(native["rows"])==94 and native["failed_cases"]==[]
               and native["source"]==value["source"]==cfg["source"] and native["native"]==cfg["image"]
               and native["frames"]==r["frames"] and native["complete_Owner_endpoints"]==r["Owner_endpoints"],
               "every original native recipe completed on current exact3439")
        G.need(pure["original_report"]=={key:r["reports"]["native94"][key] for key in ("bytes","sha256")}
               and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0)
               and pure["complete_original_case_reports_equal"] is True
               and pure["all_inputs_unchanged"] is True and pure["cases"]==94
               and pure["frames"]==native["frames"] and pure["Owner_endpoints"]==native["complete_Owner_endpoints"],
               "same entire raw native/Owner replay under the unchanged pure program")
        G.need(strict["original_native"]==pure["original_report"]
               and strict["independent_pure_report"]=={key:r["reports"]["pure94"][key] for key in ("bytes","sha256")}
               and strict["actual_reference"]==value["fixed_reference"]["actual_matmul_report"]
               and strict["original_provenance"]==value["fixed_reference"]["actual_eleven_report"]
               and strict["native_Torch_tensor_field_comparisons"]==3668 and len(strict["rows"])==94
               and strict["all11_original_predicates"] is True and strict["entire_before_after_custody_equal"] is True
               and strict["all_native_pure_input_files_reread"] is True and strict["failures"]==[]
               and strict["audit"]==dict(process_attempts=0,torch_import_attempts=0)
               and strict["processes_launched"] is False and strict["Torch_imported"] is False,
               "entire unchanged fixed92 mathematical and14field qualification")
        for path,wanted in r["inputs"].items():reads.bind(Path(path),wanted)
        for path,wanted in strict["inputs"].items():reads.bind(Path(path),wanted)
        total_frames+=native["frames"];total_owners+=native["complete_Owner_endpoints"]
        identities[side]=dict(path=str(directory/"report.json"),identity=G.identity(raw))
        reports[side]=dict(native=G.identity(reads.bind(directory/"native94/report.json")),
            pure=G.identity(reads.bind(directory/"pure94/report.json")),
            strict=G.identity(reads.bind(directory/"strict92/report.json")),
            image=cfg["image"],frames=native["frames"],Owner_endpoints=native["complete_Owner_endpoints"],
            observed_native_recipe_processes=94,observed_prerequisite_native_processes=1)
    G.need(reports["a"]["image"]==reports["b"]["image"] and AUDIT==dict(process_attempts=0,torch_import_attempts=0),
           "two independently built identical images and no numerical execution by this join")
    result.update(status="PASS_BOTH_COMBINED3439_ORIGINAL94_NATIVE_PURE_AND_HISTORICAL_FIXED92",
        source=value["source"],native=reports["a"]["image"],cases_per_image=94,
        native_recipe_processes=188,prerequisite_factory_processes=2,observed_native_processes=190,
        normal_forward_cases_per_image=80,matmul_refusal_cases_per_image=11,
        UInt64_factory97_only_cases_per_image=1,native_resource_cases_per_image=2,
        historical_reference_cases=92,native_Torch_tensor_field_comparisons=7336,
        frames=total_frames,complete_Owner_endpoints=total_owners,complete_side_reports=identities,
        complete_child_report_pins=reports,complete_preparation=G.identity(stage_raw),
        original_actual_Torch_reference_received=True,Torch_executed_this_run=False,
        new_native_executed_by_join=False,application_qualification="FINITE_ORIGINAL94_ON_BOTH_IMAGES_ONLY",
        full_pytorch_rewrite_complete=False,inputs=reads.unchanged(),audit=dict(AUDIT))
    return result


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "original isolated pure qualification flags")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("preparation","native-a","native-b","output"):parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.int64-original94-combined3439.complete-two-image-qualification.v1",
        status="FAIL",new_native_executed_by_join=False,Torch_executed_this_run=False,
        original_actual_Torch_reference_received=False,qualification="HOLD")
    try:result=execute(args,result)
    except BaseException as error:
        result["failure"]=dict(type=type(error).__name__,message=str(error))
        with (out/"failure.txt").open("x") as stream:stream.write(traceback.format_exc())
    result["audit"]=dict(AUDIT);G.dump(out/"report.json",result)
    print(json.dumps({key:result.get(key) for key in
        ("schema","status","observed_native_processes","native_Torch_tensor_field_comparisons",
         "Torch_executed_this_run","application_qualification","failure")}),flush=True)
    return int(result["status"]!="PASS_BOTH_COMBINED3439_ORIGINAL94_NATIVE_PURE_AND_HISTORICAL_FIXED92")
if __name__=="__main__":raise SystemExit(main())
