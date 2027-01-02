#!/usr/bin/env python3
"""Read-only preparation of an exact lawful prefix capture; never starts native or evaluates HIA."""
import argparse,ast,hashlib,json,resource,signal,struct,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def identity(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def bind(p,w=None):
 a=identity(p);b=p.read_bytes();assert identity(p)==a and not p.is_symlink();v=pin(b)
 if w is not None:assert all(v[k]==x for k,x in w.items()),str(p)
 return dict(path=str(p),content=v,physical_decimal_strings=a)
def frames(raw,magic):
 out=[];p=0
 while p<len(raw):
  m,n=struct.unpack_from("<8sQ",raw,p);assert m==magic and 32<=n<=1048576 and p+16+n<=len(raw);out.append(raw[p+16:p+16+n]);p+=16+n
 assert p==len(raw);return out
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,lambda *args:(_ for _ in()).throw(TimeoutError("original15wall")));signal.alarm(15)
r=dict(status="FAIL",native_started=False,source_VM_executed=False,original_results_unchanged=True,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456))
try:
 qraw=a.request.read_bytes();q=json.loads(qraw);r["request"]=pin(qraw)
 assert q["schema"]=="heptatorch.f32-nonleaf-seed.exact-first438-clear92-capture-request.v1"and q["cohort"]==dict(cases=1,stages=1)
 assert q["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
 watched=[bind(a.request)];controls={}
 for x in q["control_inputs"]:
  p=Path(x["path"]);watched.append(bind(p,x["content"]));controls[p.name]=p.read_bytes()
 for n in("CAPTURE_CASE02_FIRST438.v1.py","RUN_CAPTURE_ONCE.v1.py","PROC_EXIT_PIPE_SUPERVISOR.v3.py"):ast.parse(controls[n]);compile(controls[n],n,"exec")
 rel=json.loads(controls["COMPLETE_CONTROL_INVERSE.json"])
 assert rel["worker"]["after_text"].encode()==controls["CAPTURE_CASE02_FIRST438.v1.py"]and Path(rel["worker"]["before_path"]).read_text()==rel["worker"]["before_text"]
 assert rel["worker"]["unchanged_helpers_before_case_run"]in rel["worker"]["before_text"]and rel["worker"]["unchanged_helpers_before_case_run"]in rel["worker"]["after_text"]
 value=rel["worker"]["before_text"]
 for edit in rel["worker"]["literal_edits"]:
  assert value.count(edit["before"])==edit["count"]==len(edit["offsets"])
  for offset in reversed(edit["offsets"]):
   assert value[offset:offset+len(edit["before"])]==edit["before"]
   value=value[:offset]+edit["after"]+value[offset+len(edit["before"]):]
 assert value==rel["worker"]["after_text"]
 for edit in reversed(rel["worker"]["literal_edits"]):
  delta=len(edit["after"])-len(edit["before"])
  for k in range(len(edit["offsets"])-1,-1,-1):
   offset=edit["offsets"][k]+k*delta
   assert value[offset:offset+len(edit["after"])]==edit["after"]
   value=value[:offset]+edit["before"]+value[offset+len(edit["after"]):]
 assert value==rel["worker"]["before_text"]
 old=rel["outer"]["before_text"];assert Path(rel["outer"]["before_path"]).read_text()==old
 for before,after in rel["outer"]["literal_edits"]:assert old.count(before)==1;old=old.replace(before,after)
 assert old==rel["outer"]["after_text"]and old.encode()==controls["RUN_CAPTURE_ONCE.v1.py"]
 for before,after in reversed(rel["outer"]["literal_edits"]):assert old.count(after)==1;old=old.replace(after,before)
 assert old==rel["outer"]["before_text"]
 plan=json.loads(controls["PREDECLARED_PREFIX.json"]);assert plan["selected_frames"]==438 and plan["successful_prefix_frames"]==437 and not plan["owner_before_and_after_byte_equality_required"]
 original=Path(q["original_report"]["path"]);watched.append(bind(original,q["original_report"]["content"]));j=json.loads(original.read_bytes())
 assert j["completed_cases"]==12 and j["passed_cases"]==6 and j["completed_stages"]==42 and len(j["input_bindings_before"])==343
 for x in j["input_bindings_before"]:watched.append(bind(Path(x["path"]),x["content"]))
 for x in q["extra_inputs"]:watched.append(bind(Path(x["path"]),x["content"]))
 case=j["cases"][2];p=original.parent/"case-02"
 for name,w in case["complete_saved_files"].items():watched.append(bind(p/name,w))
 qs=frames((p/"requests.frames.bin").read_bytes(),b"HTOWNR01");rs=frames((p/"responses.frames.bin").read_bytes(),b"HTOWNS01");assert len(qs)==len(rs)==438
 assert len(plan["frames"])==438
 for i,row in enumerate(plan["frames"]):
  assert row["frame"]==i+1 and row["request"]=={k:pin(qs[i])[k]for k in("bytes","sha256")}and row["response"]=={k:pin(rs[i])[k]for k in("bytes","sha256")}
  assert struct.unpack_from("<Q",rs[i],24)[0]==row["expected_header_status"]==(7 if i==437 else 0)
 assert len(qs[437])==96 and struct.unpack_from("<8Q",qs[437],32)==(92,4311744514,0,0,0,0,0,0)
 after=[bind(Path(x["path"]))for x in watched];assert after==watched
 r.update(status="PASS_READONLY_COMPLETE_PREFIX_AND_CONTROL_PREPARATION",controls_AST=3,original_inputs=343,selected_frames=438,first_failure_status=7,before_after_owner_equality_required=False,inputs_before=watched,inputs_after=after,complete_worker_inverse=True,complete_outer_inverse=True)
except BaseException as e:r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 signal.alarm(0);r["CPU_seconds"]=time.process_time()-cpu;r["wall_seconds"]=time.monotonic()-start
 if r["CPU_seconds"]>10 or r["wall_seconds"]>15:r["status"]="FAIL_ORIGINAL_RESOURCE_LIMIT"
 put(a.output/"REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","selected_frames","first_failure_status","failure")}),flush=True)
raise SystemExit(0 if r["status"].startswith("PASS_")else 1)
