#!/usr/bin/env python3
"""Qualify the isolated RReLU ordering source through the original800 inverse."""
import argparse,importlib.util,json,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def main():
 a=argparse.ArgumentParser();a.add_argument("--parent",type=Path,required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise RuntimeError("pure isolated unoptimized source qualification")
 args.output.mkdir(parents=True,exist_ok=False);stage="projection";started=time.monotonic()
 p=load(HERE/"project.py","rrelu_order1177_preflight_project")
 try:
  local={n:p.read(HERE/n) for n in p.LOCAL};parent=p.read(args.parent,p.PARENT);candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
  (args.output/"aggregate.hepta").write_bytes(candidate);save(args.output/"source-projection.json",proof)
  stage="real-entry-original-and-repaired-model";print(json.dumps(dict(stage=stage)),flush=True)
  model=load(HERE/"model.py","rrelu_order1177_preflight_model");model.O=args.output/"entry-model";model.C=args.output/"aggregate.hepta";model.main()
  stage="semantic-source-controls";print(json.dumps(dict(stage=stage)),flush=True)
  controls=load(HERE/"source_controls.py","rrelu_order1177_preflight_controls").check(p,parent,candidate,args.output/"controls")
  stage="complete-original800-source-inverse";print(json.dumps(dict(stage=stage)),flush=True);seen={}
  def bind(path,pin=None):
   path=Path(path);raw=p.read(path,pin);p.need(path not in seen or seen[path]==raw,"same complete repeated input");seen[path]=raw;return raw
  original,whole=p.verify_source(candidate,bind)
  p.need(whole["whole_actual_to_original800_source_chain_verified"] and whole["source_sha256"]==p.SOURCE and p.sha(original)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","entire actual source to original800")
  for path,raw in seen.items():p.need(p.read(path)==raw,"all complete recursive source inputs unchanged")
  for n,raw in local.items():p.need(p.read(HERE/n)==raw,"all initial local files unchanged")
  p.need(p.read(args.parent,p.PARENT)==parent,"whole frozen parent unchanged")
  save(args.output/"aggregate.source-proof.json",whole)
  inventory={str(path):dict(bytes=len(raw),sha256=p.sha(raw)) for path,raw in sorted(seen.items())};save(args.output/"complete-inputs.json",inventory)
  result=dict(status="PASS_RRELU_SAVED_ORDER1177_SOURCE_AND_MODELS_ONLY",source_sha256=p.SOURCE,parent_source_sha256=p.PARENT,project_sha256=p.sha(local["project.py"]),source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),functions=1177,blocks=proof["blocks"],unchanged_functions=1176,complete_inputs=len(inventory),original800_sha256=p.sha(original),whole_actual_to_original800_source_chain_verified=True,original_native_frames_reproduced=7,positive_saved_getters=2,positive_complete_audits=3,semantic_controls=controls["controls"],production_refusals=controls["production_refusals"],semantic_refusals=controls["semantic_refusals"],native_executed=False,compiler_executed=False,native_qualification_transferred=False,seconds=time.monotonic()-started)
  save(args.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(args.output/"failure.json",dict(status="FAIL_RRELU_SOURCE_PREFLIGHT",stage=stage,traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
