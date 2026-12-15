#!/usr/bin/env python3
"""Repeat the original historical qualifier and re-read every native Owner blob."""
import argparse
import json
from pathlib import Path
import sys
import traceback
sys.path.insert(0,str(Path(__file__).resolve().parent))
import support as S

def qualify(record,custody):
    record=Path(record).resolve(strict=True)
    request=json.loads(custody.bind(record/"arguments.json"))
    S.need(request["producer_files"]==S.inventory(),"same complete producer source census")
    args=request["arguments"]
    S.need(Path(args["repository"])==S.ROOT and Path(args["output"])==record,"complete actual selected request")
    suite=args["suite"];directory=record/"historical"
    report=json.loads(custody.bind(directory/"report.json"))
    module,proof=S.qualifier()
    counts=module.qualify_historical(report,suite,S.ROOT,Path(args["build_directory"]),
        args["expected_build_sha256"],directory,custody)
    expected=(27,36,[2,3,5,6]) if suite=="bool27" else (24,29,[0,1,2,3])
    S.need((counts["cases"],counts["native_sessions"],counts["explicitly_changed_control_indices"])==expected
           and counts["original_report_status"]=="FAIL_RETAINED","all original cases, sessions and historical failures")
    config_path=directory/"worker-config.json";config_raw=custody.bind(config_path);config=json.loads(config_raw)
    source_raw=custody.bind(directory/"profile/source-proof.json")
    inventory=S.inventory()
    expected_config=dict(args,output=str(directory),prepare_only=False,
        profile_directory=str(directory/"profile"),original_output=str(directory/"original"),
        source_proof_sha256=S.sha(source_raw),
        adapter_sources={name:inventory[name]["sha256"] for name in ("run.py","profile.py")})
    S.need(config==expected_config,"all actual worker request fields")
    receipt=json.loads(custody.bind(directory/"original-runner.json"))
    S.need(receipt==report["original_runner"] and receipt["timeout_seconds"]==1200,
           "original exact runner authority and timeout retained")
    expected_argv=[sys.executable,"-I","-S","-B",str(S.HERE/"run.py"),
                   "--internal-worker",str(config_path),S.sha(config_raw)]
    S.need(receipt["argv"]==expected_argv,"complete original worker argv")
    module.complete_runner(receipt,expected_exit=1)
    owner=S.replay_owner(directory,config,custody)
    paths=S.source_proof(Path(args["build_directory"])/"runtime.hepta",custody)
    census={}
    for p in sorted(directory.rglob("*")):
        if p.is_file():
            S.need(not p.is_symlink(),"regular original raw evidence")
            raw=custody.bind(p)
            census[str(p.relative_to(directory))]=dict(bytes=len(raw),sha256=S.sha(raw))
    return dict(schema="heptatorch.common2019.bool-integral.original-qualification.v1",
        status="PASS_ORIGINAL_HISTORICAL_QUALIFIER_AND_FULL_OWNER_RAW",
        counts=counts,owner=owner,original_qualifier=proof,current_source=paths,
        producer_files=inventory,raw_files=census,native_executed=False,Torch_executed=False,
        original_reports_rewritten=False,original_refusal_FAIL_records_retained=True,
        historical_observed_reference_used=True,fresh_Torch_reference_claimed=False,
        original_full_transition_recomputed_claim_changed=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    S.need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated assertion-enabled pure reader")
    args.output.mkdir(parents=True,exist_ok=False)
    result=dict(status="FAIL",native_executed=False,Torch_executed=False);code=1;custody=S.inputs()
    try:
        S.verify_sources()
        outer=json.loads(custody.bind(args.record/"report.json"))
        S.need(outer["status"]=="PASS_CURRENT2019_ORIGINAL_BOOL_INTEGRAL_WITH_FAILURES_RETAINED"
               and outer["native_executed"] is True,"actual full original native qualification")
        req=json.loads(custody.bind(args.record/"arguments.json"))["arguments"]
        p=S.current_profile()
        _,before=p.complete_binding(Path(req["build_directory"]),custody.bind,req["expected_build_sha256"])
        result=qualify(args.record,custody)
        _,after=p.complete_binding(Path(req["build_directory"]),custody.bind,req["expected_build_sha256"])
        S.need(before==after and custody.unchanged(),"full117 artifacts/ancestors and every raw input unchanged")
        result.update(build_before=before,build_after=after,inputs=custody.rows,all_inputs_unchanged=True)
        code=0
    except BaseException as failure:
        result.update(status="FAIL",error=dict(type=type(failure).__name__,message=str(failure),traceback=traceback.format_exc()))
    S.dump(args.output/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","counts","error")}))
    return code

if __name__=="__main__":raise SystemExit(main())
