"""Verify complete frozen C32 component controls and exact source copies, no component execution."""
import ast,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
started=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert pin(b)=={k:q[k]for k in("bytes","sha256")};return b
mr=Path(sys.argv[1]).read_bytes();assert pin(mr)["sha256"]==sys.argv[2];M=json.loads(mr);D=Path(M["directory"]);O=Path(M["preparation_output"]);O.mkdir(parents=True,exist_ok=False)
for n,q in M["copies"].items():
 b=read(q);p=D/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert read(dict(path=str(p),**pin(b)))==b
 else:
  with p.open("xb")as f:f.write(b);f.flush()
 assert p.read_bytes()==b
rows={};asts=[]
for n,q in M["files"].items():
 b=read(dict(path=str(D/n),**q));rows[n]=dict(path=str(D/n),**pin(b))
 if n.endswith(".py"):ast.parse(b,filename=str(D/n));asts.append(n)
Q=json.loads(read(rows["INPUTS.json"]));assert Q["controller"]==rows["APPLY_COMPONENT.py"]
for k,n in(("product","PRODUCT_INPUTS.json"),("original_component_spec","C32_SPEC_V3.original.json"),("root_to_tensor_inverse","ROOT_TO_TENSOR_INVERSE.json"),("layout","LAYOUT.json"),("owner_report","OWNER_MODEL_REPORT.original.json")):assert Q[k]==rows[n]
for g,n in(("client14","CLIENT_COMPOSITION.matching.json"),("canonical_client14","CLIENT_COMPOSITION.canonical.json")):assert Q["clients"][g]==rows[n]
C=json.loads(read(rows["CONTROLLER_BINDING_INVERSE.json"]));a=C["whole_before_utf8"];b=C["whole_after_utf8"];assert pin(a.encode())==C["before"]and pin(b.encode())==C["after"]
s=a
for e in C["edits"]:assert s.count(e["before"])==1;s=s.replace(e["before"],e["after"],1)
assert s==b and b.encode()==read(rows["APPLY_COMPONENT.py"])
for e in reversed(C["edits"]):assert s.count(e["after"])==1;s=s.replace(e["after"],e["before"],1)
assert s==a and a.encode()==read(rows["history/APPLY_COMPONENT.initial.py"])
for k in("source_index","physical_inputs"):read(Q[k])
P=json.loads(read(rows["PRODUCT_INPUTS.json"]));read(P["previous_owner_model_product"])
R=json.loads(read(rows["OWNER_MODEL_REPORT.original.json"]));read(R["proof"]["compressed"])
out=dict(schema="r47.complex32.physical64.actual-control-preparation.v1",status="PASS_FROZEN_COMPONENT_CONTROLS_AST_AND_COMPLETE_BINDING_INVERSE",files=rows,ast=asts,controller_inverse_edits=len(C["edits"]),manifest=dict(path=sys.argv[1],**pin(mr)),elapsed_seconds=time.monotonic()-started,cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=60,cgroup_claimed=False,component_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
raw=enc(out);p=O/"REPORT.json"
with p.open("xb")as f:f.write(raw)
assert p.read_bytes()==raw
print(json.dumps(dict(status=out["status"],files=len(rows),elapsed_seconds=out["elapsed_seconds"],report=dict(path=str(p),**pin(raw))),sort_keys=True),flush=True)
