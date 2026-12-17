#!/usr/bin/env python3
"""Execute all eleven unchanged original native Generator cases on exact2662."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import source_stage as F
import native_trace as T
assert sys.path.pop(0)==str(HERE)

def main():
    C.flags()
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("abi-repository","support","capsule","stage","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    args=parser.parse_args()
    for name in ("abi_repository","support","capsule","stage"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    out=args.output.absolute();C.need(not out.exists(),"fresh original native11 execution");out.mkdir(parents=True)
    result=dict(schema="heptatorch.generator131.original-native11-exact2662.v1",status="FAIL",error=None,
       cases=0,original131_qualified=False,original35_qualified=False,
       historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False,
       independent_pure_replay_performed=False,Torch_executed=False,native_executed=False)
    code=1
    with C.abi(args.abi_repository) as modules:
        S=modules["support"];inputs=S.Inputs();kernel=references=None
        try:
            C.rebind(S,modules["admission_inputs"],inputs)
            own=C.own_sources(S,inputs,args.source_manifest_sha256)
            inputs.bind(Path(sys.executable).resolve(strict=True))
            source=F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)
            capsule_before=S.capsule(args.capsule,inputs)
            supervisor=S.module(args.support/"tests/current_runtime_process.py","fixed_actual_reference_supervisor",inputs,C.SUPERVISOR)
            kernel=T.SystemCapture(S,out/"actual-system-observations")
            references=T.ReferenceProcesses(S,supervisor,out/"actual-reference-authorities")
            with C.qualifier(S,args.stage/"qualifier",inputs) as originals:
                run=originals["run"];original_loader=run.loaded_module
                actual_subprocess=originals["processes"].subprocess
                def observed_loader(path,raw,name):
                    value=original_loader(path,raw,name)
                    if name=="generator712_original_native11":
                        C.need(Path(path)==args.stage/"qualifier/qualify.py","same entire original numerical entry")
                        kernel.install(value)
                    return value
                try:
                    run.loaded_module=observed_loader
                    originals["processes"].subprocess=references
                    original_args=types.SimpleNamespace(build_directory=args.capsule/"native",
                                                         expected_build_sha256=S.BUILD)
                    group=run.native11(original_args,inputs,out/"native11")
                finally:
                    run.loaded_module=original_loader
                    originals["processes"].subprocess=actual_subprocess
                result["group"]=group;result["native_executed"]=group["native_executed"]
                C.need(group["status"]=="PASS" and group["cases"]==11 and group["error"] is None,
                       "all unchanged original11 comparisons must pass")
                C.need(group["frames"]==1715 and group["exact_output_values"]==121611
                       and group["full_rng_state_checks"]==471 and group["full_pool_failure_rollbacks"]==72,
                       "original complete native11 denominators")
                originals["observe"].require_children(group["native_children"],S.IMAGE)
                C.need(len(group["native_children"])==5,"all five persistent original native children")
                result["actual_reference_authorities"]=references.finish(group["independent_reference_processes"])
            result["actual_system_observations"]=kernel.finish();kernel=None
            result["complete_native_files"]=modules["native59"].native_inventory(out/"native11",inputs)
            result["complete_system_files"]=modules["native59"].native_inventory(out/"actual-system-observations",inputs)
            result["complete_reference_authority_files"]=modules["native59"].native_inventory(out/"actual-reference-authorities",inputs)
            C.need(S.capsule(args.capsule,inputs)==capsule_before,"all207 original capsule files unchanged")
            C.need(F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)==source,
                   "all original source and explicit complete inverses unchanged")
            result.update(status="PASS_ALL_ORIGINAL11_NATIVE_COMPARISONS_ON_EXACT2662",
              cases=11,frames=1715,exact_output_values=121611,full_rng_state_checks=471,
              full_pool_failure_rollbacks=72,persistent_processes=5,
              source_sha256=S.SOURCE,native_sha256=S.IMAGE,build_sha256=S.BUILD,
              source_stage=S.pin(inputs.bind(args.stage/"report.json")),
              own_sources=own,all_actual_inputs_unchanged=True)
            inputs.finish();code=0
        except BaseException:
            result["error"]=traceback.format_exc()
        finally:
            if kernel is not None:
                result["partial_actual_system_observations"]=kernel.finish()
            if references is not None and "actual_reference_authorities" not in result:
                result["partial_actual_reference_authorities"]=references.rows
            result["inputs"]=dict(inputs.rows)
            S.save(out/"report.json",result)
    print(json.dumps({key:result[key] for key in ("status","cases","native_executed","original131_qualified")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code

if __name__=="__main__":raise SystemExit(main())

