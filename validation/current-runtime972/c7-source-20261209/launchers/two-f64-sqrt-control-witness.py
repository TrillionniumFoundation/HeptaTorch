#!/usr/bin/env python3
"""Two actual972 F64 sqrt control/lifetime sessions and full raw Replay."""
import argparse,fcntl,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
ROOT=B/"canonical972-original35-v1/candidate"
NATIVE=B/"canonical972-integrated-build-v1/native"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
BUILD="15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def run(output):
    output=Path(output).absolute();output.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(ROOT/"tests"))
    from numeric_predicates.run import Inputs
    from numeric_predicates.native import Live,Replay,load_wire
    from wide_neg.run import Observer
    from wide_neg.cases import CASES as WIDE
    from typed_relu.cases import CASES as TYPED
    from public_f64_sqrt_controls.reader import read_locator
    from public_f64_sqrt_controls.native import successful_control
    inputs=Inputs();inputs.bind(Path(__file__).resolve())
    for folder in ("wide_neg","typed_relu","half_neg","numeric_predicates","half_logical","public_f64_sqrt_controls"):
        for path in sorted((ROOT/"tests"/folder).glob("*.py")):inputs.bind(path)
    rt=load(ROOT/"tools/current_runtime/canonical933_admission/runtime.py","actual972_witness_admission")
    built,canonical,ancestry=rt.bind_actual_build(NATIVE,inputs)
    need((built["source_sha256"],built["native_sha256"],built["functions"],len(built["units"]))==
         (SOURCE,IMAGE,972,21),"explicit actual972 physical admission")
    reference=read_locator(ROOT,inputs)
    require_map={"wide_neg":WIDE,"typed_relu":TYPED}
    need(len(WIDE)==405 and len(TYPED)==776 and len(reference["report"]["rows"])==2,
         "all original mother matrices and exactly two independent control recipes")
    wire=load_wire(ROOT,inputs.bind)
    report=dict(schema="heptatorch.canonical972.two-F64-sqrt-original-control-witness.v1",
        status="FAIL",source_sha256=SOURCE,native_sha256=IMAGE,build_sha256=BUILD,functions=972,units=21,
        expected_sessions=2,results=[],failures=[],strict_reference_sha256=reference["report_sha256"],
        strict_reference_custody=reference["custody"],complete_actual_source_inverse=ancestry,
        native_execution_performed=False,Torch_executed_in_this_witness=False,
        full_original405_or776_requalified=False,old_refusal_claimed_PASS=False,
        host_expected_values_computed=False)
    start=time.monotonic()
    def observe(session,refrow):
        n=Observer(session,wire,dict(reference,f64_sqrt_successors=reference))
        spec=refrow["spec"];original=require_map[spec["source_suite"]][spec["source_case_index"]]
        need(original["input"]==spec["input"],"unchanged original404 literal source")
        original_row=dict(index=spec["source_case_index"],spec=original,input=refrow["input"])
        generator,rng=n.begin()
        source,handles=n.setup(spec["input"])
        value=successful_control(n,original_row,11,source,spec["source_suite"])
        for handle in handles:n.one(41,handle)
        n.end(generator,rng)
        return dict(result=value,checks=n.checks)
    for index,row in enumerate(reference["report"]["rows"]):
        directory=output/("control-%d"%index);session=None
        saved=dict(index=index,suite=row["spec"]["source_suite"],status="FAIL",native_session_started=False)
        try:
            session=Live(NATIVE/"heptatorch",wire,directory,inputs.bind)
            report["native_execution_performed"]=True
            saved["native_session_started"]=True
            saved.update(observe(session,row));saved["finish"]=session.finish();session=None
            replay=Replay(NATIVE/"heptatorch",wire,directory,inputs.bind)
            repeated=observe(replay,row);finish=replay.finish()
            need(repeated==dict(result=saved["result"],checks=saved["checks"]) and finish==saved["finish"],
                 "all numerical geometry owner version lifetime and EOF predicates replay exactly")
            saved.update(status="PASS",complete_physical_replay=True)
        except BaseException:
            saved["error"]=traceback.format_exc()
            report["failures"].append(index)
        finally:
            if session is not None:
                try:saved["failure_finish"]=session.finish()
                except BaseException:saved["failure_finish_error"]=traceback.format_exc()
            if directory.exists():save(directory/"observation.json",saved)
        report["results"].append(saved)
    inputs.recheck();report["inputs"]=inputs.records
    if len(report["results"])==2 and not report["failures"]:report["status"]="SCOPED_PASS_TWO_ORIGINAL_F64_SQRT_CONTROLS"
    report.update(actual_sessions=sum(row["native_session_started"] for row in report["results"]),elapsed_seconds=time.monotonic()-start,
        frames=sum(row.get("finish",{}).get("frames",0) for row in report["results"]),
        checks=sum(row.get("checks",0) for row in report["results"]),
        owner_reads=sum(row.get("finish",{}).get("owner_reads",0) for row in report["results"]),
        mapping_reads=sum(row.get("finish",{}).get("mapping_reads",0) for row in report["results"]),
        all_inputs_unchanged=True)
    save(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","actual_sessions","frames","checks","owner_reads","mapping_reads","failures")}),flush=True)
    return 0 if not report["failures"] else 1
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();start=time.monotonic()
    with (B/"oracle.lock").open("a+b") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        print(json.dumps(dict(status="ACQUIRED_ORACLE_LOCK",wait_seconds=time.monotonic()-start)),flush=True)
        return run(a.output)
if __name__=="__main__":raise SystemExit(main())
