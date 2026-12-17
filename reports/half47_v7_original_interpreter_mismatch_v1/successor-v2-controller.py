#!/usr/bin/env python3
"""Recover the exact original reference bytes, then execute frozen Half47/239."""
import hashlib, importlib.util, inspect, json, sys, traceback
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as f:f.write(raw)
    return pin(raw)
def module(path,name,sha):
    raw=path.read_bytes();need(pin(raw)["sha256"]==sha,"whole fixed module "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    p=json.load(sys.stdin)
    need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
         "actual isolated unoptimized complete supervisor")
    need(sys.orig_argv[-2:]==["-c",p["controller_source"]],"exact actual executed controller")
    out=Path(p["output"]);out.mkdir(parents=True,exist_ok=False)
    result=dict(status="RUNNING",fresh_Torch_executed=False,original47_qualified=False,
                original239_qualified=False,previous_native_PASS_transferred=False)
    try:
        (out/"actual-controller.py").write_text(p["controller_source"])
        save(out/"request-context.json",p)
        repo=Path(p["repository"]).resolve(strict=True)
        src=Path(p["source"]).resolve(strict=True)
        old_source=Path(p["original_source"]).resolve(strict=True)
        C=module(src/"common.py","half47_v7_complete_actual_common",
            "a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471")
        sources=C.source_manifest(src,p["source_manifest_sha256"])
        need(sys.executable=="/usr/bin/python3","real original cohort interpreter invocation spelling")
        predecessor=C.read(Path(p["predecessor_failure_report"]),dict(bytes=16521,
            sha256="54f323d2aee2caa634d0f5b19d2685fcb9de9a6e0430102375bb7e57cf9b8081"))
        predecessor_stderr=C.read(Path(p["predecessor_stderr"]),dict(bytes=984,
            sha256="3e2834f2e2200745e2ae6eb48ab4d853cd4554b3e3c5819036c9d435df8ebf18"))
        need(json.loads(predecessor)["actual_process"]["exit_code"]==1 and
             json.loads(predecessor)["actual_process"]["stdout_bytes"]==0 and
             json.loads(predecessor)["complete_original_supervisor_report"] is None,
             "preserve exact pre-native original argv mismatch failure")
        (out/"preserved-v1-report.json").write_bytes(predecessor)
        (out/"preserved-v1-stderr.txt").write_bytes(predecessor_stderr)
        historical={}
        cohort=Path(p["reference_cohort"]).parent
        for family in ("half_mul","half_neg","half_addsub","half_div"):
            directory=cohort/"processes"/(family+"-original-reader")
            raw=C.read(directory/"process.json");intent=C.read(directory/"request-intent.json")
            receipt=json.loads(raw);request=json.loads(intent)
            need(receipt["argv"][0]==sys.executable and receipt["argv"]==request["argv"]
                 and C.complete_receipt(receipt,receipt["argv"]),
                 "whole historical actual reader argv and complete terminal "+family)
            historical[family]=dict(receipt=pin(raw),intent=pin(intent),argv=receipt["argv"])
        save(out/"actual-interpreter-and-historical-reader-contract.json",
            dict(actual_sys_executable=sys.executable,actual_orig_argv=sys.orig_argv,
                actual_version=sys.version,physical_interpreter=C.identity(Path(sys.executable).resolve(strict=True)),
                historical_readers=historical,old_records_modified=False,
                original_run_entry_math_Owner_and_reader_sources_modified=False))
        stage=C.read(Path(p["source_stage"]),dict(bytes=28020,
            sha256="a2699668e9e2c8a5295f292229ffe510287debbd435dfe874759b67319d214a8"))
        need(json.loads(stage)["status"]=="PASS_ALL28_COMPLETE_SOURCE_INVERSES_DERIVATIONS_AND_REAL_ISOLATED_CLI",
             "complete actual original source inverse and CLI stage")
        binding=module(repo/"tests/current_runtime_original35/binding.py","half47_v7_old_original_inputs",
            "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a")
        inputs=binding.Inputs()
        wrapper_path=repo/"tests/current_runtime_half_fixtures.py"
        wrapper=module(wrapper_path,"half47_v7_unmodified_reference_transport",
            "4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4")
        inputs.bind(wrapper_path,"4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4")
        reference=out/"original-reference"
        restored=wrapper.restore_reference(repo,reference,old_source,inputs)
        inputs.recheck()
        original_report=C.identity(reference/"report.json")
        need(original_report["sha256"]=="ae6079c8f0960db53d26e056cc67fbe0a8eee7de04aa0644f4475afc368a75fe",
             "whole exact original mathematical reference")
        recovery=dict(status="PASS_ALL_ORIGINAL134_REFERENCE_AND146_SOURCE_BYTES_MODES_AND140_PRODUCER_INPUTS",
            root=str(reference),original_source=str(old_source),original_reference_report=original_report,
            original_reference_manifest=restored["manifest"],complete_inputs=inputs.records,
            original_producer_inputs=restored["original_producer_inputs"],
            fresh_Torch_executed=False,historical_missing_receipt_or_argv_inferred=False,
            old_native_PASS_transferred=False)
        save(out/"original-reference-recovery-report.json",recovery)
        process=module(Path(p["process_source"]),"half47_v7_complete_original9586_supervisor",
            "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        command=[sys.executable,"-I","-S","-B",str(src/"run.py"),
            "--repository",str(repo),"--build-report",p["build_report"],
            "--complete-build-recheck",p["complete_build_recheck"],
            "--reference-cohort",p["reference_cohort"],
            "--original-source",str(old_source),"--original-reference",str(reference),
            "--alias-reference-execution",p["alias_reference_execution"],
            "--environment",p["environment"],"--output",str(out/"execution"),
            "--source-manifest-sha256",p["source_manifest_sha256"],
            "--alias-reference-supervisor-sha256",p["alias_reference_supervisor_sha256"],
            "--environment-sha256",p["environment_sha256"]]
        d=out/"process";d.mkdir()
        save(d/"request-intent.json",dict(argv=command,cwd=str(repo),timeout_seconds=23400))
        inspect.signature(process.execute).bind(command,d,23400,cwd=repo,mirror_stderr=False)
        receipt=process.execute(command,d,23400,cwd=repo,mirror_stderr=False)
        result["actual_process"]=receipt
        need(json.loads((d/"runner.json").read_bytes())==receipt,"whole exact actual receipt")
        for channel in ("stdout","stderr"):
            raw=(d/("runner."+channel)).read_bytes()
            need(len(raw)==receipt[channel+"_bytes"] and pin(raw)["sha256"]==receipt[channel+"_sha256"],
                 "whole complete actual stream "+channel)
        report_path=out/"execution/report.json"
        if report_path.is_file():
            raw=C.read(report_path);child=json.loads(raw)
            result["complete_original_supervisor_report"]=pin(raw)
            result["original_supervisor_status"]=child["status"]
            result["complete_original_populations"]=child["complete_original_populations"]
            result["native_failures"]=child["native_failures"]
            result["native_executed"]=child["native_executed"]
            result["original_complete_pure_passed"]=child["original_complete_pure_passed"]
            passed=(C.complete_receipt(receipt,command) and
                child["status"]=="PASS_ALL_ORIGINAL_HALF47_AND_SQRT2_AND_ALIAS_VIEW8_NATIVE_AND_COMPLETE_PURE" and
                child["full_original_population_attempted"] is True and
                child["original_complete_pure_passed"] is True)
        else:
            passed=False
            result["complete_original_supervisor_report"]=None
        C.unchanged(sources);inputs.recheck()
        result.update(status="PASS_ORIGINAL47_AND_ALL239_EXPLICIT_ALIAS_VIEW_SUCCESSOR_COMPLETE_ACTUAL_SUPERVISION" if passed else
            "FAIL_OR_OPEN_PRESERVED_ORIGINAL47_239_EXACT_ACTUAL_SUPERVISION",
            original47_qualified=passed,original239_qualified=passed,
            original47_denominator=47,original239_denominator=239,
            original_numeric_and_existing_math_predicates_unchanged=True,
            additional_alias_view_cases=8,complete_source_inputs=sources,
            reference_recovery=pin((out/"original-reference-recovery-report.json").read_bytes()),
            full_heap_release_claimed=False,full_PyTorch_rewrite_complete=False)
    except BaseException as e:
        result.update(status="FAIL_PRESERVED_ORIGINAL47_239_COMPLETE_SUPERVISION",
            error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    save(out/"report.json",result)
    print(json.dumps({k:result.get(k) for k in
        ("status","original47_qualified","original239_qualified","complete_original_populations","error")}),flush=True)
    return 0 if result["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
