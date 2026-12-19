"""Prepare only outer F64-step16 controllers; target admission remains mandatory."""
import argparse,hashlib,json,stat
from pathlib import Path
PARENT_INDEX={"bytes":12145,"sha256":"fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();need(__debug__,"assertions enabled")
 index=(a.basis/"source-lock.json").read_bytes();need(pin(index)==PARENT_INDEX,"full frozen parent index");rows={x["path"]:x for x in json.loads(index)["files"]}
 changes={
 "run_native.py":[
 ("ORIGINAL=HERE/'original-native'","ORIGINAL=HERE/'basis-consumer'/'original-native'",1),
 ("'joint3836_f64_source_gate'","'joint3837_f64_source_gate'",1),
 ("'joint3836_complete_admission'","'joint3837_complete_admission'",1),
 ("accepted['external_call_sites']==31533","accepted['external_call_sites']==31560",1),
 (" and accepted['processes']==64"," and accepted['processes']==64 and accepted['source']==source_gate['source'] and accepted['native']==source_gate['native']",1)],
 "run_pure.py":[
 ('"joint3836_f64_pure_source_gate"','"joint3837_f64_pure_source_gate"',1),
 ('"joint3836_f64_pure_admission"','"joint3837_f64_pure_admission"',1),
 ('HERE/"original-pure/compare_component.py"','HERE/"basis-consumer/original-pure/compare_component.py"',2),
 ('"heptatorch.f64-step16-joint3836.whole-strict.v1"','"heptatorch.f64-step16-joint3837.whole-strict.v1"',1),
 ('"PASS_EXACT_F64_STEP16_JOINT3836"','"PASS_EXACT_F64_STEP16_JOINT3837"',1),
 ('"FAIL_EXACT_F64_STEP16_JOINT3836"','"FAIL_EXACT_F64_STEP16_JOINT3837"',1)],
 "native_guard.py":[
 ('HERE/"basis-process.py"','HERE/"basis-consumer/basis-process.py"',1),
 ('"PASS_UNCHANGED_F64_STEP16_JOINT3836_CONSUMER_SOURCE_ONLY"','"PASS_UNCHANGED_F64_STEP16_JOINT3837_CONSUMER_SOURCE_ONLY"',1)],
 "pure_guard.py":[
 ('HERE/"basis-process.py"','HERE/"basis-consumer/basis-process.py"',1),
 ('"PASS_UNCHANGED_F64_STEP16_JOINT3836_CONSUMER_SOURCE_ONLY"','"PASS_UNCHANGED_F64_STEP16_JOINT3837_CONSUMER_SOURCE_ONLY"',1),
 ('"PASS_EXACT_F64_STEP16_JOINT3836"','"PASS_EXACT_F64_STEP16_JOINT3837"',1)]}
 a.output.mkdir(parents=True,exist_ok=False);records={}
 for name,edits in changes.items():
  path=a.basis/name;s=path.lstat();before=path.read_bytes();need(stat.S_IMODE(s.st_mode)==0o644 and s.st_nlink==1 and pin(before)=={k:rows[name][k]for k in("bytes","sha256")},"complete frozen controller")
  after=before
  for x,y,count in edits:
   need(after.count(x.encode())==count,"exact counted outer forward");after=after.replace(x.encode(),y.encode())
  back=after
  for x,y,count in reversed(edits):
   need(back.count(y.encode())==count,"exact counted outer reverse");back=back.replace(y.encode(),x.encode())
  need(back==before,"entire old controller recovered");compile(after.decode(),name,"exec")
  inv={"original":pin(before),"derived":pin(after),"changes":[dict(before=x,after=y,count=n)for x,y,n in edits],"whole_forward_and_reverse_verified":True}
  write(a.output/"before"/name,before);write(a.output/"outer-draft"/name,after);write(a.output/"inverses"/(name+".json"),enc(inv));records[name]={"original":pin(before),"derived":pin(after),"whole_inverse_changes":len(edits)}
 report={"schema":"heptatorch.joint3837.f64-step16.outer-controller-draft.v1","status":"SOURCE_ONLY_DRAFT_EXACT_OUTER_INVERSES","parent_index":PARENT_INDEX,"controllers":records,"case_plan_changed":False,"original22_native_body_changed":False,"original25_pure_body_changed":False,"reference_changed":False,"original_budgets_changed":False,"whole_original_process_supervisor_changed":False,"source_gate_assembly_pending":True,"complete_target_admission_pending":True,"target_native_observed_by_owner":{"bytes":13361152,"sha256":"c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25"},"execution_ready":False,"native_executed":False,"Torch_executed":False}
 write(a.output/"draft-report.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
