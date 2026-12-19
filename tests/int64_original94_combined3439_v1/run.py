#!/usr/bin/env python3
"""Execute the original94, exact pure94 and fixed92 strict join on one same-workspace combined3439 image."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    A=module(HERE/"adapt.py","int64_complete3439_original94_adaptation")
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated supervisor")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--original-root",required=True,type=Path);p.add_argument("--config",required=True,type=Path);p.add_argument("--config-sha256",required=True);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
    A.ORIGINAL=a.original_root.absolute()
    A.need(A.ORIGINAL==A.ORIGINAL.resolve(strict=True) and not A.ORIGINAL.is_symlink(),"canonical complete original94 source checkout")
    original_inputs=A.package_inputs();cfg,external=A.config_inputs(a.config,a.config_sha256)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);(out/"processes").mkdir()
    report=dict(schema="heptatorch.int64-original94-combined3439-native-pure-fixed92.v1",status="FAIL",error=None,
        config=cfg,inputs={**original_inputs,**external},processes={},reports={},
        old2856_v6_outcome="unknown",old2973_cloud20912_outcome="unknown",
        original_unknown_request_replayed=False,old_numerical_qualification_transferred=False,
        actual_Torch_executed=False,Torch_executed_this_run=False,original_actual_Torch_reference_received=True,
        original_actual_Torch_reference_admission_complete=True,same_producer_workspace_only=True,
        artifact_relocation_accepted=False,native_execution_attempted=False,native_executed=None,
        full_rewrite_complete=False)
    process=module(A.ORIGINAL/"basis-native/basis/process.py","original_9586_int643439_supervisor")
    A.need(A.pin(A.read(A.ORIGINAL/"basis-native/basis/process.py"))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original process supervisor")
    def stage(name,argv,budget):
        directory=out/"processes"/name;directory.mkdir()
        if name in ("UInt64-factory-control","native94"):report["native_execution_attempted"]=True
        A.save(directory/"request.json",dict(argv=argv,cwd=str(out),timeout_seconds=budget,controller=A.pin(A.read(__file__)),config=A.pin(A.read(a.config))))
        receipt=process.execute(argv,directory,budget,cwd=out,mirror_stderr=True);A.save(directory/"receipt.json",receipt);report["processes"][name]=receipt
        A.need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False
            and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual stage "+name)
        return receipt
    def full_report(name,path,status):
        raw=A.read(path);value=json.loads(raw);A.need(value["status"]==status,"whole actual report "+name)
        report["reports"][name]=dict(path=str(path),**A.pin(raw),status=value["status"]);return value
    try:
        prepared=out/"prepared"
        stage("prepare-source",[sys.executable,"-I","-S","-B",str(HERE/"adapt.py"),"--original-root",str(A.ORIGINAL),"--config",str(a.config),"--config-sha256",a.config_sha256,"--output",str(prepared)],600)
        full_report("source",prepared/"source-admission.json","PASS_COMBINED3439_ORIGINAL94_COMPLETE_SOURCE_ADAPTATION_ONLY")
        build=Path(cfg["build_directory"]);observer=out/"native-source"
        stage("observer-source",[sys.executable,"-I","-S","-B",str(prepared/"native-producer/prepare3439.py"),"--build",str(build),"--output",str(observer)],600)
        A.need(A.read(observer/"cases.json")==A.read(A.ORIGINAL/"basis-native/cases94-original.json"),"every original94 literal byte unchanged")
        source_index=A.pin(A.read(observer/"source-index.json"))
        stage("UInt64-factory-control",[sys.executable,"-I","-S","-B",str(prepared/"native-producer/one-factory-control.py"),"--build",str(build),"--observer",str(observer),"--source-index-sha256",source_index["sha256"],"--output",str(out/"UInt64-factory-control")],600)
        factory=full_report("UInt64-factory-control",out/"UInt64-factory-control/report.json","PASS_EXACT_SINGLE_FACTORY_CONTROL_ONLY")
        factory_case_raw=A.read(out/"UInt64-factory-control/91/report.json");factory_case=json.loads(factory_case_raw)
        A.need(A.pin(factory_case_raw)==factory["case_report"] and factory_case["native_exit_code"]==0
               and factory_case["actual_pid"]>0 and factory_case["matmul_executed"] is False,"complete actual prerequisite factory process")
        report["native_executed"]=True;report["prerequisite_native_process"]=dict(pid=factory_case["actual_pid"],report=A.pin(factory_case_raw))
        native=out/"native94"
        stage("native94",[sys.executable,"-I","-S","-B",str(observer/"probe.py"),"--build",str(build),"--source-index-sha256",source_index["sha256"],"--output",str(native)],5400)
        n=full_report("native94",native/"report.json","PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER")
        A.need(n["cases"]==len(n["rows"])==94 and n["baseline"] is False and n["failed_cases"]==[],"entire new-image original94")
        pure=out/"pure94"
        stage("pure94",[sys.executable,"-I","-S","-B",str(prepared/"pure-producer/pure.py"),"--native-directory",str(native),"--observer-directory",str(observer),"--build-directory",str(build),"--output",str(pure)],10800)
        q=full_report("pure94",pure/"report.json","PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY")
        strict_source=out/"strict-source";reference=Path(cfg["reference_directory"])
        stage("strict-source",[sys.executable,"-I","-S","-B",str(prepared/"strict-producer/prepare3439.py"),
            "--native-report",str(native/"report.json"),"--native-report-sha256",A.pin(A.read(native/"report.json"))["sha256"],
            "--pure-report",str(pure/"report.json"),"--pure-report-sha256",A.pin(A.read(pure/"report.json"))["sha256"],
            "--reference",str(reference),"--reference-relocations",cfg["reference_relocations_path"],
            "--reference-relocations-sha256",cfg["reference_relocations"]["sha256"],"--output",str(strict_source)],1800)
        strict=out/"strict92"
        stage("strict92",[sys.executable,"-I","-S","-B",str(strict_source/"compare.py"),"--variant","int64_combined3439",
            "--native-report",str(native/"report.json"),"--pure-report",str(pure/"report.json"),"--build-directory",str(build),
            "--native-sources",str(observer),"--reference",str(reference),"--reference-relocations",str(strict_source/"reference-relocations.json"),"--output",str(strict)],5400)
        s=full_report("strict92",strict/"report.json","PASS_ALL80_INT64_FORWARD351_VALUES_AND_ALL94_EXPLICIT_SCOPES_WITH_FIXED_TORCH92")
        A.need(s["native_Torch_tensor_field_comparisons"]==3668,"every262 native/reference tensor and14 fields")
        for path,wanted in report["inputs"].items():A.need(A.pin(A.read(path))==wanted,"all complete adapter/build/reference inputs unchanged")
        report.update(status="PASS_COMBINED3439_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT",native_cases=94,normal_forwards=80,values=351,
            matmul_refusals=11,UInt64_factory_only_controls=1,resource_controls=2,reference_cases=92,native_Torch_fields=3668,
            frames=n["frames"],Owner_endpoints=n["complete_Owner_endpoints"],all_inputs_unchanged=True,
            original_raw_replay_complete=True,actual_reference_rerun=False,
            side=cfg["side"],observed_native_recipe_processes=94,observed_prerequisite_native_processes=1,
            observed_native_processes=95,original_reference_recovery=cfg["reference_recovery"],qualification="FINITE_ORIGINAL94_ONLY")
    except BaseException:report["error"]=traceback.format_exc()
    A.save(out/"report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","native_cases","normal_forwards","values","matmul_refusals","UInt64_factory_only_controls","resource_controls","reference_cases","native_Torch_fields","frames","Owner_endpoints","error")}),flush=True)
    return int(report["status"]!="PASS_COMBINED3439_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT")
if __name__=="__main__":raise SystemExit(main())
