"""Prepare two explicit source namespaces and exercise the full Half47 adapters."""
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
DEST=Path("/data/heptatorch-1b03-half47-current2019-src-v4")
MATERIAL=Path("/home/qian-qi/heptatorch-1b03-half47-original-material-v1")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary source "+str(p))
 r=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
 need(expected is None or sha(r)==expected,"complete source identity "+str(p));return r
def pin(path):
 r=read(path);return dict(bytes=len(r),sha256=sha(r),mode=stat.S_IMODE(Path(path).stat().st_mode))
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path)==raw,"whole exact staged copy")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin)
need(set(P)=={"schema","package","original_additions","historical_profile","self_source"}and P["schema"]=="heptatorch.half47.current2019.explicit-stage.v4","exact stage request")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"complete original predicates enabled")
base_raw=read(BASE/"source-stage.json","855428061afb3d050baa1b958331010f3434770a2a084124934503cd363297da");base=json.loads(base_raw)
need(base["source_files"]==len(base["files"])==542,"complete frozen cohort source")
estimated=2*(sum(v["bytes"]for v in base["files"].values())+
 sum(v["bytes"]for v in P["original_additions"].values())+2_000_000)+sum(v["bytes"]for v in P["package"].values())
free=os.statvfs(DEST.parent).f_bavail*os.statvfs(DEST.parent).f_frsize
need(free>=10*(1<<30)+estimated,"10GiB reserve plus full two-copy source budget")
need(not DEST.exists(),"fresh source-only namespace");DEST.mkdir()
repo=DEST/"repository";history=DEST/"historical800"/"repository"
write(DEST/"stage.py",P["self_source"].encode());dump(DEST/"stage-request.json",P)
for name,row in base["files"].items():
 need(pin(BASE/"repository"/name)==row,"every original source full bytes/mode")
 raw=read(BASE/"repository"/name,row["sha256"])
 write(repo/name,raw,row["mode"])
 if name=="tools/current_runtime/qualification.py":
  raw=P["historical_profile"]["text"].encode();need(sha(raw)==P["historical_profile"]["sha256"]=="f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6","exact historical admission code")
 write(history/name,raw,row["mode"])
for name,row in P["original_additions"].items():
 need(name not in base["files"],"restore only genuinely absent original files")
 raw=row["text"].encode();need(sha(raw)==row["sha256"]and len(raw)==row["bytes"],"full restored original source")
 for root in(repo,history):write(root/name,raw)
for name,row in P["package"].items():
 need(name.startswith(("tests/common2019_half_fixture_v4/","tests/common2019_dtype_fixture_adapter_v1/","tests/common2019_dtype_fixture_adapter_v2/","tests/common2019_half_native_v1/"))and name not in base["files"],"new owned source namespace")
 raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete adapted source")
 write(repo/name,raw)
for name in("current-half47-source","current-half47-reference"):
 for filename in("manifest.json","complete.tar.xz"):
  path=MATERIAL/"repository/validation"/name/filename
  row=pin(path);raw=read(path,row["sha256"])
  for root in(repo,history):write(root/"validation"/name/filename,raw,row["mode"])
context=dict(schema="heptatorch.current2019.dtype-fixture.context.v1",historical_repository=str(history),
             build_directory=str(BUILD),build_sha256="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae")
dump(repo/"tests/common2019_dtype_fixture_adapter_v1/context.json",context)
derive=load(repo/"tests/common2019_half_fixture_v4/derive.py","half47_complete_source_deriver")
inverses={}
for original,target,fn in(("current_runtime_half_fixtures.py","run.py",derive.derive_wrapper),
                          ("current_runtime_half_readback.py","readback.py",derive.derive_readback)):
 raw,proof=fn(read(repo/"tests"/original))
 write(repo/"tests/common2019_half_fixture_v4"/target,raw)
 dump(DEST/(target+"-inverse.json"),proof);inverses[target]=proof
for root in(repo,history):
 for path in root.rglob("*.py"):ast.parse(read(path),filename=str(path))
files={str(p.relative_to(repo)):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()}
historical_files={str(p.relative_to(history)):pin(p)for p in sorted(history.rglob("*"))if p.is_file()}
stage=dict(schema="heptatorch.half47.current2019.source-stage.v1",status="PREPARED_NOT_ADMITTED",
 repository=str(repo),historical_repository=str(history),files=files,historical_files=historical_files,
 source_files=len(files),historical_source_files=len(historical_files),base_source_sha256=sha(base_raw),
 original_source_files=542,restored_original_files=len(P["original_additions"]),
 original_Half47_native_denominator=47,original_input_values=908216,shared_fresh_reference_cases=4066,
 whole_original_wrapper_and_readback_inverses=inverses,source_capacity=dict(free_before=free,estimated_copy_bytes=estimated,reserve=10*(1<<30)),
 native_executed=False,Torch_executed=False,build_admission_executed=False,runtime_qualified=False)
dump(DEST/"source-stage.json",stage)
result=dict(schema="heptatorch.half47.current2019.adapter-preflight.v1",status="RUNNING",failures=[])
try:
 wrapper=load(repo/"tests/common2019_half_fixture_v4/run.py","half47_current2019_complete_transport")
 kwargs={family:dict(root=REFERENCE/family/"reference",execution=REFERENCE/family/"reference-execution")
         for family in("half_mul","half_neg","half_addsub","half_div")}
 bridge=wrapper.current_bridge(repo,MATERIAL/"original-source",**kwargs)
 with bridge.original_modules()as(originals,old_run,startup):
  inputs=originals["common"].Inputs();adapter=bridge.Adapter(originals,old_run,startup)
  result["original_reader_manifest"]=adapter.bind_package(inputs)
  result["source_admission"]=adapter.candidate_admission(repo,inputs)
  result["complete_current_cold_admission"]=adapter.cold_admission(BUILD,wrapper.CURRENT_IMAGE,context["build_sha256"],repo,inputs)
  owner=adapter.make_owner(repo,wrapper.CURRENT_IMAGE,inputs)
  need(owner.SOURCE==wrapper.CURRENT_SOURCE and owner.IMAGE==wrapper.CURRENT_IMAGE,"actual complete Owner namespace")
  plan=adapter.groups(repo,inputs);compare,proof=adapter.comparisons(repo,inputs)
  need(len(plan)==26,"all26 original numeric groups")
  reference=old_run.Reference(MATERIAL/"original-reference/report.json",wrapper.REFERENCE,inputs,plan,bridge.PRODUCER_MANIFEST,proof)
  need(len(reference.data["groups"])==26 and len(reference.data["boundary_cases"])==16
       and len(reference.data["allocation_recovery"])==4,"complete47 frozen denominator and reference")
  main=adapter.current_main();need(callable(main),"complete actual47 main is composed")
  inputs.unchanged()
  result.update(status="PASS_SOURCE_ADAPTER_AND_COMPLETE_COLD_PREFLIGHT_NOT_NATIVE",source_files=len(files),
   historical_source_files=len(historical_files),original_numeric_groups=26,
   original_boundary_cases=16,original_entry_sessions=1,original_allocation_sessions=4,
   original_native_sessions=47,whole_owner_count_guards_only=True,
   actual2019_FE=adapter.half_addsub_successor.proof["actual2019_FE_application"],
   historical_reference_missing_argv_python_terminal_fields_remain_false=True,
   native_executed=False,Torch_executed=False,current_cold_admission_executed=True,
   original_inputs=inputs.rows)
except BaseException as e:
 result.update(status="FAIL_SOURCE_ADAPTER_PREFLIGHT",failures=[dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())])
finally:
 for root,expected in((repo,files),(history,historical_files)):
  need({str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}==set(expected),"whole source population unchanged")
  for name,row in expected.items():need(pin(root/name)==row,"whole staged input unchanged")
 need(read(BASE/"source-stage.json")==base_raw,"reference producer unchanged")
 dump(DEST/"adapter-preflight.json",result)
print(json.dumps(dict(status=result["status"],stage=pin(DEST/"source-stage.json"),preflight=pin(DEST/"adapter-preflight.json"),
 source_files=len(files),historical_source_files=len(historical_files),failures=result["failures"]),sort_keys=True),flush=True)
raise SystemExit(0 if result["status"]=="PASS_SOURCE_ADAPTER_AND_COMPLETE_COLD_PREFLIGHT_NOT_NATIVE"else 1)
