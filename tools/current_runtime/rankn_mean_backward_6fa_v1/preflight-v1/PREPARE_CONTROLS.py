import ast,hashlib,json,os,resource,signal,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15)
os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time()
data=json.load(sys.stdin);Q=Path(data["root"]);controls=Q/"controls";out=Q/"preflight-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 p=Path(p);a=physical(p);b=p.read_bytes();need(a==physical(p),"stable read "+str(p));v=pin(b)
 if w is not None:need(v==w,"whole exact input "+str(p))
 return b,dict(path=str(p),content=v,physical_decimal_strings=[str(x)for x in a])
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
 need(p.read_bytes()==b,"complete installed readback")
def apply(s,edits,reverse=False):
 for e in(reversed(edits)if reverse else edits):
  a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"])
  need(s.count(a)==e.get("count",1),"exact edit occurrence")
  s=s.replace(a,b)
 return s
report=dict(schema="heptatorch.mean12-on6fa.readonly-install-preflight.v1",status="FAIL",native_executed=False,Torch_executed=False,SOURCE_VM_executed=False,limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19))
Q.mkdir(parents=True,exist_ok=False);controls.mkdir();out.mkdir()
try:
 oqraw,ob=read(data["parent_request"]["path"],data["parent_request"]["content"]);oq=json.loads(oqraw)
 oldworker,ow=read(oq["worker"]["path"],oq["worker"]["content"])
 nqraw=data["request_text"].encode();nq=json.loads(nqraw)
 worker=data["worker_text"].encode()
 wi=json.loads(data["worker_inverse_text"]);qi=json.loads(data["request_inverse_text"])
 need(pin(nqraw)==data["request_content"]and pin(worker)==data["worker_content"],"frozen prepared bytes")
 need(wi["parent"]["text"].encode()==oldworker and wi["candidate"]["text"].encode()==worker,"whole worker parent/candidate")
 need(pin(oldworker)==wi["parent"]["content"]and pin(worker)==wi["candidate"]["content"],"worker inverse pins")
 need(apply(oldworker.decode(),wi["edits"])==worker.decode()and apply(worker.decode(),wi["edits"],True)==oldworker.decode(),"full worker forward reverse")
 need(len(wi["edits"])==5,"exactly five identity constants")
 need(qi["parent"]["text"].encode()==oqraw and qi["candidate"]["text"].encode()==nqraw,"whole request old/new")
 need(apply(oqraw.decode(),qi["edits"])==nqraw.decode()and apply(nqraw.decode(),qi["edits"],True)==oqraw.decode(),"whole request forward reverse")
 allowed={"SOURCE","PROFILE","COUNTS","IMPORTED_CALLS","IMAGE"}
 def remaining(t):
  tree=ast.parse(t)
  tree.body=[x for x in tree.body if not(isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id in allowed)]
  return ast.dump(tree,include_attributes=False)
 need(remaining(oldworker.decode())==remaining(worker.decode()),"all non-identity worker AST unchanged")
 def functions(t):
  lines=t.splitlines(keepends=True)
  return{x.name:"".join(lines[x.lineno-1:x.end_lineno]).encode()for x in ast.parse(t).body if isinstance(x,ast.FunctionDef)}
 need(functions(oldworker.decode())==functions(worker.decode())and len(functions(worker.decode()))==8,"all eight complete function bodies identical")
 for k in("schema","kind","cohort_name","cohort","limits","expected_worker_status","client","client_manifest","checked_inputs_count"):
  need(nq[k]==oq[k],"unchanged request contract "+k)
 for k in("plan","reference"):need(nq[k]["content"]==oq[k]["content"],"unchanged reference content")
 need(nq["cohort"]==dict(cases=12,stages=96),"original12/96")
 need(nq["limits"]==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"original application resources")
 need(len(nq["control_inputs"])==len(oq["control_inputs"])==14,"all fourteen controls")
 intended={str(controls/"CHECK_MEAN_BACKWARD_NATIVE12.py"):worker,str(Q/"REQUEST.json"):nqraw,str(controls/"WORKER_IDENTITY_INVERSE.json"):data["worker_inverse_text"].encode(),str(controls/"REQUEST_IDENTITY_INVERSE.json"):data["request_inverse_text"].encode()}
 for old,new in zip(oq["control_inputs"],nq["control_inputs"]):
  if str(new["path"]).startswith(str(controls)+"/"):
   need(old["content"]==new["content"],"copied original control bytes unchanged")
   b,_=read(old["path"],old["content"]);intended[new["path"]]=b
 for p,b in intended.items():put(Path(p),b)
 installed=[]
 for row in[dict(path=str(Q/"REQUEST.json"),content=pin(nqraw)),nq["worker"]]+nq["control_inputs"]:
  _,b=read(row["path"],row["content"]);installed.append(b)
 need(Path(nq["output"]).is_relative_to(Q)and not Path(nq["output"]).exists(),"new application output not created")
 need(not (Q/"actual-native12-v1"/"process").exists(),"new application process not launched")
 brraw,_=read(nq["image_binding"]["path"],nq["image_binding"]["content"]);br=json.loads(brraw)
 oldbrraw,_=read(oq["image_binding"]["path"],oq["image_binding"]["content"]);oldbr=json.loads(oldbrraw)
 need(br["schema"]==nq["image_binding_schema"]=="heptatorch.exact6fa66d74.native65-image-binding.v1","actual schema")
 need(br["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","actual complete binding PASS")
 need(br["original14_limits"]==oldbr["original14_limits"],"all original14 limits unchanged")
 need(br["source_counts"]==dict(blocks=46110,functions=4757,instructions=219567,units_planned=64),"source population")
 need((br["runtime"]["content"]["bytes"],br["runtime"]["content"]["sha256"])==(16569114,"6fa66d74d0e09ebe8a4850a1380e6a987b39c465424d5cd24a752ceaafe3c5a1"),"whole actual6fa source")
 need((br["profile"]["content"]["bytes"],br["profile"]["content"]["sha256"])==(94220,"cd1304b5cae02a2532be773facacafa3768f7543c57f25f5200c3e242aeaa48b"),"whole actual profile")
 need(nq["expected_image"]==dict(bytes=16560128,sha256="41fc260240ec4672765eede15b945d58f4425c7f067dc804517428b02e414b2f"),"actual image")
 need(all(br["image"]["content"][k]==v for k,v in nq["expected_image"].items()),"same image binding")
 need(br["completed_native_processes"]==65 and br["source_units"]==64 and br["objects_reused"]is False and br["native_application_execution_inherited"]is False,"new exact64+1 scope")
 need(len(br["checked_inputs"])==316 and len({r["path"]for r in br["checked_inputs"]})==316,"complete316 input population")
 native_inputs=[]
 for row in br["checked_inputs"]:
  _,got=read(row["path"],row["content"])
  need([int(x)for x in got["physical_decimal_strings"]]==row["physical"],"actual original physical input")
  native_inputs.append(got)
 pp=Path(br["profile"]["path"]);profile=json.loads(pp.read_bytes())
 paths={str(pp.parent/n)for n in profile["files"]}|{str(pp),str(pp.parent/profile["builder"]["path"]),str(pp.parent/profile["stack_inspector"]["path"])}
 need(len(paths)==113 and paths<={r["path"]for r in br["checked_inputs"]},"complete113 package")
 mb,_=read(nq["machine"]["path"],nq["machine"]["content"]);m=json.loads(mb)
 need(m["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and m["all64_machine_frames_decoded"]is True and m["imported_call_occurrences"]==28349 and m["native"]["sha256"]==nq["expected_image"]["sha256"],"actual same-image machine64")
 cr,_=read(nq["client_manifest"]["path"],nq["client_manifest"]["content"]);cm=json.loads(cr);client=Path(nq["client"])
 need(len(cm["files"])==16 and set(cm["files"])=={p.relative_to(client).as_posix()for p in(client/"heptatorch").rglob("*.py")},"whole unchanged client16 population")
 clients=[]
 for name,want in cm["files"].items():
  _,got=read(client/name,want);clients.append(got)
 pr,_=read(nq["plan"]["path"],nq["plan"]["content"]);plan=json.loads(pr)
 rr,_=read(nq["reference"]["path"],nq["reference"]["content"]);ref=json.loads(rr)
 need(ref["status"]=="PASS_COMPLETE_FIXED_TORCH_MEAN_BACKWARD_COHORT"and ref["completed_cases"]==ref["passed_cases"]==12 and ref["completed_stages"]==96,"fixed66612 complete reference")
 need(len(plan["cases"])==len(ref["cases"])==12 and plan["total_stages"]==96,"fixed full12/96")
 for spec,want in zip(plan["cases"],ref["cases"]):need(enc(spec)==enc(want["spec"])and len(want["stages"])==8,"all original spec/eight typed stages")
 for row in installed+native_inputs+clients:
  _,again=read(row["path"],row["content"]);need(again==row,"all whole installed/input identities unchanged")
 elapsed=time.monotonic()-start;used=time.process_time()-cpu
 need(elapsed<15 and used<10,"original preparation resource bounds")
 report.update(status="PASS_CREATE_ONLY_COMPLETE_CONTROL_INVERSE_AND_ALL348_INPUTS",request=pin(nqraw),worker=pin(worker),worker_identity_edits=5,request_identity_fragments=len(qi["edits"]),unchanged_functions=sorted(functions(worker.decode())),installed_controls=installed,native_inputs=native_inputs,client_inputs=clients,input_count=len(installed)+len(native_inputs)+len(clients),all113_package_inputs=True,all14_caps_equal=True,actual_machine_imports=m["imported_call_occurrences"],application_output_absent=True)
except BaseException as e:
 report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-start
rb=enc(report);put(out/"REPORT.json",rb)
print(json.dumps({k:report.get(k)for k in("status","request","worker","input_count","CPU_seconds","wall_seconds","failure")}),flush=True)
sys.exit(0 if report["status"].startswith("PASS_")else 1)
