#!/usr/bin/env python3
"""Archive complete selected original preparation evidence without modifying inputs."""
import gzip,hashlib,io,json,lzma,os,stat,sys,tarfile,traceback
from pathlib import Path
ROOT=Path("/tmp/heptatorch-reference31216-success-archive-c10d-v1")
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
report=dict(schema="heptatorch.reference31216.complete-selected-success-evidence-archive.v1",status="FAIL",files=[],not_included=[],compiler_executed=False,native_HIA_executed=False,Torch_executed_here=False,reference_qualification_transferred=False,validation_qualification_transferred=False)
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
 base=Path("/tmp/heptatorch-reference31216-desktop-c10d-v2")
 first=base/"prepared-v1"
 for name in ("executed-launcher.py","launch.json","creation-mode-probe"):file("reference-launch",base/name)
 for name in ("executed.py","report.json","report.json.gz","summary.json","runtime-copy.json","installer-source-inverse.json","complete-private-pair.json","snapshot-preparation.lock"):file("reference-success",first/name)
 for name in ("processes","private-copy-a","private-copy-b","derived","independent-original-snapshots"):tree("reference-success/"+name,first/name)
 for role in ("a","b"):
  env=first/("environment-"+role)
  for p in sorted(env.iterdir()):
   if p.name in ("inputs","wheels"):
    report["not_included"].append(dict(path=str(p),reason="large immutable runtime/wheel payloads remain in complete verified preparation; exact bytes and identities are bound by original reports"))
   elif p.is_dir():tree("reference-success/environment-"+role+"/"+p.name,p)
   else:file("reference-success/environment-"+role,p)
  repository=first/("repository-"+role)
  for p in sorted(repository.rglob("*")):
   assert not p.is_symlink()
   if p.is_file()and "build"not in p.relative_to(repository).parts:file("reference-success/repository-"+role,p,p.relative_to(repository).as_posix())
  build=repository/"build"
  for p in sorted(build.iterdir()):
   if p.is_file()and p.suffix in (".json",".lock",".txt"):file("reference-success/repository-"+role+"/build",p)
   else:report["not_included"].append(dict(path=str(p),reason="complete installed immutable snapshot or wheel remains at original validated location; full census is archived"))
 for name in ("bootstrap-runtime","installed-a","installed-b","reference-a","reference-b","pip-cache"):
  report["not_included"].append(dict(path=str(first/name),reason="large runtime/installation/cache payload remains at original location; all full private file census, source custody and snapshot metadata are archived"))

 total=0
 for name,p in sorted(paths.items()):
  b,physical=stable(p);total+=len(b)
  assert total<=256*(1<<20),"bounded selected evidence"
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
 report.update(status="PASS_COMPLETE_SELECTED_REFERENCE_SUCCESS_EVIDENCE_ARCHIVE_ONLY",complete_selected_files=len(paths),complete_selected_bytes=total,archive_bytes=len(packed),archive_sha256=digest(packed),tar_bytes=len(raw),archive_physical=packed_phys,all_selected_file_postreads_unchanged=True,all_tar_members_modes_and_full_payloads_verified=True,full_XZ_CRC_and_EOF_verified=True)
except BaseException:report["error"]=traceback.format_exc()
dump(ROOT/"index.json",report)
print(json.dumps({k:v for k,v in report.items()if k not in ("files","not_included","archive_physical")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
