import gzip,hashlib,importlib.util,json,os,stat,sys,traceback,types,zipfile
from pathlib import Path
base=Path("/tmp/heptatorch-reference31216-desktop-c10d-v1/prepared-v1")
repo=base/"repository-a";prefix=base/"reference-a"
wheel=base/"environment-a/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl"
out=Path("/tmp/heptatorch-reference31216-full-mode-observation-c10d-v1");assert not out.exists();out.mkdir()
(out/"executed.py").write_text(sys.stdin.read())
fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
bound={}
def read(p,expected=None):
 p=Path(p).absolute();a=p.lstat();assert p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1
 raw=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in fields)
 h=hashlib.sha256(raw).hexdigest();assert expected is None or h==expected
 row=dict(bytes=len(raw),sha256=h,physical={k:getattr(a,k)for k in fields})
 bound[str(p)]=row;return raw,row
def module(p,name,digest):
 raw,_=read(p,digest);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec"),m.__dict__);return m
report=dict(schema="heptatorch.reference31216.complete-wheel-mode-observation.v1",status="FAIL_COMPLETE_MODE_OBSERVATION",files=[],native_HIA_executed=False,Torch_executed=False,complete_reference_qualification=False)
try:
 old=os.umask(0o077);os.umask(old);report["observed_process_umask"]=old
 environment=module(repo/"tests/rankn_float_copysign_v1/reference_environment.py","unchanged_original_environment","04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1")
 custody=module(repo/"tests/pinned_reference_custody.py","unchanged_original_custody","fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e")
 wheel_raw,w=read(wheel,"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3");assert len(wheel_raw)==209530490;del wheel_raw
 def bind(p,expected=None):
  selected=wheel if Path(p)==repo/custody.WHEEL_ARCHIVE_PATH else Path(p)
  return read(selected,expected)[0]
 immutable=custody.immutable_members(custody.wheel_anchor(repo,bind))
 assert len(immutable)==12567 and sum(r["bytes"]for r in immutable.values())==751277549
 mismatched_bytes=[];mismatched_modes=[];mask_explained=0
 with zipfile.ZipFile(wheel)as archive:
  assert len(archive.namelist())==len(set(archive.namelist()))
  for info in archive.infolist():
   if info.is_dir()or info.filename not in immutable:continue
   declared=immutable[info.filename];expected=archive.read(info)
   assert len(expected)==declared["bytes"]and hashlib.sha256(expected).hexdigest()==declared["sha256"]and stat.S_IMODE(info.external_attr>>16)==declared["mode"]
   path=environment.mapped(prefix,info.filename);assert path.is_relative_to(prefix)
   raw,actual=read(path);expected_mode=custody.installed_mode(declared);mode=stat.S_IMODE(actual["physical"]["st_mode"])
   same=raw==expected
   if not same:mismatched_bytes.append(info.filename)
   if mode!=expected_mode:mismatched_modes.append(info.filename)
   if mode==(expected_mode&~old):mask_explained+=1
   report["files"].append(dict(member=info.filename,expected=declared,expected_installed_mode=expected_mode,actual=actual,actual_mode=mode,whole_bytes_equal=same,mode_equals_expected_masked_by_observed_umask=mode==(expected_mode&~old)))
 del raw,expected
 for relative in ("pip/_internal/operations/install/wheel.py","pip/_internal/utils/unpacking.py","pip/_internal/utils/misc.py"):
  p=base/"installed-a/lib/python3.12/site-packages"/relative;raw,row=read(p);target=out/"actual-pip-source"/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 report["pip_source_files"]={p:r for p,r in bound.items()if "/pip/_internal/"in p}
 assert len(report["files"])==12567 and not mismatched_bytes
 for path,row in list(bound.items()):
  raw,again=read(Path(path));assert again==row
 report.update(status="OBSERVED_COMPLETE_WHEEL_BYTES_AND_ALL_MODE_DIFFERENCES_ONLY",complete_members=12567,complete_bytes=751277549,
  byte_mismatches=mismatched_bytes,mode_mismatches=mismatched_modes,umask_explained_members=mask_explained,
  all_observed_files_physically_unchanged=True,all_archive_member_crc_verified=True)
except BaseException:report["error"]=traceback.format_exc()
report["source_inputs"]={p:r for p,r in bound.items()if not p.startswith(str(prefix)+"/")}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(raw);packed=gzip.compress(raw,mtime=0);assert gzip.decompress(packed)==raw;(out/"report.json.gz").write_bytes(packed)
summary={k:report.get(k)for k in ("status","complete_members","complete_bytes","observed_process_umask","umask_explained_members","error")}
summary.update(byte_mismatches=len(report.get("byte_mismatches",[])),mode_mismatches=len(report.get("mode_mismatches",[])),report_bytes=len(raw),report_sha256=hashlib.sha256(raw).hexdigest(),gzip_bytes=len(packed),gzip_sha256=hashlib.sha256(packed).hexdigest())
(out/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n");print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("OBSERVED_")else 1)
