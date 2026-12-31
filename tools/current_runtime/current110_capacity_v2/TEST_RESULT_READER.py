#!/usr/bin/env python3
"""Test aggregate-reader boundaries with original, fully captured CI4 machine data."""
import ast,copy,hashlib,importlib.util,json,sys,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
p=ROOT/"VERIFY_CAPACITY_RESULT.py";raw=p.read_bytes();ast.parse(raw)
s=importlib.util.spec_from_file_location("_capacity_final_reader_test",p);F=importlib.util.module_from_spec(s);s.loader.exec_module(F)
zp=Path(sys.argv[1]);h=hashlib.sha256()
with zp.open("rb")as f:
 while True:
  b=f.read(1048576)
  if not b:break
  h.update(b)
need(zp.stat().st_size==51289021 and h.hexdigest()=="6f86e089728acf8748689437cee64cb37537622325c4608b9400fa07fb87e195","entire captured original archive")
seen={};results=[]
with zipfile.ZipFile(zp)as Z:
 rraw=Z.read("machine/result/REPORT.json");R=json.loads(rraw)
 prefix=R["native"]["path"].split("/native/result/cold/heptatorch")[0]+"/"
 need(R["native"]["path"]==prefix+"native/result/cold/heptatorch","exact original archive namespace")
 def original(row):
  path=row["path"];need(path.startswith(prefix),"only actual capture root")
  name=path[len(prefix):];b=Z.read(name)
  need(pin(b)==F.ident(row),"full original capture identity")
  seen[name]=pin(b);return b
 original_row_read=F.row_read;F.row_read=original
 q=F.machine(R,F.BASE_NATIVE)
 need(len(q["units"])==64 and len(q["complete_stack"]["per_function_path_bytes"])>8000,"genuine whole64 actual proof")
 results.append({"case":"genuine-CI4-whole-machine64-proof-and-image","passed":True,"qualification":None})
 def refuses(name,mutate):
  x=copy.deepcopy(R);mutate(x)
  try:F.machine(x,F.BASE_NATIVE)
  except (AssertionError,ValueError,KeyError,TypeError,zlib.error)as e:results.append({"case":name,"rejected":True,"error":type(e).__name__,"message":str(e)})
  else:raise AssertionError("mutant accepted: "+name)
 refuses("status",lambda r:r.update(status="PASS_OBSERVATION"))
 refuses("63-units",lambda r:r.update(units_decoded=63))
 refuses("machine-error",lambda r:r.update(error={"error":"actual"}))
 refuses("raised-image-cap",lambda r:r["original_limits"].update(image_bytes=33554432))
 refuses("raised-stack-cap",lambda r:r["original_limits"].update(stack_bytes=16777216))
 for k in("all110_files_fully_read","all65_products_fully_read","all64_call_matrices_recomputed","all64_machine_frames_decoded","whole_stack_longest_path_recomputed","all14_limits_unchanged","original65_process_records_fully_verified","original65_child_argv_cwd_env_runtime_observed","all_inputs_unchanged"):
  refuses("missing-actual-"+k,lambda r,k=k:r.__setitem__(k,False))
 for k in("full_SOURCE_admission","numerical_qualification","cgroup_qualification"):
  refuses("borrowed-"+k,lambda r,k=k:r.__setitem__(k,True))
 for k in("native_execution","torch_execution","compiler_execution","linker_execution","runtime_qualified","full_pytorch_rewrite_complete","historical_H_job_completion_claimed"):
  refuses("wrong-scope-"+k,lambda r,k=k:r.__setitem__(k,True))
 refuses("native-digest",lambda r:r["native"].update(sha256="0"*64))
 refuses("decoded-digest",lambda r:r["complete_machine_proof"]["decoded"].update(sha256="0"*64))
 refuses("proof-expansion-bound",lambda r:r["complete_machine_proof"]["decoded"].update(bytes=16777217))
 refuses("stack-path",lambda r:r["stack"].update(maximum_path_bytes=8384513))
 original_packed=F.packed
 def badproof(name,edit):
  t=copy.deepcopy(q);edit(t);F.packed=lambda row:t
  try:refuses(name,lambda r:None)
  finally:F.packed=original_packed
 badproof("proof-population63",lambda t:t["units"].pop())
 badproof("proof-image",lambda t:t["native"].update(sha256="1"*64))
 badproof("proof-call-matrix",lambda t:t.update(all64_call_matrices_recomputed=False))
 badproof("proof-frame-decoding",lambda t:t.update(all64_machine_frames_decoded=False))
 badproof("proof-build-binding",lambda t:t["original_build"].update(sha256="2"*64))
 b=original(R["complete_machine_proof"]["compressed"]);expected=R["complete_machine_proof"]["decoded"]
 for name,bad in(("trailing-zlib-bytes",b+b"x"),("two-zlib-streams",b+b),("truncated-zlib",b[:-1])):
  F.row_read=lambda row,bad=bad:bad
  try:F.packed({"compressed":pin(bad),"decoded":expected})
  except (AssertionError,ValueError,KeyError,TypeError,zlib.error)as e:results.append({"case":name,"rejected":True,"error":type(e).__name__,"message":str(e)})
  else:raise AssertionError(name+" accepted")
  finally:F.row_read=original
 F.row_read=original_row_read
report={"schema":"heptatorch.capacity-ci.result-reader-local-check.v2","status":"PASS_GENUINE_ORIGINAL_MACHINE_FIXTURE_AND_STRICT_REFUSALS",
        "reader":pin(raw),"captured_original_report":pin(rraw),"archive":{"path":str(zp),"bytes":51289021,"sha256":h.hexdigest()},
        "complete_original_capture_reads":seen,"positive_tests":1,"negative_tests":len(results)-1,"results":results,
        "fixture_mapping":"only archived absolute paths mapped to their identical ZIP members; production reader unchanged",
        "current_candidate_main_executed":False,"new_native_execution":False,"new_native_build":False,"new_machine_execution":False,"qualification":None}
out=ROOT/"RESULT_READER_ACTUAL.json"
with out.open("xb")as f:f.write(enc(report))
print(json.dumps({"status":report["status"],"positive_tests":1,"negative_tests":len(results)-1,"report":pin(out.read_bytes())},sort_keys=True))
