#!/usr/bin/env python3
"""Run the fixed SOURCE, independent Torch, both real Owners, and full pure readback."""
import argparse
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import gates
import invocations as I
import inventory
import population
import reference_preparation
import resources

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","build","base","upstream","installation","reference-preparation",
                 "forward224-records","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment();paths={name:str(getattr(a,name).absolute()) for name in
        ("repository","build","base","upstream","installation","reference_preparation","forward224_records","output")}
    out=Path(paths["output"])
    C.need(not out.exists() and out.resolve()==out,"fresh cumsum AD attempt directory")
    for role,value in paths.items():
        if role!="output":
            q=Path(value);C.need(q.resolve(strict=True)==q,"canonical complete prerequisite "+role)
            C.need(not out.is_relative_to(q) and not q.is_relative_to(out),"separate complete output "+role)
    out.mkdir(parents=True)
    attempt=dict(schema="heptatorch.cumsum-ad-f32.public-attempt.v1",status="FAIL",
        source=C.SOURCE,contract_sha256=a.contract_sha256,processes=[],workers=[],
        historical_AD_qualification_inherited=False,native_execution="NOT_ENTERED",Torch_execution="NOT_ENTERED")
    env=None
    try:
        env=C.load(Path(paths["repository"]),a.contract_sha256)
        P=C.module(env,env["producer"]/"tests/current_runtime_process.py","cumsum_original_complete_process_supervisor")
        invocation=dict(schema="heptatorch.cumsum-ad-f32.public-invocation.v1",source=C.SOURCE,
            contract=env["contract"],context=env["G"].context(),paths=paths,
            child_environment=gates.CHILD_ENVIRONMENT)
        C.bounded_save(env,out/"invocation.json",invocation)
        invocation_pin=C.identity(env["inputs"].bind(out/"invocation.json"))
        attempt.update(invocation=invocation_pin,context=invocation["context"],
            census=population.validate(population.cases()),resource_before=resources.resources(out,initial=True))
        def invoke(name,argv,timeout,record=True):
            directory=out/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
            intent=dict(argv=argv,cwd=str(env["producer"]),timeout_seconds=timeout,
                        environment=gates.CHILD_ENVIRONMENT)
            C.bounded_save(env,directory/"intent.json",intent)
            row=dict(name=name,intent=intent,receipt=None,status="ENTERED_OUTCOME_PENDING")
            if record:attempt["processes"].append(row)
            try:
                row["receipt"]=P.execute(argv,directory,timeout,cwd=env["producer"])
                row["status"]="COMPLETE_ORIGINAL_SUPERVISOR_RETURNED"
                C.check_process(env,directory,row["receipt"],argv,timeout,env["producer"])
            except BaseException as e:
                row["failure"]=C.error(e)
                if row["receipt"] is None and (directory/"runner.json").is_file():
                    row["complete_saved_runner"]=C.decode(env["inputs"].bind(directory/"runner.json"))
                C.bounded_save(env,directory/"complete-failure.json",row)
                raise
            return dict(name=name,intent=intent,receipt=row["receipt"])
        source_process=invoke("source",I.source_argv(env,out),env["config"]["source_timeout_seconds"])
        source,source_id=gates.source(env,out,invocation_pin,invocation["context"])
        attempt["complete_source_process"]=source_process
        bound=C.binding(env,Path(paths["build"]),Path(paths["base"]),Path(paths["upstream"]),invocation["context"])
        C.bounded_save(env,out/"complete-build-before.json",bound)
        installation,installation_id=C.installation(env,Path(paths["installation"]))
        C.need(C.canonical(installation["complete_candidate_build_admission"])==C.canonical(bound),
               "original real dtype/Tensor installation and the same exact candidate image")
        old=gates.forward224(env,Path(paths["forward224_records"]),bound)
        prerequisite=dict(source_report=source_id,complete_source=source,complete_build=bound,
            installation=installation_id,complete_installation=installation,complete_original224=old)
        attempt["prerequisites"]=gates.identities(prerequisite)
        private=reference_preparation.read(env,Path(paths["reference_preparation"]))
        C.bounded_save(env,out/"complete-private-preparation.json",private)
        for side in ("reference","a","b"):
            name="worker-"+side;argv=I.worker_argv(env,out,side,private)
            timeout=env["config"]["reference_timeout_seconds" if side=="reference" else "native_side_timeout_seconds"]
            row=dict(side=side,name=name,argv=argv,timeout_seconds=timeout,status="ENTERED_OUTCOME_PENDING")
            attempt["workers"].append(row)
            attempt["Torch_execution" if side=="reference" else "native_execution"]="ENTERED_OUTCOME_PENDING"
            row["process"]=invoke(name,argv,timeout)
            raw=env["inputs"].bind(out/side/"report.json");worker=C.decode(raw)
            C.need(worker["schema"]=="heptatorch.cumsum-ad-f32.public-worker.v1"
                   and worker["status"]=="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_WORKER"
                   and worker["side"]==side and worker["source"]==C.SOURCE
                   and worker["cleanup_errors"]==[],"complete returned worker; failures cannot become qualification")
            row.update(status="COMPLETE_WORKER_RETURNED",report=C.identity(raw))
            C.bounded_save(env,out/("saved-worker-"+side+".json"),row)
        attempt["Torch_execution"]="COMPLETE_INDEPENDENT_FIXED_TORCH_RETURNED"
        attempt["native_execution"]="COMPLETE_BOTH_PUBLIC_OWNERS_RETURNED"
        after=C.binding(env,Path(paths["build"]),Path(paths["base"]),Path(paths["upstream"]),invocation["context"])
        C.need(C.canonical(after)==C.canonical(bound),"both candidate cold images and all ELF/stack/source facts unchanged")
        C.bounded_save(env,out/"complete-build-after.json",after)
        attempt["resource_after"]=resources.resources(out,initial=False)
        env["inputs"].finish()
        attempt["status"]="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_ATTEMPT"
    except BaseException as e:attempt["failure"]=C.error(e)
    if env is not None:
        attempt["complete_inputs"]=dict(env["inputs"].rows)
        C.bounded_save(env,out/"attempt.json",attempt)
    else:C.save(out/"attempt.json",attempt)
    final=dict(schema="heptatorch.cumsum-ad-f32.public-final.v1",status="FAIL",
        source=C.SOURCE,original_attempt=C.identity((out/"attempt.json").read_bytes()),
        numerical_qualified=False,historical_AD_qualification_inherited=False,
        original224_qualification_replaced=False,full_PyTorch_complete=False)
    if env is not None and attempt["status"]=="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_ATTEMPT":
        try:
            final["readback_process"]=invoke("complete-readback",I.reader_argv(env,out),
                env["config"]["pure_readback_timeout_seconds"],record=False)
            raw=env["inputs"].bind(out/"complete-readback/report.json");readback=C.decode(raw)
            C.need(readback["status"]=="PASS_COMPLETE_PUBLIC_CUMSUM_AD_F32_CURRENT64"
                   and readback["numerical_qualified"] is True and readback["forbidden_attempts"]==[]
                   and readback["cases_per_side"]==30 and readback["backward_calls_both_sides"]==174
                   and readback["whole_original224_per_side"]==224,
                   "new public first-order AD is qualified only by complete real Torch/native readback")
            final.update(status="PASS_COMPLETE_PUBLIC_CUMSUM_AD_F32_AND_ORIGINAL224",numerical_qualified=True,
                         complete_readback=C.identity(raw),cases_per_side=30,whole_original224_per_side=224)
        except BaseException as e:final["readback_failure"]=C.error(e)
    if env is not None:
        try:final["complete_output_inventory"]=inventory.build(env,out)
        except BaseException as e:
            final.update(status="FAIL",numerical_qualified=False,inventory_failure=C.error(e))
        C.bounded_save(env,out/"report.json",final)
    else:C.save(out/"report.json",final)
    print(final["status"],flush=True)
    return 0 if final["numerical_qualified"] else 1

if __name__=="__main__":raise SystemExit(main())
