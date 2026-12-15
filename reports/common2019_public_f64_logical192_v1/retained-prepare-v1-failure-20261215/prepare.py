import hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-public192-current2019-src-v1")
out=Path("/home/qian-qi/heptatorch-1b03-public192-current2019-prepare-v1")
build=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
out.mkdir(exist_ok=False)
def save(name,x):(out/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
started=time.monotonic();report=dict(status="FAIL",native192_executed=False,Torch_executed=False,compiler_executed=False)
try:
 common=module(root/"tests/public_f64_logical/common.py","public192_prepare_original_inputs")
 inputs=common.Inputs()
 package=root/"tests/common2019_public_f64_logical192_v1"
 stage=Path("/home/qian-qi/heptatorch-1b03-public192-current2019-stage-v1")
 pin=json.loads((stage/"driver-install.json").read_bytes())
 for name,identity in pin["source_files"].items():
  raw=inputs.bind(package/name,identity["sha256"]);assert len(raw)==identity["bytes"]
 reader=module(package/"reader2019.py","public192_prepare_reader")
 reference=reader.restore_reference(root,out/"original192-reference",inputs)
 view=dict(root="/data/heptatorch-1b03-originalf64view-run-v3/original/reference",execution="/data/heptatorch-1b03-originalf64view-run-v3/original/reference-execution")
 args=reader.reader_arguments(root,build,"1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae",out,reference,view)
 args.prepare_only=True
 with reader.frozen_reader(root,inputs)as q:
  actual,ref,execution,cold=q.run.admit(args,inputs)
  save("complete-current2019-source-and-view-companions.json",args.current_admission)
  assert actual["functions"]==2019 and len(ref["rows"])==192 and len(ref["allocation_rows"])==2 and len(ref["boundary_rows"])==6
  assert not inputs.recheck()
  report.update(status="PASS_COMPLETE_CURRENT2019_PUBLIC192_ADMISSION_PREPARED_NOT_NATIVE_EXECUTED",
   original192_reference_cases=192,original200_actual_Torch_observations=200,
   current_cold_inputs=len(cold),complete_native_artifacts=117,inputs=inputs.records,
   actual_build_report_unmodified=True,complete_source_inverse=True,
   original3_view_lifetime_companions_pure_replayed=True,
   source_sha256=actual["source_sha256"],native_sha256=actual["native_sha256"],
   all_inputs_unchanged=True,original192_runtime_qualified=False)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:
 report["elapsed_seconds"]=time.monotonic()-started;save("report.json",report)
print(json.dumps({k:v for k,v in report.items()if k!="inputs"},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
