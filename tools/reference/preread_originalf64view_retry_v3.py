import fcntl,hashlib,json,os,shutil,sys,time,traceback,types
from pathlib import Path
SOURCE=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
PREFIX=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
MANIFEST=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/private-installation-manifest.json")
PRIOR=Path("/data/heptatorch-1b03-originalf64view-run-v2")
OUT=Path("/data/heptatorch-1b03-f64-reference-prewarm-retry-v3")
NEXT=Path("/data/heptatorch-1b03-originalf64view-run-v3")
DRIVER=SOURCE/"tests/common2019_originalf64view_official_numpy_v2/driver.py"
DSHA="bc1342b79326a78643f4161595ffb157e79e2e93629a63c6bc77972aa5e8e2b4"
MSHA="1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
CSHA="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name,expected):
 raw=path.read_bytes();need(sha(raw)==expected,"complete fixed source")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def pressure():
 return {name:Path("/proc/pressure/"+name).read_text() for name in ("io","cpu","memory")}
OUT.mkdir(exist_ok=False)
started=time.monotonic()
report=dict(status="FAIL",Torch_executed=False,native_executed=False,original300s_timeout_unchanged=True,
 original1124_cases_unchanged=True,original1175_sessions_unchanged=True,original19_controls_unchanged=True,
 original_failure_relabelled=False,new_execution_output=str(NEXT))
lock=(PREFIX/"strict-oracle.lock").open("r+b")
try:
 need(not NEXT.exists(),"new absent original output")
 need(shutil.disk_usage("/data").free>=12*1024**3,"same original12GiB execution budget")
 D=module(DRIVER,"original_f64_warm_fixed_driver",DSHA)
 C=module(SOURCE/"tests/pinned_reference_custody.py","original_f64_warm_fixed_custody",CSHA)
 manifest_raw=MANIFEST.read_bytes();need(sha(manifest_raw)==MSHA,"complete current manifest")
 manifest=json.loads(manifest_raw);need(len(manifest)==17481,"complete private population")
 prior=json.loads((PRIOR/"report.json").read_bytes())
 need(prior["status"]=="FAIL" and prior["original_result_count"]==0 and prior["native_executed"] is False
  and prior["complete_current117_artifacts_and_ancestry_before_after_equal"] is True
  and prior["complete_original_source_proof_before_after_equal"] is True,"retained failed run with complete real after-bind")
 old_private=json.loads((PRIOR/"private-before.json").read_bytes())
 old_producer=json.loads((PRIOR/"producer-before.json").read_bytes())
 report["prior_report"]=D.stable(PRIOR/"report.json")
 report["prior_failure_status"]=prior["status"]
 report["pressure_before"]=pressure()
 fcntl.flock(lock,fcntl.LOCK_EX)
 paths={str(p.relative_to(PREFIX)):p for p in PREFIX.rglob("*") if p.is_file() or p.is_symlink()}
 need(set(paths)==set(manifest)|{"strict-oracle.lock"} and len(paths)==17482,"entire unchanged private census")
 private={}
 for name,p in sorted(paths.items()):
  row=D.stable(p)
  expected=manifest[name] if name!="strict-oracle.lock" else dict(bytes=0,sha256=sha(b""),mode=420)
  need({k:row[k] for k in ("bytes","sha256","mode")}=={k:expected[k] for k in ("bytes","sha256","mode")},"all complete private bytes")
  private[name]=row
 need(private==old_private,"independent complete after-read of all17482 run-v2 physical entities")
 dump(OUT/"private-independent-after-run-v2.json",private)
 current={}
 for directory in ("tools","tests","compatibility","original800"):
  for p in sorted((SOURCE/directory).rglob("*")):
   if p.is_file():current[str(p.relative_to(SOURCE))]=D.stable(p)
 need(current==old_producer,"whole run-v2 producer set/physical identities unchanged")
 dump(OUT/"producer-independent-after-run-v2.json",current)
 anchor=C.wheel_anchor(SOURCE)
 members=C.immutable_members(anchor)
 need(len(members)==12567,"all original installed members")
 snapshot={}
 for name,pin in sorted(members.items()):
  p=SOURCE/C.INSTALLED_PATH/name
  row=D.stable(p)
  need(row["bytes"]==pin["bytes"] and row["sha256"]==pin["sha256"] and row["mode"]==C.installed_mode(pin),
       "entire current frozen installed snapshot warmed by actual reads")
  snapshot[name]=row
 dump(OUT/"whole-original-installed-snapshot.json",snapshot)
 need(MANIFEST.read_bytes()==manifest_raw,"source manifest unchanged during pre-read")
 need(D.stable(DRIVER)["sha256"]==DSHA,"exact unchanged original driver before execution")
 report.update(status="PASS_FULL_PREREAD_AND_INDEPENDENT_POSTFAIL_CUSTODY",
  complete_private_files=len(private),complete_original_installed_members=len(snapshot),
  complete_original_installed_bytes=sum(r["bytes"] for r in snapshot.values()),
  complete_private_run_v2_before_after_equal=True,complete_producer_run_v2_before_after_equal=True,
  private_bytes=sum(r["bytes"] for r in private.values()),source_files=len(current),
  pressure_after=pressure(),elapsed_seconds=time.monotonic()-started,
  exact_driver_sha256=DSHA,private_manifest_sha256=MSHA)
except BaseException as error:
 report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
finally:
 fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
 dump(OUT/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","elapsed_seconds","error","complete_private_files","complete_original_installed_members")},sort_keys=True),flush=True)
if report["status"]!="PASS_FULL_PREREAD_AND_INDEPENDENT_POSTFAIL_CUSTODY":raise SystemExit(1)
argv=["/usr/bin/python3.12","-I","-S","-B",str(DRIVER),
 "--repository",str(SOURCE),"--build-directory","/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native",
 "--expected-build-sha256","1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae",
 "--private-prefix",str(PREFIX),"--copy-manifest",str(MANIFEST),"--output",str(NEXT)]
dump(OUT/"next-original-exec.json",dict(argv=argv,original300s_reference_deadline_unchanged=True,
  original10800s_process_deadline_unchanged=True,native_started_by_prereader=False))
os.execv(argv[0],argv)
