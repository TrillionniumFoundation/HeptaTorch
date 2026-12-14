#!/usr/bin/env python3
"""Exact local v1 failure and v2 project entrypoints; no product execution."""
from pathlib import Path
import ast,hashlib,json,os,stat,sys,traceback,types
sys.dont_write_bytecode=True
B=Path("/dev/shm/heptatorch-runtime-validation-96be4b2d/unified1524_source_v2_review_v1")
OLD=Path("/dev/shm/heptatorch-runtime-validation-96be4b2d/unified1524_source_final_v1")
OUT=B/"real-project-validation-report.json"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,row=None):
 p=Path(p)
 for x in(p,*p.parents):need(not x.is_symlink(),"no symlink")
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single link");b=p.read_bytes();z=p.lstat()
 f=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(f(a)==f(z)and len(b)==a.st_size,"stable whole input")
 if row:need(all(pin(b)[k]==v for k,v in row.items()),"complete input pin")
 return b
old=json.loads(read(OLD/"complete-review.json",dict(bytes=2430019,sha256="01a4d36291a4925827eb0774ef6bce9066bdb9a5183636bcc468b3562f56f031")))
new=json.loads(read(B/"complete-preliminary-review.json",dict(bytes=3966055,sha256="c769bb4fad19ad8e6436351d399a767001c9412f948443e6c3281ab4d81230c1")))
need(old["copy_sources"]==new["copy_sources"],"all14 source copies unchanged")
def prepare(r,root):
 p=json.loads(r["source_payload"]["text"]);data=dict(p["inline_files"])
 for n,s in r["copy_sources"].items():
  need(n not in data,"disjoint source")
  x=read(OLD/"copies"/s["git_blob_sha1"],{k:s[k]for k in("bytes","sha256","git_blob_sha1")});data[n]=dict(text=x.decode(),**{k:s[k]for k in("bytes","sha256","git_blob_sha1","mode")})
 c=json.loads(data["source-contract.json"]["text"])
 need(len(data)==96 and len(c["local_inputs"])==95 and set(data)==set(c["local_inputs"])|{"source-contract.json"}and set(c["local_inputs"])==set(c["local_modes"]),"all96 exact sources")
 root.mkdir(mode=0o700)
 for n,s in data.items():
  raw=s["text"].encode();need(pin(raw)=={k:s[k]for k in("bytes","sha256","git_blob_sha1")}and s["mode"]==420,"whole source")
  if n!="source-contract.json":need(c["local_inputs"][n]==s["sha256"]and c["local_modes"][n]==s["mode"],"contract identity")
  t=root/n;t.parent.mkdir(parents=True,exist_ok=True)
  with t.open("xb")as stream:stream.write(raw)
  t.chmod(s["mode"])
 need({x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file()}==set(data),"strict census")
 return data,c
q1=B/"local-v1";q2=B/"local-v2";f1,c1=prepare(old,q1);f2,c2=prepare(new,q2)
need({n for n in f1 if f1[n]["text"]!=f2[n]["text"]}=={"project.py","project-complete-derivation.json","README.md","source-contract.json"},"only4 new source bodies")
need((c2["total_source_variants"],c2["total_source_identity_refusals"],c2["complete_typed_diagnostic_roundtrips"])==(97,194,71),"unchanged full gate")
def census(q):
 result={}
 for p in q.rglob("*"):
  if p.is_file():
   s=p.lstat();result[p.relative_to(q).as_posix()]=(pin(read(p)),s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
 return result
before1=census(q1);before2=census(q2)
audit=dict(process=0,network=0,Torch_import=0,source_write=0)
def guard(e,a):
 if e in("subprocess.Popen","os.system","os.exec","os.posix_spawn","os.fork","os.forkpty"):audit["process"]+=1;raise AssertionError("no subprocess")
 if e.startswith("socket."):audit["network"]+=1;raise AssertionError("no network")
 if e=="import"and str(a[0]).split(".")[0]in{"torch","numpy","ctypes"}:audit["Torch_import"]+=1;raise AssertionError("no Tensor/Torch/foreign execution")
 if e=="open":
  p,m,f=a;w=bool(isinstance(m,str)and any(x in m for x in"wax+"))or bool(isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if w and(not isinstance(p,(str,bytes,os.PathLike))or Path(p)!=OUT):audit["source_write"]+=1;raise AssertionError("no source mutation")
sys.addaudithook(guard)
def module(p,n):
 raw=read(p);ast.parse(raw,filename=str(p));m=types.ModuleType(n);m.__file__=str(p);exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
v1=module(q1/"project.py","frozen_failed_v1");v2=module(q2/"project.py","frozen_corrected_v2")
a=dict(v1.CONFIG);b=dict(v2.CONFIG)
for k in("planned_namespace","planned_output"):a.pop(k);b.pop(k)
need(a==b,"original config unchanged except isolated Q/O")
parent=read(q1/"origin/common0433.hepta");atoms={n:read(q1/n)for n in v1.CONFIG["frozen"]if n.startswith(("before/","after/","added/"))};need(len(atoms)==53,"whole53 HIA atoms")
failure=None
try:v1.compose_static(parent,atoms)
except ValueError as e:
 need(str(e)=="only11 complete common bodies changed","exact original predicate")
 failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
need(failure is not None,"must reproduce exact v1 failure")
candidate,static=v2.compose_static(parent,atoms)
need(pin(candidate)=={k:new["candidate"][k]for k in("bytes","sha256","git_blob_sha1")}and len(candidate)==4991576,"entire exact candidate")
need(static["complete_parent_inverse"]and static["complete_leaf1505_inverse"]and static["complete_where1512_inverse"],"all3 entire inverses")
need((static["functions"],static["unchanged_parent_functions"],len(static["changed_parent_functions"]),len(static["added_functions"]))==(1524,1482,11,31),"all complete function counts")
old_functions=v2.functions(parent);new_functions=v2.functions(candidate)
actual_order=[n for n in old_functions if old_functions[n]!=new_functions[n]];expected_order=[n for n in old_functions if n in v2.CONFIG["changed"]]
need(actual_order==expected_order and len(v2.CONFIG["changed"])==len(set(v2.CONFIG["changed"]))==11 and set(v2.CONFIG["changed"])<=set(old_functions)and set(actual_order)==set(v2.CONFIG["changed"]),"strict unique names and parent order")
calls=[]
captured,previous,capture,parent_proof,parent_actual=v2._collect()
need(len(captured)==96 and parent_actual["job_id"]=="1a2717f5f5d-10ced-15233","actual _collect all96 and full original parent evidence")
calls.append(dict(name="_collect",files=len(captured),bytes=sum(map(len,captured.values())),parent_job=parent_actual["job_id"]))
inputs=v2.verify_inputs();need(inputs==captured,"actual whole verify_inputs");calls.append(dict(name="verify_inputs",files=len(inputs),bytes=sum(map(len,inputs.values()))))
composed,proof=v2.compose();need(composed==candidate and proof["parent_proof"]==parent_proof and proof["parent_actual_SOURCE"]==parent_actual,"actual full compose");calls.append(dict(name="compose",candidate=pin(composed),inputs=len(proof["inputs"])))
verified=v2.verify_source(candidate);need(verified==proof,"actual verify_source whole proof equality");calls.append(dict(name="verify_source",full_proof_equal=True,inputs=len(verified["inputs"])))
restored=v2.recover_parent(candidate);need(restored==parent,"actual complete recover_parent");calls.append(dict(name="recover_parent",parent=pin(restored)))
need(census(q1)==before1 and census(q2)==before2,"all192 source bytes and metadata unchanged")
need(all(x==0 for x in audit.values()),"no prohibited execution or writes")
result=dict(schema="heptatorch.unified1524.actual-local-v2-project-validation.v1",status="PASS_EXACT_V1_FAILURE_REPRODUCED_V2_ALL_PROJECT_ENTRYPOINTS",old_project=pin(f1["project.py"]["text"].encode()),new_project=pin(f2["project.py"]["text"].encode()),original_v1_failure=failure,declared_edit_order=v2.CONFIG["changed"],actual_parent_order=actual_order,strict_parent_projection=expected_order,candidate=pin(candidate),complete_static_proof=static,complete_project_proof=proof,actual_entrypoints=calls,source_files_per_version=96,all192_source_identities_unchanged=True,expected_remote_counts=[97,194,71],audit=audit,remote_SOURCE_executed=False,cold_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,qualification_transfer=False)
raw=(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
with OUT.open("xb")as s:s.write(raw)
print(json.dumps(dict(status=result["status"],report_path=str(OUT),report=pin(raw),original_failure=failure["message"],candidate=pin(candidate),actual_entrypoints=[x["name"]for x in calls],source_files_per_version=96,audit=audit),sort_keys=True))
