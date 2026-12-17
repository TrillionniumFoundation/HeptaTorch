#!/usr/bin/env python3
"""Revalidate the completed original cold pair and run the explicit reordered300 successor."""
import argparse,json,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support as S
import native59 as N
import stage as T
import resource_budget as E
assert sys.path.pop(0)==str(HERE)
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
OLD_FAILURE="a93bb77be176a1c4c262594235c5395907b750c37a4a0776a995404814578386"
POLICY=E.POLICY

def rebind(rows,inputs):
    for path,wanted in rows.items():
        inputs.bind(path,wanted["sha256"])
        S.need(inputs.rows[str(Path(path).absolute())]==wanted,"all original full input bytes and physical fields")

def actual_receipt(directory,request,receipt,inputs):
    S.need(json.loads(inputs.bind(directory/"request.json"))==request
      and json.loads(inputs.bind(directory/"runner.json"))==receipt
      and receipt["argv"]==request["argv"],"entire original actual request and terminal")
    for name in ("stdout","stderr"):
        raw=inputs.bind(directory/("runner."+name),receipt[name+"_sha256"])
        S.need(len(raw)==receipt[name+"_bytes"] and receipt[name+"_EOF"] is True,"both complete actual original streams")
    S.need(receipt["started"] is True and not receipt["forced_cleanup"]
      and not receipt.get("timed_out") and not receipt.get("execution_error")
      and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
      and receipt["terminated_process_groups"]==[],"ordinary actual completed outer process")
    return receipt

def prior_complete(args,inputs):
    root=args.original_root
    raw=inputs.bind(root/"native59/report.json",OLD_FAILURE);failure=json.loads(raw)
    group=failure["groups"]["entry59"];rows=group["tool_and_probe_processes"]
    S.need(failure["status"]==group["status"]=="FAIL" and failure["cases"]==group["cases"]==0
      and len(rows)==71 and [r["index"] for r in rows]==list(range(71))
      and rows[70]["timed_out"] is True and rows[70]["exit_code"]==-9
      and rows[70]["current51_object_reordered_link"] is True
      and rows[70]["binary_sha256"]==S.LINKER
      and all(not r["timed_out"] and r["error"] is None for r in rows[:70]),
      "complete original30-second failed terminal remains failed")
    for row in rows:
        directory=Path(row["directory"])
        S.need(json.loads(inputs.bind(directory/"process.json"))==row,"entire original tool receipt")
        for name in ("input","stdout","stderr"):
            raw=inputs.bind(directory/(name+".bin"),row[name+"_sha256"])
            S.need(len(raw)==row[name+"_bytes"],"every complete original failed or preceding tool stream")
    old_files=N.native_inventory(root/"native59/entry59",inputs)
    ci_raw=inputs.bind(root/"ci-report.json");ci=json.loads(ci_raw)
    labels=["git-head-project","git-head-support","git-head-hepta","git-head-capsule",
      "complete-original-source-preflight","original-bootstrap","cold-first","cold-second",
      "complete-pair-before","restore-common207","complete-source-stage","original59-native"]
    S.need(ci["schema"]=="heptatorch.workspace32.original59.independent-desktop.v1"
      and ci["status"].startswith("FAIL") and ci["error"] is not None
      and [r["name"] for r in ci["stages"]]==labels,"complete actual failed desktop pipeline identity")
    for i,stage in enumerate(ci["stages"]):
        receipt=actual_receipt(Path(stage["directory"]),stage["request"],stage["receipt"],inputs)
        S.need(receipt["exit_code"]==(1 if i==len(labels)-1 else 0)
          and (i==len(labels)-1 or receipt["stderr_bytes"]==0),
          "all earlier real source/bootstrap/cold stages passed; original native stage failed")
    rebind(ci["inputs"],inputs)
    boot=json.loads(inputs.bind(root/"toolchain/build.json"))
    S.need(boot["status"]=="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
      and boot["original_capacity_controls"]==16 and boot["all_inputs_unchanged"] is True
      and len(boot["processes"])==12,"all actual original bootstrap12 and16 controls retained")
    old=N.S.module(args.project/"tests/generator_workspace32_abi59_ci_v1/native59.py",
                   "unchanged_original_native59_pair_reader",inputs)
    pair=old.whole_pair(args,inputs)
    S.need(pair==json.loads(inputs.bind(root/"pair-before.json"))
      and pair==json.loads(inputs.bind(root/"native59/complete-pair-before.json")),
      "complete425/108/53/20 original cold pair re-read equals both actual pre-failure records")
    T.verify_stage(args.stage,args.support,args.capsule,inputs)
    return dict(original30s_status="FAIL",original30s_report=S.pin(inputs.bind(root/"native59/report.json")),
      original_actual_pipeline=S.pin(ci_raw),original_bootstrap_phases=12,original_capacity_controls=16,
      actual_cold_products_revalidated=True,complete_ABI_inputs=425,complete_ABI_artifacts=108,
      identical_nonreport_artifact_pairs=53,actual_original_ABI_processes=20,
      previous_native_files_read=len(old_files),previous_native_inventory=old_files,
      original_actual_tool_rows=71,previous_failure_reclassified=False,pair=pair)

def main():
    S.flags()
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("original-root","project","support","upstream","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    parser.add_argument("--source-only",action="store_true")
    args=parser.parse_args()
    for name in ("original_root","project","support","upstream"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    args.output=args.output.absolute();args.output.mkdir(parents=True,exist_ok=False)
    args.capsule=args.original_root/"common2662";args.stage=args.original_root/"source-stage"
    args.first=args.original_root/"abi-first";args.second=args.original_root/"abi-second"
    args.toolchain=args.original_root/"toolchain"
    attempts=dict(process=0,Torch=0)
    def audit(event,values):
        if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
            attempts["process"]+=1;raise RuntimeError("source-only preparation rejects process execution")
        if event=="import" and (values[0]=="torch" or str(values[0]).startswith("torch.")):
            attempts["Torch"]+=1;raise RuntimeError("source-only preparation rejects Torch")
    if args.source_only:sys.addaudithook(audit)
    inputs=S.Inputs();code=1
    result=dict(schema="heptatorch.workspace32.desktop59.reordered300-resume.v1",status="FAIL",
      actual_argv=list(sys.orig_argv),original131_qualified=False,original35_qualified=False,
      original_30_second_execution_qualified=False,previous_failure_reclassified=False,
      new_bootstrap_or_cold_processes_started=False,Git_ref_modified=False,stages=[],error=None)
    try:
        policy=E.bind_sources(S,args,inputs)
        prior=prior_complete(args,inputs)
        S.save(args.output/"complete-original-prior.json",prior)
        result["prior"]=S.pin(inputs.bind(args.output/"complete-original-prior.json"))
        result["source_policy"]=policy
        if args.source_only:
            result.update(status="PASS_COMPLETE_PRIOR_COLD_AND_EXPLICIT_RESOURCE_SOURCE_ONLY",
              source_only=True,native_executed=False,Torch_executed=False,audit=attempts)
        else:
            supervisor=S.module(args.support/"tests/current_runtime_process.py",
                                "original_unchanged_36e_supervisor",inputs,SUPERVISOR)
            common=[]
            for name in ("support","capsule","stage","first","second","upstream","toolchain","project"):
                common.extend(["--"+name,str(getattr(args,name))])
            common.extend(["--source-manifest-sha256",args.source_manifest_sha256])
            python=Path(sys.executable).resolve(strict=True);inputs.bind(python)
            for label,script,extra in (("native59","native59.py",[]),
                    ("pure59","pure59.py",["--records",str(args.output/"native59")])):
                directory=args.output/"processes"/label;directory.mkdir(parents=True)
                command=[str(python),"-I","-S","-B",str(HERE/script),*common,*extra,
                         "--output",str(args.output/label)]
                request=dict(argv=command,cwd=str(args.project),timeout_seconds=3600)
                S.save(directory/"request.json",request)
                receipt=supervisor.execute(command,directory,3600,cwd=args.project,mirror_stderr=False)
                actual_receipt(directory,request,receipt,inputs)
                result["stages"].append(dict(name=label,directory=str(directory),request=request,receipt=receipt))
                S.need(receipt["exit_code"]==0 and receipt["stderr_bytes"]==0,"actual complete new native/pure stage")
            native_raw=inputs.bind(args.output/"native59/report.json")
            pure_raw=inputs.bind(args.output/"pure59/report.json")
            native,pure=json.loads(native_raw),json.loads(pure_raw)
            S.need(native["status"]=="PASS_ORIGINAL59_NUMERICS_WITH_EXPLICIT_REORDERED300_BUDGET"
              and pure["status"]=="PASS_ALL_ORIGINAL59_ASSERTIONS_AND_OWNER_REPLAY_REORDERED300"
              and native["cases"]==pure["cases"]==59
              and native["resource_budget_policy"]==pure["resource_budget_policy"]==POLICY
              and pure["native_report"]==S.pin(native_raw)
              and pure["native_executed"] is False and pure["Torch_executed"] is False,
              "same actual59 and complete independent Owner/expectation replay")
            after=prior_complete(args,inputs)
            S.need(after==prior,"every retained original failed record, source and cold product unchanged")
            result.update(status="PASS_ORIGINAL59_AND_PURE_WITH_ONLY_REORDERED300_BUDGET",
              source_only=False,original59_cases=59,actual_tool_and_probe_processes=71,
              persistent_frames=5,complete_Owner_endpoints=10,
              resource_budget_policy=POLICY,native_report=S.pin(native_raw),pure_report=S.pin(pure_raw),
              retained_original_cold_pair_revalidated=True,
              native_executed=True,Torch_executed=False,independent_zero_process_replay=True)
        inputs.finish();code=0
    except BaseException:result["error"]=traceback.format_exc()
    result["inputs"]=dict(inputs.rows)
    S.save(args.output/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","original59_cases","source_only","native_executed","original131_qualified")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
