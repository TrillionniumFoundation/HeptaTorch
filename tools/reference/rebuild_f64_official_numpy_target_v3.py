"""Recover the real independent NumPy installation using an explicit empty target."""
import ast,fcntl,hashlib,json,os,shutil,stat,sys,time,traceback,types
from pathlib import Path
PRIOR=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1")
old_code=(PRIOR/"rebuild.py").read_bytes()
assert hashlib.sha256(old_code).hexdigest()=="11cdc08dde81bdf7ce6cfa58d2c8d79eb1123179b956aac7ec4c5ad8ac7c502d"
helper=old_code.decode().split("ROOT.mkdir(parents=True,exist_ok=False)",1)[0]
exec(compile(helper,"<unchanged prior complete inventory and byte reader>","exec"),globals())
ROOT=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3")
PREFIX=PRIOR/"private"
TARGET=ROOT/"numpy-installed"
R=ROOT/"report.json"
started=time.monotonic()
ROOT.mkdir(parents=True,exist_ok=False)
os.umask(0o022)
report=dict(schema="heptatorch.f64-noad.reference-official-numpy-target-recovery.v3",status="FAIL",
 shared_private_modified=False,old_failure_relabelled=False,actual_pip_executed=False,
 native_executed=False,Torch_executed=False,private_prefix=str(PREFIX),actual_install_target=str(TARGET))
try:
 payload=json.loads(sys.stdin.buffer.read());(ROOT/"rebuild.py").write_text(payload["source"])
 prior=json.loads((PRIOR/"report.json").read_bytes())
 failed=json.loads((PRIOR/"pip-install/process.json").read_bytes())
 need(prior["status"]=="FAIL" and failed["started"] and failed["exit_code"]==1
      and failed["stdout_EOF"] and failed["stderr_EOF"] and not failed["forced_cleanup"],"exact complete first pip failure retained")
 need((PRIOR/"pip-install/runner.stdout").read_bytes()==b""
      and sha((PRIOR/"pip-install/runner.stderr").read_bytes())=="f327860a94b20895b30d480f6df299780aea2ca1806a51dd27806705991f66ba",
      "actual retained externally-managed-prefix refusal")
 report["retained_pip_failure"]=dict(process=stable(PRIOR/"pip-install/process.json"),stdout=stable(PRIOR/"pip-install/runner.stdout"),stderr=stable(PRIOR/"pip-install/runner.stderr"))
 network_root=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v2")
 network=json.loads((network_root/"pip-install/process.json").read_bytes())
 need(network["started"] and network["exit_code"]==2 and network["stdout_EOF"] and network["stderr_EOF"]
      and sha((network_root/"pip-install/runner.stderr").read_bytes())=="4602d66bcb8b54c2e3b76e1596a8cb7e2517010769a5d30359ef6c73646273d1",
      "whole actual prior official URL ReadTimeout retained")
 report["retained_network_failure"]=dict(process=stable(network_root/"pip-install/process.json"),stdout=stable(network_root/"pip-install/runner.stdout"),stderr=stable(network_root/"pip-install/runner.stderr"))
 copied=json.loads((PRIOR/"copied-before-pip.json").read_bytes())
 need(inventory(PREFIX)==copied,"all17482 independent copied physical files unchanged by first failed pip")
 before=json.loads((PRIOR/"shared-before.json").read_bytes())
 original_manifest_raw=OLD_MANIFEST.read_bytes()
 need(sha(original_manifest_raw)==OLD_MANIFEST_SHA,"unchanged complete original shared manifest")
 with (OLD/"strict-oracle.lock").open("r+b") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);need(inventory(OLD)==before,"all shared files still exactly original");fcntl.flock(lock,fcntl.LOCK_UN)
 need(shutil.disk_usage("/data").free>=8*(1<<30),"full same-run installed target and source-copy capacity")
 supervisor_raw=(SOURCE/"tests/current_runtime_process.py").read_bytes();need(sha(supervisor_raw)==SUPERVISOR_SHA,"unchanged complete process-tree supervisor")
 S=types.ModuleType("f64_numpy_target_original_supervisor");S.__file__=str(SOURCE/"tests/current_runtime_process.py");sys.modules[S.__name__]=S
 exec(compile(supervisor_raw,S.__file__,"exec",dont_inherit=True,optimize=0),S.__dict__)
 def execute(label,argv,timeout):
  out=ROOT/label;out.mkdir()
  dump(out/"request.json",dict(argv=list(map(str,argv)),cwd=str(ROOT),timeout_seconds=timeout,environment=dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8")))
  receipt=S.execute(list(map(str,argv)),out,timeout,cwd=ROOT,mirror_stderr=False);dump(out/"process.json",receipt)
  if label=="pip-install":report.update(actual_pip_executed=receipt["started"],pip_exit_code=receipt["exit_code"])
  need(receipt["argv"]==list(map(str,argv)) and receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
   and not receipt.get("timed_out") and not receipt["forced_cleanup"] and not receipt.get("execution_error") and not receipt.get("error")
   and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[] and receipt["terminated_process_groups"]==[],"complete actual owned child: "+label)
  for channel in ("stdout","stderr"):
   row=stable(out/("runner."+channel));need(row["bytes"]==receipt[channel+"_bytes"] and row["sha256"]==receipt[channel+"_sha256"],"full actual process stream")
  return receipt
 requirement=(SOURCE/"compatibility/pytorch-reference-requirements.txt").read_bytes()
 need(requirement==(PRIOR/"reference-requirements.txt").read_bytes(),"same entire original support requirement")
 (ROOT/"reference-requirements.txt").write_bytes(requirement)
 lines=[s.strip() for s in requirement.decode().splitlines() if s.strip() and not s.lstrip().startswith("#")]
 need(len(lines)==1,"all original support requirements consist of exactly one pinned NumPy URL")
 url,digest=lines[0].split("#sha256=")
 need(url.startswith("https://files.pythonhosted.org/") and digest=="0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28","same fixed original URL, filename and archive SHA")
 pip_report=ROOT/"official-numpy-install.json"
 pipargv=[PREFIX/"bin/python3.12","-I","-B","-m","pip","install","--disable-pip-version-check","--no-input","--no-cache-dir","--no-compile",
  "--target",TARGET,"--ignore-installed","--no-deps","--require-hashes","--only-binary=:all:","--progress-bar","off","--timeout","300","--retries","3",
  "--report",pip_report,"-r",ROOT/"reference-requirements.txt"]
 need(not TARGET.exists(),"new empty explicit installation target")
 report["pip_process"]=execute("pip-install",pipargv,2400)
 pip=json.loads(pip_report.read_bytes());need(len(pip["install"])==1,"one genuinely installed support package")
 row=pip["install"][0]
 need(row["metadata"]["name"].lower()=="numpy" and row["metadata"]["version"]=="2.3.5" and row["requested"] is True
      and row["download_info"]["url"]==url and row["download_info"]["archive_info"]["hashes"]["sha256"]==digest,
      "all unchanged original support-receipt predicates satisfied by real official pip")
 need(inventory(PREFIX)==copied,"explicit target installation did not modify any copied Python or shared NumPy")
 actual_target=inventory(TARGET);dump(ROOT/"actual-target-inventory.json",actual_target)
 mapped={}
 for name,pin in actual_target.items():
  if name.startswith("bin/"):
   need(name in ("bin/f2py","bin/numpy-config"),"exact two actual NumPy entry scripts")
   relative=name
  else:
   need(name.startswith(("numpy/","numpy.libs/","numpy-2.3.5.dist-info/")),"only complete actual NumPy distribution")
   relative="lib/python3.12/site-packages/"+name
  need(relative not in mapped,"one-to-one installed-to-private file mapping")
  mapped[relative]=dict(source=str(TARGET/name),source_identity=pin)
 allowed=lambda n:(n.startswith(("lib/python3.12/site-packages/numpy/","lib/python3.12/site-packages/numpy.libs/","lib/python3.12/site-packages/numpy-2.3.5.dist-info/")) or n in ("bin/f2py","bin/numpy-config"))
 need(set(mapped)=={n for n in copied if allowed(n)},"all and only same-version original NumPy files have actual new installed sources")
 for relative,row in mapped.items():shutil.copy2(row["source"],PREFIX/relative)
 installed=inventory(PREFIX)
 need(set(installed)==set(copied) and len(installed)==17482,"entire private census retained without omissions")
 need(all(compact(installed[n])==compact(row["source_identity"]) for n,row in mapped.items()),"every loaded private NumPy file is exact actual installed source bytes and mode")
 need(all(installed[n]==copied[n] for n in installed if n not in mapped),"all non-NumPy private files retain complete physical identity")
 direct=json.loads((PREFIX/"lib/python3.12/site-packages/numpy-2.3.5.dist-info/direct_url.json").read_bytes())
 need(direct["url"]==url and direct["archive_info"]["hashes"]["sha256"]==digest,"actual installed and privately copied NumPy URL and artifact")
 verify_code="import json,sys,numpy;from pathlib import Path;p=Path(sys.argv[1]).resolve();assert numpy.__version__=='2.3.5';assert Path(numpy.__file__).resolve().is_relative_to(p);assert all(Path(x).resolve().is_relative_to(p) for x in sys.path);assert numpy.array([1,2],dtype=numpy.float32).sum()==3;print(json.dumps(dict(version=numpy.__version__,module=numpy.__file__,prefix=sys.prefix,path=sys.path)))"
 report["actual_numpy_process"]=execute("numpy-import",[PREFIX/"bin/python3.12","-I","-B","-c",verify_code,PREFIX],120)
 need(inventory(PREFIX)==installed and inventory(TARGET)==actual_target,"all complete installed and copied bytes remain unchanged after import")
 dump(ROOT/"installed-to-private-map.json",mapped);dump(ROOT/"private-after-copy.json",installed)
 newmanifest={}
 for name,record in installed.items():
  if name=="strict-oracle.lock":continue
  origin=(dict(kind="actual-official-pip-installed-file-copy",receipt=str(pip_report),url=url,archive_sha256=digest,**mapped[name])
          if name in mapped else dict(kind="unchanged-complete-original-private-copy",path=str(OLD/name),source=before[name]))
  newmanifest[name]=dict(compact(record),origin=origin)
 dump(ROOT/"private-installation-manifest.json",newmanifest)
 manifest_raw=(ROOT/"private-installation-manifest.json").read_bytes();manifest_sha=sha(manifest_raw)
 need(len(newmanifest)==17481,"all original private files plus separate empty lock")
 with (OLD/"strict-oracle.lock").open("r+b") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  shared_after=inventory(OLD);need(shared_after==before and OLD_MANIFEST.read_bytes()==original_manifest_raw,"full shared original prefix unchanged after real separate installation")
  dump(ROOT/"shared-after.json",shared_after);fcntl.flock(lock,fcntl.LOCK_UN)
 shutil.copytree(SOURCE,DEST,copy_function=shutil.copy2)
 (DEST/"build/pytorch-reference-support-install.json").write_bytes(pip_report.read_bytes())
 old_driver=(SOURCE/"tests/common2019_originalf64view_v1/driver.py").read_bytes();need(sha(old_driver)==OLD_DRIVER_SHA,"entire frozen original driver")
 old='MANIFEST_SHA = "'+OLD_MANIFEST_SHA+'"';new='MANIFEST_SHA = "'+manifest_sha+'"'
 old_text=old_driver.decode();need(old_text.count(old)==1,"single exact whole-private manifest pin")
 derived=old_text.replace(old,new);need(derived.replace(new,old)==old_text,"complete original driver inverse")
 driver_dir=DEST/"tests/common2019_originalf64view_official_numpy_v2";driver_dir.mkdir()
 (driver_dir/"driver.py").write_text(derived)
 dump(driver_dir/"driver-inverse.json",dict(original_sha256=OLD_DRIVER_SHA,derived_sha256=sha(derived.encode()),before=old,after=new,
  whole_source_inverse_exact=True,original_numeric_Owner_reference_and_transport_bodies_unchanged=True))
 delta=[]
 def content_hash(path):
  h=hashlib.sha256()
  with path.open("rb") as stream:
   for part in iter(lambda:stream.read(1<<20),b""):h.update(part)
  return h.hexdigest()
 for directory,subdirs,files in os.walk(SOURCE):
  for name in files:
   rel=Path(directory).relative_to(SOURCE)/name;a,b=SOURCE/rel,DEST/rel
   hashes=(content_hash(a),content_hash(b))
   if hashes[0]!=hashes[1]:delta.append(dict(path=str(rel),before_sha256=hashes[0],after_sha256=hashes[1]))
 need([r["path"]for r in delta]==["build/pytorch-reference-support-install.json"],"only genuine support receipt differs in copied predecessor files")
 need(inventory(PREFIX)==installed and inventory(TARGET)==actual_target,"whole actual input populations unchanged")
 report.update(status="PASS_INDEPENDENT_OFFICIAL_NUMPY_INSTALL_COPY_AND_FULL_PREFIX_CUSTODY",
  new_manifest=dict(path=str(ROOT/"private-installation-manifest.json"),bytes=len(manifest_raw),sha256=manifest_sha),
  actual_official_numpy_pip_report=stable(pip_report),private_files=17482,original_private_files=17482,
  actual_installed_numpy_files=len(actual_target),whole_installed_to_private_copy_map=stable(ROOT/"installed-to-private-map.json"),
  source_delta=delta,driver_path=str(driver_dir/"driver.py"),derived_driver_sha256=sha(derived.encode()),
  full_original_outer_driver_inverse=True,complete_shared_private_before_after_equal=True,
  complete_non_numpy_entities_unchanged=True,exact_fixed_official_support_URL_and_SHA_in_genuine_pip_report=True)
except BaseException as error:
 report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
finally:
 report["elapsed_seconds"]=time.monotonic()-started;dump(R,report)
 print(json.dumps({k:report.get(k) for k in ("status","error","elapsed_seconds","new_manifest","derived_driver_sha256","private_files","actual_pip_executed","pip_exit_code")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_INDEPENDENT_OFFICIAL_NUMPY_INSTALL_COPY_AND_FULL_PREFIX_CUSTODY" else 1)

