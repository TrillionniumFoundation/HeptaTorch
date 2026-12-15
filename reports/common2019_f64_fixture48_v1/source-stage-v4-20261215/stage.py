import ast,hashlib,importlib.util,json,os,shutil,stat,sys
from pathlib import Path
p=json.loads(sys.stdin.read());assert sys.orig_argv[-1]==p["code"]
root=Path("/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v4");root.mkdir(exist_ok=False)
(root/"stage.py").write_text(p["code"])
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary independent source")
 raw=path.read_bytes();b=path.lstat();need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))and len(raw)==a.st_size,"whole stable source")
 return raw,stat.S_IMODE(a.st_mode)
def inventory(directory):
 out={}
 for path in sorted(Path(directory).rglob("*")):
  if path.is_symlink():raise ValueError("source symlink")
  if path.is_file():
   data,mode=read(path);out[str(path.relative_to(directory))]=dict(mode=mode,**identity(data))
 return out
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(shutil.disk_usage(root).free>2*1024**3,"two GiB explicit source-stage budget")
origins=[];replacements=[]
def copy_tree(origin,destination):
 origin=Path(origin).resolve(strict=True);before=inventory(origin);destination.mkdir(parents=True,exist_ok=True)
 for name,pin in before.items():
  data,mode=read(origin/name);need(identity(data)=={k:pin[k]for k in("bytes","sha256","git_blob_sha1")},"exact entire original tree input")
  put(destination/name,data,mode,origin/name)
 need(inventory(origin)==before,"whole original source tree unchanged")
 origins.append(dict(source=str(origin),target=str(destination),files=before))
def put(path,data,mode,source):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():
  prior,prior_mode=read(path)
  if prior==data and prior_mode==mode:return
  old=root/"retained-before-explicit-overlay"/path.relative_to(root)
  old.parent.mkdir(parents=True,exist_ok=True)
  if not old.exists():old.write_bytes(prior);old.chmod(prior_mode)
  replacements.append(dict(path=str(path),previous=identity(prior),previous_mode=prior_mode,replacement=identity(data),replacement_mode=mode,source=str(source),retained_before=str(old)))
  path.chmod(0o600)
 path.write_bytes(data);path.chmod(mode);need(read(path)==(data,mode),"complete staged physical copy")
repository=root/"repository";historical=root/"historical800/repository"
copy_tree("/data/heptatorch-1b03-half47-current2019-src-v4/repository",repository)
copy_tree("/data/heptatorch-1b03-half47-current2019-src-v4/historical800/repository",historical)
for family in("f64_view","numeric_predicates","half_logical"):
 copy_tree(Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2/tests")/family,repository/"tests"/family)
copy_tree("/home/qian-qi/heptatorch-1b03-public2541-current2019-src-v4/repository/tests/public_f64_arithmetic",repository/"tests/public_f64_arithmetic")
for name,row in p["fixed"].items():
 data=row["content"].encode();need(identity(data)["git_blob_sha1"]==row["git_blob_sha1"],"complete explicit published fixed source")
 put(repository/name,data,0o644,"exact fixed Git blob "+row["git_blob_sha1"])
here=repository/"tests/common2019_f64_fixture_v1"
for name,content in p["files"].items():put(here/name,content.encode(),0o644,"new independent source")
context=dict(schema="heptatorch.current2019.dtype-fixture.context.v1",historical_repository=str(historical),
 build_directory="/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native",
 build_sha256="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae")
put(repository/"tests/common2019_dtype_fixture_adapter_v1/context.json",(json.dumps(context,sort_keys=True,indent=2)+"\n").encode(),0o644,"explicit current and historical context")
spec=importlib.util.spec_from_file_location("f6448_explicit_derivation",here/"derive.py")
derive=importlib.util.module_from_spec(spec);spec.loader.exec_module(derive);proofs={}
for kind,name,old in(("neg","neg_reference.py","current_runtime_f64_neg_successor.py"),("arithmetic","arithmetic_reference.py","current_runtime_f64_arithmetic_successor.py"),("readback","readback.py","current_runtime_f64_readback.py")):
 original,_=read(repository/"tests"/old);current,proof=derive.derive(original,kind)
 put(here/name,current,0o644,"exact reversible derivation of "+old);proofs[kind]=proof
prior_root=Path("/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v1")
previous,previous_mode=read(prior_root/"repository/tests/common2019_f64_fixture_v1/adapter.py")
current,current_mode=read(Path("/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v2/repository/tests/common2019_f64_fixture_v1/adapter.py"))
need(previous.count(b"__code__is")==2 and current.replace(b"__code__ is",b"__code__is")==previous,
     "exact two lexical separators restore complete failed adapter source")
failure=root/"retained-v1-source-stage-failure";failure.mkdir()
for name,content in p["prior_failure"].items():(failure/name).write_text(content)
(failure/"adapter.py").write_bytes(previous)
save(root/"v2-lexical-source-inverse.json",dict(previous=identity(previous),current=identity(current),
 substitutions=2,whole_previous_adapter_restored=True,native_executed_by_failed_attempt=False,
 old_failed_job="1a27bde9763-10ced-1eb2a",old_failed_source_preserved=str(prior_root)))
context_prior_root=Path("/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v2")
context_prior,_=read(context_prior_root/"repository/tests/common2019_f64_fixture_v1/reference_context.py")
context_current,_=read(here/"reference_context.py");reversed_text=context_current.decode()
for change in reversed(p["context_changes"]):
 need(reversed_text.count(change["after"])==change["occurrences"],"one complete explicit reference-context inverse")
 reversed_text=reversed_text.replace(change["after"],change["before"],change["occurrences"])
need(reversed_text.encode()==context_prior,"whole failed reference-context source restored")
save(root/"v3-reference-context-inverse.json",dict(previous=identity(context_prior),current=identity(context_current),
 complete_source_edits=p["context_changes"],whole_previous_source_restored=True,
 original_reader_numerical_source_and_all_reference_predicates_changed=False,
 exact_native_only_file="tests/half_logical/run.py",native_only_file_not_claimed_as_actual_producer=True))
failure2=root/"retained-v1-reference-preflight-failure";failure2.mkdir()
for name,content in p["reference_failure"].items():(failure2/name).write_text(content)
prior_report,_=read("/home/qian-qi/heptatorch-1b03-f6448-current2019-preflight-v1/report.json")
need(len(prior_report)==77365 and sha(prior_report)=="bb4b260f07bfd02a706fc6bd4520bb57faf53fb20da6eecc17272739084f360c","complete original failed report retained")
(failure2/"report.json").write_bytes(prior_report)
(failure2/"reference_context.py").write_bytes(context_prior)
adapter_prior,_=read("/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v3/repository/tests/common2019_f64_fixture_v1/adapter.py")
adapter_current,_=read(here/"adapter.py");adapter_inverse=adapter_current.decode()
for change in reversed(p["adapter_changes"]):
 need(adapter_inverse.count(change["after"])==change["occurrences"],"one explicit current FE namespace edit")
 adapter_inverse=adapter_inverse.replace(change["after"],change["before"],change["occurrences"])
need(adapter_inverse.encode()==adapter_prior,"whole preceding F64 adapter source restored")
save(root/"v4-FE-identity-inverse.json",dict(previous=identity(adapter_prior),current=identity(adapter_current),
 complete_source_edits=p["adapter_changes"],whole_previous_adapter_restored=True,
 original_FE_helper_byte_for_byte=True,full_FE_verifier_code_object_and_closure_retained=True,
 all_original_numerical_and84word_and8table_predicates_unchanged=True))
failure3=root/"retained-v2-missing-original-dependency-failure";failure3.mkdir()
for name,content in p["dependency_failure"].items():(failure3/name).write_text(content)
old2,_=read("/home/qian-qi/heptatorch-1b03-f6448-current2019-preflight-v2/report.json")
need(len(old2)==505267 and sha(old2)=="291ba36a2e907232c669f5642eeab85f4d9f5ab74e91e9cd341cd1f0414388da","whole original missing-dependency failure")
(failure3/"report.json").write_bytes(old2)
for path in here.glob("*.py"):
 data,_=read(path);ast.parse(data);compile(data,str(path),"exec",dont_inherit=True,optimize=0)
source_files=inventory(here);save(here/"source-files.json",dict(schema="heptatorch.current2019.f6448.source-files.v1",files={n:{k:v for k,v in row.items()if k!="git_blob_sha1"}for n,row in source_files.items()}))
save(root/"source-derivation.json",proofs);save(root/"source-origins.json",origins);save(root/"explicit-overlays.json",replacements)
stage=inventory(repository);history=inventory(historical);save(root/"source-stage.json",dict(repository=str(repository),files=stage,historical_repository=str(historical),historical_files=history))
report=dict(status="PASS_F6448_SOURCE_STAGE_AND_COMPLETE_CONSTRUCTOR_READER_INVERSES",repository=str(repository),historical_repository=str(historical),
 current_files=len(stage),historical_files=len(history),adapter_files=len(source_files)+1,whole_original_source_inverses=True,
 numerical_and_Owner_and48_recipe_bodies_unchanged=True,original_physical_reader_complete=True,
 source_stage=identity((root/"source-stage.json").read_bytes()),derivation=identity((root/"source-derivation.json").read_bytes()),
 native_executed=False,Torch_executed=False,source_admission_and_build_binding_pending=True,full_project_status="HOLD")
save(root/"report.json",report);print(json.dumps(report,sort_keys=True))
