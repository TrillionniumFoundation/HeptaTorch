"""Only complete source/AST/factory preflight; does not execute any HIA call."""
import ast,hashlib,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
qraw=Path(sys.argv[1]).read_bytes();q=json.loads(qraw);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
r=dict(schema="r47.f32-view-model.factory-preflight.v1",status="RUNNING",inputs=pin(qraw),HIA_calls=0);exitcode=1
try:
 inputs={}
 for key,e in q.items():
  if isinstance(e,dict)and set(("path","bytes","sha256"))<=e.keys():
   raw=Path(e["path"]).read_bytes();need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"whole "+key);inputs[key]=raw
 source=inputs["controller"];ast.parse(source);compiled=compile(source,q["controller"]["path"],"exec")
 m=types.ModuleType("view_model_preflight");m.__file__=q["controller"]["path"];exec(compiled,m.__dict__)
 F=m.whole_functions(inputs["runtime"].decode());C=json.loads(inputs["contracts"])
 VM,inverse=m.make_vm(inputs["vm"],inputs["owner_adapter"],C,F)
 need(len(F)==4460 and callable(VM),"complete namespace and factory")
 r.update(status="PASS_STATIC_AST_AND_COMPLETE_FACTORY",functions=len(F),VM_projection=pin(m.enc(inverse)),canonical_primitive_names=inverse["canonical_getw_names"],whole_input_count=len(inputs))
except BaseException as e:r.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
else:exitcode=0
r.update(exit_code=exitcode,wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,budget=dict(cpu_seconds=10,as_bytes=2147483648,alarm_seconds=60))
body=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with(out/"REPORT.json").open("xb")as f:f.write(body);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status=r["status"],report=dict(path=str(out/"REPORT.json"),**pin(body)),exit_code=exitcode),sort_keys=True),flush=True)
sys.exit(exitcode)
