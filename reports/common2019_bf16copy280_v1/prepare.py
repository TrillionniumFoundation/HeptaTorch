import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-src-v3")
ROOT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-src-v1")
REPO=ROOT/"repository"
SOURCE=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),str(p)
 assert expected is None or sha(b)==expected,str(p);return b
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))
def dump(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
raw_payload=read(sys.argv[1],sys.argv[2]);payload=json.loads(raw_payload)
space=os.statvfs(ROOT.parent);assert space.f_bavail*space.f_frsize>=10*(1<<30)
os.umask(0o022);ROOT.mkdir(exist_ok=False);REPO.mkdir()
(ROOT/"prepare.py").write_bytes(read(Path(__file__)));(ROOT/"prepare-inputs.json").write_bytes(raw_payload)
stage_raw=read(BASE/"derivation.json","f574f848caab0981bf2e47422b44e2698072038e031175c1da24e570a270e715");stage=json.loads(stage_raw)
assert len(stage["files"])==stage["source_files"]==502
files={}
for name,row in stage["files"].items():
 p=BASE/"repository"/name;b=read(p);assert pin(p)==row
 q=REPO/name;q.parent.mkdir(parents=True,exist_ok=True);q.open("xb").write(b);q.chmod(row["mode"]);files[name]=pin(q)
originals={};changed=[];added=[]
expected={"tests/"+d+"/"+n for d,names in{
 "bf16_copy":("__init__.py","cases.py","reference.py","run.py"),
 "numeric_predicates":("__init__.py","cases.py","native.py","reference.py","run.py"),
 "half_logical":("__init__.py","native.py","reference.py","run.py")}.items()for n in names}
assert set(payload["original_files"])==expected
for name,row in payload["original_files"].items():
 b=row["content"].encode();blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
 assert blob==row["git_blob_sha1"]and row["commit"]=="3bc597535a2ae28accddfaa514e4490d0933196a",name
 ast.parse(b)
 p=REPO/name
 if name in files:
  if read(p)!=b:changed.append(name)
 else:added.append(name)
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
 originals[name]=dict(git_commit=row["commit"],git_blob_sha1=blob,**pin(p));files[name]=pin(p)
 assert read(p)==b
assert read(REPO/"tools/current_runtime/qualification.py","566dddd2c038a5228df44a034211c61a59012a8094dd091e03c3a298f43ed640")
assert read(REPO/"compatibility/pytorch-reference-requirements.txt","cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89")
helper=REPO/"tests/common2019_sum_f32_v1/source_binding.py"
raw_helper=read(helper,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
spec=importlib.util.spec_from_file_location("bf16copy280_full2019_to800",helper);m=importlib.util.module_from_spec(spec)
exec(compile(raw_helper,str(helper),"exec",dont_inherit=True,optimize=0),m.__dict__)
actual=read(SOURCE,"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
restored,proof=m.restore_canonical(actual,read);dump(ROOT/"complete-source-inverse.json",proof)
spec=importlib.util.spec_from_file_location("bf16copy280_original_cases",REPO/"tests/bf16_copy/cases.py");cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
assert len(cases.INPUTS)==70 and len(cases.CASES)==280
for name,row in files.items():assert pin(REPO/name)==row
for name,row in stage["files"].items():assert pin(BASE/"repository"/name)==row
assert read(BASE/"derivation.json")==stage_raw
report=dict(schema="heptatorch.bf16copy280.common2019.source-preparation.v1",status="PASS_COMPLETE_ORIGINAL_BF16COPY280_SOURCE_PREPARATION",
 inherited_stage=pin(BASE/"derivation.json"),inherited_source_files=502,source_files=len(files),files=files,
 original_commit="3bc597535a2ae28accddfaa514e4490d0933196a",original_files=originals,
 original_dependencies_restored_from_exact_Git_bytes=changed,original_files_added=added,
 whole_original_bf16_runner_reference_cases_unchanged=True,all_original_dependency_bodies_unchanged=True,
 source_admission=pin(REPO/"tools/current_runtime/qualification.py"),complete_current2019_to800_inverse=pin(ROOT/"complete-source-inverse.json"),
 actual_source_sha256=sha(actual),restored_canonical_sha256=sha(restored),
 cases=280,literal_input_recipes=70,case_sha256=cases.CASE_SHA256,
 numerical_or_Owner_predicates_modified=False,invalid_opcode_fixture_modified=False,
 inherited_stage_bytes_and_modes_unchanged=True,full_source_bytes_and_modes_rechecked=True,
 native_executed=False,Torch_executed=False,installed_snapshot_pending=True,complete_pytorch_rewrite=False)
dump(ROOT/"derivation.json",report)
print(json.dumps(dict(status=report["status"],source_files=len(files),original_files=len(originals),restored_dependencies=changed,added=added,derivation=pin(ROOT/"derivation.json"),source_inverse=pin(ROOT/"complete-source-inverse.json")),sort_keys=True),flush=True)
