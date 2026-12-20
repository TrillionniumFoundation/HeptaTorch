"""Seal all fresh replay originals with exact-content references to already sealed inputs."""
import base64,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
P=Path("/tmp/HeptaTorch-predicate-prefix-publication-v1")
N=P/"repository/tools/current_runtime/successor_admission/current_predicate_prefix_f65_v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:json.dump(v,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
known={}
for row in json.loads((N/"archive-manifest.json").read_text())["files"]:
 known[(row["bytes"],row["sha256"],row["mode"])]=dict(kind="complete-original-member",member=row["path"])
archive_pin=json.loads((N/"transport-index.json").read_text())["archive"]
known[(archive_pin["bytes"],archive_pin["sha256"],0o644)]=dict(kind="complete-compressed-archive")
for p in sorted(N.rglob("*")):
 if p.is_file():
  b=p.read_bytes();key=(len(b),sha(b),stat.S_IMODE(p.stat().st_mode))
  if key not in known:known[key]=dict(kind="published-file",path=p.relative_to(N).as_posix())
rows=[];blobs={}
for name in ("independent-v3","independent-control-v3","complete-review-v1","complete-control-v1"):
 root=P/name
 for p in sorted(root.rglob("*")):
  if not p.is_file():continue
  before=physical(p);b=p.read_bytes();assert physical(p)==before
  key=(len(b),sha(b),stat.S_IMODE(before["mode"]))
  storage=known.get(key)
  if storage is None:
   digest=key[1];blobs[digest]=b;storage=dict(kind="saved-cas",sha256=digest)
  rows.append(dict(path=name+"/"+p.relative_to(root).as_posix(),source=str(p),
     bytes=len(b),sha256=key[1],mode=key[2],original_physical=before,storage=storage))
archive=P/"saved-replay-cas.tar.gz"
with archive.open("xb") as target:
 with gzip.GzipFile(fileobj=target,mode="wb",mtime=0,filename="",compresslevel=6) as gz:
  with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for digest,b in sorted(blobs.items()):
    info=tarfile.TarInfo("blobs/"+digest);info.size=len(b);info.mode=0o644;info.mtime=0
    tar.addfile(info,io.BytesIO(b))
 target.flush();os.fsync(target.fileno())
seen=set()
with tarfile.open(archive,"r|gz") as tar:
 for m in tar:
  b=tar.extractfile(m).read();digest=m.name[6:]
  assert m.isfile() and m.name=="blobs/"+sha(b) and b==blobs[digest] and m.mode==0o644
  seen.add(digest)
assert seen==set(blobs)
whole=archive.read_bytes();parts=[]
D=N/"saved-review";D.mkdir()
for offset in range(0,len(whole),48000):
 raw=whole[offset:offset+48000];b=base64.b64encode(raw)+b"\n";path="saved-review/part-"+str(len(parts)).zfill(5)+".b64"
 (N/path).write_bytes(b);parts.append(dict(path=path,offset=offset,bytes=len(b),sha256=sha(b),
  decoded_bytes=len(raw),decoded_sha256=sha(raw)))
save(D/"index.json",dict(schema="heptatorch.predicate-prefix.saved-replay-custody.v1",
 status="COMPLETE_ALL_SAVED_REPLAY_BYTES",member_count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),
 files=rows,cas=dict(archive=dict(bytes=len(whole),sha256=sha(whole)),members=[
 dict(sha256=k,bytes=len(v)) for k,v in sorted(blobs.items())],parts=parts),
 original_physical_identities_are_provenance_not_recreated=True))
print(json.dumps(dict(saved_replay_members=len(rows),logical_bytes=sum(r["bytes"] for r in rows),
 unique_new_blobs=len(blobs),archive_bytes=len(whole),archive_sha256=sha(whole),parts=len(parts)),sort_keys=True))
