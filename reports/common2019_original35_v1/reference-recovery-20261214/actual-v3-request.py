import contextlib,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-original35-current-v2-src")
base=Path("/data/heptatorch-1b03-original35")
out=base/"native-run-v3";out.mkdir(exist_ok=False)
private=base/"private-v2"
env=dict(os.environ)
for k in ("PYTHONPATH","PYTHONHOME","ATEN_CPU_CAPABILITY"):env.pop(k,None)
env["PYTHONDONTWRITEBYTECODE"]="1"
os.umask(0o022)
def dump(path,obj):
 temporary=path.with_suffix(path.suffix+".tmp")
 temporary.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
 temporary.replace(path)
def run(name,argv,budget):
 start=time.monotonic()
 stdout=out/(name+".stdout");stderr=out/(name+".stderr")
 with stdout.open("xb") as so,stderr.open("xb") as se:
  result=subprocess.run(argv,stdout=so,stderr=se,env=env,cwd=root,timeout=budget)
 record=dict(argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,stdout_sha256=hashlib.sha256(stdout.read_bytes()).hexdigest(),stderr_sha256=hashlib.sha256(stderr.read_bytes()).hexdigest())
 dump(out/(name+".process.json"),record)
 assert result.returncode==0,(name,record)
 return record
custody_code="""
import hashlib,importlib.util,json,sys
from pathlib import Path
prefix,root,manifest,target=map(Path,sys.argv[1:])
assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert Path(sys.executable).resolve()==prefix/"bin/python3.12"
assert Path(sys.prefix).resolve()==Path(sys.base_prefix).resolve()==prefix
assert all(not Path(p).exists() or Path(p).resolve().is_relative_to(prefix) for p in sys.path)
source=root/"tests/rankn_float_copysign_v1/reference_environment.py"
raw=source.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
spec=importlib.util.spec_from_file_location("original35_full_private_custody",source)
module=importlib.util.module_from_spec(spec)
exec(compile(raw,str(source),"exec"),module.__dict__)
report=module.verify(prefix,prefix/"pytorch-reference-wheel.whl",manifest)
target.write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10))
print(json.dumps(report,sort_keys=True))
"""
status=dict(schema="heptatorch.original35.actual-complete-driver.v3",status="RUNNING",prior_outer_job="1a275bf5b11-10ced-1a8ee",prior_outer_status="failed exit1 with complete durable empty H streams; zero-byte preimage rejected before any native execution",prior_supervisor_disappeared_job="1a275ac9937-10ced-1a76a",prior_actual_native_output_absent=True,explicit_quiescence_observation_job="1a275bd959c-10ced-1a8d0",all_full_child_streams_stored_on_data=True,H_supervisor_progress_stdout_required=False,executions={})
dump(out/"driver.json",status)
exit_code=1
with (out/"driver.stdout").open("x") as driver_stdout,(out/"driver.stderr").open("x") as driver_stderr,contextlib.redirect_stdout(driver_stdout),contextlib.redirect_stderr(driver_stderr):
 try:
  assert not (base/"native-original35-v1").exists() and not (base/"native-original35-v2").exists()
  v=os.statvfs(base);assert v.f_bavail*v.f_frsize>32*1024**3
  preparation=json.loads((base/"private-preparation-v2.json").read_bytes())
  assert preparation["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and preparation["complete_wheel_member_bytes_and_modes_verified"] is True and preparation["wheel_members"]==12567 and preparation["installation_files"]==17482
  assert hashlib.sha256((base/"private-copy-manifest-v2.json").read_bytes()).hexdigest()=="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3"
  report_path=root/"build/pytorch-install.json"
  old=report_path.read_bytes()
  actual=(base/"official-install-mode022.json").read_bytes()
  actual_hash=hashlib.sha256(actual).hexdigest()
  assert len(actual)==34147 and actual_hash=="d5c8632a047f9fd708424fa6e1052d34870a9978ab07fd7d6135ca65b736b821"
  recovery=dict(source=str(base/"official-install-mode022.json"),source_sha256=actual_hash,source_bytes=len(actual),destination=str(report_path),observed_preimage_sha256=hashlib.sha256(old).hexdigest(),observed_preimage_bytes=len(old),prior_driver_failure="1a275bf5b11-10ced-1a8ee",prior_failed_driver_native_executions=0,actual_pip_installation_job="1a275a8053a-10ced-1a6f7",modified_reference_provenance_assertions=False)
  if old!=actual:
   assert old==b"" and report_path.stat().st_mtime_ns==1797270919335401443
   preserved=out/"preserved-zero-byte-install-report.json"
   with preserved.open("xb") as f:f.write(old)
   temporary=report_path.with_name("pytorch-install.actual-recovery.tmp")
   with temporary.open("xb") as f:
    f.write(actual);f.flush();os.fsync(f.fileno())
   assert temporary.read_bytes()==actual and report_path.read_bytes()==old
   temporary.replace(report_path)
   recovery["action"]="atomic byte-identical restoration from the complete genuine pip receipt; zero-byte failed copy preserved"
  else:recovery["action"]="already equal to the complete genuine pip receipt"
  assert report_path.read_bytes()==actual
  dump(out/"install-report-recovery.json",recovery)
  lock=json.loads((root/"compatibility/pytorch-oracle-lock.json").read_bytes())
  installed=json.loads(actual)["install"]
  assert len(installed)==1 and installed[0]["download_info"]["url"]==lock["oracle"]["wheel"]["url"] and installed[0]["download_info"]["archive_info"]["hashes"]["sha256"]==lock["oracle"]["wheel"]["sha256"]
  direct=next((private/"lib/python3.12/site-packages").glob("torch-*.dist-info/direct_url.json"))
  assert json.loads(direct.read_bytes())["url"]==lock["oracle"]["wheel"]["url"]
  for phase in ["before","native","after"]:
   if phase=="native":
    build=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
    pin=hashlib.sha256((build/"build.json").read_bytes()).hexdigest()
    assert pin=="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
    argv=["/usr/bin/python3.12","-I","-S","-B",str(root/"tests/common2019_original35_v1/run.py"),"--build-directory",str(build),"--expected-build-sha256",pin,"--torch-python",str(private/"bin/python3.12"),"--output",str(base/"native-original35-v3")]
    status["executions"][phase]=run(phase,argv,6000)
   else:
    argv=[str(private/"bin/python3.12"),"-I","-B","-c",custody_code,str(private),str(root),str(base/"private-copy-manifest-v2.json"),str(out/(phase+"-custody.json"))]
    status["executions"][phase]=run(phase,argv,900)
   status["last_complete_stage"]=phase;dump(out/"driver.json",status)
  report=json.loads((base/"native-original35-v3/report.json").read_bytes())
  assert report["status"]=="PASS" and report["cases"]==35 and report["frames"]==6344 and report["compared_values"]==2590274
  status.update(status="PASS_ALL_ACTUAL_ORIGINAL35_STAGES_AND_FULL_REFERENCE_CUSTODY",native_report_sha256=hashlib.sha256((base/"native-original35-v3/report.json").read_bytes()).hexdigest(),cases=35,frames=6344,compared_values=2590274)
  exit_code=0
 except BaseException as error:
  status.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  traceback.print_exc()
 finally:
  dump(out/"driver.json",status)
raise SystemExit(exit_code)
