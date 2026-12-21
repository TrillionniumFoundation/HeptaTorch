#!/usr/bin/env python3
"""Fresh fixed-Torch observations for all verbatim recovered AD597 specifications."""
import argparse
import json
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import population
import source_gate
import private_reference as private

def literal(torch,shape,values):
    raw=struct.pack("<%dQ"%len(values),*values)
    return (torch.frombuffer(bytearray(raw),dtype=torch.float64).clone().reshape(shape)
            .clone(memory_format=torch.contiguous_format)) if raw else torch.empty(shape,dtype=torch.float64)

def observe(torch,spec,tensor,out,rng):
    source=literal(torch,spec["shape"],spec["logical_words"])
    source.requires_grad_(True)
    before=tensor(torch,source,out)
    row=dict(index=spec["index"],spec=spec,input=before,accepted=False)
    nodes=[source];forwards=[]
    for op in spec["operations"]:
        value=getattr(torch,population.NAMES[op])(nodes[-1]);value.retain_grad()
        C.need(all(value._cdata!=p._cdata and value.untyped_storage()._cdata!=p.untyped_storage()._cdata
                   for p in nodes),"actual fresh tracked F64 output")
        forwards.append(tensor(torch,value,out));nodes.append(value)
    previous=[None]*len(nodes);held=[];known=set();steps=[]
    for step,(seed_words,retain) in enumerate(zip(spec["gradient_seeds"],spec["retain_graph"])):
        seed=literal(torch,spec["shape"],seed_words);seed_before=tensor(torch,seed,out)
        old=[(g,tensor(torch,g,out)) for index,g in held if index>0]
        nodes[-1].backward(seed,retain_graph=retain)
        gradients=[];same=[]
        for index,node in enumerate(nodes):
            grad=node.grad;C.need(grad is not None,"actual complete fixed first-order gradient")
            gradients.append(tensor(torch,grad,out))
            same.append(grad._cdata==previous[index] if previous[index] is not None else None)
            if grad._cdata not in known:
                known.add(grad._cdata);held.append((index,grad))
            previous[index]=grad._cdata
        preserved=[tensor(torch,g,out)==old_value for g,old_value in old]
        C.need(all(preserved) and tensor(torch,source,out)==before and tensor(torch,seed,out)==seed_before,
               "actual old retained gradients, complete input and explicit seed preserved")
        steps.append(dict(index=step,seed=seed_before,gradients=gradients,
            same_previous_gradient_tensor=same,previous_nonleaf_gradients_unchanged=preserved))
    freed=None
    try:nodes[-1].backward(seed,retain_graph=False)
    except RuntimeError as error:freed=dict(type=type(error).__name__,message=str(error))
    C.need(freed is not None and freed["message"],"actual freed-graph RuntimeError")
    for node in nodes:node.grad=None
    after_clear=[dict(node_index=index,tensor=tensor(torch,g,out)) for index,g in held]
    C.need(tensor(torch,source,out)==before,"actual original leaf preserved")
    nodes.clear();source=None;value=None;node=None
    after_drop=[dict(node_index=index,tensor=tensor(torch,g,out)) for index,g in held]
    C.need(after_clear==after_drop,"all published actual gradient objects survive graph handles")
    row.update(forwards=forwards,steps=steps,freed_backward_error=freed,
        held_after_clear=after_clear,held_after_drop=after_drop,
        complete_source_tensor_unchanged=True,all_old_nonleaf_gradients_unchanged=True,
        gradients_survive_all_graph_handles_dropped=True,failed_backward_atomicity_qualified=False)
    C.need(bytes(torch.get_rng_state().tolist())==rng,"whole reference Generator unchanged")
    row.update(accepted=True,rng_unchanged=True)
    return row

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","source-report","output"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--contract-sha256",required=True);a=ap.parse_args()
    env=C.load(a.producer_root,a.contract_sha256,active=True,torch=True)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);(out/"blobs").mkdir()
    state=None;result=dict(schema="heptatorch.main3908.original597.fresh-private-reference.v1",
        status="FAIL",source=C.SOURCE,rows=[],failures=[],Torch_executed=False,native_executed=False,
        host_expected_values_computed=False,historical_reference_result_reused=False,
        historical_population_identity_recreated=False)
    try:
        gate=source_gate.read(env,a.source_report)
        fixed,pin=population.read(env)
        result.update(population=pin,complete_source_gate=gate,Torch_executed=None,
                      Torch_execution_status="PRIVATE_BEGIN_ENTERED_OUTCOME_PENDING")
        state=private.begin(env,out,__file__);torch=state["torch"]
        result.update(Torch_executed=True,Torch_execution_status="ACTUAL_FIXED_TORCH_OBSERVED")
        sys.path.insert(0,str(env["producer"]/"tests"))
        from numeric_predicates.reference import tensor
        for name in ("reference.py","cases.py","__init__.py"):
            env["inputs"].bind(env["producer"]/"tests/numeric_predicates"/name,
                env["config"]["original_inputs"]["tests/numeric_predicates/"+name])
        rng=bytes(torch.get_rng_state().tolist());C.write(out/"rng-before.bin",rng)
        result["oracle_provenance"]=state["provenance"]
        for spec in fixed:
            try:row=observe(torch,spec,tensor,out,rng)
            except BaseException as error:
                row=dict(index=spec["index"],spec=spec,accepted=False,error=C.error(error))
                result["failures"].append(spec["index"])
            raw=(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
            C.need(len(raw)<=env["config"]["member_raw_limit"],"complete individual reference case respects original16MiB cap")
            name="case-%04d.json"%spec["index"];identity=C.write(out/name,raw)
            result["rows"].append(dict(index=spec["index"],path=name,identity=identity,accepted=row["accepted"]))
        C.write(out/"rng-after.bin",bytes(torch.get_rng_state().tolist()))
        C.need((out/"rng-before.bin").read_bytes()==(out/"rng-after.bin").read_bytes(),"complete actual reference RNG bytes")
        state["finish_entered"]=True
        private.finish(state);state["finish_completed"]=True
        env["inputs"].finish()
        C.need(len(result["rows"])==597 and not result["failures"],"all original597 actual observations")
        result.update(status="OBSERVED_COMPLETE_ORIGINAL597_FRESH_FIXED_TORCH",
            census=pin["census"],all_inputs_unchanged=True,rng_unchanged=True)
    except BaseException as error:result["error"]=C.error(error)
    finally:
        if state is not None and not state.get("finish_entered"):
            state["finish_entered"]=True
            try:private.finish(state)
            except BaseException as error:result["private_finish_error"]=C.error(error)
    result["complete_inputs"]=env["inputs"].rows
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    C.need(len(raw)<=env["config"]["member_raw_limit"],"bounded complete reference index")
    C.write(out/"report.json",raw)
    print(json.dumps({k:result.get(k) for k in ("status","census","failures","error","private_finish_error")}),flush=True)
    return int(result["status"]!="OBSERVED_COMPLETE_ORIGINAL597_FRESH_FIXED_TORCH")

if __name__=="__main__":raise SystemExit(main())
