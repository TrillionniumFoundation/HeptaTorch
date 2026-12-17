"""Stage an independent Half47 successor reader, leaving every earlier failure intact."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/data/heptatorch-1b03-half47-current2019-src-v4")
DEST=Path("/data/heptatorch-1b03-half47-current2019-src-v6")
BASE_SHA="2a9098b56e339ec0ffd4a4b3b93a3ada3b36ba1457cef50d0a4917f307961068"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary source "+str(p))
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
    need(expected is None or sha(raw)==expected,"complete source SHA "+str(p));return raw
def pin(path):
    raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw)
    path.chmod(mode);need(read(path)==raw,"every exact staged byte")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
    exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin)
need(set(P)=={"schema","package","self_source"}and P["schema"]=="heptatorch.half47.explicit-ten.stage.v1","exact stage request")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"full unoptimized isolated predicates")
base_raw=read(BASE/"source-stage.json",BASE_SHA);base=json.loads(base_raw)
need(base["source_files"]==len(base["files"])==578 and base["historical_source_files"]==560,"complete original current/historical copies")
estimate=sum(v["bytes"]for v in base["files"].values())+sum(v["bytes"]for v in P["package"].values())+1000000
s=os.statvfs(DEST.parent);need(s.f_bavail*s.f_frsize>=10*(1<<30)+estimate,"complete source copy plus10GiB reserve")
need(not DEST.exists(),"new immutable source namespace");DEST.mkdir();repo=DEST/"repository"
write(DEST/"stage.py",P["self_source"].encode());dump(DEST/"stage-request.json",P)
for name,row in base["files"].items():
    need(name not in P["package"]and pin(BASE/"repository"/name)==row,"no old source replacement")
    write(repo/name,read(BASE/"repository"/name,row["sha256"]),row["mode"])
need(len(P["package"])==17,"all17 standalone successor source and original witnesses")
for name,row in P["package"].items():
    need(name.startswith("tests/common2019_half47_successors_v2/"),"only new own source namespace")
    raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"all new source bytes")
    write(repo/name,raw)
for p in repo.rglob("*.py"):ast.parse(read(p),filename=str(p))
sys.path.insert(0,str(repo/"tests"))
from common2019_half47_successors_v2 import cases,owner,overlay
need(len(cases.CASES)==10 and len(cases.LABELS)==10,"complete exact ten original request slots")
controls=cases.source_contract()
need(owner.PROOF["source_inverse_exact"]and owner.PROOF["old_f64_role_unchanged"],"whole explicit two-byte Family inverse")
derive=load(repo/"tests/common2019_half47_successors_v2/derive.py","half47_ten_whole_deriver")
inverses={}
for original,target,fn in(("current_runtime_half_fixtures.py","run.py",derive.derive_wrapper),
    ("current_runtime_half_readback.py","readback.py",derive.derive_readback)):
    raw,inverse=fn(read(repo/"tests"/original))
    write(repo/"tests/common2019_half47_successors_v2"/target,raw)
    dump(DEST/(target+"-inverse.json"),inverse);inverses[target]=inverse
parse=load(repo/"tests/common2019_sum_f32_v1/source_binding.py","half47_ten_current_parser")
read(repo/"tests/common2019_sum_f32_v1/source_binding.py","650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
source=read(BUILD/"runtime.hepta","0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
_,functions=parse.functions(source,2019)
kernels=("to_command","shape_previous_to_command","to_strided_view","rng_strided_view",
         "public_f64_empty_strided_view","to_view_root_retain","native_half_sqrt",
         "detach","data_alias","scalar_previous_data_alias","bind_alias","descriptor")
need(sha(functions["detach"])=="2eb1066aeb5d80662528c227afabb51e0de14ec65a65d27b44905bd128a58406"
    and sha(functions["data_alias"])=="baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad"
    and sha(functions["scalar_previous_data_alias"])=="c9ae84496c651a98c4c9e4b31e2495658c262e294d12213201a7beec9f823d53",
    "exact actual existing detach and independent-Version data implementation")
source_scope=dict(actual_source_sha256=sha(source),actual_functions=2019,
    exact_current_bodies={name:dict(bytes=len(functions[name]),sha256=sha(functions[name]))for name in kernels},
    current_two_byte_view_constructor_is_explicit_extension=True,
    old_rng69_refusal_remains=True,full_original47_ancestor_proof_retained_in_base=True,
    all117_current_build_and_entire_ancestry_rebinding_required_by_execution=True,
    no_universal_source_equivalence_or_runtime_qualification_claim=True)
dump(DEST/"ten-source-scope.json",source_scope)
history=Path(base["historical_repository"])
for name,row in base["historical_files"].items():need(pin(history/name)==row,"all original historical witness files unchanged")
for name,row in base["files"].items():need(pin(BASE/"repository"/name)==row,"all earlier current producer source unchanged")
need(read(BASE/"source-stage.json")==base_raw and "torch"not in sys.modules,"no previous source mutation or Torch execution")
files={str(p.relative_to(repo)):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()}
need(len(files)==597,"complete578 prior+17 new+2 derived files")
result=dict(schema="heptatorch.half47.ten-successors.current2019.source-stage.v1",
    status="PREPARED_HALF47_WITH_TEN_EXPLICIT_SUCCESSORS_NOT_RUN",repository=str(repo),
    historical_repository=str(history),historical_source_files=560,historical_files=base["historical_files"],
    files=files,source_files=597,base_stage=pin(BASE/"source-stage.json"),
    whole_original_wrapper_and_readback_inverses=inverses,original_controls=controls,
    ten_source_scope=pin(DEST/"ten-source-scope.json"),owner_role_inverse=owner.PROOF,
    original_Half47_native_denominator=47,original_input_values=908216,shared_fresh_reference_cases=4066,
    original_entry_requests=239,retained_refusals=141,prior_arithmetic_successors=88,
    explicit_sqrt_successors=2,explicit_noAD_view_successors=4,explicit_FE_view_successors=2,
    explicit_detach_successors=2,explicit_data_alias_successors=2,actual_alias_version_probes_required=4,
    native_executed=False,Torch_executed=False,full_current_cold_rebinding_required=True,runtime_qualified=False)
dump(DEST/"source-stage.json",result)
print(json.dumps(dict(status=result["status"],stage=pin(DEST/"source-stage.json"),source_files=597,
    historical_source_files=560,source_scope=result["ten_source_scope"],owner_role_inverse=owner.PROOF),sort_keys=True),flush=True)
