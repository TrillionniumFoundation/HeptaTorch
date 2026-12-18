#!/usr/bin/env python3
"""Archive complete selected original preparation evidence without modifying inputs."""
import gzip,hashlib,io,json,lzma,os,stat,sys,tarfile,traceback
from pathlib import Path
ROOT=Path("/tmp/heptatorch-deployment-preparation-failures-archive-c10d-v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def identity(p):
 s=p.lstat();return {k:getattr(s,k)for k in FIELDS}
def stable(p):
 p=p.absolute();assert p.resolve(strict=True)==p
 before=identity(p);assert stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  assert {k:getattr(os.fstat(fd),k)for k in FIELDS}==before
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  assert len(b)==before["st_size"] and before==identity(p)=={k:getattr(os.fstat(fd),k)for k in FIELDS}
 finally:os.close(fd)
 return b,before
def digest(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):
 with p.open("xb")as f:f.write((json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
assert tuple(sys.version_info[:3])==(3,12,16)and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not ROOT.exists();ROOT.mkdir(mode=0o700)
program=Path(__file__).read_bytes()
with(ROOT/"executed.py").open("xb")as f:f.write(program)
report=dict(schema="heptatorch.preparation.failures.complete-selected-evidence-archive.v1",status="FAIL",files=[],not_included=[],compiler_executed=False,native_HIA_executed=False,Torch_executed_here=False,reference_qualification_transferred=False,validation_qualification_transferred=False)
paths={}
def file(role,p,name=None):
 assert p.is_file()and not p.is_symlink()
 archive=role+"/"+(p.name if name is None else name)
 assert archive not in paths and not Path(archive).is_absolute() and ".."not in Path(archive).parts
 paths[archive]=p
def tree(role,p):
 assert p.is_dir()and not p.is_symlink()
 for q in sorted(p.rglob("*")):
  assert not q.is_symlink()
  if q.is_file():file(role,q,q.relative_to(p).as_posix())
  else:assert q.is_dir()
try:
 first=Path("/tmp/heptatorch-reference31216-desktop-c10d-v1/prepared-v1")
 for name in ("executed.py","report.json","report.json.gz","runtime-copy.json","installer-source-inverse.json"):file("reference-first",first/name)
 tree("reference-first/processes",first/"processes")
 tree("reference-first/private-copy-a",first/"private-copy-a")
 tree("reference-first/derived",first/"derived")
 env=first/"environment-a"
 for p in sorted(env.iterdir()):
  if p.name in ("inputs","wheels"):
   report["not_included"].append(dict(path=str(p),reason="large immutable runtime/wheel payloads retained in original source location; exact identities are bound by the archived original reports"))
  elif p.is_dir():tree("reference-first/environment-a/"+p.name,p)
  else:file("reference-first/environment-a",p)
 for version in ("v2","v3"):
  base=Path("/tmp/heptatorch-final3485-validation-git-c10d-"+version)/"data-v1"
  for name in ("executed.py","report.json","report.json.gz","summary.json"):file("validation-"+version,base/name)
  tree("validation-"+version+"/processes",base/"processes")
  tree("validation-"+version+"/basis",base/"basis")
  report["not_included"].append(dict(path=str(base/"git-repository"),reason="incomplete Git object database is not presented as a completed fixture tree"))
 for role,location in (
  ("validation-partial-observation","/tmp/heptatorch-validation2829-attempt1-observation-c10d-v1"),
  ("validation-response-diagnostic","/tmp/heptatorch-validation2829-response-diagnostic-c10d-v1"),
  ("validation-response-git-correction","/tmp/heptatorch-validation2829-response-git-correction-c10d-v1")):
  base=Path(location);assert base.is_dir()
  for p in sorted(base.iterdir()):
   if p.is_file()and p.suffix in (".py",".json",".gz"):file(role,p)
   else:report["not_included"].append(dict(path=str(p),reason="network probe body or unrelated directory remains in its original location; archived reports retain actual whole payload identities"))
 mode=Path("/tmp/heptatorch-reference31216-full-mode-observation-c10d-v1")
 file("reference-mode-observation",mode/"executed.py")
 tree("reference-mode-observation/actual-pip-source",mode/"actual-pip-source")
 total=0
 for name,p in sorted(paths.items()):
  b,physical=stable(p);total+=len(b)
  assert total<=100*(1<<20),"bounded selected evidence"
  report["files"].append(dict(archive_path=name,source=str(p),bytes=len(b),sha256=digest(b),physical=physical))
 archive=ROOT/"complete-selected-evidence.tar.xz"
 with lzma.LZMAFile(archive,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as packed:
  with tarfile.open(fileobj=packed,mode="w|")as tar:
   for row in report["files"]:
    b,physical=stable(Path(row["source"]));assert physical==row["physical"]and len(b)==row["bytes"]and digest(b)==row["sha256"]
    info=tarfile.TarInfo(row["archive_path"]);info.size=len(b);info.mode=stat.S_IMODE(physical["st_mode"]);info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
    tar.addfile(info,io.BytesIO(b))
 packed,packed_phys=stable(archive);decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed)
 assert decoder.eof and not decoder.unused_data
 expected={r["archive_path"]:r for r in report["files"]}
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as tar:
  members=tar.getmembers();assert len(members)==len(expected) and len({m.name for m in members})==len(expected)
  for m in members:
   assert m.name in expected and m.isfile();r=expected[m.name];b=tar.extractfile(m).read()
   assert len(b)==r["bytes"]and digest(b)==r["sha256"]and m.mode==stat.S_IMODE(r["physical"]["st_mode"])
 for row in report["files"]:
  b,physical=stable(Path(row["source"]));assert physical==row["physical"]and len(b)==row["bytes"]and digest(b)==row["sha256"]
 assert Path(__file__).read_bytes()==program
 report.update(status="PASS_COMPLETE_SELECTED_FAILURE_EVIDENCE_ARCHIVE_ONLY",complete_selected_files=len(paths),complete_selected_bytes=total,archive_bytes=len(packed),archive_sha256=digest(packed),tar_bytes=len(raw),archive_physical=packed_phys,all_selected_file_postreads_unchanged=True,all_tar_members_modes_and_full_payloads_verified=True,full_XZ_CRC_and_EOF_verified=True)
except BaseException:report["error"]=traceback.format_exc()
dump(ROOT/"index.json",report)
print(json.dumps({k:v for k,v in report.items()if k not in ("files","not_included","archive_physical")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
