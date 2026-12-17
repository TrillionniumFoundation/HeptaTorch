#!/usr/bin/env python3
"""Freeze and completely read back exact terminal cold and105 raw evidence, without execution or retirement."""
import gzip,hashlib,io,json,os,pathlib,resource,shutil,stat,tarfile,time,traceback,zlib
OUT=pathlib.Path("/tmp/HeptaTorch-current3143-cold-and-saved105-custody-v1")
COLD=pathlib.Path("/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1")
GATE=pathlib.Path("/tmp/HeptaTorch-current-clone3143-gate-H-v1")
SCOPES={
 "current3143-complete-paired-cold": [COLD,GATE/"observed-build",GATE/"observe-control"],
 "saved105-v5-complete-native-pure": [
  pathlib.Path("/tmp/HeptaTorch-f64-saved105-native-v5"),
  pathlib.Path("/tmp/HeptaTorch-f64-saved105-replay-v5"),
  pathlib.Path("/tmp/HeptaTorch-f64-saved105-reference-v1"),
  pathlib.Path("/tmp/HeptaTorch-f64-seed-singleton2814-native-v1")]}
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def memory():return int(next(row.split()[1] for row in pathlib.Path("/proc/meminfo").read_text().splitlines() if row.startswith("MemAvailable:")))*1024
def resources():
 files=[p for p in OUT.rglob("*") if p.is_file()]
 return dict(disk_free_bytes=shutil.disk_usage(OUT).free,memory_available_bytes=memory(),allocated_bytes=sum(p.stat().st_blocks*512 for p in files),
  logical_bytes=sum(p.stat().st_size for p in files),files=len(files),peak_self_RSS=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
def guard():
 r=resources();need(r["disk_free_bytes"]>=2*1024**3 and r["memory_available_bytes"]>=2*1024**3 and r["allocated_bytes"]<=256*1024**2,"explicit archive-only disk/memory/output profile")
 return r
def record(path):
 path=pathlib.Path(path);a=path.lstat();need(not stat.S_ISLNK(a.st_mode) and (stat.S_ISREG(a.st_mode) or stat.S_ISDIR(a.st_mode)),"ordinary complete original entry")
 entry=dict(source=str(path),kind="file" if stat.S_ISREG(a.st_mode) else "directory",mode=stat.S_IMODE(a.st_mode),uid=a.st_uid,gid=a.st_gid,
  device=a.st_dev,inode=a.st_ino,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,links=a.st_nlink)
 if entry["kind"]=="file":
  h=hashlib.sha256();length=0
  with path.open("rb") as stream:
   for block in iter(lambda:stream.read(1<<20),b""):h.update(block);length+=len(block)
  entry.update(bytes=length,sha256=h.hexdigest())
 b=path.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")),"original entry changed during complete read")
 return entry
def collect(roots,extra):
 paths=set(extra)
 for root in roots:
  need(root.is_dir() and not root.is_symlink(),"complete frozen original root")
  paths.add(root);paths.update(root.rglob("*"))
 rows=[]
 for i,path in enumerate(sorted(paths,key=str)):
  if i%128==0:guard()
  row=record(path);row["member"]="original/"+str(path).lstrip("/");rows.append(row)
 need(sum(row.get("bytes",0) for row in rows)<=3*1024**3,"explicit original logical-byte census cap")
 return rows
def extra_cold_inputs():
 paths=set()
 pair=json.loads((COLD/"paired-cold/build/report.json").read_bytes())
 need(pair["status"]=="PASS_CURRENT_F64_CLONE3143_PAIRED_COLD_BUILD_ONLY" and pair["functions"]==3143 and pair["complete_products_identical"],"original successful paired cold")
 def add(p,expected):
  p=pathlib.Path(p);r=record(p);need({k:r[k] for k in ("bytes","sha256")}==expected,"every whole declared original input");paths.add(p)
 for p,value in pair["inputs"].items():add(p,value)
 for side in ("native-first","native-second"):
  native=json.loads((COLD/("paired-cold/build/"+side+"/build.json")).read_bytes())
  need(native["status"]=="PASS_NATIVE_BUILD_ONLY" and not native["objects_reused"] and native["all_inputs_unchanged"],"both true complete cold trees")
  for p,value in native["inputs"].items():add(p,value)
 for p,value in json.loads((GATE/"observed-build/inputs-before.json").read_bytes()).items():add(p,value)
 for name in ("source-request.json","complete-source-restoration.json","source-preflight-process.json","source-preflight.stdout","source-preflight.stderr","observe-config.json","observe-supervisor-argv.json"):
  paths.add(GATE/name)
 paths.update((GATE/"source-preflight").rglob("*"))
 return paths
def add_member(tar,row):
 path=pathlib.Path(row["source"]);info=tarfile.TarInfo(row["member"]);info.mode=row["mode"];info.uid=row["uid"];info.gid=row["gid"]
 ns=row["mtime_ns"];info.mtime=ns//1000000000;info.pax_headers={"mtime":str(ns//1000000000)+"."+str(ns%1000000000).zfill(9)}
 if row["kind"]=="directory":info.type=tarfile.DIRTYPE;info.size=0;tar.addfile(info)
 else:
  info.size=row["bytes"]
  with path.open("rb") as stream:tar.addfile(info,stream)
def pack(label,roots,extra):
 started=time.monotonic();rows=collect(roots,extra)
 manifest=dict(schema="heptatorch.complete-cold-and-saved105.original-archive.v1",scope=label,complete_roots=list(map(str,roots)),whole_extra_inputs=list(map(str,sorted(extra,key=str))),
  entries=rows,source_inputs_never_modified=True,native_or_Torch_executed=False,all_other_ancestor_cold_trees_not_claimed=True)
 raw=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();manifest_path=OUT/(label+"-manifest.json");manifest_path.write_bytes(raw)
 producer=pathlib.Path(__file__).read_bytes();archive=OUT/(label+".tar.gz")
 class Limited:
  def __init__(self,stream):self.stream=stream;self.next=0
  def write(self,data):
   if self.stream.tell()>=self.next:guard();self.next=self.stream.tell()+1048576
   return self.stream.write(data)
  def flush(self):self.stream.flush()
 with archive.open("xb") as base:
  with gzip.GzipFile(filename="",fileobj=Limited(base),mode="wb",compresslevel=6,mtime=0) as compressed:
   with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for name,data in (("manifest.json",raw),("producer.py",producer)):
     info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(data))
    for i,row in enumerate(rows):
     if i%128==0:guard()
     add_member(tar,row)
  base.flush();os.fsync(base.fileno())
 # Read every archive member independently. No extraction or summary sampling.
 expected={"manifest.json":dict(kind="file",mode=0o644,bytes=len(raw),sha256=sha(raw)),
           "producer.py":dict(kind="file",mode=0o644,bytes=len(producer),sha256=sha(producer))}
 expected.update({row["member"]:row for row in rows})
 seen=set();total=0
 with archive.open("rb") as base,gzip.GzipFile(fileobj=base,mode="rb") as compressed:
  with tarfile.open(fileobj=compressed,mode="r|") as tar:
   for member in tar:
    need(member.name in expected and member.name not in seen,"exact full PAX member census")
    row=expected[member.name];seen.add(member.name)
    need(member.mode==row["mode"] and member.isdir()==(row["kind"]=="directory") and not member.issym() and not member.islnk(),"every exact original member mode/type")
    if "mtime_ns" in row:
     ns=row["mtime_ns"];need(member.pax_headers.get("mtime")==str(ns//1000000000)+"."+str(ns%1000000000).zfill(9),"whole original nanosecond time")
    if row["kind"]=="file":
     need(member.size==row["bytes"],"every exact original file size")
     stream=tar.extractfile(member);h=hashlib.sha256();length=0
     for block in iter(lambda:stream.read(1<<20),b""):h.update(block);length+=len(block)
     need(length==row["bytes"] and h.hexdigest()==row["sha256"],"every full original file byte")
     total+=length
    if len(seen)%128==0:guard()
  trailing=compressed.read();need(not any(trailing),"only original tar zero padding after member EOF")
 need(seen==set(expected),"all original entries and metadata read without omission")
 # A separate gzip decode enforces the exact single compressed stream EOF/CRC.
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);uncompressed=hashlib.sha256();extent=0
 with archive.open("rb") as stream:
  for block in iter(lambda:stream.read(1<<20),b""):
   pending=block
   while pending:
    data=decoder.decompress(pending,1<<20);uncompressed.update(data);extent+=len(data)
    tail=decoder.unconsumed_tail
    need(data or len(tail)<len(pending),"bounded decoder forward progress")
    need(not decoder.unused_data,"no trailing or concatenated gzip data")
    pending=tail
 data=decoder.flush();uncompressed.update(data);extent+=len(data)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"complete independent gzip EOF and CRC")
 # Read all original files again and require the same full physical census.
 after=collect(roots,extra);need(rows==after,"all original bytes/mode/device/inode/time and census unchanged")
 proof=dict(schema="heptatorch.complete-terminal-archive.readback.v1",status="PASS_ALL_ORIGINAL_MEMBERS_MODES_BYTES_CRC_EOF_AND_POSTCHECK",scope=label,
  archive=record(archive),manifest=record(manifest_path),original_files=sum(r["kind"]=="file" for r in rows),original_directories=sum(r["kind"]=="directory" for r in rows),
  original_logical_bytes=sum(r.get("bytes",0) for r in rows),archive_members=len(seen),whole_member_bytes=total,
  complete_uncompressed_stream=dict(bytes=extent,sha256=uncompressed.hexdigest()),all_originals_unchanged=True,
  elapsed=time.monotonic()-started,resources=guard(),Library_saved=False,native_or_Torch_executed=False)
 save(OUT/(label+"-readback.json"),proof);print(json.dumps({k:proof[k] for k in ("status","scope","archive","original_files","archive_members","elapsed")}),flush=True)
 return proof
def main():
 OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic();start=guard()
 save(OUT/"resource-profile.json",dict(schema="heptatorch.streaming-archive-only.profile.v1",startup_and_continuous_disk_reserve=2*1024**3,startup_and_continuous_memory_reserve=2*1024**3,
  total_new_output_cap=256*1024**2,per_scope_original_logical_cap=3*1024**3,compression="gzip6-streaming",original_numerical_profiles_unchanged=True,initial=start))
 try:
  result={}
  for label,roots in SCOPES.items():result[label]=pack(label,roots,extra_cold_inputs() if label.startswith("current3143") else set())
  save(OUT/"report.json",dict(status="PASS_BOTH_EXPLICIT_COMPLETE_TERMINAL_CHECKPOINTS",scopes=result,elapsed=time.monotonic()-started,final=guard(),Library_saved=False))
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_ARCHIVE_ATTEMPT_RETAINED",traceback=traceback.format_exc(),elapsed=time.monotonic()-started));raise
if __name__=="__main__":main()
