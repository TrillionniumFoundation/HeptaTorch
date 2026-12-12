#!/usr/bin/env python3
"""Read complete fixed-wheel arg-extrema observations; no Torch or product."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated pure observation reader")
 need(sha(Path(__file__).read_bytes())==a.expected_self_sha256,"complete reader source")
 root=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema-reference-v1")
 report_raw=(root/"report.json").read_bytes()
 need(sha(report_raw)=="4daf3dc90c4381268633193eaea4825c8b50893f1c520cd28644598c475844f8","actual fixed reference report")
 report=json.loads(report_raw);digest=hashlib.sha256();count=0;total=0
 versions=collections.Counter();classes=collections.Counter();examples={};errors=collections.Counter()
 equal_ties=0;empty_success=0;scalar_cases=[]
 with (root/"observations.jsonl").open("rb")as f:
  for raw in f:
   total+=len(raw);digest.update(raw);row=json.loads(raw);spec=row["spec"];g=spec["geometry"]
   need(spec["index"]==count,"complete ordered case indices");count+=1
   need(row["before"]==row["input_after"],"all complete unchanged input snapshots")
   if row["status"]=="REJECTED":
    errors[row["error_type"]]+=1;continue
   need(row["status"]=="SUCCESS","known actual outcome")
   out=row["output"];rank=g["rank"];dim=spec["dim"]["value"]
   extent=None if dim is None else 1 if rank==0 else g["shape"][dim if dim>=0 else dim+rank]
   category=("scalar" if rank==0 else "ranked")+";"+("none"if dim is None else "extent="+str(extent))+";"+("empty_output"if out["numel"]==0 else "nonempty_output")
   versions[str(out["version"])]+=1;classes[category+";version="+str(out["version"])]+=1
   need(out["dtype"]=="torch.int64"and out["element_width"]==8 and out["storage_offset"]==0 and out["requires_grad"]==0 and out["is_leaf"]and out["grad_fn"]is None and not out["is_view"]and out["base_is_none"],"actual fresh noAD index-result metadata")
   need(row["same_tensor"]is False and row["same_storage"]is False,"actual independent result identity")
   need(out["storage_bytes"]==out["numel"]*8 and len(bytes.fromhex(out["logical_hex"]))==out["numel"]*8,"complete result storage extent")
   logical=bytes.fromhex(row["before"]["logical_hex"]);words={logical[i:i+8]for i in range(0,len(logical),8)}
   if len(words)==1 and out["numel"]:
    need(not any(bytes.fromhex(out["logical_hex"])),"all-equal minima/maxima select first logical index")
    equal_ties+=1
   if out["numel"]==0:empty_success+=1
   if category not in examples:
    examples[category]=dict(index=spec["index"],operation=spec["operation"],rank=rank,dim=dim,keepdim=spec["keepdim"],input_shape=g["shape"],input_strides=g["strides"],output=out)
   if rank==0 and len(scalar_cases)<12:scalar_cases.append(dict(index=spec["index"],dim=dim,keepdim=spec["keepdim"],output=out))
 need(count==report["cases"]==85072 and total==report["observations"]["bytes"]and digest.hexdigest()==report["observations"]["sha256"],"whole original observation bytes")
 need(sum(versions.values())==56076 and sum(errors.values())==28996,"complete actual population")
 a.output.mkdir(parents=True,exist_ok=False)
 result=dict(schema="heptatorch.argextrema.actual-observation-census.v1",status="PASS_COMPLETE_REFERENCE_OBSERVATION_CENSUS_ONLY",cases=count,reference_observations_sha256=digest.hexdigest(),reference_observations_bytes=total,successful_result_versions=dict(versions),result_classes=dict(classes),exceptions=dict(errors),equal_logical_input_first_index_checks=equal_ties,empty_result_successes=empty_success,examples=examples,scalar_examples=scalar_cases,native_executed=False,Torch_executed=False,HIA_interpreted=False)
 (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:v for k,v in result.items()if k not in("examples","scalar_examples")},sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
