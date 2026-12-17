#!/usr/bin/env python3
"""Execute both whole lifecycle inverses before fresh Torch admission."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"complete source-only execution")
 a.output.mkdir(parents=True,exist_ok=False);proofs=[]
 for name in ("reference-stage-origin.json","reference-preflight-origin.json"):
  proof=json.loads((HERE/name).read_bytes());basis=(ROOT/proof["basis"]["path"]).read_bytes();effective=(ROOT/proof["derived"]["path"]).read_bytes()
  need(pin(basis)=={k:proof["basis"][k] for k in ("bytes","sha256")} and pin(effective)=={k:proof["derived"][k] for k in ("bytes","sha256")},"entire fixed original and successor")
  s=basis.decode()
  for edit in proof["edits"]:
   need(s.count(edit["before"])==edit["count"] and edit["after"] not in s,"whole forward count")
   s=s.replace(edit["before"],edit["after"])
  need(s.encode()==effective,"complete derived source")
  for edit in reversed(proof["edits"]):
   need(s.count(edit["after"])==edit["count"],"whole inverse count")
   s=s.replace(edit["after"],edit["before"])
  need(s.encode()==basis,"every original source byte recovered");proofs.append(proof)
 need("torch" not in sys.modules and "numpy" not in sys.modules,"no numerical execution")
 report=dict(status="PASS_WHOLE_ORIGINAL_REFERENCE_STAGE_AND_PREFLIGHT_INVERSES",proofs=proofs,actual_Torch_executed=False,native_executed=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10));print(json.dumps(dict(status=report["status"],whole_inverses=len(proofs))),flush=True)
if __name__=="__main__":main()
