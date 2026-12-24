#!/usr/bin/env python3
"""Restore and verify every archived evidence file, including original failures and native streams."""
import argparse,base64,hashlib,io,json,os,pathlib,stat,sys,tarfile,time
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def put(p,b,mode=0o600):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:
  assert f.write(b)==len(b);f.flush();os.fchmod(f.fileno(),mode);os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def safe(rel):
 p=pathlib.PurePosixPath(rel);assert not p.is_absolute()and".."not in p.parts and p.parts and str(p)==rel;return p
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--archive",required=True,choices=["complete","public","structural"]);ap.add_argument("--archive-index-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
I=json.loads(read(P/"archives"/a.archive/"INDEX.json",a.archive_index_sha256));O=pathlib.Path(a.output).absolute();assert not O.exists()and O!=P and O not in P.parents and P not in O.parents;O.mkdir(parents=True,mode=0o700);put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
archive=O/"complete-evidence.tar.xz";sha=hashlib.sha256();size=0
with archive.open("xb")as f:
 for part in I["parts"]:
  b=base64.b64decode(read(P/safe(part["file"]),part["encoded"]),validate=True);assert pin(b)==part["raw"];f.write(b);sha.update(b);size+=len(b)
 f.flush();os.fsync(f.fileno())
assert dict(bytes=size,sha256=sha.hexdigest())==I["archive"];read(archive,I["archive"]);D=O/"restored";D.mkdir(mode=0o700);byhash={}
with tarfile.open(archive,"r:xz")as tar:
 first=tar.next();assert first.name=="MANIFEST.json"and first.isfile()and first.mode==0o600;mb=tar.extractfile(first).read();assert pin(mb)==I["manifest"];M=json.loads(mb);put(O/"ORIGINAL_FILES.json",mb)
 assert M["files_count"]==I["files"]==len(M["files"])and M["total_file_bytes"]==I["raw_bytes"]and M["unique_contents"]==len(M["contents"])
 for rel,e in M["files"].items():safe(rel);byhash.setdefault(e["sha256"],[]).append(rel);assert M["contents"][e["sha256"]]=={k:e[k]for k in("bytes","sha256")}
 assert set(byhash)==set(M["contents"])and sum(e["bytes"]for e in M["files"].values())==I["raw_bytes"]
 for rel in M["directories"]:(D/safe(rel)).mkdir(parents=True,exist_ok=True)
 seen=set()
 while (member:=tar.next())is not None:
  assert member.isfile()and member.mode==0o600 and member.name.startswith("contents/");name=member.name[len("contents/"):];assert len(name)==64 and name in M["contents"]and name not in seen and member.size==M["contents"][name]["bytes"];seen.add(name);raw=tar.extractfile(member).read();assert pin(raw)==M["contents"][name]
  for rel in byhash[name]:
   mode=int(M["files"][rel]["physical"]["st_mode"])&0o777;put(D/safe(rel),raw,mode)
 assert seen==set(M["contents"])
assert {p.relative_to(D).as_posix()for p in D.rglob("*")if p.is_file()}==set(M["files"])
assert {p.relative_to(D).as_posix()for p in D.rglob("*")if p.is_dir()}==set(M["directories"])
restored={}
for rel,e in M["files"].items():
 p=D/rel;raw=read(p,e);assert int(watch[str(p)]["physical"]["st_mode"])&0o777==int(e["physical"]["st_mode"])&0o777;restored[rel]=watch[str(p)]
for path,e in list(watch.items()):read(path,e)
out=put(O/"RESTORED_FILES.json",enc(restored));rp=put(O/"REPORT.json",enc(dict(schema="heptatorch.complete-byte-evidence-restore.r46.v1",status="PASS_ACTUAL_COMPLETE_RESTORE",archive_group=a.archive,index_sha256=a.archive_index_sha256,archive=I["archive"],manifest=I["manifest"],files=I["files"],bytes=I["raw_bytes"],all_raw_bytes_modes_and_membership_equal=True,all_original_physical_metadata_preserved_in_manifest=True,restored_physical_metadata_independently_measured=True,all_restored_files_nlink1=True,all_bound_input_and_restored_bytes_and9_fields_unchanged=True,restored_files=out,original_failures_unmodified=True,numerical_cases_reexecuted=False)))
print(json.dumps(dict(status="PASS_ACTUAL_COMPLETE_RESTORE",report=rp,files=I["files"],bytes=I["raw_bytes"]),sort_keys=True),flush=True)
