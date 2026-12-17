#!/usr/bin/env python3
"""Prove both complete reference-stage derivations before any new Torch capture."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(x,m):
 if not x:raise ValueError(m)
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"source-only interpreter")
 a.output.mkdir(parents=True,exist_ok=False)
 rows={}
 for stem,target,original in (("reference-stage","reference_stage.py","tests/f64_inplace_ad_saved_v1/reference_stage.py"),("reference-preflight","reference_preflight.py","tests/f64_inplace_ad_saved_v1/reference_preflight.py")):
  proof_path=HERE/(stem+"-origin.json");proof_raw=proof_path.read_bytes();proof=json.loads(proof_raw)
  raw=(ROOT/original).read_bytes();actual=(HERE/target).read_bytes();need(pin(raw)==proof["original"] and pin(actual)==proof["effective"],"whole actual original and derived identities")
  out=raw.decode()
  for edit in proof["edits"]:
   x,y,n=edit["before"],edit["after"],edit["occurrences"];need(out.count(x)==n and y not in out,"whole forward cardinality");out=out.replace(x,y)
  need(out.encode()==actual,"entire derived file equals actual")
  for edit in reversed(proof["edits"]):
   x,y,n=edit["before"],edit["after"],edit["occurrences"];need(out.count(y)==n,"whole reverse cardinality");out=out.replace(y,x)
  need(out.encode()==raw,"entire original resource/process/population source restored")
  compile(actual,str(HERE/target),"exec",dont_inherit=True,optimize=0)
  need((ROOT/original).read_bytes()==raw and (HERE/target).read_bytes()==actual and proof_path.read_bytes()==proof_raw,"complete unchanged inputs")
  rows[target]=dict(original_path=original,original=pin(raw),effective=pin(actual),edits=proof["edits"],complete_forward_and_inverse=True)
 need("torch" not in sys.modules and "numpy" not in sys.modules,"no numerical code imported")
 report=dict(schema="heptatorch.f64-binary-ad.reference-source-inverses.v1",status="PASS_SOURCE_ONLY",derivations=rows,native_executed=False,Torch_executed=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],complete_original_inverses=len(rows))),flush=True)
if __name__=="__main__":main()
