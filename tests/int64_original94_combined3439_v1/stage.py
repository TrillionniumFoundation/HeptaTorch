#!/usr/bin/env python3
"""Prepare same-workspace actual cold binding and complete original historical92 data; no application or Torch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMMON_SHA="c752ea98713d4a1218897602a5490493221495a10eafb98dc830dce4219bff46"
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise ValueError("whole fixed application common")
spec=importlib.util.spec_from_file_location("Int64original94_stage_common",HERE/"common.py")
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)


def execute(args,output,result):
    value,reads=G.contract(),G.Reads();G.source_inventory(reads)
    G.need(value["execution_location"]=="same-producer-workspace-only"
           and value["copied_artifact_physical_records_accepted"] is False
           and value["new_compiler_linker_children_in_application_stage"]==0,
           "explicit original physical workspace; no application-stage compilation")
    original=args.original_root.resolve(strict=True)
    A,_=G.local("adapt.py");A.ORIGINAL=original;original_inputs=A.package_inputs()
    source=args.source.resolve(strict=True);cold=args.cold.resolve(strict=True)
    G.need(source.name=="admission" and cold.name=="cold" and source.parent==cold.parent,
           "actual source/cold share the original producer root")
    process_path=original/"basis-native/basis/process.py"
    process,process_code=G.load(process_path,"Int64original94_unchanged_process_supervisor",
                               value["original_suite_inputs"]["basis-native/basis/process.py"])
    result["original_supervisor_code"]=process_code

    def stage(name,argv,timeout):
        directory=output/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
        request=dict(argv=argv,cwd=str(output),timeout_seconds=timeout,
                     controller=G.identity(reads.bind(HERE/"stage.py")),
                     complete_contract=G.identity(reads.bind(HERE/"contract.json")))
        G.dump(directory/"request.json",request)
        receipt=process.execute(argv,directory,timeout,cwd=output,mirror_stderr=True)
        G.dump(directory/"receipt.json",receipt)
        result["processes"][name]=dict(request=request,receipt=receipt)
        G.need(receipt["argv"]==argv and receipt["timeout_seconds"]==timeout
               and receipt.get("started") is True and receipt.get("exit_code")==0
               and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
               and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False
               and not any(receipt.get(k) for k in ("timed_out","execution_error","resource_violation",
                   "cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
               "whole actual preparation process and original EOF/cleanup predicates")
        for channel in ("stdout","stderr"):
            data=reads.bind(directory/("runner."+channel))
            G.need(G.identity(data)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
                   "complete original preparation stream")
        recorded=G.parse(reads.bind(directory/"runner.json"))
        G.need(recorded==receipt,"entire actual original process receipt")
        return receipt

    bound=output/"cold-binding"
    stage("bind-complete-current-cold",[sys.executable,"-I","-S","-B",str(HERE/"cold_binding.py"),
        "--producer-root",str(args.producer_root.resolve(strict=True)),
        "--native-baseline",str(args.native_baseline.resolve(strict=True)),
        "--upstream",str(args.upstream.resolve(strict=True)),
        "--source",str(source),"--cold",str(cold),"--output",str(bound)],1800)
    binding_raw=reads.bind(bound/"binding.json");binding=G.parse(binding_raw)
    G.need(binding["status"]=="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
           and binding["source"]==value["source"] and binding["qualification"]=="HOLD",
           "complete original cold binder accepted before preparing native inputs")

    reference=output/"reference"
    reference_config=reads.bind(HERE/"reference-inputs.json",value["local_inputs"]["reference-inputs.json"])
    stage("restore-complete-historical-reference",[sys.executable,"-I","-S","-B",str(HERE/"reference.py"),
        "--source-root",str(args.reference_source.resolve(strict=True)),
        "--original94",str(original/"basis-native/cases94-original.json"),
        "--config",str(HERE/"reference-inputs.json"),"--config-sha256",G.identity(reference_config)["sha256"],
        "--output",str(reference)],600)
    reference_raw=reads.bind(reference/"report.json");restored=G.parse(reference_raw)
    G.need(restored["status"]=="PASS_COMPLETE_ORIGINAL_FIXED92_REFERENCE_AND_CUSTODY"
           and restored["original_actual_Torch_reference_received"] is True
           and restored["original_actual_Torch_reference_admission_complete"] is True
           and restored["Torch_executed_this_run"] is False
           and restored["native_executed_this_run"] is False,
           "complete original reference and custody received; no new reference execution")
    paired_raw=reads.bind(cold/"result.json")
    configs={}
    for side in ("a","b"):
        build=cold/side/"native";selected=binding["images"][side]
        cfg=dict(schema="heptatorch.int64-original94-combined3439.complete-image-admission.v1",
            functions=3439,units_planned=62,products_per_build=128,side=side,
            same_producer_workspace_only=True,artifact_relocation_accepted=False,
            source=value["source"],image=selected["native"],build_directory=str(build),
            build_report=G.identity(reads.bind(build/"build.json")),
            paired_report_path=str(cold/"result.json"),paired_report=G.identity(paired_raw),
            cold_binding_path=str(bound/"binding.json"),cold_binding=G.identity(binding_raw),
            reference_recovery_path=str(reference/"report.json"),reference_recovery=G.identity(reference_raw),
            reference_directory=str(reference/"actual92"),
            reference_suite=value["fixed_reference"]["suite"],
            reference_relocations_path=str(reference/"reference-relocations.json"),
            reference_relocations=G.identity(reads.bind(reference/"reference-relocations.json")),
            Torch_executed_this_run=False)
        config_path=output/("image-"+side+".json");G.dump(config_path,cfg)
        config_raw=reads.bind(config_path)
        checked,external=A.config_inputs(config_path,G.identity(config_raw)["sha256"])
        G.need(checked==cfg,"every complete actual side configuration re-admitted")
        configs[side]=dict(path=str(config_path),identity=G.identity(config_raw),
                           complete_external_inputs=external,complete_config=cfg)
    for path,wanted in original_inputs.items():reads.bind(Path(path),wanted)
    result.update(status="PASS_COMBINED3439_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION",
        source=value["source"],cold_binding=dict(path=str(bound/"binding.json"),identity=G.identity(binding_raw)),
        historical_reference=dict(path=str(reference/"report.json"),identity=G.identity(reference_raw)),
        images=configs,source_and_reference_inputs=reads.unchanged(),
        original_actual_Torch_reference_received=True,original_actual_Torch_reference_admission_complete=True,
        native_executed_by_stage=False,Torch_executed_this_run=False,
        compiler_linker_children_started_by_stage=0,same_producer_workspace_only=True,qualification="HOLD")
    return result


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.version_info[:2]==(3,12),"CPython3.12 -I -S -B actual preparation")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","native-baseline","upstream","source","cold","original-root","reference-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args();output=args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    G.need(output==output.resolve(strict=True),"fresh canonical application preparation root")
    result=dict(schema="heptatorch.int64-original94-combined3439.actual-preparation.v1",status="FAIL",
        processes={},original_actual_Torch_reference_received=False,
        original_actual_Torch_reference_admission_complete=False,native_executed_by_stage=False,
        Torch_executed_this_run=False,qualification="HOLD")
    try:
        result=execute(args,output,result)
    except BaseException as error:
        result["failure"]=dict(type=type(error).__name__,message=str(error))
        with (output/"failure.txt").open("x") as stream:stream.write(traceback.format_exc())
        raise
    finally:
        G.dump(output/"result.json",result)
        print(json.dumps({key:result.get(key) for key in
            ("schema","status","original_actual_Torch_reference_received","native_executed_by_stage",
             "Torch_executed_this_run","qualification")}),flush=True)
if __name__=="__main__":main()
