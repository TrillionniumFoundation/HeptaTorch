#!/usr/bin/env python3
"""Prepare all-F64-parent cast56 controls; no Torch/native execution."""
import ast,hashlib,json,math,os,resource,signal,struct,subprocess,time
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=B/"owner/cast14-f64-parent-v1"
PARENT=B/"root-tensor-casts-v2"
SITE=B/"owner/fixed-torch215-persistent-v1/site"
MANIFEST=SITE.parent/"LOCALIZED_SITE_MANIFEST.json"
FIXED={
"controls-v1/PLAN.json":(39316,"e08c17b2a762413423c3ed6df3a54dcb91f359e9cf8fdc8fe0455619d67424f0"),
"controls-v6/CAST_WORKER.v6.py":(19145,"a46d44de4318f2bf901db6821bb6942a9d2c4352283fb5965d2ef5012cd3c5a3"),
"controls-v1/RUN_CAST56_ONCE.v1.py":(4602,"0dd0950aff0ceb8e1b873d38f26762d9bd154e91faf2e01b1e992a07ff9e50eb"),
"controls-v1/SUM_COMMON.py":(4826,"39f3d5d163822a40bbc0a2cace5e9333f8b7a2e558c30d7fb1c0a44af6f3ef30"),
"controls-v1/PROC_EXIT_PIPE_SUPERVISOR.v3.py":(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0"),
"controls-v1/PROC_EXIT_NATIVE_HELPERS.v2.py":(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13"),
"controls-v2/COMPLETE_SITE_AUDIT_INVERSE.json":(40913,"cd4fb1dc88fcf9172405724307f3c479f1fe172420a50f85b3ca1f4401cfcd56"),
"controls-v6/COMPLETE_BOUNDED_AUDIT_INVERSE.json":(40153,"ac12947e6fb66107c32a8ad582f08fd6b522b42a8bd82496d54b87878a29b33b")}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),content=pin(b))
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.monotonic();cpu=time.process_time()
 controls=ROOT/"controls-v1";controls.mkdir(parents=True,exist_ok=False)
 raw={};bindings=[]
 for rel,w in FIXED.items():
  p=PARENT/rel;a=physical(p);d=p.read_bytes();assert not p.is_symlink()and a==physical(p)and(len(d),hashlib.sha256(d).hexdigest())==w
  raw[rel]=d;bindings.append(dict(path=str(p),content=pin(d),physical_decimal_strings=a))
 mr=MANIFEST.read_bytes();assert(len(mr),hashlib.sha256(mr).hexdigest())==(5873188,"ec4ab13a3ea05ad885f7889316166e633b16e35b1e267c0caffcd05db7faa0f8")
 assert(SITE/"torch/__init__.py").is_file()
 paths=subprocess.run(["rg","--files",str(B),"-g","*PLAN*.json","-g","*plan*.json","-g","!**/site/**"],check=True,capture_output=True,text=True).stdout.splitlines()
 checked=[];skipped=[];found=[]
 for name in paths:
  p=Path(name)
  if p.stat().st_size>1048576:skipped.append(name);continue
  d=p.read_bytes()
  try:o=json.loads(d)
  except ValueError:continue
  checked.append(dict(path=name,content=pin(d)))
  cs=o.get("cases")if isinstance(o,dict)else None
  if not isinstance(cs,list)or len(cs)!=56 or not all(isinstance(c,dict)and"method"in c and"dtype"in c for c in cs):continue
  found.append(dict(path=name,content=pin(d),dtype_counts={str(t):sum(c["dtype"]==t for c in cs)for t in sorted({c["dtype"]for c in cs})},all_F64_parent=all(c["dtype"]==4 for c in cs)))
 assert not any(x["all_F64_parent"]for x in found)
 census=put(controls/"EXISTING_PLAN_CENSUS.json",enc(dict(schema="heptatorch.cast14-f64-parent.existing-local-plan-census.v1",scope_root=str(B),rg_complete_paths=paths,parsed_complete_plans=checked,skipped_over_1MiB=skipped,matching_cast56_plans=found,complete_F64_parent_cohort_found=False,native_Torch_executed=False)))
 old=raw["controls-v1/PLAN.json"];plan=json.loads(old);original=json.loads(old);assert len(plan["cases"])==56 and [x["case"]for x in plan["cases"]]==list(range(1,57))
 changes=[]
 for a,c in zip(original["cases"],plan["cases"]):
  assert a["dtype"]in(0,4)
  if a["dtype"]==0:
   d=bytes.fromhex(a["storage_hex"]);assert pin(d)==a["storage_pin"]and len(d)%4==0
   values=struct.unpack("<"+"f"*(len(d)//4),d);assert all(math.isfinite(v)for v in values)
   widened=struct.pack("<"+"d"*len(values),*values)
   assert struct.pack("<"+"f"*len(values),*struct.unpack("<"+"d"*len(values),widened))==d
   c.update(dtype=4,name=c["name"].replace("f32","f64"),storage_hex=widened.hex(),storage_pin=pin(widened))
  assert c["dtype"]==4
  different={k for k in c if c[k]!=a[k]};assert different<=set(("dtype","name","storage_hex","storage_pin"))
  changes.append(dict(case=c["case"],changed_fields=sorted(different),before=a,after=c))
 assert sum(bool(x["changed_fields"])for x in changes)==42 and sum(not x["changed_fields"]for x in changes)==14
 plan["schema"]="heptatorch.tensor-casts14.all-f64-parent-plan.v1"
 plan["cohort_name"]="fourteen-methods-four-geometries-f64-parent"
 plan["parent_plan"]=pin(old)
 plan["derivation"]=dict(changed_parent_cases=42,retained_existing_F64_offset_cases=14,all_geometries_methods_targets_and_observation_stages_unchanged=True,widened_inputs="Finite predetermined F32 values widened exactly to IEEE binary64; signed zero retained; inverse F32 packing checked.",new_numerical_reference_executed=False)
 pb=enc(plan);pl=put(controls/"PLAN56_F64.json",pb);op=put(controls/"ORIGINAL_PLAN.json",old)
 inverse=put(controls/"COMPLETE_PLAN_INVERSE.json",enc(dict(schema="heptatorch.cast14-f64-parent.complete-plan-inverse.v1",before=old.decode(),after=pb.decode(),before_content=pin(old),after_content=pin(pb),case_relations=changes,changed_parent_cases=42,retained_existing_F64_offset_cases=14,all_old_geometries_and_method_order_exact=True)))
 outputs=[census,pl,op,inverse]
 names={"controls-v6/CAST_WORKER.v6.py":"CAST_WORKER.reference.v1.py"}
 for rel,d in raw.items():
  if rel=="controls-v1/PLAN.json":continue
  name=names.get(rel,Path(rel).name);outputs.append(put(controls/name,d))
 worker=next(x for x in outputs if Path(x["path"]).name=="CAST_WORKER.reference.v1.py")
 for rel,d in raw.items():
  if rel.endswith(".py"):ast.parse(d)
 relation=put(controls/"COMPLETE_REFERENCE_CONTROL_RELATION.json",enc(dict(schema="heptatorch.cast14-f64-parent.reference-control-relation.v1",parent_worker=pin(raw["controls-v6/CAST_WORKER.v6.py"]),new_worker=worker["content"],whole_worker_bytes_equal=True,run_case_snapshot_caught_audit_wire_site_audit_main_all_exact=True,original_limits_unchanged=True,all_helpers_byte_equal=True,bindings=bindings)))
 outputs.append(relation)
 lim=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
 q=dict(schema="heptatorch.tensor-casts14.once-request.v1",kind="reference",cohort_name=plan["cohort_name"],cohort=dict(cases=56,stages=168),limits=lim,worker=worker,site=str(SITE),site_manifest=dict(path=str(MANIFEST),content=pin(mr)),plan=pl,output=str(ROOT/"actual-reference-v1/result"),persistent_report=str(ROOT/"actual-reference-v1/ORIGINAL_REPORT.json"),worker_report_path=str(ROOT/"actual-reference-v1/result/REPORT.json"),expected_worker_status="PASS_COMPLETE_FIXED_TORCH_CAST_COHORT",control_inputs=[x for x in outputs if x is not worker]+[dict(path=str(MANIFEST),content=pin(mr))],ordinary_public_API_only=True,new_reference_identity=True,old_F32_or_mixed_reference_unchanged=True)
 req=put(controls/"REQUEST.reference.v1.json",enc(q));outputs.append(req)
 for x in bindings:
  p=Path(x["path"]);assert pin(p.read_bytes())==x["content"]and physical(p)==x["physical_decimal_strings"]
 assert MANIFEST.read_bytes()==mr
 used=time.process_time()-cpu;wall=time.monotonic()-start;assert used<10 and wall<15
 report=dict(schema="heptatorch.cast14-f64-parent.prepare.v1",status="PASS_PREPARED_NEW_F64_REFERENCE56",files=outputs,request=req,original_plan=pin(old),new_plan=pin(pb),whole_reference_worker_unchanged=True,new_parent_cases=42,retained_F64_offset_cases=14,CPU_seconds=used,wall_seconds=wall,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),Torch_native_VM_executed=False)
 rp=put(ROOT/"PREPARATION_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,request=req,CPU_seconds=used,wall_seconds=wall)),flush=True);signal.alarm(0)
if __name__=="__main__":main()

