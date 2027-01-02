"""Install and read-only admit fixed noargument clone44; never launch Torch or native."""
import ast,base64,copy,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole isolated create");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole readback")
def bind(p,w=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular input")
 keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns");physical=[str(getattr(s,k))for k in keys];h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(s.st_size).encode()+b"\0")
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b);g.update(b)
 need(physical==[str(getattr(p.lstat(),k))for k in keys],"stable complete input");v=dict(bytes=s.st_size,sha256=h.hexdigest(),git_blob_sha=g.hexdigest())
 if w is not None:need(v==w,"whole pin "+str(p))
 return dict(path=str(p),content=v,physical_decimal_strings=physical)
def eq(a,b):
 if type(a)is not type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys()and all(eq(a[k],b[k])for k in a)
 if isinstance(a,list):return len(a)==len(b)and all(eq(x,y)for x,y in zip(a,b))
 return a==b
def bodies(raw):
 ls=raw.splitlines(keepends=True);return{n.name:"".join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(max(0,19-os.nice(0)))
 def expired(*a):raise TimeoutError("original15 preflight wall")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,15)
 raw=zlib.decompress(base64.b64decode(sys.stdin.buffer.read(),validate=True));b=json.loads(raw);o=Path(b["output"]);o.mkdir(parents=True,exist_ok=False)
 put(o/"PREPARATION_INPUTS.json",raw);put(o/"PREPARE_ONLY.py",b["preparer"].encode());need(len(b["files"])==len({r["path"]for r in b["files"]})==24,"complete24 installed originals")
 installed=[]
 for r in b["files"]:
  p=Path(r["path"]);v=r["raw"].encode();need(not p.is_absolute()and".."not in p.parts and pin(v)==r["content"],"exact safe full control");put(o/p,v);installed.append(bind(o/p,r["content"]))
  if p.suffix==".py":ast.parse(v)
 q=json.loads((o/"REQUEST.json").read_bytes());wi=json.loads((o/"prepared/COMPLETE_NATIVE_WORKER_INVERSE.json").read_bytes());ri=json.loads((o/"COMPLETE_REQUEST_INVERSE.json").read_bytes())
 x=wi["before"];need(pin(x.encode())==wi["before_pin"]and pin(wi["after"].encode())==wi["after_pin"],"worker full pins")
 for e in wi["edits"]:need(x.count(e["before"])==1,"unique identity edit");x=x.replace(e["before"],e["after"],1)
 need(x==wi["after"]==(o/"prepared/CHECK_CLONE44.py").read_text(),"full worker forward")
 for e in reversed(wi["edits"]):need(x.count(e["after"])==1,"unique identity inverse");x=x.replace(e["after"],e["before"],1)
 need(x==wi["before"]==(o/"prepared/NOARG_REFERENCE_WORKER.py").read_text(),"full worker reverse")
 bn=bodies(wi["before"]);an=bodies(wi["after"]);names=("load","site_audit","snapshot","caught","audit_wire","run_case");need(all(bn[n]==an[n]for n in names),"all six nonmain bodies unchanged")
 old=json.loads(ri["before"]);new=json.loads(ri["after"]);need(pin(ri["before"].encode())==ri["before_pin"]and pin(ri["after"].encode())==ri["after_pin"],"request original pins");x=copy.deepcopy(old)
 def change(d,p,a,z):
  for k in p[:-1]:d=d[k]
  need(eq(d[p[-1]],a),"exact request field");d[p[-1]]=z
 for e in ri["edits"]:change(x,e["path"],e["before"],e["after"])
 need(eq(x,new)and eq(new,q),"whole request forward")
 for e in reversed(ri["edits"]):change(x,e["path"],e["after"],e["before"])
 need(eq(x,old),"whole request reverse")
 need(q["kind"]=="candidate-native"and q["schema"]=="heptatorch.lowprecision-clone-noarg-and-preserve.once-request.v1"and q["output"]==str(o/"run-v1/result"),"isolated new candidate scope")
 need(q["limits"]==dict(AS_bytes=2147483648,CPU_seconds=90,aggregate_cgroup_enforced=False,alarm_seconds=120,nice=19,outer_seconds=150),"unchanged original application limits")
 need(eq(old["image_binding"],q["image_binding"])and eq(old["machine"],q["machine"])and old["expected_native_sha256"]==q["expected_native_sha256"],"existing completed A834 identities unchanged")
 cm=json.loads((o/"CLIENT16_MANIFEST.json").read_bytes());src=Path(b["frozen_client"]);need(cm["schema"]=="heptatorch.client16.lowp-clone-noargument.v1"and len(cm["files"])==16 and {p.relative_to(src).as_posix()for p in src.rglob("*.py")}==set(cm["files"]),"complete frozen noarg client16")
 parent=[]
 for rel,w in cm["files"].items():
  p=src/rel;parent.append(bind(p,w));v=p.read_bytes();need(pin(v)==w,"complete exact client input");put(o/"client"/rel,v)
 need({p.relative_to(o/"client").as_posix()for p in(o/"client").rglob("*.py")}==set(cm["files"]),"new client16 population")
 before={r["path"]:bind(r["path"],r["content"])for r in q["control_inputs"]};before[str(o/"REQUEST.json")]=bind(o/"REQUEST.json")
 for rel,w in cm["files"].items():before[str(o/"client"/rel)]=bind(o/"client"/rel,w)
 br=json.loads(Path(q["image_binding"]["path"]).read_bytes());need(br["schema"]=="heptatorch.exacta8345543.native65-image-binding.v1"and br["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","actual original source native65 binding")
 need(br["runtime"]["content"]==dict(bytes=16566376,sha256="a8345543ca97ba779bb4bd0491c7f556b665f2f2691d749af9f45e06b3a70217",git_blob_sha="c729efbf52d5ddd37fb20fcd0572a0a07ccbe0d7"),"A834 source")
 need(br["image"]["content"]==dict(bytes=16560128,sha256="520c2cffb9c7c1872567754536fa6ce07e7e6a22375da36f523fbd71bc8a516b",git_blob_sha="4977e2892c031505fbabbe3e5ff57c93cc9f804c"),"A834 image")
 need(br["source_counts"]==dict(functions=4756,blocks=46102,instructions=219530,units_planned=64)and len(br["checked_inputs"])==316 and len(br["whole64_objects"])==64 and br["completed_native_processes"]==65 and br["objects_reused"]is False,"whole completed input census")
 for r in br["checked_inputs"]:
  v=bind(r["path"],r["content"]);need([int(z)for z in v["physical_decimal_strings"]]==r["physical"],"same exact bound physical source");before[r["path"]]=v
 m=json.loads(Path(q["machine"]["path"]).read_bytes());need(m["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and m["native"]["sha256"]==q["expected_native_sha256"]and m["imported_call_occurrences"]==28348 and m["all64_machine_frames_decoded"]is True,"same complete MACHINE64")
 plan=json.loads(Path(q["plan"]["path"]).read_bytes());ref=json.loads(Path(q["reference"]["path"]).read_bytes());term=json.loads((o/"reference-originals/TERMINAL.json").read_bytes())
 need(plan["cohort"]==q["cohort"]==dict(cases=44,stages=132)and plan["cohort_name"]==q["cohort_name"]==ref["cohort"],"same fixed noarg44 plan")
 need(ref["status"]=="PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT"and ref["completed_cases"]==ref["passed_cases"]==44 and ref["completed_stages"]==132,"full actual reference")
 need(term["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and term["exit_code"]==0 and term["stdout_EOF"]and term["stderr_EOF"]and term["cleanup_complete"]and term["worker_report"]==pin(Path(q["reference"]["path"]).read_bytes()),"strict original reference termination")
 need(ref["input_bindings_before"]==ref["input_bindings_after"]and ref["site_before"]==ref["site_after"]and ref["site_before"]["files"]==15400 and ref["site_before"]["bytes"]==794430212,"complete original double site audit")
 for spec,row in zip(plan["cases"],ref["cases"]):need(eq(spec,row["spec"])and len(row["stages"])==3 and row["status"]=="PASS_COMPLETE_REFERENCE_CASE","all44 exact specifications and132 observations")
 after={p:bind(p,v["content"])for p,v in before.items()};need(before==after and parent==[bind(v["path"],v["content"])for v in parent],"all original/new inputs unchanged")
 elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,"original preflight bounds")
 report=dict(schema="heptatorch.noarg-clone44.A834.preparation.v1",status="PASS_COMPLETE_NOARG44_A834_PREPARATION_AND_READONLY_PREFLIGHT",CPU_seconds=used,wall_seconds=elapsed,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19),request=pin((o/"REQUEST.json").read_bytes()),worker=pin((o/"prepared/CHECK_CLONE44.py").read_bytes()),files=installed,input_bindings_before=before,input_bindings_after=after,parent_client_bindings=parent,client16=cm["files"],worker_identity_edits=len(wi["edits"]),unchanged_nonmain_functions=list(names),request_edits=len(ri["edits"]),whole_forward_reverse_equal=True,reference_cases=44,reference_stages=132,source_inputs=316,objects=64,native_executed=False,Torch_executed=False,source_VM_executed=False)
 put(o/"PREPARATION_REPORT.json",enc(report));signal.setitimer(signal.ITIMER_REAL,0);print(json.dumps({k:report[k]for k in("status","CPU_seconds","wall_seconds","maxrss_KiB","request","worker","source_inputs")}),flush=True)
if __name__=="__main__":main()
