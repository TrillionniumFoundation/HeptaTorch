import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-src-v1")
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-current2019-src-v1")
REPO=ROOT/"repository"
DOWNLOAD=Path("/home/qian-qi/heptatorch-1b03-half264-12-reference-download-v1")
SOURCE=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),str(p)
 assert expected is None or sha(b)==expected,str(p);return b
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))
def dump(p,value):
 with p.open("x")as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def original(row):
 b=row["content"].encode();assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
 ast.parse(b);return b
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
payload_raw=read(sys.argv[1],sys.argv[2]);payload=json.loads(payload_raw)
free=os.statvfs(ROOT.parent);assert free.f_bavail*free.f_frsize>=10*(1<<30)
os.umask(0o022);ROOT.mkdir(exist_ok=False);REPO.mkdir()
(ROOT/"prepare.py").write_bytes(read(Path(__file__)));(ROOT/"prepare-inputs.json").write_bytes(payload_raw)
report={"schema":"heptatorch.half264-12.current2019.exact-source-and-shared-reference.v1","status":"RUNNING","native_executed":False,"Torch_executed":False,"private_prefix_accessed":False}
try:
 stage_raw=read(BASE/"derivation.json","c32873f7876a0f0c163fab1caf438274a69d36bc5f8c3a6392b03edc664582b5");stage=json.loads(stage_raw)
 assert stage["status"]=="PASS_COMPLETE_ORIGINAL_BF16COPY280_SOURCE_PREPARATION"and len(stage["files"])==stage["source_files"]==507
 files={}
 for name,row in stage["files"].items():
  p=BASE/"repository"/name;b=read(p);assert pin(p)==row
  q=REPO/name;q.parent.mkdir(parents=True,exist_ok=True);q.open("xb").write(b);q.chmod(row["mode"]);files[name]=pin(q)
 expected={"tests/half_logical/"+n for n in("__init__.py","native.py","reference.py","run.py")}
 assert set(payload["original_files"])==expected
 originals={}
 for name,row in payload["original_files"].items():
  assert row["commit"]=="3bc597535a2ae28accddfaa514e4490d0933196a"
  b=original(row);assert read(REPO/name)==b
  originals[name]=dict(git_commit=row["commit"],git_blob_sha1=row["git_blob_sha1"],**pin(REPO/name))
 budget_name="tests/common2019_half264_12_v1/original_coordinator.py"
 budget=original(payload["budget"]);assert payload["budget"]["commit"]=="3bc597535a2ae28accddfaa514e4490d0933196a"
 tree=ast.parse(budget);assign=next(x for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in x.targets))
 budgets=ast.literal_eval(assign.value);assert budgets["half_logical264"]==1200 and budgets["half_transactions12"]==600
 p=REPO/budget_name;assert not p.exists();p.parent.mkdir(parents=True);p.open("xb").write(budget);p.chmod(0o644);files[budget_name]=pin(p)
 helper_name="tests/common2019_saved_domain_v1/offsets.py";helper_raw=original(payload["saved_offsets"])
 assert sha(helper_raw)==payload["saved_offsets"]["sha256"]=="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
 p=REPO/helper_name
 if p.exists():assert read(p)==helper_raw
 else:p.parent.mkdir(parents=True,exist_ok=True);p.open("xb").write(helper_raw);p.chmod(0o644)
 files[helper_name]=pin(p)
 status=payload["download_authority"]["status"];state=status.get("structuredContent")or json.loads(next(x["text"]for x in status["content"]if x["type"]=="text"))
 assert not status.get("isError")and state["job_id"]=="1a27b4c1a7f-10ced-1e6b0"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]and not state["timed_out"]and not state["cancelled"]
 downloaded=json.loads(read(DOWNLOAD/"report.json"))
 assert downloaded["status"]=="PASS_COMPLETE_ORIGINAL_NINE_FILE_REFERENCE_PACKAGE"and len(downloaded["files"])==9 and downloaded["native_executed"]is False and downloaded["Torch_executed"]is False
 wanted={x["name"]:x for x in payload["download_request"]["files"]};assert len(wanted)==9
 package={}
 for item in downloaded["files"]:
  name=item["name"];expected=wanted[name];assert all(item[k]==expected[k]for k in("name","bytes","git_blob_sha1","url"))
  b=read(DOWNLOAD/name,item["sha256"]);assert len(b)==item["bytes"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==item["git_blob_sha1"]
  rel="validation/half-logical264-reference/"+name;p=REPO/rel;assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.open("xb").write(b);p.chmod(0o644)
  files[rel]=pin(p);package[rel]=dict(git_blob_sha1=item["git_blob_sha1"],**pin(p))
 assert set(files)==set(stage["files"])|{budget_name,helper_name}|set(package)
 actual=read(SOURCE,"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
 inverse=load(REPO/"tests/common2019_sum_f32_v1/source_binding.py","half264_12_complete_source_inverse")
 restored,proof=inverse.restore_canonical(actual,read)
 assert sha(restored)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
 (ROOT/"historical800.hepta").open("xb").write(restored);dump(ROOT/"complete-source-inverse.json",proof)
 offsets=load(REPO/helper_name,"half264_12_correct_saved_offsets")
 role=offsets.source_contract(actual,restored);dump(ROOT/"source-role-contract.json",role);dump(ROOT/"field-controls.json",offsets.selfcheck())
 runner=load(REPO/"tests/half_logical/run.py","half264_12_complete_original_runner")
 inputs=runner.Inputs();fixed=runner.reference.restore(REPO,ROOT/"shared-reference",inputs.bind)
 assert len(fixed["report"]["rows"])==264 and fixed["report"]["accepted"]==222 and fixed["report"]["observed_errors"]==42
 assert runner.GROUP_CASES=={"half_logical264":264,"half_transactions12":12}
 recipes={g:runner.native.recipes(fixed,g)for g in runner.GROUP_CASES};assert len(recipes["half_logical264"])==272 and len(recipes["half_transactions12"])==12
 reference_files={str(p.relative_to(ROOT/"shared-reference")):pin(p)for p in sorted((ROOT/"shared-reference").rglob("*"))if p.is_file()}
 assert len(reference_files)==375;inputs.recheck();dump(ROOT/"shared-reference-files.json",reference_files);dump(ROOT/"shared-reference-inputs.json",inputs.records)
 for name,row in files.items():assert pin(REPO/name)==row
 for name,row in stage["files"].items():assert pin(BASE/"repository"/name)==row
 assert read(BASE/"derivation.json")==stage_raw
 report.update(status="PASS_COMPLETE_ORIGINAL_HALF264_AND_TRANSACTION12_SOURCE_AND_SHARED_REFERENCE",
 inherited_stage=pin(BASE/"derivation.json"),source_files=len(files),files=files,original_files=originals,
 original_budget_source=dict(git_commit=payload["budget"]["commit"],git_blob_sha1=payload["budget"]["git_blob_sha1"],**pin(REPO/budget_name)),
 reference_package=package,original_cases={"half_logical264":264,"half_transactions12":12},original_native_sessions={"half_logical264":272,"half_transactions12":12},
 original_budgets={"half_logical264":1200,"half_transactions12":600},original_reference_members=375,original_reference_sha256=runner.reference.REPORT,
 original_reference_source_commit=runner.reference.COMMIT,original_reference_restored_and_full_reader_passed=True,original_shared_reference_reused_exactly=True,
 original_264_222_42_reference_denominator_unchanged=True,original_52_packet_controls_unchanged=True,original_six_real_allocation_recoveries_unchanged=True,
 original_six_direct_and_six_failed_FE_transactions_unchanged=True,original_twelve_mapping_observations_unchanged=True,
 numerical_or_Owner_predicates_modified=False,invalid_opcode_inputs_modified=False,all_four_original_module_bytes_unchanged=True,
 whole_current2019_to800_inverse=pin(ROOT/"complete-source-inverse.json"),historical800_source=pin(ROOT/"historical800.hepta"),
 source_role_contract=pin(ROOT/"source-role-contract.json"),shared_reference_files=pin(ROOT/"shared-reference-files.json"),
 source_admission=pin(REPO/"tools/current_runtime/qualification.py"),inherited_stage_bytes_and_modes_unchanged=True,
 full_source_bytes_and_modes_rechecked=True,full_pytorch_rewrite_complete=False)
except BaseException as e:
 report.update(status="FAIL",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc());raise
finally:dump(ROOT/"derivation.json",report)
print(json.dumps({k:report[k]for k in("status","source_files","original_cases","original_native_sessions","original_budgets","original_reference_members")},sort_keys=True),flush=True)
