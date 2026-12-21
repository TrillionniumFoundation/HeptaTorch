#!/usr/bin/env python3
"""Fresh fixed-Torch cumsum for all224 exact recovered specifications."""
import argparse
import json
from pathlib import Path
import sys
import warnings

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import population
import source_gate
import private_reference as private

def observe(torch,spec,observer,rng):
    dtype={0:torch.float32,4:torch.float64,2:torch.int64}[spec["dtype"]]
    backing=torch.frombuffer(bytearray(bytes.fromhex(spec["storage_hex"])),dtype=dtype).clone()
    source=torch.as_strided(backing,spec["shape"],spec["strides"],spec["storage_offset"])
    C.need(source.requires_grad is False and backing.requires_grad is False,"exact original untracked factory")
    before=observer(source);result=None;error=None
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:result=torch.cumsum(source,dim=spec["dim"])
        except BaseException as thrown:
            error=dict(type=type(thrown).__name__,message=str(thrown))
    warning_rows=[dict(message=str(v.message),category=v.category.__module__+"."+v.category.__name__,
                       filename=v.filename,lineno=v.lineno,line=v.line) for v in captured]
    after=observer(source)
    C.need(before==after and warning_rows==[],"complete input preserved and no unexpected cumsum warning")
    accepted=error is None
    C.need(accepted is (not spec["expected_error"]),"actual original axis acceptance")
    if not accepted:
        C.need(error["type"]=="IndexError" and error["message"] and result is None,
               "actual fixed axis error and absence of partial tensor")
    independent=(result._cdata!=source._cdata and
                 result.untyped_storage()._cdata!=source.untyped_storage()._cdata) if accepted else None
    C.need(not accepted or independent is True,"actual fresh Tensor and Storage, including empty outputs")
    value=observer(result) if accepted else None
    C.need(bytes(torch.get_rng_state().tolist())==rng,"whole independent RNG unchanged")
    return dict(name=spec["name"],spec=spec,status="PASS_COMPLETE_REFERENCE_OBSERVATION",
        accepted=accepted,error=error,input_before=before,input_after=after,result=value,
        result_independent=independent,snapshot_count=2+int(accepted),warnings=warning_rows)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","source-report","output"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--contract-sha256",required=True);a=ap.parse_args()
    env=C.load(a.producer_root,a.contract_sha256,active=True,torch=True)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    state=None;result=dict(schema="heptatorch.main3908.public-cumsum224.fresh-private-reference.v1",
        status="FAIL",source=C.SOURCE,rows=[],failures=[],Torch_executed=False,native_executed=False,
        host_expected_values_computed=False,historical_reference_result_reused=False,
        historical_population_identity_recreated=False)
    try:
        gate=source_gate.read(env,a.source_report);fixed,pin=population.read(env)
        result.update(population=pin,complete_source_gate=gate,Torch_executed=None,
                      Torch_execution_status="PRIVATE_BEGIN_ENTERED_OUTCOME_PENDING")
        state=private.begin(env,out,__file__);torch=state["torch"]
        result.update(Torch_executed=True,Torch_execution_status="ACTUAL_FIXED_TORCH_OBSERVED")
        original=C.module(env,HERE/"observer.py","cumsum224_complete_original_observer")
        rng=bytes(torch.get_rng_state().tolist());C.write(out/"rng-before.bin",rng)
        result["oracle_provenance"]=state["provenance"];snapshots=0;accepted=0
        for spec in fixed:
            try:
                row=observe(torch,spec,original.observe,rng);ok=True
                snapshots+=row["snapshot_count"];accepted+=int(row["accepted"])
            except BaseException as error:
                row=dict(name=spec["name"],spec=spec,status="FAIL",error=C.error(error));ok=False
                result["failures"].append(spec["index"])
            raw=(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
            C.need(len(raw)<=env["config"]["member_raw_limit"],"complete case within original16MiB member limit")
            name="case-%04d.json"%spec["index"];identity=C.write(out/name,raw)
            result["rows"].append(dict(index=spec["index"],path=name,identity=identity,observed=ok))
        C.write(out/"rng-after.bin",bytes(torch.get_rng_state().tolist()))
        C.need((out/"rng-before.bin").read_bytes()==(out/"rng-after.bin").read_bytes(),"whole reference RNG")
        state["finish_entered"]=True;private.finish(state);state["finish_completed"]=True
        env["inputs"].finish()
        C.need(len(result["rows"])==224 and not result["failures"] and snapshots==660 and accepted==212,
               "all original224 calls,660 actual snapshots and12 actual axis errors")
        result.update(status="OBSERVED_COMPLETE_CUMSUM224_FRESH_FIXED_TORCH",
            census=pin["census"],all_inputs_unchanged=True,rng_unchanged=True)
    except BaseException as error:result["error"]=C.error(error)
    finally:
        if state is not None and not state.get("finish_entered"):
            state["finish_entered"]=True
            try:private.finish(state)
            except BaseException as error:result["private_finish_error"]=C.error(error)
    result["complete_inputs"]=env["inputs"].rows
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    C.need(len(raw)<=env["config"]["member_raw_limit"],"bounded complete actual reference index")
    C.write(out/"report.json",raw)
    print(json.dumps({k:result.get(k) for k in ("status","census","failures","error","private_finish_error")}),flush=True)
    return int(result["status"]!="OBSERVED_COMPLETE_CUMSUM224_FRESH_FIXED_TORCH")

if __name__=="__main__":raise SystemExit(main())
