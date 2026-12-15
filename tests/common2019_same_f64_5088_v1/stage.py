"""Materialize immutable original5088 plus explicit current2019 admission."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-src-v2")
DEST=Path("/home/qian-qi/heptatorch-1b03-samef64-current2019-src-v4")
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),str(p))
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input "+str(p))
 need(expected is None or sha(raw)==expected,"whole SHA "+str(p));return raw
def identity(p):
 raw=read(p);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(p).stat().st_mode))
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True);need(not p.exists(),"new source path "+str(p));p.write_bytes(raw);p.chmod(mode)
def dump(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated source derivation")
request=json.load(sys.stdin);need(set(request)=={"schema","originals","package","context","self_source"},"exact source request fields")
need(request["schema"]=="heptatorch.same-f645088.source-staging-request.v1","source staging schema")
space=os.statvfs(DEST.parent);need(space.f_bavail*space.f_frsize>=10*(1<<30),"at least10GiB output filesystem space")
need(not DEST.exists(),"fresh independent source staging");DEST.mkdir()
write(DEST/"stage.py",request["self_source"].encode());dump(DEST/"source-request.json",request)
baseline_raw=read(BASE/"derivation.json","ac657c946ba3575f1e1e622f34dd2484626ba6594230e3ab9afe91cc6b393424")
baseline=json.loads(baseline_raw);need(baseline["source_files"]==len(baseline["files"])==494,"all494 actual prior stage files")
repo=DEST/"repository";originals=request["originals"];package=request["package"]
base_pins={}
for name,pin in baseline["files"].items():
 path=BASE/"repository"/name;need(identity(path)==pin,"unchanged complete baseline file "+name)
 base_pins[name]=pin
 # Declared overlays replace only their private-copy paths.
 if name not in originals and name not in package:write(repo/name,read(path,pin["sha256"]),pin["mode"])
for name,item in sorted(originals.items()):
 need(item["git_ref"]=="3bc597535a2ae28accddfaa514e4490d0933196a","fixed original Git object")
 raw=item["text"].encode();need(len(raw)==item["bytes"] and sha(raw)==item["sha256"],"whole frozen original "+name)
 need(hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==item["git_blob"],"whole exact original Git blob")
 write(repo/name,raw,item["mode"])
for name,item in sorted(package.items()):
 raw=item["text"].encode();need(sha(raw)==item["sha256"] and len(raw)==item["bytes"],"complete new reader source "+name)
 write(repo/name,raw,item["mode"])
context_path=repo/"tests/common2019_same_f64_5088_v1/context.json"
dump(context_path,request["context"])
derive=module(repo/"tests/common2019_same_f64_5088_v1/derive.py","samef64_declared_source_derivation")
original=read(repo/"tests/same_f64_arithmetic/run.py",originals["tests/same_f64_arithmetic/run.py"]["sha256"])
write(DEST/"original-run.py",original)
derived,inverse=derive.derive_run(original)
(repo/"tests/same_f64_arithmetic/run.py").write_bytes(derived)
dump(DEST/"run-inverse.json",inverse)
for path in sorted(repo.rglob("*.py")):ast.parse(read(path),filename=str(path))
binding=module(repo/"tests/common2019_same_f64_5088_v1/source_binding.py","samef64_current_source_only_preflight")
source=read(Path(request["context"]["build_directory"])/"runtime.hepta",binding.SOURCE)
historical,source_proof=binding.restore(source,read);dump(DEST/"source-proof.json",source_proof)
runner=module(repo/"tests/same_f64_arithmetic/run.py","samef64_original_source_only_preflight")
class Inputs:
 def bind(self,path,expected=None):return read(path,expected)
prior=runner.historical_source_inverse({"source_sha256":binding.BASELINE},Inputs())
dump(DEST/"historical-source-proof.json",prior)
need(runner.CASE_COUNT==len(runner.CASES)==5088 and runner.ORIGINAL_CASE_COUNT==3288,"complete original5088 and original3288 prefix")
need(runner.CASE_SHA256=="7762043b2bc5581cf4f72172290c95f38b25da62e807ca4b018eb8010a6a1f6c","all complete literal cases")
need(runner.ORIGINAL_CASE_SHA256=="1d43f6550bb1b732004c77798caa593cde30a7b4234e63fd70cc725a8fe233c4","exact original3288 prefix")
for name,pin in base_pins.items():need(identity(BASE/"repository"/name)==pin,"original baseline untouched")
need(read(BASE/"derivation.json")==baseline_raw,"original baseline report untouched")
files={str(p.relative_to(repo)):identity(p) for p in sorted(repo.rglob("*")) if p.is_file()}
report=dict(schema="heptatorch.same-f645088.current2019.source-stage.v1",
 status="PREPARED_ORIGINAL5088_COMMON2019_NOT_RUN",repository=str(repo),source_files=len(files),files=files,
 original_source_git_ref="3bc597535a2ae28accddfaa514e4490d0933196a",
 original_source_files={name:{k:v for k,v in row.items() if k!="text"} for name,row in originals.items()},
 original_run=identity(DEST/"original-run.py"),run_inverse=identity(DEST/"run-inverse.json"),
 source_relation=identity(DEST/"source-proof.json"),historical_source_relation=identity(DEST/"historical-source-proof.json"),
 baseline_manifest=identity(BASE/"derivation.json"),baseline_original494_files_unchanged=True,
 extra_source_domain_correction=dict(Saved_kind=5,Saved_byte_offset_word=5,Tensor_kind=1,Tensor_byte_offset_word=4,original_numerical_Owner_predicates_changed=False),
 prior_source_preflight_failure=dict(job_id="1a27a7a6186-10ced-1de72",exit_code=1,native_executed=False,reason="inherited command checker expected leaky unary; actual2019 uses ELU unary"),
 prior_launch=dict(job_id="1a27a78eb1a-10ced-1de5c",state="retired_unobserved",historical_execution_outcome="unknown",future_original_launch_fenced=True),
 original_cases=5088,original_prefix_cases=3288,appended_cases=1800,original_protocol_controls=88,
 original_genuine_allocation_recoveries=4,original_case_sha256=runner.CASE_SHA256,
 original_300_second_fresh_reference_budget_unchanged=True,original_main_qualify_Owner_and_numeric_predicates_retained=True,
 native_executed=False,Torch_executed=False,original_two_numeric_failures_relabelled=False)
dump(DEST/"derivation.json",report)
print(json.dumps(dict(status=report["status"],source_files=len(files),original_cases=5088,
 derivation=identity(DEST/"derivation.json"),source_relation=identity(DEST/"source-proof.json"),
 whole_original_run_inverse_exact=inverse["entire_original_run_inverse_exact"])),flush=True)
