"""Portable exact component replay only. No physical SOURCE, compiler or native execution."""
import ast,hashlib,json,resource,signal,sys,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
root=Path(__file__).resolve().parent;c=root/"controls-v1"
lock=json.loads((c/"LOCK.json").read_bytes());mr=(c/"MANIFEST.json").read_bytes();need(pin(mr)==lock["manifest"],"control manifest")
manifest=json.loads(mr);fixed={}
for n,e in manifest["files"].items():
 p=c/n;need(not p.is_symlink()and p.stat().st_nlink==1,"ordinary control");b=p.read_bytes();need(pin(b)==e,"whole control "+n);fixed[n]=b
 if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
S=json.loads(fixed["SPEC.json"]);R=json.loads((root/"model-v1/REPORT.json").read_bytes());A=json.loads((root/"actual-v1/ACTUAL.json").read_bytes())
need(A["exit_code"]==0 and not A["timed_out"]and A["error"]is None and A["output_complete"],"original complete actual")
need(R["status"]=="PASS_ISOLATED_GETTER_ADDRESS_INLINE_FULL_HIA_MODEL"and R["input_files"]==manifest["files"],"original input identities")
proof=(root/"model-v1/COMPLETE_MODEL.json").read_bytes();need(pin(proof)=={k:R["model"][k]for k in("bytes","sha256")},"whole original model proof")
source=(root/"model-v1/SOURCE_RELATION.json").read_bytes();need(pin(source)=={k:R["source_relation"][k]for k in("bytes","sha256")},"whole original source relation")
T=types.ModuleType("_portable_inline_component");exec(compile(fixed["TRANSFORM.py"],"TRANSFORM.py","exec"),T.__dict__);T.verify_spec(S)
M=types.ModuleType("_portable_original_HIA_reader_model");exec(compile(fixed["MODEL.py"],"MODEL.py","exec"),M.__dict__)
new=M.verify(S,fixed["SOURCE_MODEL.original.py"]);need(enc(new)==proof,"entire202 and10 model result exactly reproduced")
prior=json.loads(fixed["PREVIOUS_COMPLETE_MODEL.json"])
need(len(prior["controls"])==len(new["controls"])==202,"complete prior/current population")
retained=("function","memory_limit","failure_phase","live_slots_decimal","pointer_decimal","outcome","whole_state","byte_read_addresses","reads","before_steps","before_calls")
for a,b in zip(prior["controls"],new["controls"]):need({k:a[k]for k in retained}=={k:b[k]for k in retained},"all prior202 observable and baseline fields equal")
need(new["original_VM_methods_unchanged"]and new["primitive_whitelist_unchanged"],"original executable VM")
print(json.dumps(dict(status="PASS_PORTABLE_FULL_HIA_COMPONENT_REPLAY_ONLY",controls=202,mutations=10,whole_result=pin(proof),SOURCE_executed=False,compiler_executed=False,native_executed=False,native_performance_qualified=False),sort_keys=True),flush=True)
