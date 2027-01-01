#!/usr/bin/env python3
import ast,hashlib,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
root=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/precision")
out=Path("/workspace/library-files/heptatorch-execution-cp175/precision/local-static-preflight-v2");out.mkdir(exist_ok=False)
started=time.monotonic();cpu=time.process_time()
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 p=Path(p);need(p.is_file()and not p.is_symlink(),"ordinary full input");a=physical(p);b=p.read_bytes();need(a==physical(p)and len(b)==a[6],"complete stable physical EOF")
 if w:
  h=pin(b)
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(h[k]==w[k],"fixed whole input "+k)
 return b,dict(path=str(p),**pin(b),physical_fields=a)
def save(name,x):
 raw=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode();p=out/name
 with p.open("xb")as f:need(f.write(raw)==len(raw),"whole output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"whole readback");return pin(raw)
report=dict(status="FAIL",native_executed=False,source_VM_executed=False,full113_preparation_executed=False,full64_source_executed=False,actual_AST_and_original_unit_parser=True,old_H_failure_cause=None,old_H_identity="1a2d05ec8b4-17916-cf2",inputs=[],units=[])
try:
 disk=os.statvfs(out);need(disk.f_bavail*disk.f_frsize>=16*1024*1024,"original16MiB disk preflight")
 request_raw,_=read(Path("/workspace/library-files/heptatorch-execution-cp175/precision/native-local-controls/REQUEST.json"),dict(bytes=179930,sha256="c04ef3671a87019159ad7cc280db3b501b7795792311ee40a3d9b0e13559ba4f"));q=json.loads(request_raw)
 for role in("parent_unit","parent_profile","parent_source_report","builder","inspector","compiler","prior4512_unit","prior4512_object","previous_shared_unit","previous_shared_object"):
  raw,row=read(q[role]["path"],q[role]);report["inputs"].append(dict(role=role,**row))
 for rel,w in[
 ("native-failed-fixed/NATIVE_SHARED_NAN_DCE_UNIT_V1.py",dict(bytes=13948,sha256="75a8f4a311c84629cae083bbedfffa98f35c52588e8e6d5c23080c5c36c4b349")),
 ("final113/PREPARE_COMPLETE_PROFILE.py",dict(bytes=18500,sha256="fe8a24c2c2b6ddfb2788e220ed07aa0a3c26a9064de3d86c31949bac99050f25"))]:
  raw,row=read(root/rel,w);ast.parse(raw,filename=str(root/rel));compile(raw,str(root/rel),"exec");report["inputs"].append(dict(role="compiled_AST_only",**row))
 braw,brow=read(q["builder"]["path"],q["builder"]);B=types.ModuleType("fixed_original_source_builder");B.__file__=q["builder"]["path"];exec(compile(braw,B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==q["original14_limits"],"all original14 limits")
 for label,path,count,w in[
 ("original55",root/"final113/ORIGINAL_55_FUNCTION_UNIT.hepta",55,None),
 ("parent95",Path(q["parent_unit"]["path"]),95,q["parent_unit"]),
 ("loops95",Path(q["previous_shared_unit"]["path"]),95,q["previous_shared_unit"]),
 ("final96",root/"final113/CANDIDATE_96_FUNCTION_UNIT.hepta",96,q["candidate_expected"])]:
  raw,row=read(path,w);parsed=B.parse_source(raw,unit=True);need(parsed["functions"]==count,"fixed definition population")
  report["units"].append(dict(role=label,**row,source_counts={k:parsed[k]for k in("functions","blocks","instructions")},declarations=len(parsed["signatures"]),imports=len(parsed["imports"])))
 report["original14_limits"]=B.LIMITS;report["status"]="PASS_EXACT_LOCAL_INPUTS_AST_AND_ORIGINAL_UNIT_SOURCE_GATES_ONLY"
except BaseException:
 report["error"]=traceback.format_exc()
report.update(elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0)),python=sys.version)
result=save("REPORT.json",report);signal.alarm(0);print(json.dumps(dict(status=report["status"],report=result,error=report.get("error"),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
raise SystemExit(int(not report["status"].startswith("PASS_")))
