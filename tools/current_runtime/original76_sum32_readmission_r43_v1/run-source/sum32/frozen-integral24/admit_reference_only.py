#!/usr/bin/env python3
"""Pure original-reference24 admission; no native child or Torch import."""
import argparse
from pathlib import Path
import sys
import traceback
from admit_reference24 import admit_reference, require
from replay_integral24 import admit_integral_package, unchanged_inputs, write_json

def main():
    require(not sys.flags.optimize,"assertions-enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-binding",type=Path,required=True)
    parser.add_argument("--reference-binding-sha256",required=True)
    parser.add_argument("--parent-native-package",type=Path,required=True)
    parser.add_argument("--package-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    root,output=Path(__file__).resolve().parent,args.output.resolve()
    require(not output.is_relative_to(root) and
            not output.is_relative_to(args.parent_native_package.resolve()),"new-external-output")
    output.mkdir(parents=True,exist_ok=False)
    inputs={}
    result={"schema":"heptatorch.sum-integral.reference24-pure-admission.v1",
        "status":"FAIL","case_count":24,"native_executed":False,"Torch_executed":False,
        "compiler_executed":False,"runtime_qualified":False,"schema_closure":False,
        "full_project_status":"HOLD"}
    code=1
    try:
        admit_integral_package(root,args.package_sha256,args.parent_native_package.resolve(),inputs)
        actual,contract,summary=admit_reference(args.reference_binding,args.reference_binding_sha256,inputs)
        result.update(status="PASS_ORIGINAL_REFERENCE_ONLY",admission=summary,
            cases=[{"index":row["index"],"name":row["name"],"status":row["status"],
                    "target_accepted":row["target_accepted"],"event_count":len(row["events"]),
                    "events":[{"label":e["label"],"accepted":e["accepted"],"error":e["error"]}
                              for e in row["events"]],
                    "final_expired":row["final_expired"],
                    "final_tensor_weak_alive":row["final_tensor_weak_alive"]}
                   for row in actual["rows"]])
        code=0
    except BaseException as error:
        result["error"]={"type":type(error).__name__,"message":str(error),
                         "traceback":traceback.format_exc()}
    finally:
        errors=unchanged_inputs(inputs)
        result["checked_inputs"]={name:entry["record"] for name,entry in inputs.items()}
        result["input_recheck_errors"]=errors
        result["all_inputs_unchanged"]=not errors
        if errors:
            result["status"],code="FAIL",1
        write_json(output/"report.json",result)
    return code

if __name__=="__main__":
    raise SystemExit(main())
