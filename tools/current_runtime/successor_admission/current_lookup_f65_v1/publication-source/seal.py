import base64,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
W=Path("/tmp/HeptaTorch-current-lookup-component-v1")
P=Path("/tmp/HeptaTorch-current-lookup-publication-v1")
N=P/"repository/tools/current_runtime/successor_admission/current_lookup_f65_v1"
N.mkdir(parents=True,exist_ok=False)
(N/"transport").mkdir()
(P/"work").mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def phy(p):
 s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
for sub in ("actual-v1","prefix-actual-v1"):
 ledger=json.loads((W/sub/"complete-input-identities.json").read_text())
 for name,row in ledger["files"].items():
  p=Path(name);b=p.read_bytes();s=phy(p)
  assert len(b)==row["bytes"] and sha(b)==row["sha256"]
  expected=row["physical"]
  observed=s if isinstance(expected,dict) else [s[k] for k in ("dev","ino","mode","nlink","bytes","mtime_ns","ctime_ns")]
  assert observed==expected,name
for control in ("control-v1","prefix-control-v1"):
 t=json.loads((W/control/"terminal.json").read_text())
 assert t["exit_code"]==0 and not t["timed_out"] and t["stdout_eof"] and t["stderr_eof"] and t["stderr"]["bytes"]==0
 for stream in ("stdout","stderr"):
  b=(W/control/(stream+".bin")).read_bytes()
  assert t[stream]==dict(bytes=len(b),sha256=sha(b))
files=sorted(p for p in W.rglob("*") if p.is_file())
rows=[]
for p in files:
 before=phy(p);b=p.read_bytes();assert phy(p)==before
 rows.append(dict(path=p.relative_to(W).as_posix(),bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(before["mode"]),original_path=str(p),original_physical=before))
archive=P/"work/originals.tar.gz"
class Hashed:
 def __init__(self,target):self.target=target;self.digest=hashlib.sha256();self.bytes=0
 def write(self,b):self.digest.update(b);self.bytes+=len(b);return self.target.write(b)
 def flush(self):return self.target.flush()
with archive.open("xb") as f:
 with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6) as z:
  h=Hashed(z)
  with tarfile.open(fileobj=h,mode="w|",format=tarfile.PAX_FORMAT) as t:
   for row in rows:
    p=W/row["path"];assert phy(p)==row["original_physical"]
    info=tarfile.TarInfo(row["path"]);info.size=row["bytes"];info.mode=row["mode"];info.mtime=0;info.uid=0;info.gid=0;info.uname="";info.gname=""
    with p.open("rb") as inp:t.addfile(info,inp)
    assert phy(p)==row["original_physical"]
  raw_pin=dict(bytes=h.bytes,sha256=h.digest.hexdigest())
 f.flush();os.fsync(f.fileno())
raw_hash=hashlib.sha256();raw_size=0
with gzip.open(archive,"rb") as f:
 for b in iter(lambda:f.read(65536),b""):raw_hash.update(b);raw_size+=len(b)
assert raw_pin==dict(bytes=raw_size,sha256=raw_hash.hexdigest())
seen=[]
with tarfile.open(archive,"r|gz") as t:
 for member in t:
  row=rows[len(seen)]
  assert member.isfile() and member.name==row["path"] and member.size==row["bytes"] and member.mode==row["mode"]
  digest=hashlib.sha256();size=0
  with t.extractfile(member) as archived,(W/row["path"]).open("rb") as original:
   while True:
    b=archived.read(65536);other=original.read(65536);assert b==other
    if not b:break
    digest.update(b);size+=len(b)
  assert size==row["bytes"] and digest.hexdigest()==row["sha256"]
  assert phy(W/row["path"])==row["original_physical"]
  seen.append(member.name)
assert len(seen)==len(rows)
encoded_parts=[]
whole=archive.read_bytes()
for offset in range(0,len(whole),48000):
 b=whole[offset:offset+48000];text=base64.b64encode(b)+b"\n"
 name=f"transport/part-{len(encoded_parts):05d}.b64"
 (N/name).write_bytes(text)
 assert base64.b64decode(text,validate=False)==b
 encoded_parts.append(dict(path=name,bytes=len(text),sha256=sha(text),decoded_bytes=len(b),decoded_sha256=sha(b),offset=offset))
manifest=dict(schema="heptatorch.current-lookup.complete-originals.v1",member_count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),files=rows)
save(N/"archive-manifest.json",manifest)
transport=dict(schema="heptatorch.current-lookup.transport.v1",archive=dict(bytes=len(whole),sha256=sha(whole)),raw_tar=raw_pin,parts=encoded_parts)
save(N/"transport-index.json",transport)
proof=json.loads((W/"actual-v1/proof.json").read_text())
prefix=json.loads((W/"prefix-actual-v1/proof.json").read_text())
status=dict(schema="heptatorch.current-lookup.scope.v1",status=proof["status"],source_sha256=proof["source_sha256"],source_functions=3752,
 member_count=len(rows),logical_bytes=manifest["logical_bytes"],archive=transport["archive"],
 proof=dict(bytes=(W/"actual-v1/proof.json").stat().st_size,sha256=sha((W/"actual-v1/proof.json").read_bytes())),
 controls=dict(bytes=(W/"actual-v1/controls.json").stat().st_size,sha256=sha((W/"actual-v1/controls.json").read_bytes())),
 prefix_proof=dict(bytes=(W/"prefix-actual-v1/proof.json").stat().st_size,sha256=sha((W/"prefix-actual-v1/proof.json").read_bytes())),
 original_gate_rejections=2,selector_cells=16,main_negative_controls=26,prefix_negative_controls=1,readonly_unique_functions=15,
 old_api_or_preflight_callback_modified=False,source33_qualified=False,original35_qualified=False,population_provenance_complete=False,
 owner_geometry_complete=False,default_promoted=False,full_rewrite_qualified=False,native_executed=False,Torch_executed=False)
save(N/"STATUS.json",status)
(N/"source").mkdir()
for p in sorted((W/"source").glob("*.py")):(N/"source"/p.name).write_bytes(p.read_bytes())
(N/"PROOF.md").write_bytes((W/"PROOF.md").read_bytes())
for sub in ("actual-v1","control-v1","prefix-actual-v1","prefix-control-v1"):
 dest=N/"evidence"/sub;dest.mkdir(parents=True)
 for p in sorted((W/sub).iterdir()):
  if p.is_file():(dest/p.name).write_bytes(p.read_bytes())
seal=dict(status="PASS_ALL_ORIGINALS_WHOLE_BYTE_AND_MODE_ARCHIVE_READBACK",member_count=len(rows),logical_bytes=manifest["logical_bytes"],archive=transport["archive"],raw_tar=raw_pin,
 parts=len(encoded_parts),all_source_and_record_members_recovered=True,full_original_input_physical_identity_recheck=True,archive_contains_unique_originals=True)
save(N/"evidence/archive-seal.json",seal)
save(P/"work/seal.json",seal)
print(json.dumps(seal,sort_keys=True),flush=True)
