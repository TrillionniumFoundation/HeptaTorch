import fcntl,hashlib,json,os,shutil,stat,sys,time,traceback,types
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1")
OLD=Path("/data/heptatorch-1b03-original35/private-v2")
OLD_MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
SOURCE=Path("/data/heptatorch-1b03-f64-view-common2019-src-v1")
DEST=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
PREFIX=ROOT/"private"
OLD_MANIFEST_SHA="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
OLD_DRIVER_SHA="34b3901d045eb45088b426d4eead664262b1c87003874632a9effefa77aee377"
R=ROOT/"report.json"
started=time.monotonic()
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def stable(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary singly linked input: "+str(path))
 h=hashlib.sha256()
 with path.open("rb") as stream:
  for part in iter(lambda:stream.read(1<<20),b""):h.update(part)
 after=path.lstat()
 physical=lambda s:{k:getattr(s,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink")}
 need(physical(before)==physical(after),"whole stable physical input")
 return dict(bytes=after.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(after.st_mode),physical=physical(after))
def inventory(root):
 rows={}
 for directory,subdirs,files in os.walk(root):
  need(not any((Path(directory)/n).is_symlink() for n in subdirs),"ordinary directories only")
  for name in files:
   p=Path(directory)/name;need(p.suffix not in (".pyc",".pyo"),"no newly compiled bytecode")
   rows[str(p.relative_to(root))]=stable(p)
 return rows
def compact(row):return {k:row[k] for k in ("bytes","sha256","mode")}
ROOT.mkdir(parents=True,exist_ok=False)
os.umask(0o022)
report=dict(schema="heptatorch.f64-noad.reference-official-numpy-rebuild.v1",status="FAIL",
 shared_private_modified=False,old_failure_relabelled=False,actual_pip_executed=False,
 native_executed=False,Torch_executed=False,source=str(SOURCE),destination=str(DEST),private_prefix=str(PREFIX))
try:
 need(shutil.disk_usage("/data").free>=12*(1<<30),"full independent copy and retained failure budget")
 payload=json.loads(sys.stdin.buffer.read());(ROOT/"rebuild.py").write_text(payload["source"])
 original_manifest_raw=OLD_MANIFEST.read_bytes()
 need(sha(original_manifest_raw)==OLD_MANIFEST_SHA,"whole original fixed private manifest")
 manifest=json.loads(original_manifest_raw)
 (ROOT/"original-copy-manifest.json").write_bytes(original_manifest_raw)
 with (OLD/"strict-oracle.lock").open("r+b") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  before=inventory(OLD)
  need(set(before)==set(manifest)|{"strict-oracle.lock"} and len(before)==17482,"exact complete original private census")
  for name,row in before.items():
   if name!="strict-oracle.lock":need(compact(row)=={k:manifest[name][k] for k in ("bytes","sha256","mode")},"original whole manifest member")
   else:need(compact(row)==dict(bytes=0,sha256=sha(b""),mode=420),"original empty shared lock")
  dump(ROOT/"shared-before.json",before)
  shutil.copytree(OLD,PREFIX,copy_function=shutil.copy2)
  copied=inventory(PREFIX)
  need(set(copied)==set(before) and all(compact(copied[n])==compact(before[n]) for n in before),"entire independent copy retains all bytes and modes")
  need(all(copied[n]["physical"]["st_ino"]!=before[n]["physical"]["st_ino"] or copied[n]["physical"]["st_dev"]!=before[n]["physical"]["st_dev"] for n in before),"private files never alias source inodes")
  need(inventory(OLD)==before and OLD_MANIFEST.read_bytes()==original_manifest_raw,"full shared installation unchanged during copy")
  fcntl.flock(lock,fcntl.LOCK_UN)
 dump(ROOT/"copied-before-pip.json",copied)
 supervisor_raw=(SOURCE/"tests/current_runtime_process.py").read_bytes()
 need(sha(supervisor_raw)==SUPERVISOR_SHA,"whole original supervisor")
 S=types.ModuleType("f64_real_numpy_install_supervisor");S.__file__=str(SOURCE/"tests/current_runtime_process.py");sys.modules[S.__name__]=S
 exec(compile(supervisor_raw,S.__file__,"exec",dont_inherit=True,optimize=0),S.__dict__)
 def execute(label,argv,timeout):
  out=ROOT/label;out.mkdir()
  dump(out/"request.json",dict(argv=list(map(str,argv)),cwd=str(ROOT),timeout_seconds=timeout,environment=dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8")))
  receipt=S.execute(list(map(str,argv)),out,timeout,cwd=ROOT,mirror_stderr=False)
  dump(out/"process.json",receipt)
  need(receipt["argv"]==list(map(str,argv)) and receipt["started"] and receipt["exit_code"]==0
   and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt.get("timed_out") and not receipt["forced_cleanup"]
   and not receipt.get("execution_error") and not receipt.get("error") and receipt["cleanup_errors"]==[]
   and receipt["running_descendants_after_cleanup"]==[] and receipt["terminated_process_groups"]==[],"complete actual owned child: "+label)
  for channel in ("stdout","stderr"):
   row=stable(out/("runner."+channel));need(row["bytes"]==receipt[channel+"_bytes"] and row["sha256"]==receipt[channel+"_sha256"],"whole actual child stream")
  return receipt
 reloc_code="import json,sys;from pathlib import Path;p=Path(sys.argv[1]).resolve();assert Path(sys.prefix).resolve()==p and Path(sys.exec_prefix).resolve()==p;assert all(Path(x).resolve().is_relative_to(p) for x in sys.path);print(json.dumps(dict(prefix=sys.prefix,executable=sys.executable,path=sys.path)))"
 report["relocated_python_process"]=execute("relocated-python",[PREFIX/"bin/python3.12","-I","-B","-c",reloc_code,PREFIX],60)
 requirement=(SOURCE/"compatibility/pytorch-reference-requirements.txt").read_bytes()
 (ROOT/"reference-requirements.txt").write_bytes(requirement)
 lines=[s.strip() for s in requirement.decode().splitlines() if s.strip() and not s.lstrip().startswith("#")]
 need(len(lines)==1,"one original fixed support requirement")
 url,digest=lines[0].split("#sha256=")
 need(url.startswith("https://files.pythonhosted.org/") and digest=="0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28","original fixed official URL and artifact hash")
 pip_report=ROOT/"official-numpy-install.json"
 pipargv=[PREFIX/"bin/python3.12","-I","-B","-m","pip","install","--disable-pip-version-check","--no-input","--no-cache-dir","--no-compile",
  "--force-reinstall","--no-deps","--require-hashes","--only-binary=:all:","--timeout","60","--retries","2","--report",pip_report,"-r",ROOT/"reference-requirements.txt"]
 report["pip_process"]=execute("pip-install",pipargv,900);report["actual_pip_executed"]=True
 pip=json.loads(pip_report.read_bytes())
 need(len(pip["install"])==1,"only fixed NumPy actually installed")
 row=pip["install"][0]
 need(row["metadata"]["name"].lower()=="numpy" and row["metadata"]["version"]=="2.3.5" and row["requested"] is True
  and row["download_info"]["url"]==url and row["download_info"]["archive_info"]["hashes"]["sha256"]==digest,"genuine official-url pip install receipt satisfies unchanged original predicate")
 verify_code="import json,sys,numpy;from pathlib import Path;p=Path(sys.argv[1]).resolve();assert numpy.__version__=='2.3.5';assert Path(numpy.__file__).resolve().is_relative_to(p);assert all(Path(x).resolve().is_relative_to(p) for x in sys.path);assert numpy.array([1,2],dtype=numpy.float32).sum()==3;print(json.dumps(dict(version=numpy.__version__,module=numpy.__file__,prefix=sys.prefix,path=sys.path)))"
 report["actual_numpy_process"]=execute("numpy-import",[PREFIX/"bin/python3.12","-I","-B","-c",verify_code,PREFIX],120)
 installed=inventory(PREFIX)
 need(set(installed)==set(copied) and len(installed)==17482,"entire same-version private census, no missing or extra file")
 allowed=lambda n:(n.startswith(("lib/python3.12/site-packages/numpy/","lib/python3.12/site-packages/numpy.libs/","lib/python3.12/site-packages/numpy-2.3.5.dist-info/")) or n in ("bin/f2py","bin/numpy-config"))
 changed=[n for n in installed if compact(installed[n])!=compact(copied[n])]
 need(changed and all(allowed(n) for n in changed),"only actual fixed NumPy installation changes")
 need(all(compact(installed[n])==compact(copied[n]) for n in installed if not allowed(n)),"all Python/Torch/other support entities unchanged")
 direct=json.loads((PREFIX/"lib/python3.12/site-packages/numpy-2.3.5.dist-info/direct_url.json").read_bytes())
 need(direct["url"]==url and direct["archive_info"]["hashes"]["sha256"]==digest,"actual installed NumPy direct URL equals genuine receipt")
 dump(ROOT/"private-after-pip.json",installed)
 newmanifest={}
 for name,record in installed.items():
  if name=="strict-oracle.lock":continue
  origin=(dict(kind="actual-official-fixed-numpy-pip-install",receipt=str(pip_report),url=url,archive_sha256=digest)
          if allowed(name) else dict(kind="complete-original-private-copy",path=str(OLD/name),source=before[name]))
  newmanifest[name]=dict(compact(record),origin=origin)
 dump(ROOT/"private-installation-manifest.json",newmanifest)
 manifest_new_raw=(ROOT/"private-installation-manifest.json").read_bytes();manifest_new_sha=sha(manifest_new_raw)
 need(len(newmanifest)==17481,"new independent manifest retains all original file population")
 with (OLD/"strict-oracle.lock").open("r+b") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  shared_after=inventory(OLD)
  need(shared_after==before and OLD_MANIFEST.read_bytes()==original_manifest_raw,"whole shared prefix unchanged after actual independent pip")
  dump(ROOT/"shared-after.json",shared_after)
  fcntl.flock(lock,fcntl.LOCK_UN)
 shutil.copytree(SOURCE,DEST,copy_function=shutil.copy2)
 (DEST/"build/pytorch-reference-support-install.json").write_bytes(pip_report.read_bytes())
 driver_path=SOURCE/"tests/common2019_originalf64view_v1/driver.py"
 old_driver=driver_path.read_bytes()
 need(sha(old_driver)==OLD_DRIVER_SHA,"exact complete retained first outer driver")
 old='MANIFEST_SHA = "'+OLD_MANIFEST_SHA+'"';new='MANIFEST_SHA = "'+manifest_new_sha+'"'
 text=old_driver.decode();need(text.count(old)==1,"single declared outer private manifest constant")
 derived=text.replace(old,new)
 need(derived.replace(new,old)==text,"whole original outer driver inverse")
 driver_dir=DEST/"tests/common2019_originalf64view_official_numpy_v2";driver_dir.mkdir()
 (driver_dir/"driver.py").write_text(derived)
 dump(driver_dir/"driver-inverse.json",dict(original_sha256=OLD_DRIVER_SHA,derived_sha256=sha(derived.encode()),
  before=old,after=new,whole_source_inverse_exact=True,original_numeric_Owner_reference_and_transport_bodies_unchanged=True))
 source_delta=[]
 for directory,subdirs,files in os.walk(SOURCE):
  for name in files:
   rel=Path(directory).relative_to(SOURCE)/name
   a,b=(SOURCE/rel).read_bytes(),(DEST/rel).read_bytes()
   if a!=b:source_delta.append(dict(path=str(rel),before_sha256=sha(a),after_sha256=sha(b)))
 need([x["path"]for x in source_delta]==["build/pytorch-reference-support-install.json"],"only genuine support receipt differs in copied predecessor stage")
 need(inventory(PREFIX)==installed,"entire new prefix remains unchanged after validation")
 report.update(status="PASS_INDEPENDENT_OFFICIAL_NUMPY_INSTALL_AND_FULL_PREFIX_CUSTODY",
  new_manifest=dict(path=str(ROOT/"private-installation-manifest.json"),bytes=len(manifest_new_raw),sha256=manifest_new_sha),
  actual_official_numpy_pip_report=stable(pip_report),private_files=17482,original_private_files=17482,
  changed_numpy_files=changed,source_delta=source_delta,driver_path=str(driver_dir/"driver.py"),
  derived_driver_sha256=sha(derived.encode()),full_original_outer_driver_inverse=True,
  complete_shared_private_before_after_equal=True,complete_non_numpy_entities_unchanged=True,
  exact_fixed_official_support_URL_and_SHA_in_genuine_pip_report=True)
except BaseException as error:
 report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
finally:
 report["elapsed_seconds"]=time.monotonic()-started
 dump(R,report)
 print(json.dumps({k:report.get(k) for k in ("status","error","elapsed_seconds","new_manifest","derived_driver_sha256","private_files","actual_pip_executed")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_INDEPENDENT_OFFICIAL_NUMPY_INSTALL_AND_FULL_PREFIX_CUSTODY" else 1)

