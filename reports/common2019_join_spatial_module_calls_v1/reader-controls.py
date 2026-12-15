import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-module-aware-closure-controls-v3");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(root/"input.json").write_bytes(raw);payload=json.loads(raw)
helper=payload["helper"].encode();(root/"source_binding.py").write_bytes(helper)
prior=root/"retired-unobserved-v1";prior.mkdir()
for name,text in payload["history"].items():(prior/name).write_text(text)
fence=json.loads(payload["history"]["fence.json"]);assert fence["future_original_launch_fenced"]and fence["original_request_must_not_be_replayed"]and fence["historical_execution_outcome"]=="unknown"
def sha(b):return hashlib.sha256(b).hexdigest()
inputs={}
def read(p,want):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 raw=p.read_bytes();z=p.lstat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert sha(raw)==want
 inputs[str(p)]=dict(bytes=len(raw),sha256=want);return raw
def module(raw,path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
p=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-src-v3/repository/tests/common2019_sum_f32_v1/source_binding.py")
parser=module(read(p,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35"),p,"closed_hia_parser")
m=module(helper,root/"source_binding.py","module_aware_closure")
src=read("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta","0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
rng=read("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
_,core=parser.functions(src,2019);_,support=parser.functions(rng,18)
def call(*targets):
 return b"".join(('  q:u64 = call() {"function":"'+name+'"}\n').encode()for name in targets)
def rejected(label,f,g,roots,message):
 try:m.closure(f,g,m.RNG_EXPORTS,roots,parser.calls)
 except ValueError as ex:
  assert message in str(ex),(label,str(ex));return dict(status="PASS_REJECTED",reason=str(ex))
 raise AssertionError(label+" accepted")
checks={}
checks["undefined_core"]=rejected("undefined core",{"probe":call("never_defined")},support,["probe"],"unresolved HIA call core/probe -> never_defined")
checks["unexported_support"]=rejected("unexported support",{"probe":call("rng_error")},support,["probe"],"unresolved HIA call core/probe -> rng_error")
bad=dict(support);bad["rng_seed"]=call("never_defined")
checks["undefined_support_local"]=rejected("undefined support",{"probe":call("rng_seed")},bad,["probe"],"unresolved HIA call rng03/rng_seed -> never_defined")
probe=dict(core);assert "probe"not in probe;probe["probe"]=call("getw","rng_next")
result=m.closure(probe,support,m.RNG_EXPORTS,["probe"],parser.calls)
assert result["edges"]["core/probe"]==["core/getw","rng03/rng_next"]
assert "core/getw"in result["bodies"]and"rng03/getw"in result["bodies"]
assert result["bodies"]["core/getw"]==sha(core["getw"])and result["bodies"]["rng03/getw"]==sha(support["getw"])
assert all(edge.startswith("rng03/")for owner,edges in result["edges"].items()if owner.startswith("rng03/")for edge in edges)
checks["same_name_local_resolution"]=dict(status="PASS_DISTINCT_MODULES",complete_graph=result)
for path,row in tuple(inputs.items()):assert read(path,row["sha256"])is not None
report=dict(status="PASS_ALL_MODULE_NAMESPACE_AND_UNRESOLVED_CALL_CONTROLS",checks=checks,helper_sha256=sha(helper),inputs=inputs,
 source_mutated=False,runtime_executed=False,Torch_executed=False,numerical_equivalence_inferred=False)
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],controls=len(checks),report_sha256=sha((root/"report.json").read_bytes()),helper_sha256=sha(helper))),flush=True)
