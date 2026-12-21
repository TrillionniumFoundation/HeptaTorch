#!/usr/bin/env python3
"""Fresh SOURCE, fresh fixed Torch, both current64 images and complete pure readback."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import invocations as I
import observations as O
import inventory
import reference_preparation
import source_gate

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","reference-preparation","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment()
    producer,gate,base,upstream,private_path,out=[getattr(a,k).absolute() for k in
        ("producer_root","gate_root","base","upstream","reference_preparation","output")]
    C.need(not out.exists() and all(path.resolve(strict=True)==path for path in
           (producer,gate,base,upstream,private_path)),"fresh output and complete original prerequisite paths")
    C.need(all(not out.is_relative_to(path) and not path.is_relative_to(out)
               for path in (producer,gate,base,upstream,private_path.parent)),"independent current597 output")
    out.mkdir(parents=True)
    attempt=dict(schema="heptatorch.main3908.original597.current64-attempt.v1",status="FAIL",
        source=C.SOURCE,contract_sha256=a.contract_sha256,source_phase=None,reference_phase=None,
        native_phases=[],processes=[],failures=[],native_executed=False,Torch_executed=False,
        current_image_rebuilt=False,historical_numeric_qualification_inherited=False,
        historical_reference_result_reused=False,historical_population_identity_recreated=False,
        host_expected_values_computed=False)
    env=None;processes=attempt["processes"]
    try:
        env=C.load(producer,a.contract_sha256,active=True)
        P=C.module(env,producer/"tests/current_runtime_process.py","original597_complete_original_process_supervisor")
        context=env["G"].context()
        invocation=dict(schema=I.SCHEMA,source=C.SOURCE,contract_sha256=a.contract_sha256,
            paths=dict(producer=str(producer),gate=str(gate),base=str(base),upstream=str(upstream),
                       reference_preparation=str(private_path),output=str(out)),context=context,
            new_independent_current64_attempt=True,historical_numeric_result_reused=False)
        C.save(out/"invocation.json",invocation)
        attempt["invocation"]=C.identity(env["inputs"].bind(out/"invocation.json"))
        def invoke(name,argv,timeout):
            argv=list(map(str,argv));directory=out/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
            intent=dict(argv=argv,cwd=str(producer),timeout_seconds=timeout,environment=I.BASE_ENVIRONMENT)
            C.save(directory/"intent.json",intent)
            record=dict(name=name,intent=intent,receipt=None,process_entry_status="ENTERED_OUTCOME_PENDING")
            processes.append(record)
            try:
                record["receipt"]=P.execute(argv,directory,timeout,cwd=producer)
                record["process_entry_status"]="COMPLETE_SUPERVISOR_RETURNED"
                C.check_process(env,directory,record["receipt"],argv,timeout,producer)
            except BaseException as error:
                record["error"]=C.error(error)
                C.save(directory/"complete-invocation-failure.json",record)
                raise
            return dict(name=name,intent=intent,receipt=record["receipt"])
        source_process=invoke("fresh-complete-source",I.source_argv(env,out),env["config"]["source_timeout_seconds"])
        source=source_gate.read(env,out/"source-check/report.json")
        attempt["source_phase"]=dict(process=source_process,complete_readback=source)
        bound=C.binding(env,gate,base,upstream,context)
        C.save(out/"complete-current-build-before.json",bound)
        private=reference_preparation.read(env,private_path)
        C.save(out/"complete-private-preparation.json",private)
        ref_argv=I.reference_argv(env,out,private)
        reference_record=dict(name="fresh-fixed-Torch-reference",status="FAIL",argv=ref_argv,
            timeout_seconds=env["config"]["reference_timeout_seconds"],output="reference",process=None)
        attempt["reference_phase"]=reference_record
        attempt["Torch_executed"]=None
        reference_record["execution_status"]="ENTERED_OUTCOME_PENDING"
        reference_record["process"]=invoke(reference_record["name"],ref_argv,reference_record["timeout_seconds"])
        fixed=O.reference(env,out/"reference",out/"processes"/reference_record["name"],
                          reference_record["process"]["receipt"],ref_argv,reference_record["timeout_seconds"])
        C.save(out/"complete-new-reference-custody.json",fixed["custody"])
        reference_record.update(status="OBSERVED",execution_status="COMPLETE_FIXED_TORCH_RETURNED",
                                report=fixed["identity"],population=fixed["population"])
        attempt["Torch_executed"]=True
        C.save(out/"saved-reference-phase.json",reference_record)
        for side in ("a","b"):
            name="current64-"+side;argv=I.native_argv(env,out,side)
            record=dict(side=side,name=name,status="FAIL",argv=argv,output="native-"+side,
                timeout_seconds=env["config"]["native_side_timeout_seconds"],process=None,
                execution_status="ENTERED_OUTCOME_PENDING")
            attempt["native_phases"].append(record);attempt["native_executed"]=None
            try:
                record["process"]=invoke(name,argv,record["timeout_seconds"])
                raw=env["inputs"].bind(out/record["output"]/"report.json");child=C.decode(raw)
                C.need(child["status"]=="OBSERVED_COMPLETE_ORIGINAL597_CURRENT64_SIDE"
                       and child["side"]==side and child["native_executed"] is True
                       and child["Torch_executed"] is False
                       and child["original_observation_status"]=="PASS_ALL_ORIGINAL597_CURRENT64_CASES",
                       "entire original597 current native phase")
                record.update(status="OBSERVED",execution_status="COMPLETE_NATIVE_SIDE_RETURNED",
                              report=C.identity(raw))
            except BaseException as error:
                record["error"]=C.error(error);attempt["failures"].append(name)
            C.save(out/("saved-native-"+side+".json"),record)
        attempt["native_executed"]=True if all(x["status"]=="OBSERVED" for x in attempt["native_phases"]) else None
        after=C.binding(env,gate,base,upstream,context)
        C.need(C.canonical(after)==C.canonical(bound),"entire original current admission unchanged through both native sides")
        C.save(out/"complete-current-build-after.json",after)
        env["inputs"].finish()
        C.need(len(attempt["native_phases"])==2 and not attempt["failures"],"both complete original populations required")
        attempt.update(status="OBSERVED_COMPLETE_ORIGINAL597_ON_BOTH_CURRENT64_IMAGES",
                       all_complete_inputs_unchanged=True)
    except BaseException as error:attempt["error"]=C.error(error)
    if env is not None:attempt["complete_inputs"]=env["inputs"].rows
    C.save(out/"attempt.json",attempt)
    final=dict(schema="heptatorch.main3908.original597.current64-final.v1",status="FAIL",
        original_attempt=C.identity((out/"attempt.json").read_bytes()),numerical_qualified=False,
        historical_numeric_qualification_inherited=False,historical_reference_result_reused=False,
        historical_population_identity_recreated=False,full_PyTorch_complete=False)
    if env is not None:
        try:
            final["readback_process"]=invoke("complete-pure-readback",I.read_argv(env,out),
                                            env["config"]["pure_readback_timeout_seconds"])
            raw=env["inputs"].bind(out/"complete-readback/report.json");readback=C.decode(raw)
            C.need(readback["status"]=="PASS_COMPLETE_ORIGINAL597_CURRENT64_READBACK"
                   and readback["cases_both_images"]==1194 and readback["forward_calls_both_images"]==1554
                   and readback["backward_calls_both_images"]==3582
                   and set(readback["sides"])=={"a","b"} and readback["forbidden_attempts"]==[],
                   "whole independent same-image original597 numerical, Owner and process qualification")
            final.update(status="PASS_COMPLETE_ORIGINAL597_CURRENT64_AND_FRESH_REFERENCE",
                numerical_qualified=True,complete_readback=C.identity(raw),cases_per_image=597,
                forward_calls_per_image=777,backward_calls_per_image=1791,input_elements_per_image=59968)
        except BaseException as error:final["readback_error"]=C.error(error)
        try:final["complete_output_inventory"]=inventory.build(env,out)
        except BaseException as error:
            final["inventory_error"]=C.error(error);final["status"]="FAIL";final["numerical_qualified"]=False
    C.save(out/"report.json",final)
    print(json.dumps({key:final.get(key) for key in
        ("status","numerical_qualified","complete_readback","readback_error","inventory_error")}),flush=True)
    return int(final["status"]!="PASS_COMPLETE_ORIGINAL597_CURRENT64_AND_FRESH_REFERENCE")

if __name__=="__main__":raise SystemExit(main())
