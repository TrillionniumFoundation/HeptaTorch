#!/usr/bin/env python3
"""Run the complete unchanged original six production and31 ABI dispatcher controls."""
import argparse
import copy
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared as G
assert sys.path.pop(0)==str(HERE)

def main():
    G.flags();args=G.paths(G.arguments(argparse.ArgumentParser(description=__doc__)).parse_args())
    out=args.output;G.need(not out.exists(),"fresh complete original37 native output");out.mkdir(parents=True)
    result=dict(schema="heptatorch.generator131.original37.exact2662-native.v1",status="FAIL",error=None,
      cases=0,native_executed=False,Torch_executed=False,original131_qualified=False,original35_qualified=False,
      historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False,
      independent_pure_replay_performed=False,new_control_cases_added=False)
    code=1;inputs=None;tools=None;guard=None
    try:
        with G.bindings(args) as (C,F,S,modules,inputs,source,actual,old_group,metadata):
            inputs.bind(Path(sys.executable).resolve(strict=True))
            image=args.capsule/"native/heptatorch";probe=actual.records/"entry59/original/step-probe"
            with C.qualifier(S,args.stage/"qualifier",inputs) as originals:
                run=originals["run"];owner,owner_inverse=run.tensor_owner(inputs,out)
                owner.pin_profile(image,args.capsule/"native/runtime.hepta")
                inputs.bind(out/"tensor-owner-inverse.json")
                controls=originals["controls"]
                S.need(S.sha(inputs.bind(Path(controls.__file__)))==G.ORIGINAL_CONTROLS,"every original37 control byte unchanged")
                client=run.loaded_module(args.stage/"qualifier/client.py",inputs.bind(args.stage/"qualifier/client.py"),"original37_complete_client")
                images={str(image):S.IMAGE}
                tools=originals["processes"].ToolAudit(out/"tools",args.capsule/"native",actual.first,
                    actual.records/"entry59/original",inputs.bind(args.stage/"qualifier/probe.hia"),images)
                tools.rows=copy.deepcopy(old_group["tool_and_probe_processes"])
                compiled=[r for r in tools.rows if r["binary_sha256"]==S.COMPILER
                    and r["input_sha256"]==S.sha(tools.probe_source) and r["exit_code"]==0]
                S.need(len(compiled)==1,"one actual original59 probe compilation")
                tools.probe_object=inputs.bind(Path(compiled[0]["directory"])/"stdout.bin",compiled[0]["stdout_sha256"])
                tools.probe_image=old_group["actual_current51_probe_sha256"]
                tools.reordered_image=old_group["actual_current51_reordered_image_sha256"]
                inputs.bind(probe,tools.probe_image)
                images[str((actual.records/"entry59/original/reordered-service").resolve())]=tools.reordered_image
                request=originals["processes"].link_request(b"HIASTKR1",tools.objects+[tools.probe_object],b"probe")
                S.need(S.sha(request)==S.PROBE_REQUEST and len(request)==12967069,"same original complete52-object request")
                tools.require_complete()
                guard=dict(calls=0,active=True)
                def native_audit(event,values):
                    if event in {"os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
                        raise RuntimeError("only the fixed original37 native Popen operations are admitted")
                    if event=="import" and (values[0]=="torch" or str(values[0]).startswith("torch.")):
                        raise RuntimeError("original37 uses no Torch process")
                    if event=="subprocess.Popen":
                        n=guard["calls"];expected=image if n<6 else probe
                        S.need(guard["active"] and n<37 and len(values)==4
                             and str(values[0])==str(expected) and list(values[1])==[str(expected)]
                             and values[2] is None and values[3]=={"PATH":""},"exact ordered original37 native process contract")
                        guard["calls"]+=1
                sys.addaudithook(native_audit)
                result["native_executed"]=True
                group=controls.run(out/"controls",image,S.IMAGE,client.packet,owner,tools)
                guard["active"]=False
                result["group"]=group
                S.need(group["status"]=="PASS" and group["case_count"]==37
                     and group["production_cases"]==6 and group["qualification_abi_cases"]==31
                     and len(group["cases"])==37 and guard["calls"]==37,"all unchanged original37 controls actually pass")
                originals["observe"].require_children(group["native_children"],S.IMAGE)
                S.need(len(group["native_children"])==6 and sum(c["frames_completed"] for c in group["native_children"])==18,
                       "all six original production services and18 actual frames")
                with S.fixture_modules(args.support,inputs):
                    reader=S.module(args.support/"tests/current_runtime_generator131.py","original37_complete_raw_reader",inputs,S.ORIGINAL_READER)
                    frames=reader.children(out/"controls/native",group["native_children"],originals["observe"],owner,[S.IMAGE]*6,inputs)
                    S.need(frames==18,"all36 actual complete Owner endpoints")
                    probes=G.new_probe_rows(S,reader,group["probe_processes"],old_group,probe,inputs)
                S.need(tools.rows[:71]==old_group["tool_and_probe_processes"] and tools.rows[71:]==group["probe_processes"],
                       "actual new31 rows append to the independently verified original71, no fabricated executions")
                native_pids={c["pid"] for c in group["native_children"]}
                probe_pids={r["pid"] for r in group["probe_processes"]}
                S.need(len(native_pids)==6 and not native_pids&probe_pids,"all37 actual subprocess identities are distinct")
                result["tensor_owner_source_inverse"]=owner_inverse
            result["complete_control_files"]=modules["native59"].native_inventory(out/"controls",inputs)
            result["complete_tool_files"]=modules["native59"].native_inventory(out/"tools",inputs)
            S.need(F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)==source,"all original14 source and207 copy inputs unchanged")
            _,group_after,shared_after=G.actual59(args,C,S,modules,inputs)
            S.need(group_after==old_group and shared_after==metadata["shared_actual59"],"same complete actual59 shared inputs after all37")
            result.update(status="PASS_ALL_ORIGINAL37_CONTROLS_ON_EXACT2662",cases=37,production_cases=6,
              qualification_abi_cases=31,persistent_frames=18,complete_Owner_endpoints=36,
              source_sha256=S.SOURCE,native_sha256=S.IMAGE,original_controls_sha256=G.ORIGINAL_CONTROLS,
              shared_prerequisites=metadata,probe_validation=probes,all_actual_inputs_unchanged=True,
              original59_numerical_reexecuted_here=False,original71_tool_records_reused_explicitly=True)
            inputs.finish();code=0
    except BaseException:result["error"]=traceback.format_exc()
    finally:
        if guard is not None:guard["active"]=False;result["actual_native_Popen_calls"]=guard["calls"]
        if tools is not None:result["observed_new_probe_rows"]=tools.rows[71:]
        result["inputs"]=dict(inputs.rows) if inputs is not None else {}
        (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","cases","native_executed","original131_qualified")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code

if __name__=="__main__":raise SystemExit(main())
