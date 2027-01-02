import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.lstat();return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,expected):
 need(all(not x.is_symlink()for x in(p,*p.parents)),"all ordinary path components");before=phys(p);b=p.read_bytes();need(stat.S_ISREG(p.stat().st_mode)and phys(p)==before and pin(b)==expected,"whole bound regular file");return b,before
def create(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);need(all(not x.is_symlink()for x in(p,*p.parents)),"no symlink creation")
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write");f.flush();os.fsync(f.fileno())
 need(read(p,pin(b))[0]==b,"whole create-only readback");return dict(path=str(p),content=pin(b))
qraw=sys.stdin.buffer.read();q=json.loads(qraw);R=Path(q["root"]);P=Path(q["source"]);controls=R/"controls";O=R/"control-preflight-v1";need(not O.exists(),"new preflight identity");O.mkdir(parents=True)
report=dict(schema="heptatorch.6fa.native65-frozen-controls-create-only-preflight.v1",status="FAIL",native_executed=False,SOURCE_executed=False,VM_executed=False,files=[],inputs=[],limits=dict(CPU_seconds=10,wall_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19))
try:
 bodies={}
 for f in q["files"]:
  need("/"not in f["name"]and f["name"]not in(".",".."),"fixed control filename");b=f["text"].encode();need(pin(b)==f["content"],"frozen complete control")
  if f["name"].endswith(".py"):ast.parse(f["text"])
  path=controls/f["name"];need(not path.exists(),"create-only controller file");report["files"].append(create(path,b));bodies[f["name"]]=b
 first=json.loads(bodies["NATIVE_CONTROL_A834_TO_F8D_INVERSE.json"]);second=json.loads(bodies["NATIVE_CONTROL_F8D_TO_6FA_INVERSE.json"])
 for relation in(first,second):
  value=relation["before"]["complete_body"]
  for e in relation["edits"]:
   at=e["offset"];need(value[at:at+len(e["before"])]==e["before"],"complete forward location");value=value[:at]+e["after"]+value[at+len(e["before"]):]
  need(value==relation["after"]["complete_body"],"complete forward text equality")
  for e in reversed(relation["edits"]):
   at=e["offset"];need(value[at:at+len(e["after"])]==e["after"],"complete reverse location");value=value[:at]+e["before"]+value[at+len(e["after"]):]
  need(value==relation["before"]["complete_body"],"complete reverse text equality")
 need(pin(first["before"]["complete_body"].encode())["git_blob_sha"]==q["old_controller"]and first["after"]["complete_body"]==second["before"]["complete_body"]and second["after"]["complete_body"].encode()==bodies["RUN_NATIVE65.py"],"both complete controller generations joined")
 for name,path in(("PROFILE",P/"package/PROFILE.json"),("ENTRY",P/"ENTRY.py"),("REPORT",P/"REPORT.json")):
  b,v=read(path,q[name]);report["inputs"].append(dict(role=name,path=str(path),content=pin(b),physical_decimal_strings=v));bodies[name]=b
 profile=json.loads(bodies["PROFILE"]);source_report=json.loads(bodies["REPORT"])
 need(profile["source_counts"]==q["counts"]and profile["files"]["source82/tools/current_runtime/source/runtime.hepta"]==q["runtime"],"whole profile source identity and counts")
 need(source_report["status"]=="PASS_COMPLETE113_SOURCE_ONLY"and source_report["profile"]==q["PROFILE"]and source_report["ENTRY"]==q["ENTRY"]and source_report["runtime"]==q["runtime"]and source_report["source_imported_call_occurrences"]==q["imports"],"actual complete original SOURCE report")
 need(source_report["source"]["complete_core_bodies_matched"]==4757 and len(source_report["all64_units"])==64 and sum(x["definitions"]for x in source_report["all64_units"])==4787 and sum(x["source_imported_call_occurrences"]for x in source_report["all64_units"])==28349,"complete64 actual census")
 need(bodies["ENTRY"]==bodies["ENTRY.py"]and bodies["REPORT"]==bodies["SOURCE_REPORT.json"],"copied original source evidence")
 tree=ast.parse(bodies["RUN_NATIVE65.py"]);assign={x.targets[0].id:x.value for x in tree.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)}
 need(ast.literal_eval(assign["SOURCE"])==q["runtime"]and ast.literal_eval(assign["EXPECTED_PROFILE"])=={k:q["PROFILE"][k]for k in("bytes","sha256")}and ast.literal_eval(assign["LIMITS"])==profile["original14_limits"],"all14 limits and controller source identity")
 need(assign["PACKAGE"].args[0].value==str(P/"package")and assign["OUT"].args[0].value==str(R/"native65"),"exact new controller paths")
 req=json.loads(bodies["REQUEST_NATIVE65.json"]);need(req["args"]==["-I","-S","-B",str(controls/"RUN_NATIVE65.py")]and req["timeout_seconds"]==630 and req["memory_max_bytes"]==4294967296 and req["nice"]==0,"original native outer request")
 need(not(R/"native65").exists(),"no native output or execution")
 for x in report["inputs"]:need(read(Path(x["path"]),x["content"])[1]==x["physical_decimal_strings"],"actual original inputs unchanged")
 report["status"]="PASS_CREATE_ONLY_NATIVE65_CONTROLS_AND_EXACT_SOURCE_PREFLIGHT"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 if report["CPU_seconds"]>=10 or report["wall_seconds"]>=15:report["status"]="FAIL_ORIGINAL_PREPARATION_BOUND"
 rp=create(O/"REPORT.json",enc(report));create(O/"REQUEST.json",qraw);signal.alarm(0);print(json.dumps(dict(status=report["status"],REPORT=rp,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
