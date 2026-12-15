"""Reapply the complete same-image1124/1175 view physical gate before original F64_48."""
import fcntl,hashlib,json,shutil,stat,sys,time,traceback,types
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
TYPED=Path("/home/qian-qi/heptatorch-1b03-f64-typed-controls-src-v3")
OLD=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/typed-controls-run-v3")
ORIGINAL_OUTPUT=Path("/data/heptatorch-1b03-originalf64view-run-v3/original")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ident(raw):return dict(bytes=len(raw),sha256=sha(raw))
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 output=Path(sys.argv[1]).resolve();need(not output.exists(),"fresh prerequisite output")
 need(shutil.disk_usage(output.parent).free>256*1024**2,"explicit256MiB metadata budget")
 output.mkdir();started=time.monotonic();fixed={};inputs=None;lock=None
 report=dict(schema="heptatorch.current2019.f6448.full-view-prerequisite.v1",
  status="FAIL",native_executed=False,Torch_executed=False,compiler_executed=False,
  original35_groups_executed_here=False,full_project_status="HOLD",
  original_failed_attempts_relabelled=False,prior_PASS_without_raw_replay_transferred=False)
 def raw(path,pin=None):
  path=Path(path).resolve(strict=True);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary exact input")
  data=path.read_bytes();b=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
  need(all(getattr(a,k)==getattr(b,k)for k in keys)and len(data)==a.st_size,"whole stable input")
  record=dict(**ident(data),identity={k:getattr(a,k)for k in keys})
  need(pin is None or sha(data)==pin,"entire fixed input source")
  need(str(path)not in fixed or fixed[str(path)]==record,"repeated whole input identical")
  fixed[str(path)]=record;return data
 def load(path,name,pin):
  path=Path(path).resolve(strict=True);data=raw(path,pin);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(data,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
 try:
  need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original assertions")
  raw(__file__)
  lock_path=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock")
  need(raw(lock_path)==b"","the same existing empty shared reference lock")
  lock=lock_path.open("r+b");fcntl.flock(lock,fcntl.LOCK_SH)
  runner=load(ROOT/"tests/f64_view/run.py","f6448_same_build_complete_view_runner","8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5")
  inputs=runner.Inputs()
  qualified=json.loads(raw(OLD/"report.json","1b16f4c1207c2f51a18bb4f24afb1375af0e94d4dc4bd12e1be8253852f26853"))
  need(qualified["status"]=="PASS_CURRENT2019_F64_NOAD_WITH_TWO_EXPLICIT_TYPED_CONTROLS"
   and qualified["physical_sessions"]==1175 and qualified["tensor_cases"]==1124
   and qualified["source_sha256"]==SOURCE and qualified["native_sha256"]==IMAGE
   and qualified["actual_build_sha256"]==BUILD_SHA
   and qualified["complete_original1175_physical_replay"]is True,
   "same complete qualified image and all original sessions before independent replay")
  combined_raw=raw(OLD/"combined-native-observations.json","86c83f849b00bc41925cbc0aa3eda1d530bbdb5cfe0bfcf75bd4b45c24ed6c74")
  combined=json.loads(combined_raw)
  saved_raw=raw(OLD/"complete1175-physical-replay.json","2713cce24d2909effe82b4bdd28ccdcbe21196ee96f8f89e6a74d02f8ec311e7")
  correction=raw(OLD.parent/"control-v2/proof-field-scope-correction.json","dabdfbd52b229b491324114405e47666f912643dff4737e3006cbae1ac69d0e5")
  package=TYPED/"tests/common2019_f64_typed_controls_v3"
  contract=load(package/"contract.py","contract","615e3e7ebf8cdcca62f6062ce870125fa3c8c1e24efe8b96bdffb93048713ab8")
  reader=load(package/"reference_reader.py","f6448_same_actual_typed_reference","e467916745cd0ba2c8ea4ca9bb02ae081b75005e919839d4c8096958264a3537")
  typed=reader.read(TYPED,OLD/"reference",OLD/"reference-execution",inputs)
  need(typed["report_sha256"]==qualified["actual_typed_reference_sha256"],"same complete actual two-literal typed reference")
  packet,relation=contract.native_adapter(runner,typed)
  need(relation==qualified["source_relation"],"all original control/Owner source inverses identical")
  qualify,qualifier_relation=contract.replay_adapter(runner,packet,OLD/"successor-native")
  need(qualifier_relation==qualified["qualifier_relation"],"whole original1175 physical qualifier inverse identical")
  physical=qualify(combined,ROOT,BUILD,BUILD_SHA,ORIGINAL_OUTPUT,inputs)
  need(physical==json.loads(saved_raw) and physical["cases"]==1124
   and physical["native_sessions"]==1175 and physical["protocol_controls"]==19
   and physical["frames"]==55586 and physical["checks"]==392226
   and physical["all84_live_descriptor_words_checked"]is True
   and physical["all8_live_owner_table_inventories_checked"]is True
   and physical["complete_raw_physical_replay"]is True,
   "all unchanged original full-view physical predicates reapplied with exact saved result")
  inputs.recheck()
  save(output/"complete1175-physical-replay.json",physical)
  save(output/"source-relation.json",relation);save(output/"qualifier-relation.json",qualifier_relation)
  save(output/"inputs.json",inputs.records)
  report.update(status="PASS_SAME2019_COMPLETE1124_1175_VIEW_PREREQUISITE",
   source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD_SHA,
   original1124_reference_unchanged=True,complete_original1175_replayed=True,
   original_failed_report_unchanged=True,original_protocol_controls=19,
   retained_original_protocol_expectations=17,explicit_typed_successor_expectations=2,
   prior_overbroad_source_proof_field_retained_and_corrected=ident(correction),
   physical_sessions=1175,tensor_cases=1124,frames=55586,checks=392226,
   owner_reads=30218,mapping_reads=14,input_files=len(inputs.records),
   exact_original_physical_result_equal=True,original1124_F64_numeric_and_retained_Owner_predicates_unchanged=True,
   original_complete_current117_build_and_source_admission_executed=True,
   all11_original_reference_provenance_checks_recomputed=True,
   full_input_manifest=ident((output/"inputs.json").read_bytes()),
   strict_reference_directory=str(ORIGINAL_OUTPUT/"reference"),
   strict_reference_execution=str(ORIGINAL_OUTPUT/"reference-execution"))
 except BaseException as error:
  report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 finally:
  try:
   if inputs is not None:
    inputs.recheck();save(output/"final-inputs.json",inputs.records)
   before=dict(fixed)
   for path,pin in before.items():raw(path,pin["sha256"])
   need(fixed==before,"every fixed producer and report physically unchanged")
   report["all_fixed_inputs_before_after_equal"]=True
  except BaseException as error:
   report["status"]="FAIL";report["after_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
  if lock is not None:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
  save(output/"fixed-inputs.json",fixed);report["elapsed_seconds"]=time.monotonic()-started
  save(output/"report.json",report)
 print(json.dumps({k:report.get(k)for k in("status","tensor_cases","physical_sessions","frames","checks","input_files","error","after_error")},sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_SAME2019_COMPLETE1124_1175_VIEW_PREREQUISITE"else 1
if __name__=="__main__":raise SystemExit(main())
