#!/usr/bin/env python3
"""Observe three exact legacy factory slots and replay every physical frame."""
import argparse
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
BUILD="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
BASELINE="9ecf6470e9255f8077adafe8978a1ef14109d769ab0a51ec28afca25c4510436"
SLOTS=(("half_neg",369),("half_neg",370),("wide_neg",404))
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def need(ok,message):
    if not ok:
        raise ValueError("three original factory controls: "+message)

def dump(path,value):
    with path.open("x") as stream:
        stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")

def module(path,name,bind):
    raw=bind(path)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value
    spec.loader.exec_module(value)
    return value

def observe(driver,helper,wire,session,row,negation_reference,factory_reference,group):
    n=driver.Observer(session,wire,negation_reference)
    result=None
    error=None
    try:
        spec=row["spec"]
        n.check("entire original recipe equals its independently retained observation",
                spec,driver.CASES[row["index"]])
        generator,rng=n.begin()
        source,handles=n.setup(spec["input"])
        original,source_node=n.tensor(source)
        n.check("complete original source equals the unchanged real Torch observation",
                original,n.expected(row["input"]))
        status,records,before,after=n.issue(wire.packet([(3,6,source)]))
        n.check("original negation acceptance",status,0)
        n.check("one complete original negation response",[r["opcode"] for r in records],[3])
        n.check("all84 original input words survive negation",
                driver.Memory(before["bytes"]).node(source),driver.Memory(after["bytes"]).node(source))
        negation=records[0]["value"]
        actual,node=n.tensor(negation)
        n.check("complete negation equals unchanged actual Torch bytes and metadata",
                actual,n.expected(row["result"]))
        n.check("negation owns independent Tensor Storage and Version",
                [negation!=source,node[27]!=source_node[27],node[28]!=source_node[28]],[True]*3)
        request=driver.factory_packet(n,spec["input"],requires=True)
        result=helper.compare(n,row,source,negation,generator,request,factory_reference,group)
        for token in handles:
            n.one(41,token)
        n.check("entire negation result survives input release",n.tensor(negation)[0],actual)
        n.one(41,negation)
        n.end(generator,rng)
    except BaseException as caught:
        error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
    finish=None
    finish_error=None
    try:
        finish=session.finish()
    except BaseException as caught:
        finish_error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
    return dict(status="PASS" if error is None and finish_error is None else "FAIL",result=result,error=error,
                finish_error=finish_error,finish=finish,checks=n.checks,original_refusal_counted_as_PASS=False)

def comparable(value):
    return dict(status=value["status"],result=value["result"],
                error=None if value["error"] is None else
                      {k:value["error"][k] for k in ("type","message")},
                finish_error=None if value["finish_error"] is None else
                      {k:value["finish_error"][k] for k in ("type","message")},
                finish=value["finish"],checks=value["checks"])

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository",type=Path,required=True)
    ap.add_argument("--legacy-repository",type=Path,required=True)
    ap.add_argument("--build-directory",type=Path,required=True)
    ap.add_argument("--baseline",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--source-only",action="store_true")
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "nonoptimized isolated original interpreter flags")
    repository=args.repository.resolve(strict=True)
    legacy=args.legacy_repository.resolve(strict=True)
    build=args.build_directory.resolve(strict=True)
    baseline=args.baseline.resolve(strict=True)
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh isolated complete observation output")
    output.mkdir(parents=True)
    policy=json.loads((HERE/"policy.json").read_bytes())
    for name,pin in policy["original_sources"].items():
        raw=(repository/name).read_bytes()
        need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],
             "complete original imported source "+name)
    for name,pin in policy["legacy_sources"].items():
        raw=(legacy/name).read_bytes()
        need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],
             "complete unchanged original physical reference reader "+name)
    sys.path.insert(0,str(repository/"tests"))
    from numeric_predicates.run import Inputs
    from numeric_predicates.native import Live,Replay,load_wire
    from original35_half_grad_factory_control import native as helper
    from original35_half_grad_factory_control import reader as half_reader
    inputs=Inputs()
    report=dict(schema="heptatorch.original35.explicit-factory-controls3.v1",status="RUNNING",
                source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD,
                cases=3,results=[],pure_replay=[],failures=[],
                native_executed=False,Torch_executed_here=False,
                original_half371_and_wide405_qualified=False,
                original_refusals_all_passed=False,full_pytorch_rewrite_complete=False)
    try:
        lock=json.loads(inputs.bind(HERE/"source-lock.json"))
        for pin in lock["files"]:
            raw=inputs.bind(HERE/pin["path"],pin["sha256"])
            need(len(raw)==pin["bytes"] and stat.S_IMODE((HERE/pin["path"]).stat().st_mode)==pin["mode"],
                 "complete frozen new consumer source")
        for name,pin in policy["original_sources"].items():
            inputs.bind(repository/name,pin["sha256"])
        for name,pin in policy["legacy_sources"].items():
            inputs.bind(legacy/name,pin["sha256"])
        source_admission=module(HERE/"consumer_source_admission.py",
                                "factory3_frozen_selected_consumer_source",inputs.bind)
        report["selected_consumer_source_proof"]=source_admission.admit(repository,legacy,inputs,policy)
        half_driver=module(legacy/"tests/half_neg/run.py","factory3_original_half_neg_reader",inputs.bind)
        wide_driver=module(legacy/"tests/wide_neg/run.py","factory3_original_wide_neg_reader",inputs.bind)
        f64_reader=module(legacy/"tests/f64_grad_factory_control/reader.py",
                          "factory3_original_f64_factory_reader",inputs.bind)
        inputs.bind(Path(sys.executable).resolve(strict=True))
        admission=module(repository/"tools/current_runtime/qualification.py",
                         "original_factory3_complete_build_admission",inputs.bind)
        built=admission.admit_build(build,inputs.bind,BUILD)
        need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE,
             "same complete actual original b689 image")
        report["source_proof"]=helper.admit_source(build/"runtime.hepta",inputs)
        baseline_report=json.loads(inputs.bind(baseline/"qualification.json",BASELINE))
        need(baseline_report["status"]=="FAIL" and baseline_report["source_sha256"]==SOURCE
             and baseline_report["native_sha256"]==IMAGE,
             "the complete actual original failure remains unmodified")
        baseline_rows={row["name"]:row for row in baseline_report["suites"]}
        negation={}
        for group,driver in (("half_neg",half_driver),("wide_neg",wide_driver)):
            pin=baseline_rows[group]["original_report"]
            old=json.loads(inputs.bind(baseline/pin["path"],pin["sha256"]))
            need(old["status"]=="FAIL" and old["source_sha256"]==SOURCE
                 and old["native_sha256"]==IMAGE,"preserved original failed group")
            negation[group]=driver.read_reference(Path(old["reference_directory"]),
                                                  Path(old["reference_process_directory"]),inputs)
        del baseline_report
        factories={"half_neg":half_reader.read_locator(repository,inputs),
                   "wide_neg":f64_reader.read_locator(legacy,inputs)}
        report["reference_sha256"]={group:{"negation":negation[group]["report_sha256"],
                                          "factory":factories[group]["report_sha256"]}
                                    for group in factories}
        wire=load_wire(repository,inputs.bind)
        if args.source_only:
            report["status"]="PASS_COMPLETE_SOURCE_BUILD_AND_FIXED_REFERENCE_ADMISSION_ONLY"
        else:
            for group,index in SLOTS:
                driver=half_driver if group=="half_neg" else wide_driver
                row=negation[group]["report"]["rows"][index]
                need(row["index"]==index,"exact original reference row index")
                name=group+"-"+str(index)
                session=Live(build/"heptatorch",wire,output/name,inputs.bind)
                report["native_executed"]=True
                saved=observe(driver,helper,wire,session,row,negation[group],factories[group],group)
                saved.update(group=group,original_case_index=index,name=name)
                dump(output/name/"observation.json",saved)
                report["results"].append(saved)
                replay=Replay(build/"heptatorch",wire,output/name,inputs.bind)
                reread=observe(driver,helper,wire,replay,row,negation[group],factories[group],group)
                need(comparable(saved)==comparable(reread),"all original frames, complete owners and predicates replay exactly")
                report["pure_replay"].append(dict(name=name,status="PASS_COMPLETE_IDENTICAL_RAW_REPLAY",
                                                   observed_status=reread["status"],finish=reread["finish"],
                                                   checks=reread["checks"]))
                if saved["status"]!="PASS":
                    report["failures"].append(name)
                print(json.dumps({key:saved[key] for key in ("name","status","error","finish_error","finish","checks")}),flush=True)
            need(len(report["results"])==len(report["pure_replay"])==3,"all three distinct original factory slots")
            report["status"]="PASS_EXPLICIT_FACTORY_CONTROLS3_AND_COMPLETE_RAW_REPLAY" if not report["failures"] else "FAIL"
        inputs.recheck()
        report["all_inputs_unchanged"]=True
    except BaseException:
        report.update(status="FAIL",error=traceback.format_exc())
    finally:
        report["inputs"]=inputs.records
        dump(output/"report.json",report)
        print(json.dumps({key:report.get(key) for key in ("status","cases","failures","error")}),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1

if __name__=="__main__":
    raise SystemExit(main())
