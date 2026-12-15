import difflib,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
out=Path("/home/qian-qi/heptatorch-1b03-forward462-core-probe-v2");out.mkdir(exist_ok=False);os.umask(0o077)
(out/"reader.py").write_text(sys.argv[1])
authority=json.load(sys.stdin)
(out/"failed-first-probe-authority.json").write_text(json.dumps(authority,sort_keys=True,indent=2)+"\n")
state=json.loads(authority["status"]);assert state["state"]=="failed"and state["exit_code"]==1
repo=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-src-v3/repository")
facts={}
def bind(p,wanted=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
 assert wanted is None or h==wanted
 facts[str(p)]=dict(bytes=len(raw),sha256=h,mode=stat.S_IMODE(s.st_mode));return raw
def module(p,n,wanted):
 raw=bind(p,wanted);spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
source=bind(Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta"),"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
relation=module(repo/"tests/common2019_numeric485_v1/source_binding.py","full_forward_source_relation","de76c028f838ac70f2d8068986f17cada9636e8c535c2dd0086a8b59cf6220cd")
original,proof=relation.restore(source,bind)
parser=module(repo/"tests/common2019_sum_f32_v1/source_binding.py","full_original_core_parser","650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
_,before=parser.functions(original,800);_,after=parser.functions(source,2019)
names=("matmul","softmax","matmul_forward_index","matmul_forward_point","softmax_forward_group","matmul_output_version","matmul_index","matmul_point","softmax_group","backward","bind_alias","record")
rows={n:dict(original_sha256=hashlib.sha256(before[n]).hexdigest(),current_sha256=hashlib.sha256(after[n]).hexdigest(),unchanged=before[n]==after[n])for n in names}
changed={n for n,r in rows.items()if not r["unchanged"]}
assert changed=={"softmax","softmax_forward_group","softmax_group"},changed
for n in names:
 (out/(n+"-original.hepta")).write_bytes(before[n]);(out/(n+"-current.hepta")).write_bytes(after[n])
 if n in changed:
  delta="".join(difflib.unified_diff(before[n].decode().splitlines(keepends=True),after[n].decode().splitlines(keepends=True),fromfile=n+"-original.hepta",tofile=n+"-current.hepta"))
  (out/(n+"-full.diff")).write_text(delta)
(out/"softmax-function-names.json").write_text(json.dumps([n for n in after if "softmax"in n],sort_keys=True,indent=2)+"\n")

for p,r in list(facts.items()):assert bind(p)==Path(p).read_bytes()and facts[p]==r
(out/"source-proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
(out/"inputs.json").write_text(json.dumps(facts,sort_keys=True,indent=2)+"\n")
report=dict(status="OBSERVED_COMPLETE_FORWARD462_CURRENT_SOFTMAX_BODY_DIFFERENCES",core=rows,changed_core_names=sorted(changed),original_core_bodies_all_unchanged=False,original_functions=800,current_functions=2019,
 source_sha256=hashlib.sha256(source).hexdigest(),restored_sha256=hashlib.sha256(original).hexdigest(),
 source_proof_sha256=hashlib.sha256((out/"source-proof.json").read_bytes()).hexdigest(),bound_inputs=len(facts),
 native_executed=False,Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
(out/"reader.py").write_text(sys.argv[1]);print(json.dumps(report,sort_keys=True))
