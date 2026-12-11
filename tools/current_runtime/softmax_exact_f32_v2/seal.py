#!/usr/bin/env python3
"""Seal the complete exact Softmax source and actual original800 inverse; no native execution."""
import argparse,hashlib,importlib.util,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent-source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 spec=importlib.util.spec_from_file_location("softmax_exact_f32_seal_project",HERE/"project.py");p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 p.contract();parent=p.read(a.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 a.output.mkdir(parents=True,exist_ok=False);snapshots=a.output/"source-inputs";snapshots.mkdir();watched={};start=time.monotonic()
 def bind(path,expected=None):
  path=Path(path);raw=p.read(path,expected);digest=p.sha(raw);row=dict(bytes=len(raw),sha256=digest,mode=path.stat().st_mode&511,snapshot="source-inputs/"+digest+".bin")
  p.need(str(path) not in watched or watched[str(path)]==row,"single complete input identity")
  q=a.output/row["snapshot"]
  if q.exists():p.need(q.read_bytes()==raw,"duplicate source snapshot exact")
  else:
   with q.open("xb") as f:f.write(raw)
  watched[str(path)]=row;return raw
 bind(a.parent_source.resolve(strict=True),p.PARENT)
 original,proof=p.verify_source(candidate,bind)
 p.need(proof["whole_actual_to_original800_source_chain_verified"] and proof["source_sha256"]==p.SOURCE,"full actual inverse")
 for path,row in list(watched.items()):p.need(bind(Path(path),row["sha256"])==(a.output/row["snapshot"]).read_bytes(),"entire source unchanged")
 (a.output/"aggregate.hepta").write_bytes(candidate);(a.output/"canonical800.hepta").write_bytes(original)
 for name,value in (("aggregate.source-proof.json",proof),("source-input-manifest.json",watched)):
  with (a.output/name).open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
 report=dict(status="PASS_COMPLETE_SOFTMAX_EXACT_F32_SOURCE_TO_ORIGINAL800_ONLY",source_sha256=p.SOURCE,source_contract_sha256=p.sha((HERE/"source-contract.json").read_bytes()),project_sha256=p.sha((HERE/"project.py").read_bytes()),functions=p.FUNCTIONS,source_input_files=len(watched),canonical800_source_sha256=p.sha(original),complete_proof_sha256=p.sha((a.output/"aggregate.source-proof.json").read_bytes()),source_input_manifest_sha256=p.sha((a.output/"source-input-manifest.json").read_bytes()),native_executed=False,compiler_executed=False,numerical_qualification_transferred=False,seconds=time.monotonic()-start)
 with (a.output/"report.json").open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
