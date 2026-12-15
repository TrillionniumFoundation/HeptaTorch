#!/usr/bin/env python3
"""Execute the complete original Bool27 or Integral24 on the fixed2019 image."""
import argparse
import json
from pathlib import Path
import sys
import traceback
sys.path.insert(0,str(Path(__file__).resolve().parent))
import support as S
import read_record as R

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite",choices=["bool27","integral24"],required=True)
    for n in ("repository","build-directory","bool-reference","references-directory","owner-directory","output"):
        parser.add_argument("--"+n,type=Path,required=True)
    parser.add_argument("--expected-build-sha256",required=True)
    args=parser.parse_args()
    S.need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated assertion-enabled native gate")
    for n,v in vars(args).items():
        if isinstance(v,Path):setattr(args,n,v.resolve())
    S.need(args.repository==S.ROOT,"own explicitly staged repository")
    args.output.mkdir(parents=True,exist_ok=False)
    inventory=S.inventory()
    request={n:str(v) if isinstance(v,Path) else v for n,v in vars(args).items()}
    S.dump(args.output/"arguments.json",dict(arguments=request,producer_files=inventory,argv=sys.argv))
    p=S.current_profile();custody=S.inputs()
    report=dict(schema="heptatorch.common2019.bool-integral.full-run.v1",status="FAIL",
        suite=args.suite,native_executed=False,Torch_executed=False,source_sha256=p.SOURCE,native_sha256=p.IMAGE,
        actual_build_sha256=args.expected_build_sha256,producer_files=inventory,
        historical_observed_reference_used=True,fresh_Torch_reference_claimed=False,
        original_reports_rewritten=False,full_project_status="HOLD",schema_closure=False)
    code=1
    try:
        original_source=S.verify_sources()
        _,before=p.complete_binding(args.build_directory,custody.bind,args.expected_build_sha256)
        S.dump(args.output/"build-before.json",before)
        paths=S.source_proof(args.build_directory/"runtime.hepta",custody)
        original=S.original_reader()
        argv=[str(S.HERE/"run.py")]
        for n,v in request.items():
            if n=="output":v=str(args.output/"historical")
            argv.extend(["--"+n.replace("_","-"),str(v)])
        sys.argv=argv
        exit_code=original.main()
        inner=args.output/"historical/original/report.json"
        if inner.is_file():report["native_executed"]=json.loads(custody.bind(inner)).get("native_executed") is True
        S.need(exit_code==0,"complete original historical outer gate must pass")
        qualified=R.qualify(args.output,custody)
        S.dump(args.output/"qualification.json",qualified)
        _,after=p.complete_binding(args.build_directory,custody.bind,args.expected_build_sha256)
        S.dump(args.output/"build-after.json",after)
        S.need(before==after and inventory==S.inventory() and custody.unchanged(),
               "all117 artifacts and complete original inputs unchanged")
        report.update(status="PASS_CURRENT2019_ORIGINAL_BOOL_INTEGRAL_WITH_FAILURES_RETAINED",
            native_executed=True,counts=qualified["counts"],owner=qualified["owner"],
            source_adaptation=original_source,current_source=paths,build_before=before,build_after=after,
            inputs=custody.rows,all_inputs_unchanged=True,original_refusal_FAIL_records_retained=True)
        code=0
    except BaseException as failure:
        report.update(status="FAIL",error=dict(type=type(failure).__name__,message=str(failure),
                                              traceback=traceback.format_exc()),inputs=custody.rows)
    S.dump(args.output/"report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","suite","counts","error")}))
    return code

if __name__=="__main__":raise SystemExit(main())
