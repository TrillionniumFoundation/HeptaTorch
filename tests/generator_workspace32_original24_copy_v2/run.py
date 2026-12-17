#!/usr/bin/env python3
"""Supervise the unchanged original24 with complete fixed215 custody and pure full-byte joins."""
import argparse
import fcntl
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source as B
import reference_trace as R
assert sys.path.pop(0)==str(HERE)

def main():
    args=B.paths(B.arguments(argparse.ArgumentParser(description=__doc__)).parse_args())
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("real isolated assertion-enabled actual coordinator")
    args.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.generator131.original24.complete-fixed215-suite.v1",
      status="FAIL",error=None,original131_qualified=False,original35_qualified=False,
      historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False,
      previous_actual_reference_observations_transferred=False)
    inputs=None;code=1
    try:
        with B.bindings(args) as (C,F,S,T,modules,inputs,pins,environment,torch_sources,stage,metadata):
            custody=S.module(args.fixed_torch_package/"custody.py","exact_complete_fixed215_custody",inputs,B.TORCH_CUSTODY)
            supervisor=S.module(args.support/"tests/current_runtime_process.py","unchanged_original_process_supervisor",inputs,B.SUPERVISOR)
            reference=args.output/"collector-repository";reference.mkdir()
            for name,(raw,mode) in B.original_reference_files(S,T,args,pins,environment,inputs).items():
                path=reference/name;path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as stream:stream.write(raw)
                path.chmod(mode)
            collector=B.verify_collector(S,T,args,pins,environment,reference,inputs)
            prefix=Path(environment["private_prefix"]).resolve(strict=True)
            command=[str(prefix/pins["python"]["path"]),"-B",str(HERE/"worker.py")]
            for name in ("abi_repository","native_source","support","capsule","stage","fixed_torch_package","environment"):
                command.extend(["--"+name.replace("_","-"),str(getattr(args,name))])
            command.extend(["--environment-sha256",args.environment_sha256,
                "--source-manifest-sha256",args.source_manifest_sha256,
                "--reference-repository",str(reference),"--records-root",str(args.output/"records"),
                "--output",str(args.output/"worker")])
            process=args.output/"actual-reference-process";process.mkdir()
            intent=dict(argv=command,cwd=str(reference),timeout_seconds=7200)
            S.save(process/"request.json",intent)
            lock_path=prefix/"strict-oracle.lock";lock_before=T.identity(lock_path)
            S.need(lock_before["nlink"]==1,"one exact existing reference lock")
            receipt=None
            with lock_path.open("r+b") as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                before=custody.verify(args.environment,args.environment_sha256)
                S.save(args.output/"complete-private-before.json",before);del before
                try:
                    receipt=supervisor.execute(command,process,7200,cwd=reference,mirror_stderr=False)
                except BaseException:result["actual_reference_process_error"]=traceback.format_exc()
                finally:
                    after=custody.verify(args.environment,args.environment_sha256)
                    S.save(args.output/"complete-private-after.json",after);del after
                B.equal_files(args.output/"complete-private-before.json",args.output/"complete-private-after.json")
                S.need(T.identity(lock_path)==lock_before,"actual original lock file unchanged")
            # All following verification is process-free; the exact reference lock is released.
            sys.addaudithook(S.pure_audit)
            S.need(receipt is not None and T.complete_receipt(receipt,command)
                   and not result.get("actual_reference_process_error"),"complete actual original24 worker terminal")
            S.need(C.process(S,process,inputs,command)==receipt
                   and json.loads(inputs.bind(process/"request.json"))==intent,"entire original request and terminal")
            worker_raw=inputs.bind(args.output/"worker/report.json");worker=json.loads(worker_raw)
            S.need(worker["status"]=="PASS_ALL_ORIGINAL24_ACTUAL_FIXED_TORCH_COMPARISONS"
              and worker["cases"]==24 and worker["Torch_executed"] is True and worker["native_executed"] is True
              and worker["all_inputs_unchanged"] is True and worker["metadata"]==metadata
              and worker["audit"]==dict(actual_native_start_attempts=24,other_process_attempts=0),
              "complete actual24, exact metadata and original24 native startup audit")
            actual=worker["actual_process"]
            S.need(actual["pid"]==receipt["pid"] and actual["argv"]==command
              and actual["cwd"]==str(reference) and actual["sys_prefix"]==str(prefix)
              and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
              and actual["python"]==T.identity(prefix/pins["python"]["path"]),
              "actual private Python, PID, complete argv and real normal-site flags")
            C.rebind(S,worker["inputs"],inputs)
            group=worker["group"];records=args.output/"records"
            S.need(json.loads(inputs.bind(records/"oracle24/report.json"))==group,"entire original group report")
            original=json.loads(inputs.bind(records/"oracle24/original-report.json",group["original_report"]["sha256"]))
            S.need(original["status"]=="PASS" and original["cases"]==original["expected_cases"]==len(original["rows"])==24
              and original["failed_cases"]==0 and original["native_executable_sha256"]==S.IMAGE,
              "all complete original24 comparison rows")
            pure=R.verify(S,records/"oracle24-reference",records/"oracle24/native",group,original,inputs)
            with C.qualifier(S,args.stage/"qualifier",inputs) as original_modules:
                provenance=group["oracle_provenance"]
                S.need(provenance["status"]=="PASS" and set(provenance["checks"])==original_modules["admission"].CHECKS
                    and all(value is True for value in provenance["checks"].values()),"all11 actual original Torch predicates")
                original_modules["observe"].require_children(group["native_children"],S.IMAGE)
                with S.fixture_modules(args.support,inputs):
                    raw_reader=S.module(args.stage/"qualifier/qualification-raw-reader.py","original_complete24_raw_reader",inputs)
                    frames=raw_reader.children(records/"oracle24/native",group["native_children"],
                              original_modules["observe"],None,[S.IMAGE]*24,inputs)
                    S.need(frames==group["frames"]==original["frames"],"every original frame and both complete RNG Owner endpoints")
            S.need(pure==worker["full_reference_bytes_join"],"independent pure expected-byte replay equals actual worker join")
            native_inventory=modules["native59"].native_inventory(records/"oracle24",inputs)
            reference_inventory=modules["native59"].native_inventory(records/"oracle24-reference",inputs)
            S.need(native_inventory==worker["complete_native_files"]
                   and reference_inventory==worker["complete_reference_files"],"all complete original native and reference files")
            S.need(B.verify_collector(S,T,args,pins,environment,reference,inputs)==collector,
                   "all exact copied reference sources unchanged")
            S.need(F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)==stage,
                   "all original source and actual fixed native capsule unchanged")
            T.unchanged(torch_sources);inputs.finish()
            result.update(status="PASS_COMPLETE_ORIGINAL24_AND_INDEPENDENT_REFERENCE_OWNER_REPLAY",
              cases=24,frames=frames,complete_Owner_endpoints=2*frames,
              exact_values=original["exact_values"],serialized_state_bytes=original["serialized_state_bytes_compared"],
              actual_reference_process=receipt,actual_worker_report=S.pin(worker_raw),
              independent_reference_byte_replay=pure,whole_original24_provenance=provenance,
              full_private_files=17467,full_official_wheel_members=12567,
              before=T.identity(args.output/"complete-private-before.json"),
              after=T.identity(args.output/"complete-private-after.json"),
              entire_private_before_after_equal=True,lock_held_during_pure_replay=False,
              all_actual_inputs_unchanged=True,source_sha256=S.SOURCE,native_sha256=S.IMAGE,
              native_executed=True,Torch_executed=True)
            code=0
    except BaseException:result["error"]=traceback.format_exc()
    finally:
        if inputs is not None:result["inputs"]=dict(inputs.rows)
        with (args.output/"report.json").open("x") as stream:
            stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:result.get(key) for key in ("status","cases","frames","native_executed","Torch_executed")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
