#!/usr/bin/env python3
"""Independently reexecute all original37 expectations over complete recorded bytes."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared as G
if __name__=="__main__":sys.addaudithook(G.pure_audit)
import replay as R
assert sys.path.pop(0)==str(HERE)

def main():
    G.flags();parser=G.arguments(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--records",type=Path,required=True)
    args=G.paths(parser.parse_args());args.records=args.records.resolve(strict=True)
    out=args.output;G.need(not out.exists(),"fresh independent original37 replay");out.mkdir(parents=True)
    result=dict(schema="heptatorch.generator131.original37.exact2662-independent-pure.v1",status="FAIL",error=None,
       native_executed=False,Torch_executed=False,original131_qualified=False,original35_qualified=False,
       historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False,
       earliest_process_Torch_and_live_proc_audit=True,new_control_cases_added=False)
    inputs=None;code=1
    try:
        with G.bindings(args) as (C,F,S,modules,inputs,source,actual,old_group,metadata):
            inputs.bind(Path(sys.executable).resolve(strict=True))
            native_raw=inputs.bind(args.records/"report.json");native=json.loads(native_raw)
            S.need(native["schema"]=="heptatorch.generator131.original37.exact2662-native.v1"
                 and native["status"]=="PASS_ALL_ORIGINAL37_CONTROLS_ON_EXACT2662" and native["cases"]==37
                 and native["production_cases"]==6 and native["qualification_abi_cases"]==31
                 and native["persistent_frames"]==18 and native["complete_Owner_endpoints"]==36
                 and native["source_sha256"]==S.SOURCE and native["native_sha256"]==S.IMAGE
                 and native["original_controls_sha256"]==G.ORIGINAL_CONTROLS
                 and native["shared_prerequisites"]==metadata and native["actual_native_Popen_calls"]==37
                 and native["error"] is None and native["original131_qualified"] is False,
                 "entire bounded original37 actual native report and same complete source/59 join")
            modules["pure59"].full_inputs(native["inputs"],inputs)
            group=native["group"]
            S.need(json.loads(inputs.bind(args.records/"controls/report.json"))==group,"whole original37 native subgroup report")
            image=args.capsule/"native/heptatorch";probe=actual.records/"entry59/original/step-probe"
            with C.qualifier(S,args.stage/"qualifier",inputs) as originals:
                owner,proof=originals["run"].tensor_owner(inputs,out)
                owner.pin_profile(image,args.capsule/"native/runtime.hepta")
                inputs.bind(out/"tensor-owner-inverse.json")
                S.need(proof==native["tensor_owner_source_inverse"],"same entire original TensorOwner source inverse")
                with S.fixture_modules(args.support,inputs):
                    reader=S.module(args.support/"tests/current_runtime_generator131.py","original37_independent_full_raw_reader",inputs,S.ORIGINAL_READER)
                    frames=reader.children(args.records/"controls/native",group["native_children"],originals["observe"],owner,[S.IMAGE]*6,inputs)
                    S.need(frames==18,"independent complete original Owner reader covers all18 frames")
                    probes=G.new_probe_rows(S,reader,group["probe_processes"],old_group,probe,inputs)
                replay=R.replay(S,modules["pure59"],inputs,originals,old_group,actual,group,args.records,out,image,owner)
            S.need(modules["native59"].native_inventory(args.records/"controls",inputs)==native["complete_control_files"]
                 and modules["native59"].native_inventory(args.records/"tools",inputs)==native["complete_tool_files"],
                 "every captured native file and original mode reread")
            S.need(F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)==source,"all original14 inputs unchanged around replay")
            _,again,shared_again=G.actual59(args,C,S,modules,inputs)
            S.need(again==old_group and shared_again==metadata["shared_actual59"],"same complete actual59 prerequisites after original37 replay")
            result.update(status="PASS_ALL_ORIGINAL37_ASSERTIONS_AND_COMPLETE_OWNER_RAW_REPLAY",cases=37,
               native_report=S.pin(native_raw),persistent_frames=18,complete_Owner_endpoints=36,
               shared_prerequisites=metadata,probe_validation=probes,replay=replay,
               complete_control_files=len(native["complete_control_files"]),complete_tool_files=len(native["complete_tool_files"]),
               original_complete_raw_reader_source_sha256=S.ORIGINAL_READER,full_original131_reader_invoked=False)
            inputs.finish();code=0
    except BaseException:result["error"]=traceback.format_exc()
    finally:
        result["inputs"]=dict(inputs.rows) if inputs is not None else {}
        (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","native_executed","Torch_executed","original131_qualified")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code

if __name__=="__main__":raise SystemExit(main())
