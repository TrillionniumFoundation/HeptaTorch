"""Verify the published 878 records with the unchanged original comparers; no native or oracle execution."""
import argparse,hashlib,json,subprocess,sys,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
ap=argparse.ArgumentParser();ap.add_argument("--root",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
R=Path(a.root).resolve();O=Path(a.output).resolve();O.mkdir(parents=True,exist_ok=False)
inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"]
for rel,row in inventory.items():
 if pin((R/rel).read_bytes())!={k:row[k]for k in("bytes","sha256")}:raise ValueError("restored evidence changed: "+rel)
E=json.loads((R/"EVIDENCE.public.json").read_bytes());results={}
for name,spec in E["suites"].items():
 C=R/"controls"/name;D=R/"evidence"/name;P=json.loads((C/"PLAN.json").read_bytes());reference=json.loads((C/"REFERENCE.json").read_bytes());actual=json.loads((D/"actual.json").read_bytes());prior=json.loads((D/"comparison.json").read_bytes())
 ids=[x["id"]for x in P["cases"]]
 if ids!=[x["id"]for x in reference["cases"]]or ids!=[x["id"]for x in actual["cases"]]or ids!=[x["id"]for x in prior["rows"]]:raise ValueError("complete original order")
 if actual["backend"]!="native"or actual["native_imported_oracle_modules"]:raise ValueError("recorded native capture")
 if name=="normalization494":
  argv=[sys.executable,"-I","-B","-S",str(C/"compare.py"),"--reference",str(C/"REFERENCE.json"),"--native",str(D/"actual.json"),"--plan",str(C/"PLAN.json"),"--output",str(O/(name+".json"))]
  p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  (O/(name+".stdout")).write_bytes(p.stdout);(O/(name+".stderr")).write_bytes(p.stderr)
  if p.returncode:raise ValueError("original 494 comparison failed")
  got=json.loads((O/(name+".json")).read_bytes())
  if got!=prior:raise ValueError("494 comparison changed")
  owner=sum(x.get("audit")is True and x.get("ownership",{}).get("only_descriptor_pages_remain")is True for x in actual["cases"])
  replay=sum(x.get("replay",{}).get("all_wire_bytes_equal")is True for x in actual["cases"])
  if owner!=466 or replay!=466:raise ValueError("494 recorded ownership/replay")
  results[name]={"cases":got["cases"],"passed":got["passed"],"owner":owner,"replay":replay}
 else:
  raw=(C/"compare.py").read_bytes();m=types.ModuleType("original_comparison");m.__file__=str(C/"compare.py");exec(compile(raw,m.__file__,"exec"),m.__dict__);m.P=P;rows=[]
  for r,n in zip(reference["cases"],actual["cases"]):
   ds,maximum,count=m.compare(r.get("observation"),n.get("observation"))
   complete=n["status"]=="PASS_OBSERVATION"and n.get("audit")is True and n.get("owner",{}).get("only_descriptor_pages_remain")is True and n.get("replay",{}).get("all_wire_bytes_equal")is True
   rows.append({"id":n["id"],"passed":not ds and complete,"differences":ds,"owner_and_fresh_replay":complete,"numerical_fields":count,"maximum_absolute_difference":maximum,"runtime_errors":{k:n[k]for k in("stage","error","cleanup_error","replay_error","close_error")if k in n}})
  if rows!=prior["rows"]:raise ValueError("original frozen comparison rows changed")
  got={"cases":len(rows),"passed":sum(x["passed"]for x in rows),"owner":sum(x["owner_and_fresh_replay"]for x in rows),"replay":sum(x["owner_and_fresh_replay"]for x in rows),"numerical_fields":sum(x["numerical_fields"]for x in rows)}
  (O/(name+".json")).write_bytes(enc({"result":got,"rows":rows}));results[name]=got
 if results[name]["passed"]!=spec["cases"]:raise ValueError("incomplete cohort")
if sum(v["passed"]for v in results.values())!=878 or sum(v["owner"]for v in results.values())!=850:raise ValueError("complete 878")
report={"status":"PASS_PUBLISHED_ORIGINAL878_RECORDS","qualified_native":E["native"],"results":results,"records_recompared_here":878,"native_or_oracle_executed_here":False,"full_pytorch_rewrite_complete":False}
(O/"REPORT.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
