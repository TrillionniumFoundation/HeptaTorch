#!/usr/bin/env python3
"""Execute the bounded remaining13 regression on both already admitted current64 images."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMMON_SHA="ef7a087b6be99351a40b5be7824b83afc45b2c404779be4acd82ac6820353c67"
def common():
    path=HERE/"common.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise ValueError("complete pinned runner common")
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("remaining13_runner_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    if path.read_bytes()!=raw:raise ValueError("runner common changed")
    return value

def error_record(error):
    return dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())

def check_process(C,G,directory,row,argv,timeout):
    original=G.decode(G.read(directory/"runner.json")[0])
    C.need(original==row and row["argv"]==list(map(str,argv)) and row["timeout_seconds"]==timeout
           and row["started"] is True and row["exit_code"]==0
           and row["stdout_EOF"] is True and row["stderr_EOF"] is True
           and row["forced_cleanup"] is False and not row.get("timed_out")
           and not row.get("execution_error") and row["cleanup_errors"]==[]
           and row["running_descendants_after_cleanup"]==[] and row["terminated_process_groups"]==[],
           "original complete process-tree receipt, successful normal exit and both EOFs")
    for channel in ("stdout","stderr"):
        G.read(directory/("runner."+channel),
               dict(bytes=row[channel+"_bytes"],sha256=row[channel+"_sha256"]))
    return original

def run_side(C,env,bound,side,directory,fixed,loaded,guard):
    G=env["G"];directory.mkdir(parents=True,exist_ok=False)
    image,_,_=C.image(env,bound,side)
    report=dict(schema="heptatorch.remaining13.actual-side.v1",status="FAIL",side=side,source=C.SOURCE,
        image=image,reference=fixed["identity"],lowrank_results=[],failures=[],
        lowrank_totals=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0),
        original_full_exhaustive_suites_qualified=False,all17site_qualification=False,
        actual_branch_instrumentation=False)
    report["source_association"]=guard.check(C,env,bound,side)
    for index,reference in enumerate(fixed["report"]["lowrank_rows"]):
        where=directory/("lowrank-%03d"%index)
        row=dict(index=index,status="FAIL");session=observer=None
        try:
            session=loaded["base"].Live(Path(image["path"]),loaded["wire"],where,env["inputs"].bind)
            observer=loaded["Observer"](session,loaded["wire"],fixed)
            row["result"]=loaded["native"].execute_case(observer,reference,env["M"],loaded["base"].Memory)
            row["status"]="PASS"
        except BaseException as error:
            row["error"]=error_record(error)
        finally:
            if session is not None:
                try:row["finish"]=session.finish()
                except BaseException as error:
                    row["status"]="FAIL";row["finish_error"]=error_record(error)
            row["checks"]=observer.checks if observer is not None else 0
            C.save(G,where/"observation.json",row)
        report["lowrank_results"].append(row)
        if row["status"]!="PASS":report["failures"].append("lowrank-%03d"%index)
        for key in report["lowrank_totals"]:
            report["lowrank_totals"][key]+=row["checks"] if key=="checks" else row.get("finish",{}).get(key,0)
        if index%16==0 or row["status"]!="PASS":
            print(json.dumps(dict(side=side,index=index,status=row["status"],error=row.get("error")),
                             sort_keys=True),flush=True)
    rankn_rows=[];observed_failed=[];incomplete=[]
    for index,spec in enumerate(env["rankn"]["cases"]):
        row=loaded["rankn"].observe(Path(image["path"]),directory/"rankn"/("%03d"%index),spec)
        rankn_rows.append(row)
        if row["status"]!="PASS_COMPLETE_OBSERVATION_ONLY":observed_failed.append(spec["name"])
        if not row.get("forward_chain_completed") or not row.get("backward") or row["backward"]["status"]:
            incomplete.append(spec["name"])
    report["rankn_observation"]=dict(rows=rankn_rows,observation_failed=observed_failed,
        functionality_incomplete=incomplete,original_observer_unchanged=True,
        original_cases=C.identity(env["rankn_raw"]))
    try:
        comparison=loaded["comparison"].compare_original16(env["rankn"],report["rankn_observation"],
            {"rows":fixed["report"]["rankn_rows"]},
            lambda index:G.decode(env["inputs"].bind(directory/"rankn"/("%03d"%index)/"report.json")))
        report["rankn_comparison"]=comparison
        if comparison["status"]!="PASS_EXACT_F32_NONLEAF16":report["failures"].append("original-rankn16")
    except BaseException as error:
        report["rankn_comparison_error"]=error_record(error)
        report["failures"].append("original-rankn16")
    if observed_failed:report["failures"].append("original-rankn16-observer")
    C.image(env,bound,side)
    if not report["failures"]:report["status"]="PASS"
    C.save(G,directory/"report.json",report)
    return report

def inventory(C,G,directory):
    rows=[]
    for path in sorted(directory.rglob("*")):
        if path.is_dir():
            C.need(not path.is_symlink(),"ordinary evidence directory")
            continue
        raw,fact=G.read(path)
        rows.append(dict(path=path.relative_to(directory).as_posix(),
                         identity=C.identity(raw),physical=fact["physical"]))
    C.need(len({x["path"] for x in rows})==len(rows),"complete unique evidence inventory")
    return dict(schema="heptatorch.remaining13.complete-output-inventory.v1",files=rows,
                complete_files=len(rows),complete_bytes=sum(r["identity"]["bytes"] for r in rows),
                native_outputs_are_original_bytes=True,nested_archives_not_executed=True)

def main():
    C=common();C.environment();parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","output","private-environment"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    args=parser.parse_args()
    producer,gate,base,upstream,out,private=[getattr(args,x).absolute() for x in
        ("producer_root","gate_root","base","upstream","output","private_environment")]
    C.need(not out.exists() and all(p.resolve(strict=True)==p for p in (producer,gate,base,upstream)),
           "fresh output and exact existing independent workspaces")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.remaining13.actual-complete-attempt.v1",status="FAIL",
        source=C.SOURCE,native_executed=False,Torch_executed=False,compiler_executed=False,
        lowrank_cases_per_image=108,rankn_cases_per_image=16,all17site_qualification=False,
        old_complete_exhaustive_suites_qualified=False,failures=[],sides={},
        actual_native_branch_instrumentation=False)
    env=None
    try:
        env=C.load(producer,args.contract_sha256,active=True)
        G=env["G"];inputs=env["inputs"];config=env["config"]
        reader=G.module(HERE/"read.py","remaining13_actual_and_saved_reader",config["local_inputs"]["read.py"])
        guard=G.module(HERE/"source_guard.py","remaining13_actual_cold_source_guard",
                       config["local_inputs"]["source_guard.py"])
        P=G.module(producer/"tests/current_runtime_process.py","remaining13_original_process_supervisor",
                   config["original_inputs"]["tests/current_runtime_process.py"])
        bound=C.binding(env,base,upstream,gate,G.context())
        report["same_image_admission"]=C.save(G,out/"complete-same-image-admission.json",bound)
        context=G.context();C.save(G,out/"outer-context.json",context)
        installer=G.module(HERE/"reference_install.py","remaining13_original_private_install",
                           config["local_inputs"]["reference_install.py"])
        def invoke(name,argv,cwd,where,timeout):
            timeout=1800 if timeout is None else timeout
            process_dir=where/"processes"/name;process_dir.mkdir(parents=True,exist_ok=False)
            intent=dict(argv=list(map(str,argv)),cwd=str(cwd),timeout_seconds=timeout,
                        environment={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"})
            C.save(G,process_dir/"intent.json",intent)
            row=P.execute(argv,process_dir,timeout,cwd=cwd)
            check_process(C,G,process_dir,row,argv,timeout)
            return dict(row,stdout=dict(bytes=row["stdout_bytes"],sha256=row["stdout_sha256"]),
                        stderr=dict(bytes=row["stderr_bytes"],sha256=row["stderr_sha256"]))
        preparation=installer.install(C,producer,out/"preparation",config,inputs,invoke,private)
        C.save(G,out/"reference-preparation.json",preparation)
        custody=G.module(producer/"tests/pinned_reference_custody.py","remaining13_original_reference_supervisor",
                         config["original_inputs"]["tests/pinned_reference_custody.py"])
        execution=out/"reference-execution";execution.mkdir()
        argv=[preparation["python"],"-B",str(HERE/"reference.py"),"--output",str(out/"reference")]
        process=custody.supervise(P,argv,execution,300,producer,inputs.bind)
        C.save(G,execution/"process.json",process)
        fixed=reader.reference(C,env,out/"reference",execution)
        report.update(Torch_executed=True,reference=fixed["identity"],
                      original_complete_custody=C.save(G,out/"reference-custody-proof.json",fixed["custody"]))
        loaded=reader.modules(C,env)
        for side in ("a","b"):
            report["native_executed"]=True
            observed=run_side(C,env,bound,side,out/side,fixed,loaded,guard)
            if observed["status"]!="PASS":
                report["failures"].append(side);continue
            try:
                proof=reader.side(C,env,bound,side,out/side,fixed,loaded)
                report["sides"][side]=C.save(G,out/side/"complete-readback.json",proof)
            except BaseException as error:
                C.save(G,out/side/"complete-readback-failure.json",error_record(error))
                report["failures"].append(side+"-readback")
        again=C.binding(env,base,upstream,gate,context)
        C.need(reader.canonical(again)==reader.canonical(G.decode(inputs.bind(out/"complete-same-image-admission.json"))),
               "entire current admission unchanged through all native and reference work")
        inputs.finish()
        report["complete_inputs"]=inputs.rows
        C.need(set(report["sides"])=={"a","b"} and not report["failures"],
               "both independently cold-built images require complete observed and saved comparisons")
        report["status"]="PASS_BOUNDED_REMAINING13_REGRESSION_ON_BOTH_CURRENT_IMAGES"
    except BaseException as error:
        report["error"]=error_record(error)
        if env is not None:
            report["complete_inputs"]=env["inputs"].rows
    if env is not None:
        G=env["G"]
    else:
        G=C.bootstrap(producer/C.APP/"common.py",C.APP_COMMON,"remaining13_failure_writer")
    C.save(G,out/"report.json",report)
    C.save(G,out/"evidence-inventory.json",inventory(C,G,out))
    print(json.dumps({key:report.get(key) for key in ("status","lowrank_cases_per_image",
          "rankn_cases_per_image","native_executed","Torch_executed","failures","error")},sort_keys=True),flush=True)
    return int(report["status"]!="PASS_BOUNDED_REMAINING13_REGRESSION_ON_BOTH_CURRENT_IMAGES")

if __name__=="__main__":
    raise SystemExit(main())
