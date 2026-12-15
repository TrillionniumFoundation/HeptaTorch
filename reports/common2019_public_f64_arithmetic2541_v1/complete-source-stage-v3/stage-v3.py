"""Stage the entire frozen2541 cohort with explicit current2019 source admission."""
import ast,hashlib,importlib.util,json,os,shutil,stat,sys,traceback
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-src-v2")
DEST=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-src-v3")
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary entire source")
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(z)and len(raw)==a.st_size,"stable entire source")
 need(expected is None or sha(raw)==expected,"whole source SHA "+str(path));return raw
def identity(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode)
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"whole isolated source derivation")
request=json.load(sys.stdin);need(set(request)=={"originals","package","context","self_source"},"complete explicit source request")

new_binding=request["package"]["tests/common2019_public_f64_arithmetic2541_v1/source_binding.py"]["text"]
old_binding=request["context"]["source_binding_v2_proof"]["original_source"];restored=new_binding
for edit in reversed(request["context"]["source_binding_v2_proof"]["edits"]):
 need(restored.count(edit["after"])==edit["count"],"exact declared source admission correction");restored=restored.replace(edit["after"],edit["before"])
need(restored==old_binding and sha(old_binding.encode())=="8c7565e6681d70f3f89a5729b8947414f720e0c25ed9ebc158f33709531cfb12","whole prior source binding inverse; old failures unchanged")
need(not DEST.exists(),"new independent current2019 original2541 source path")
baseline_raw=read(BASE/"derivation.json","ac657c946ba3575f1e1e622f34dd2484626ba6594230e3ab9afe91cc6b393424")
baseline=json.loads(baseline_raw);need(baseline["source_files"]==len(baseline["files"])==494,"all494 original independent stage files")
need(shutil.disk_usage(DEST.parent).free>=8*1024**3,"8GiB minimum on actual source/output filesystem")
DEST.mkdir();write(DEST/"stage.py",request["self_source"].encode());dump(DEST/"source-request.json",request)
report=dict(schema="heptatorch.public-f642541.current2019.source-stage.v1",status="FAIL_SOURCE_PREPARATION",
 native_executed=False,Torch_executed=False,current_complete117_build_binding_executed=False)
try:
 repo=DEST/"repository";originals=request["originals"];package=request["package"]
 pip_sources={
  "build/pytorch-install.json":("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2/build/pytorch-install.json","d5c8632a047f9fd708424fa6e1052d34870a9978ab07fd7d6135ca65b736b821"),
  "build/pytorch-reference-support-install.json":("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/official-numpy-install.json","32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742")}
 overlays=set(originals)|set(package)|set(pip_sources);base_pins={}
 for name,pin in baseline["files"].items():
  path=BASE/"repository"/name;need(identity(path)==pin,"whole unchanged baseline file "+name);base_pins[name]=pin
  if name not in overlays:write(repo/name,read(path,pin["sha256"]),pin["mode"])
 original_pins={}
 for name,item in sorted(originals.items()):
  raw=item["text"].encode();need(item["git_ref"]=="3bc597535a2ae28accddfaa514e4490d0933196a"and len(raw)==item["bytes"],"whole original file")
  need(hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==item["git_blob"],"entire exact original Git blob "+name)
  if "sha256"in item:need(sha(raw)==item["sha256"],"whole fixed original SHA")
  write(repo/name,raw,item["mode"]);original_pins[name]={k:v for k,v in item.items()if k!="text"}
  original_pins[name]["sha256"]=sha(raw)
 for name,item in sorted(package.items()):
  raw=item["text"].encode();need(len(raw)==item["bytes"],"entire new source");write(repo/name,raw,item["mode"])
 pip_records={}
 for name,(path,pin)in pip_sources.items():
  raw=read(path,pin);write(repo/name,raw);pip_records[name]=dict(source=path,source_identity=identity(path),copied_identity=identity(repo/name))
 dump(repo/"tests/common2019_public_f64_arithmetic2541_v1/context.json",request["context"])
 need((repo/"compatibility/pytorch-reference-requirements.txt").is_file(),"original capture dependencies include the whole requirements file")
 derive=module(repo/"tests/common2019_public_f64_arithmetic2541_v1/derive.py","public2541_declared_source_derivation")
 original=read(repo/"tests/public_f64_arithmetic/run.py","3a3b94a106af23972dc18177bfb4ab996e0d87351a3f49412ca85ed4a53b0e3b")
 write(DEST/"original-run.py",original);derived,inverse=derive.derive_run(original)
 (repo/"tests/public_f64_arithmetic/run.py").write_bytes(derived);dump(DEST/"run-inverse.json",inverse)
 for path in sorted(repo.rglob("*.py")):ast.parse(read(path),filename=str(path))
 binding=module(repo/"tests/common2019_public_f64_arithmetic2541_v1/source_binding.py","public2541_full_current_source_preflight")
 current=read(Path(request["context"]["build_directory"])/"runtime.hepta",binding.SOURCE)
 historical,source_proof=binding.restore(current,read);dump(DEST/"source-proof.json",source_proof)
 runner=module(repo/"tests/public_f64_arithmetic/run.py","public2541_complete_original_source_preflight")
 class Inputs:
  def bind(self,path,expected=None):return read(path,expected)
 prior=runner.historical_source_inverse({"source_sha256":binding.BASELINE},Inputs());dump(DEST/"historical-source-proof.json",prior)
 need(runner.CASE_COUNT==len(runner.CASES)==2541 and runner.CASE_SHA256=="03f58c4d5ae32ccec0eb3772c6bfcf3f06e868b2bab3fc7ca1d3a196210df239","whole original literal2541 cohort")
 for name,pin in base_pins.items():need(identity(BASE/"repository"/name)==pin,"all494 original baseline files unchanged")
 need(read(BASE/"derivation.json")==baseline_raw,"original complete stage manifest unchanged")
 for name,(path,pin)in pip_sources.items():need(identity(path)==pip_records[name]["source_identity"],"actual original pip report unchanged")
 files={str(path.relative_to(repo)):identity(path)for path in sorted(repo.rglob("*"))if path.is_file()}
 report.update(status="PREPARED_ORIGINAL2541_COMMON2019_NOT_RUN",repository=str(repo),source_files=len(files),files=files,
  original_source_git_ref="3bc597535a2ae28accddfaa514e4490d0933196a",original_source_files=original_pins,
  original_run=identity(DEST/"original-run.py"),run_inverse=identity(DEST/"run-inverse.json"),
  source_relation=identity(DEST/"source-proof.json"),historical_source_relation=identity(DEST/"historical-source-proof.json"),
  baseline_manifest=identity(BASE/"derivation.json"),baseline_original494_files_unchanged=True,actual_pip_reports=pip_records,
  original_cases=2541,original_protocol_controls=82,original_genuine_allocation_recoveries=4,
  original_case_sha256=runner.CASE_SHA256,original_reference600_native3600_second_budgets_unchanged=True,
  original_main_qualify_reference_Owner_and_numeric_predicates_retained=True,
  entire_original_run_inverse_exact=True,historical_full800_775_773_771_inverse_preserved=True,
  full_actual2019_to800_source_inverse_and_forward_roundtrip=True,
  exact_unknown_control_substitution_sites=3,original_expected_unknown_status=4,unknown_opcode=65535,
  shared_private_prefix_modified=False)
except BaseException as error:report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
dump(DEST/"derivation.json",report)
print(json.dumps({"status":report["status"],"source_files":report.get("source_files"),"original_cases":2541,
 "derivation":identity(DEST/"derivation.json"),"source_relation":report.get("source_relation"),"error":report.get("error")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PREPARED_ORIGINAL2541_COMMON2019_NOT_RUN"else 1)
