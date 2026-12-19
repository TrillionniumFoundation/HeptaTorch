#!/usr/bin/env python3
"""Run the unchanged original Adam16 population on the same two current3908 cold images."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BINDING={"bytes":14003,"sha256":"49c2d70a0717390430794763c296eda072c108c5bff00e23288747a758441cf8"}

def load_binding():
    path=HERE/"build_admission.py";raw=path.read_bytes()
    if dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())!=BINDING:
        raise ValueError("whole fixed current cold reader")
    spec=importlib.util.spec_from_file_location("adam16_current_build_admission",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    if path.read_bytes()!=raw:raise ValueError("cold reader changed during import")
    return module

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    for name in ("producer-root","gate-root","base","upstream","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    args=parser.parse_args()
    B=load_binding();C=B.common_module(args.producer_root.resolve(strict=True));C.environment()
    need=C.need
    producer=args.producer_root.resolve(strict=True);base=args.base.resolve(strict=True)
    upstream=args.upstream.resolve(strict=True);gate=args.gate_root.resolve(strict=True)
    output=args.output.absolute()
    need(producer==ROOT and HERE==producer/"tests/main3884_call_forwarders_public48_v1/original16" and not output.exists()
         and output.parent.resolve(strict=True)==output.parent and not output.is_relative_to(producer)
         and output==gate/"applications/step16x2/original-adam16",
         "one fresh original16 output below the existing current3884 application archive")
    contract_raw,contract_physical=C.read(HERE/"contract.json")
    need(C.identity(contract_raw)["sha256"]==args.contract_sha256,"whole externally pinned application contract")
    contract=C.decode(contract_raw)
    need(contract["source"]==B.SOURCE and contract["execution_enabled"] is True
         and contract["native_contract"]==C.identity(C.read(producer/B.NAMESPACE/"contract.json")[0])
         and contract["baseline_commit"]=="6c31c2b753f923276a2e9138709f6cb3974bcfda"
         and contract["upstream_commit"]=="f33d8da316de8fdf27b504371f1a5310997ff548",
         "activated exact current source/controller without a fixed inherited image")
    output.mkdir()
    report=dict(schema="heptatorch.main3884-original-adam16.actual-double-cold-public16.v1",
        status="INCOMPLETE_OR_FAILED",source=B.SOURCE,actual_native=None,sides={},processes=[],
        original_fixed_reference=contract["fixed_reference"],historical_reference_reexecuted=False,
        runtime_image_inherited=False,application_attempted=False,native_case_processes_actual=None,
        cycles_actual=None,snapshots_actual=None,frames_actual=None,all_original_numeric_fields_and_tolerances_preserved=True,
        whole_PyTorch_rewrite_complete=False,qualification="HOLD")
    C.save(output/"run.json",report)
    inputs=C.Inputs()
    try:
        for path,pin in contract["files"].items():
            inputs.read(C.relative(HERE,path),pin)
        for path,pin in contract["native_producer_files"].items():
            inputs.read(C.relative(producer,path),pin)
        inputs.read(HERE/"contract.json")
        native_contract=C.decode(inputs.read(producer/B.NAMESPACE/"contract.json",contract["native_contract"]))
        original_source=inputs.module(producer/B.NAMESPACE/"source.py","adam16_original_receipt_interfaces",
                                      native_contract["local_inputs"]["source.py"])
        original,supervisor=original_source.originals(inputs,base,native_contract)
        history=output/"historical-reference"
        for relative,pin in contract["reference_observed_files"].items():
            raw=inputs.read(C.relative(HERE/"reference-observed",relative),pin)
            C.write_new(C.relative(history,relative),raw)
        need(C.identity(C.read(history/"actual-provenance/adam-default-step-report.json")[0])==contract["fixed_reference"],
             "complete unmodified original reference bytes")
        def write(path,raw):
            C.write_new(path,raw)
            need(C.read(path)[0]==raw,"full generated source/config readback")
        def encoded(value):
            return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
        def command(label,argv,directory):
            directory.mkdir(parents=True,exist_ok=False)
            row=dict(label=label,argv=argv,cwd=str(producer),timeout_seconds=1800,status="IN_PROGRESS")
            report["processes"].append(row);C.save(output/"run.json",report)
            try:
                receipt=supervisor.execute(argv,directory,1800,cwd=producer)
                row["receipt"]=receipt
                original.check_receipt(receipt,directory)
                need(receipt["argv"]==argv and receipt["timeout_seconds"]==1800,
                     "actual command and original controller timeout")
                row["status"]="PASS"
                return receipt
            except BaseException as error:
                row.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error)))
                if (directory/"runner.json").is_file():row["receipt"]=C.decode(C.read(directory/"runner.json")[0])
                C.write_new(directory/"controller-failure.txt",traceback.format_exc().encode())
                raise
            finally:C.save(output/"run.json",report)
        for side in ("a","b"):
            side_root=output/side;side_root.mkdir()
            result=dict(status="INCOMPLETE_OR_FAILED",image_side=side,native_executed=None,
                        comparison_executed=False,qualification="HOLD")
            report["sides"][side]=result;C.save(output/"run.json",report)
            try:
                config=dict(source=B.SOURCE,native=None,native_binding_pending=True,image_side=side,
                    gate_root=str(gate),baseline_root=str(base),upstream_root=str(upstream),
                    producer_root=str(producer),production_root=str(producer),runtime_image_inherited=False,
                    native_contract=contract["native_contract"])
                binding=B.verify(gate,producer,config)
                need(binding["source"]==B.SOURCE and binding["runtime_compiler_linker_children"]==130
                     and binding["separate_fresh_linker_native_children"]==8,"current complete cold inputs")
                config.update(native=binding["native"],native_binding_pending=False,
                    outer_workflow_context=binding["actual_workflow_context"],
                    production=dict(resource_report=binding["current_run"],paired_report=binding["current_cold"]))
                result["complete_initial_cold_binding"]=binding
                report["actual_native"]=binding["native"]
                source=side_root/"source"
                for relative,original_name in contract["staged_source_map"].items():
                    write(C.relative(source,relative),inputs.read(C.relative(HERE,original_name),contract["files"][original_name]))
                write(source/"native/production-binding.json",encoded(config))
                native_files={str(path.relative_to(source/"native")):C.identity(C.read(path)[0])
                              for path in sorted((source/"native").rglob("*")) if path.is_file()}
                native_manifest=dict(schema="heptatorch.main3777-adam-order.native-source-manifest.v1",
                    source=B.SOURCE,native=binding["native"],image_side=side,files=native_files)
                write(source/"native/native-source-manifest.json",encoded(native_manifest))
                source_files={str(path.relative_to(source)):C.identity(C.read(path)[0])
                              for path in sorted(source.rglob("*")) if path.is_file()}
                manifest=dict(schema="heptatorch.main3777-adam-order.strict-source-manifest.v1",
                    source=B.SOURCE,native=binding["native"],image_side=side,files=source_files,
                    paired_build_report=binding["current_cold"],resource_build_report=binding["current_run"],
                    original_reference_reexecuted=False,original_reference_private_environment_reopened=False)
                write(source/"source-manifest.json",encoded(manifest))
                C.save(side_root/"initial-binding.json",binding)
                native_output=side_root/"observed"
                argv=[sys.executable,"-I","-S","-B",str(source/"native/run_native.py"),
                    "--build-output",str(gate),"--supervisor",str(source/"native/basis-supervisor.py"),
                    "--repository",str(producer),"--output",str(native_output),
                    "--manifest-sha256",C.identity(encoded(native_manifest))["sha256"]]
                report["application_attempted"]=True
                command(side+"/native16",argv,output/"processes"/side/"native")
                observed_raw=C.read(native_output/"report.json")[0];observed=C.decode(observed_raw)
                need(observed["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY"
                     and (observed["cases"],observed["cycles"],observed["snapshots"],observed["frames"])==(16,128,3104,12512)
                     and observed["source"]==B.SOURCE and observed["native"]==binding["native"],
                     "all original sixteen actual cases and full frame population")
                result.update(native_executed=True,complete_native_resource_report=C.identity(observed_raw))
                qualification=side_root/"qualification"
                argv=[sys.executable,"-I","-S","-B",str(source/"compare.py"),
                    "--source",str(source),"--native",str(native_output),"--reference",str(history),
                    "--output",str(qualification),"--manifest-sha256",C.identity(encoded(manifest))["sha256"]]
                result["comparison_attempted"]=True
                command(side+"/pure16",argv,output/"processes"/side/"pure")
                joined_raw=C.read(qualification/"report.json")[0];joined=C.decode(joined_raw)
                need(joined["status"]=="PASS_ADAM16_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC"
                     and joined["difference_count"]==0 and joined["differences"]==[]
                     and joined["cases"]==16 and joined["cycles"]==128
                     and joined["counters"]["snapshots"]==joined["counters"]["replayed_snapshots"]==3104
                     and joined["counters"]["field_comparisons"]==37248
                     and joined["counters"]["replayed_frames"]==12512
                     and joined["fixed_reference"]==contract["fixed_reference"]
                     and joined["source"]==B.SOURCE and joined["native"]==binding["native"]
                     and joined["public_fields_compared"]==12 and joined["reference_original_fields_archived"]==14
                     and joined["policy"]==contract["comparison"] and joined["audit"]==dict(process_attempts=0,Torch_import_attempts=0),
                     "entire original public fields, complete original reference and zero-tolerance numeric join")
                need(B.verify(gate,producer,config)==binding,"complete current cold bytes/custody unchanged through all application observations")
                result.update(status="PASS_ORIGINAL_ADAM16_CURRENT_IMAGE",comparison_executed=True,
                    complete_qualification=C.identity(joined_raw),counters=joined["counters"],
                    wire_totals=joined["wire_totals"],cases=16,cycles=128,snapshots=3104,frames=12512,
                    qualification="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY")
            except BaseException as error:
                result.update(status="FAIL_RETAINED",error=dict(type=type(error).__name__,message=str(error)))
                C.write_new(side_root/"failure.txt",traceback.format_exc().encode())
            finally:
                C.save(side_root/"result.json",result);C.save(output/"run.json",report)
        complete=all(x["status"]=="PASS_ORIGINAL_ADAM16_CURRENT_IMAGE" for x in report["sides"].values()) and len(report["sides"])==2
        report["complete_source_inputs"]=inputs.finish()
        need(C.read(HERE/"contract.json")== (contract_raw,contract_physical),"entire application contract physically unchanged")
        if complete:
            a,b=report["sides"]["a"],report["sides"]["b"]
            need(a["counters"]==b["counters"] and a["wire_totals"]==b["wire_totals"],"both complete original bounded populations")
            report.update(status="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES",
                native_case_processes_actual=32,cycles_actual=256,snapshots_actual=6208,frames_actual=25024,
                per_image=dict(cases=16,cycles=128,snapshots=3104,frames=12512,public_fields=12,reference_fields=14),
                all_complete_source_inputs_unchanged=True,qualification="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY")
    except BaseException as error:
        report["failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    finally:
        C.save(output/"run.json",report)
        print(C.canonical({k:report.get(k) for k in ("status","source","actual_native","native_case_processes_actual",
              "cycles_actual","snapshots_actual","frames_actual","qualification","failure")}),flush=True)
    return int(report["status"]!="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES")

if __name__=="__main__":
    raise SystemExit(main())
