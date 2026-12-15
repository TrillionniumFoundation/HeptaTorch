"""Additional finite Tensor/Saved offset facts after unchanged Half264 physical replay.
This is not a replacement full Owner verifier and runs no Torch or native image.
"""
import ast,hashlib,importlib.util,json,lzma,os,re,stat,struct,sys,time,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-current2019-src-v1")
REPO=ROOT/"repository"
RUN=Path("/home/qian-qi/heptatorch-1b03-half_logical264-current2019-run-v2")
GROUP="half_logical264"
GATE=RUN/GROUP
REFERENCE=ROOT/"shared-reference"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
ROLE_ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-current2019-src-v1")
OUT=Path("/home/qian-qi/heptatorch-1b03-half264-offset-supplement-v2")
LIMIT=1073741824
SOURCE_SHA=SOURCE
SESSIONS=272
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 assert expected is None or sha(b)==expected,str(p);return b
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(p),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def unwrap(v):return v.get("structuredContent")or json.loads(next(x["text"]for x in v["content"]if x["type"]=="text"))
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o022);OUT.mkdir(exist_ok=False);(OUT/"producer.py").write_bytes(read(Path(__file__)))
payload_raw=sys.stdin.buffer.read();(OUT/"authority.json").write_bytes(payload_raw);payload=json.loads(payload_raw)
state=unwrap(payload["native_outer_status"])
assert state["job_id"]=="1a27b613cf4-10ced-1e782"and state["state"]=="succeeded"and state["exit_code"]==0
assert state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]and not state["timed_out"]and not state["cancelled"]
driver_raw=read(RUN/"driver-report.json","800b6114668937e38c762d50bb5dfba51c59ce7a85041c02f568ccabf90c82ab")
driver=json.loads(driver_raw);assert driver["status"]=="PASS_COMPLETE_ORIGINAL_HALF_LOGICAL264_COMMON2019"and not driver["failures"]
stage_raw=read(ROOT/"derivation.json","cd23bab6111cf3595c1609cd26bfbac03eacc5b5350ffe4b9e82ef5d5104ce6d");stage=json.loads(stage_raw)
assert stage["source_files"]==len(stage["files"])==518
reference_census_raw=read(ROOT/"shared-reference-files.json",stage["shared_reference_files"]["sha256"]);reference_expected=json.loads(reference_census_raw)
assert len(reference_expected)==375
read(REPO/"tests/half_logical/run.py","f358bc08f4d35ad48c16ebd024f2341fb4bde8a8f58cab2746635912a0fc7199")
read(REPO/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
runner=load(REPO/"tests/half_logical/run.py","half264_original_unchanged_supplement_runner")
Memory=runner.native.Memory
profile=load(REPO/"tools/current_runtime/qualification.py","half264_supplement_complete_build")
assert profile.SOURCE==SOURCE and profile.IMAGE==IMAGE
roles_path=ROLE_ROOT/"repository/tests/common2019_saved_domain_v1/offsets.py"
read(roles_path,"0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b")
roles=load(roles_path,"half264_supplement_exact_source_roles")
def census(prefix,expected,lock=False):
 files={};inodes=set()
 for p in sorted(prefix.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):assert not p.is_symlink();continue
  assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p)
  inode=(s.st_dev,s.st_ino);assert inode not in inodes;inodes.add(inode)
  name=p.relative_to(prefix).as_posix();r=pin(p)
  wanted=expected[name]if name in expected else dict(bytes=0,sha256=sha(b""),mode=420)
  assert {k:wanted[k]for k in("bytes","sha256","mode")}==r,name
  files[name]=dict(**r,device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 assert set(files)==set(expected)|({"strict-oracle.lock"}if lock else set())
 return files

def sources():
 for name,row in stage["files"].items():assert pin(REPO/name)==row,name
 assert len(stage["files"])==518 and read(ROOT/"derivation.json")==stage_raw
 for name,row in stage["original_files"].items():
  b=read(REPO/name);assert pin(REPO/name)=={k:row[k]for k in ("bytes","sha256","mode")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
  assert row["git_commit"]=="3bc597535a2ae28accddfaa514e4490d0933196a"
 for name,row in stage["reference_package"].items():
  b=read(REPO/name);assert pin(REPO/name)=={k:row[k]for k in ("bytes","sha256","mode")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
 relation_path=REPO/"tests/common2019_sum_f32_v1/source_binding.py"
 read(relation_path,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
 relation=load(relation_path,"half264_12_full_textual_source_inverse")
 actual=read(BUILD/"runtime.hepta",SOURCE_SHA);historical,proof=relation.restore_canonical(actual,read)
 assert proof==json.loads(read(ROOT/"complete-source-inverse.json",stage["whole_current2019_to800_inverse"]["sha256"]))
 assert proof["whole_inverse_exact"]and proof["whole_forward_roundtrip_exact"]and not proof["runtime_qualification_transferred"]
 assert historical==read(ROOT/"historical800.hepta",stage["historical800_source"]["sha256"])
 role=load(REPO/"tests/common2019_saved_domain_v1/offsets.py","half264_12_source_role_contract")
 assert role.source_contract(actual,historical)==json.loads(read(ROOT/"source-role-contract.json",stage["source_role_contract"]["sha256"]))
 return dict(files=518,all_four_original_modules_whole_bytes_unchanged=True,nine_original_reference_package_files_exact=True,
 whole_current2019_to800_source_inverse_reexecuted=True,source_relation_only=True,other_suites_runtime_qualification_transferred=False,
 source_sha256=SOURCE_SHA,all_source_bytes_and_modes_unchanged=True)
def reference_check(label):
 inventory=census(REFERENCE,reference_expected)
 inputs=runner.Inputs();fixed=runner.reference.read(REPO,REFERENCE,inputs.bind)
 assert len(fixed["report"]["rows"])==264 and fixed["report"]["accepted"]==222 and fixed["report"]["observed_errors"]==42
 assert len(runner.native.recipes(fixed,GROUP))==SESSIONS
 inputs.recheck()
 dump(OUT/(label+"-inventory.json"),inventory);dump(OUT/(label+"-inputs.json"),inputs.records)
 return inventory,inputs.records
def source_check():
 return sources()
def finite_fields(tables):
 assert set(tables)=={str(k)for k in range(1,9)}
 counts={str(k):0 for k in range(1,9)};maximum={"Tensor":0,"Saved":0}
 for kind in range(1,9):
  for row in tables[str(kind)]:
   assert len(row)==8 and all(type(x)is int and 0<=x<1<<64 for x in row)
   assert row[1]in(0,1)
   if not row[1]:continue
   counts[str(kind)]+=1
   if kind in(1,5):
    field=4 if kind==1 else 5;role="Tensor"if kind==1 else"Saved"
    assert 0<=row[field]<=LIMIT,(role,"offset",row[field])
    maximum[role]=max(maximum[role],row[field])
 return dict(live_rows=counts,max_offsets=maximum)
def controls():
 def tables():return {str(k):[]for k in range(1,9)}
 a=tables();assert finite_fields(a)["live_rows"]=={str(k):0 for k in range(1,9)}
 b=tables();b["1"]=[[1,1,0,0,LIMIT,0,0,0]];b["5"]=[[1,1,0,0,LIMIT+1,LIMIT,0,0]];b["4"]=[[1,1,0,0,LIMIT+1,LIMIT+1,0,0]]
 assert finite_fields(b)["max_offsets"]==dict(Tensor=LIMIT,Saved=LIMIT)
 rejected=0
 for kind,index in((1,4),(5,5)):
  c=tables();row=[1,1,0,0,0,0,0,0];row[index]=LIMIT+1;c[str(kind)]=[row]
  try:finite_fields(c)
  except AssertionError:rejected+=1
  else:raise AssertionError("over-limit field accepted")
 c=tables();c["1"]=[[1,0,0,0,LIMIT+1,0,0,0]];c["5"]=[[1,0,0,0,0,LIMIT+1,0,0]]
 assert finite_fields(c)["live_rows"]["1"]==finite_fields(c)["live_rows"]["5"]==0
 assert rejected==2
 return dict(empty_eight_tables=True,inclusive_limit=True,Tensor_word4_rejects_over_limit=True,Saved_word5_rejects_over_limit=True,
 Saved_word4_not_misidentified=True,Weak4_not_treated_as_Saved5=True,inactive_rows_not_counted_as_live=True,
 only_additional_domain_checker_tested=True,original_numerical_predicates_modified=False)
domains={}
class Inputs(runner.Inputs):
 def bind(self,path,expected=None):
  raw=super().bind(path,expected);p=Path(path).resolve(strict=True)
  if p.is_relative_to(GATE)and re.fullmatch("[0-9a-f]{64}\\.owner\\.xz",p.name):
   key=str(p);current=pin(p)
   if key in domains:assert domains[key]["compressed"]==current;return raw
   decoder=lzma.LZMADecompressor();owner=decoder.decompress(raw,max_length=(64<<20)+1)
   assert decoder.eof and not decoder.unused_data and len(owner)<=64<<20 and sha(owner)==p.name[:-9]
   if owner:
    memory=Memory(owner)
    tables={str(k):[list(struct.unpack_from("<8Q",owner,139264+128+((k-1)*memory.slots+i)*64))for i in range(memory.slots)]for k in range(1,9)}
    facts=finite_fields(tables);facts.update(slots=memory.slots,pool=memory.pool)
   else:facts=dict(live_rows={str(k):0 for k in range(1,9)},max_offsets=dict(Tensor=0,Saved=0),slots=0,pool=0)
   domains[key]=dict(compressed=current,raw_bytes=len(owner),raw_sha256=sha(owner),**facts)
  return raw
report=dict(status="RUNNING",schema="heptatorch.original-half264.additional-finite-offset-domain.v1",native_executed=False,Torch_executed=False,
 original_gate_unchanged=True,original_complete_physical_replay_reexecuted=False,
 new_complete_owner_verifier_claimed=False,other_domains_runtime_qualification_transferred=False,
 scope="all eight physical tables decoded; additional finite Tensor1.word4/Saved5.word5 facts only",
 complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False)
started=time.monotonic();before=None;source_before=None;failure=None;reference_before=None;reference_inputs_before=None
try:
 source_before=source_check();dump(OUT/"source-integrity.json",source_before);dump(OUT/"field-controls.json",controls())
 reference_before,reference_inputs_before=reference_check("reference-before")
 _,before=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",before)
 actual=json.loads(read(GATE/"report.json"));assert actual["status"]=="PASS"and actual["cases"]==264 and len(actual["results"])==272
 inputs=Inputs();pure=runner.qualify(actual,REPO,BUILD,BUILD_SHA,GATE,inputs);inputs.recheck()
 assert pure==driver["gate"]==json.loads(read(GATE/"physical-qualification.json"))
 assert pure["cases"]==264 and pure["native_sessions"]==272 and pure["owner_snapshots"]==1964
 assert pure["additional_packet_controls"]==52 and pure["additional_allocation_recoveries"]==6 and pure["mapping_snapshots"]==0
 aggregate={str(k):0 for k in range(1,9)};maximum=dict(Tensor=0,Saved=0);observations=[];seen=set()
 for result in actual["results"]:
  case=GATE/result["name"];assert case.parent==GATE
  rows=json.loads(inputs.bind(case/"owners.json"));assert len(rows)==result["finish"]["owner_reads"]
  for ordinal,row in enumerate(rows):
   path=case/(row["sha256"]+".owner.xz");inputs.bind(path)
   fact=domains[str(path.resolve())];assert fact["raw_sha256"]==row["sha256"]and fact["raw_bytes"]==row["length"]
   if row["length"]==0:assert row["pointer"]==0
   # The transport live field is a scalar flag, independent of the eight table counts.
   for k in aggregate:aggregate[k]+=fact["live_rows"][k]
   for role in maximum:maximum[role]=max(maximum[role],fact["max_offsets"][role])
   seen.add(str(path.resolve()));observations.append(dict(case=result["name"],ordinal=ordinal,frame=row["frame"],pointer=row["pointer"],length=row["length"],live=row["live"],raw_sha256=row["sha256"],**{k:fact[k]for k in("live_rows","max_offsets")}))
 assert len(observations)==1964 and seen==set(domains)
 inputs.recheck();dump(OUT/"independent-original-qualification.json",pure);dump(OUT/"physical-inputs.json",inputs.records)
 dump(OUT/"all-observed-offset-domains.json",observations);dump(OUT/"unique-complete-owner-files.json",domains)
 report.update(status="PASS_COMPLETE_ORIGINAL_HALF264_REPLAY_AND_ADDITIONAL_FINITE_OFFSET_DOMAIN",
 original_complete_physical_replay_reexecuted=True,original_qualification=pure,owner_observations=len(observations),
 unique_owner_files=len(domains),all_eight_table_live_row_counts=aggregate,max_offsets=maximum,
 Tensor_rows=aggregate["1"],Saved_rows=aggregate["5"],Weak_rows_observed_only=aggregate["4"],
 all_original_owner_bytes_and_observation_order_consumed=True,physical_inputs=len(inputs.records))
except BaseException as e:
 report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc());failure=e
finally:
 try:
  if before is not None:
   _,after=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",after);assert after==before
   report["all117_build_artifacts_and_all_ancestry_unchanged"]=True
  if source_before is not None:assert source_check()==source_before;report["all518_original_source_files_unchanged"]=True
  if reference_before is not None:
   reference_after,reference_inputs_after=reference_check("reference-after")
   assert reference_before==reference_after and reference_inputs_before==reference_inputs_after and read(ROOT/"shared-reference-files.json")==reference_census_raw
   report["all375_original_reference_members_bytes_modes_physical_identities_unchanged"]=True
   report["full_original_shared_reference_reader_before_and_after"]=True
  assert read(RUN/"driver-report.json")==driver_raw
 except BaseException as e:
  report.update(status="FAIL_RETAINED",final_binding_error=str(e),final_binding_traceback=traceback.format_exc());failure=e
 report["elapsed_seconds"]=time.monotonic()-started;dump(OUT/"report.json",report)
print(json.dumps({k:report.get(k)for k in("status","owner_observations","unique_owner_files","Tensor_rows","Saved_rows","Weak_rows_observed_only","max_offsets","error","final_binding_error")},sort_keys=True),flush=True)
raise SystemExit(0 if failure is None and report["status"]=="PASS_COMPLETE_ORIGINAL_HALF264_REPLAY_AND_ADDITIONAL_FINITE_OFFSET_DOMAIN"else 1)
