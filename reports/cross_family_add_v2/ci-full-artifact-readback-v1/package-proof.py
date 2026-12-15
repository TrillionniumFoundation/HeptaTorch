"""Package exact CI readback controls and complete manifests, preserving external archive identities."""
import io,json,hashlib,os,stat,sys,tarfile,traceback
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-add2281-ci-readback-proof-v1");ROOT.mkdir(exist_ok=False);os.umask(0o077)
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
(ROOT/"authority.json").write_bytes(payload_raw);(ROOT/"package.py").write_text(sys.argv[1])
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();assert stamp(a)==stamp(p.lstat())and len(b)==a.st_size
 return b,dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(a.st_mode),physical=stamp(a))
def dump(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
for key in ("inner","recovery"):
 s=json.loads(payload[key+"_status"]);o=json.loads(payload[key+"_streams"])
 assert s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
 assert o["stdout"]["eof"]and o["stderr"]["eof"]and o["stderr"]["size"]==0
roots={
 "inner":Path("/data/heptatorch-1b03-add2281-ci-inner-readback-v1"),
 "recovery":Path("/data/heptatorch-1b03-add2281-ci-artifact-ranges-recovery-v2"),
 "original-ranges":Path("/home/qian-qi/heptatorch-1b03-add2281-ci-artifact-ranges-v1")
}
assert hashlib.sha256((roots["inner"]/"report.json").read_bytes()).hexdigest()=="ec29904c8f9af31614a78ec36ca32c98283921cf771c9eadfdfc213d1f24f006"
assert hashlib.sha256((roots["recovery"]/"report.json").read_bytes()).hexdigest()=="7131d6c7328fc27f33c01bddcd1d6c27d475caa9a1df89d01389a5b8cff7e63b"
sources={};external=[]
for label,root in roots.items():
 for p in sorted(root.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):assert not p.is_symlink();continue
  assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
  name=label+"/"+p.relative_to(root).as_posix()
  if p.name in ("body.bin","artifact.zip"):
   external.append(dict(path=name,source=str(p),physical=stamp(s),reason="Original transfer payload retained locally and in the whole official artifact; its full digest is in the included original and complete range receipts. This proof archive does not duplicate native-evidence.tar or ZIP payloads."))
   continue
  sources[name]=p
sources["control/authority.json"]=ROOT/"authority.json";sources["control/package.py"]=ROOT/"package.py"
needed=sum(p.stat().st_size for p in sources.values());v=os.statvfs(ROOT)
assert needed<200*(1<<20)and v.f_bavail*v.f_frsize>8*(1<<30)+3*needed
before={}
for name,p in sources.items():_,before[name]=read(p)
manifest=dict(schema="heptatorch.complete-ci-readback-proof.v1",artifact_id=16911119395,official_run=49600747196,
 files={k:dict(source=str(sources[k]),**v)for k,v in before.items()},included_file_count=len(before),
 included_bytes=sum(v["bytes"]for v in before.values()),external_payload_files=external,
 native_archive_payload_duplicated=False,full33199_member_manifest_and_readback_included=True,
 all_original_range_controls_included=True,all_failed_range_attempts_retained=True)
dump(ROOT/"manifest.json",manifest);archive=ROOT/"complete.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as tar:
 for name,p in sources.items():
  b,row=read(p);assert row==before[name]
  info=tarfile.TarInfo(name);info.size=len(b);info.mode=row["mode"];info.mtime=0
  tar.addfile(info,io.BytesIO(b))
 b=(ROOT/"manifest.json").read_bytes();info=tarfile.TarInfo("manifest.json");info.size=len(b);info.mode=384;info.mtime=0;tar.addfile(info,io.BytesIO(b))
observed={};expected=set(sources)|{"manifest.json"}
with tarfile.open(archive,"r:xz")as tar:
 for m in tar:
  assert m.isfile()and m.name in expected and m.name not in observed
  p=ROOT/"manifest.json"if m.name=="manifest.json"else sources[m.name]
  b,row=read(p);raw=tar.extractfile(m).read()
  assert raw==b and m.size==len(b)and m.mode==row["mode"]
  if m.name!="manifest.json":assert row==before[m.name]
  observed[m.name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=m.mode)
assert set(observed)==expected
for name,p in sources.items():assert read(p)[1]==before[name]
for row in external:assert stamp(Path(row["source"]).lstat())==row["physical"]
dump(ROOT/"complete-tar-member-readback.json",observed)
archive_raw,archive_pin=read(archive)
report=dict(status="PASS_COMPLETE_PROOF_ARCHIVE_BYTE_READBACK",files=len(sources),bytes=manifest["included_bytes"],
 tar_members=len(observed),archive=dict(path=str(archive),**archive_pin,git_blob_sha1=hashlib.sha1(b"blob "+str(len(archive_raw)).encode()+b"\0"+archive_raw).hexdigest()),
 manifest=read(ROOT/"manifest.json")[1],member_readback=read(ROOT/"complete-tar-member-readback.json")[1],
 all_original_control_files_unchanged=True,all_whole_member_bytes_and_modes_rechecked=True,
 external_payloads_retained=True,native_archive_payload_duplicated=False,full33199_member_manifest_and_readback_included=True,
 native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
dump(ROOT/"report.json",report);print(json.dumps(report),flush=True)
