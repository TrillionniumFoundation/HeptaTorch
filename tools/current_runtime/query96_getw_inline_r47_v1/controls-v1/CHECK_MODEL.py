"""Bounded full-HIA component model, not a native run."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,types,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");b=f.read();z=os.fstat(f.fileno())
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable full read")
 return b
root=Path(__file__).resolve().parent;out=Path(sys.argv[1]);out.mkdir()
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=out/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback");return dict(path=str(p),**pin(b))
lock=json.loads(read(root/"LOCK.json"));mr=read(root/"MANIFEST.json");need(pin(mr)==lock["manifest"],"fixed manifest")
manifest=json.loads(mr);fixed={}
for n,p in manifest["files"].items():
 b=read(root/n);need(pin(b)==p,"whole input "+n);fixed[n]=b
 if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
S=json.loads(fixed["SPEC.json"]);T=types.ModuleType("_root_inline_transform");exec(compile(fixed["TRANSFORM.py"],str(root/"TRANSFORM.py"),"exec"),T.__dict__)
R=dict(schema="r47.query96.getter-address-inline-model-actual-result.v1",status="STARTING",limits=dict(cpu_seconds=20,address_space_bytes=536870912,alarm_seconds=60),native_executed=False,compiler_executed=False,SOURCE_executed=False,started_ns=time.time_ns())
start=time.process_time_ns()
try:
 inv=json.loads(fixed["MODEL_INVERSE.json"]);before=fixed["PARENT_MODEL.py"].decode();need(before==inv["whole_before_utf8"]and fixed["MODEL.py"].decode()==inv["whole_after_utf8"],"entire original model endpoints")
 for e in inv["exact_edits"]:
  need(pin(before.encode())==e["whole_before"]and before.count(e["before_utf8"])==1,"original model forward span");before=before.replace(e["before_utf8"],e["after_utf8"],1);need(pin(before.encode())==e["whole_after"],"complete model edit")
 need(before.encode()==fixed["MODEL.py"],"complete model forward")
 for e in reversed(inv["exact_edits"]):need(before.count(e["after_utf8"])==1,"model inverse span");before=before.replace(e["after_utf8"],e["before_utf8"],1)
 need(before.encode()==fixed["PARENT_MODEL.py"],"whole original model recovered")
 parent=read(S["parent_runtime"]["path"]);unit=read(S["parent_unit"]["path"])
 new_runtime,new_unit,relation=T.apply(parent,unit,S)
 need(read(S["parent_runtime"]["path"])==parent and read(S["parent_unit"]["path"])==unit,"original source never modified")
 R["source_relation"]=put("SOURCE_RELATION.json",relation)
 M=types.ModuleType("_root_inline_full_hia_model");exec(compile(fixed["MODEL.py"],str(root/"MODEL.py"),"exec"),M.__dict__)
 result=M.verify(S,fixed["SOURCE_MODEL.original.py"])
 need(result["status"]=="PASS_202_FULL_HIA_READ_CONTROLS"and len(result["controls"])==202 and len(result["mutation_controls"])==10,"complete declared HIA population")
 previous_raw=fixed["PREVIOUS_COMPLETE_MODEL.json"];need(pin(previous_raw)=={k:S["previous_complete_model"][k]for k in("bytes","sha256")},"complete previous202 proof identity")
 previous=json.loads(previous_raw);need(len(previous["controls"])==len(result["controls"])==202,"exact previous/current population")
 retained=("function","memory_limit","failure_phase","live_slots_decimal","pointer_decimal","outcome","whole_state","byte_read_addresses","reads","before_steps","before_calls")
 for old,current in zip(previous["controls"],result["controls"]):need({k:old[k]for k in retained}=={k:current[k]for k in retained},"all original202 before/outcome/memory/trace fields")
 R["previous202_before_and_observable_fields_equal"]=True
 R.update(status="PASS_ISOLATED_GETTER_ADDRESS_INLINE_FULL_HIA_MODEL",model=put("COMPLETE_MODEL.json",result),controls=202,negative_controls=10,all_whole_memory_returns_errors_and_ordered_byte_reads_equal=result["all_whole_memory_returns_errors_and_ordered_byte_reads_equal"])
except BaseException as e:R.update(status="FAIL_ISOLATED_GETTER_ADDRESS_INLINE_FULL_HIA_MODEL",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 R["input_files"]={n:pin(read(root/n))for n in manifest["files"]};need(R["input_files"]==manifest["files"],"all original controls unchanged")
 R["cpu_ns"]=time.process_time_ns()-start;R["finished_ns"]=time.time_ns();rp=put("REPORT.json",R)
 print(json.dumps(dict(status=R["status"],report=rp,controls=R.get("controls"),negative_controls=R.get("negative_controls")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
