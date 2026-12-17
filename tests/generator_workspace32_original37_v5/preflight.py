#!/usr/bin/env python3
"""Read every original37 prerequisite without starting any process."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared as G
assert sys.path.pop(0)==str(HERE)
sys.addaudithook(G.pure_audit)

def main():
    G.flags();args=G.paths(G.arguments(argparse.ArgumentParser(description=__doc__)).parse_args())
    args.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.generator131.original37-resource-source-preflight.v1",
      status="FAIL",error=None,source_only=True,native_executed=False,Torch_executed=False,
      original37_executed=False,original131_qualified=False,full_pytorch_rewrite_complete=False)
    inputs=None;code=1
    try:
        with G.bindings(args) as (C,F,S,modules,inputs,source,actual,group,metadata):
            inputs.finish()
            report.update(status="PASS_COMPLETE_ORIGINAL37_SOURCE_AND_SAME_ACTUAL59_ZERO_PROCESS",
              native37_pure37_replay_run_original_bytes_unchanged=True,
              complete_actual59_inputs_revalidated=True,shared_prerequisites=metadata,
              cases_to_execute=37,original_production_controls=6,original_probe_controls=31,
              original59_cases=group["cases"],original59_reexecuted=False)
            code=0
    except BaseException:report["error"]=traceback.format_exc()
    report["inputs"]=dict(inputs.rows) if inputs is not None else {}
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source_only","native_executed","original37_executed")},sort_keys=True))
    if report["error"]:print(report["error"],file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
