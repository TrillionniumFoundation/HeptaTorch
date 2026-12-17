import sys,json,hashlib
from pathlib import Path
_parent=Path("/data/heptatorch-1b03-join-spatial-cas-writer-v1/writer.py").read_bytes()
assert hashlib.sha256(_parent).hexdigest()=="2a74e40429c13d9df08be184b52f71e09b7a30229376b34426a32df8e21b02d1"
_edits=json.loads("[[\"SCHEMA=\\\"\\\"\\\"HeptaTorch Join414/Spatial344 complete file payload archive, schema v1.\\ncontrol/manifest.json is the exact path-to-object manifest. Every entry in files\\nhas its full original absolute path, SHA-256, byte length, mode, physical identity\\nand roles. objects/<sha256> contains its complete bytes, once per unique payload.\\nAll 12,568 selected source, raw, build, supervisor, failed-attempt and producer\\npaths are represented; only byte-identical payloads are deduplicated.\\ndeclared_external_duplicate_inputs lists the separately pinned installed-library\\ncopies and private reference inputs. These are verified separately and are not\\nrepresented as embedded payloads. The complete official wheel remains embedded.\\nObject tar modes are fixed transport metadata; original file modes and nanosecond\\nidentity observations are retained in the manifest. Reconstruct only into a fresh\\nuser-selected destination, mapping an original absolute path to a path beneath\\nthat destination. Never extract manifest paths directly into the live filesystem.\\n\\\"\\\"\\\"\\n\",\"SCHEMA=\\\"\\\"\\\"HeptaTorch Add2281 entry-allocation complete file payload archive, schema v1.\\ncontrol/manifest.json is the exact path-to-object manifest. Every entry in files\\nhas its full original absolute path, SHA-256, byte length, mode, physical identity\\nand roles. objects/<sha256> contains its complete bytes, once per unique payload.\\nAll 7,029 selected source, raw, build, supervisor, failed-attempt and producer\\npaths are represented; only byte-identical payloads are deduplicated.\\ndeclared_external_duplicate_inputs lists all separately pinned original35/private-v2\\nreference installation files and observed external interpreter/system inputs.\\nThey are verified separately and are not represented as embedded payloads.\\nThe original opened application inputs and complete wheel are embedded where\\nselected by the exact manifest. No numerical result is transferred between builds.\\nObject tar modes are fixed transport metadata; original file modes and nanosecond\\nidentity observations are retained in the manifest. Reconstruct only into a fresh\\nuser-selected destination, mapping an original absolute path to a path beneath\\nthat destination. Never extract manifest paths directly into the live filesystem.\\n\\\"\\\"\\\"\\n\",1],[\"/data/heptatorch-1b03-join-spatial-cas-writer-v1\",\"/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1\",1],[\"/data/heptatorch-1b03-join-spatial-cas-archive-v1\",\"/data/heptatorch-1b03-add2281-entry-allocation-cas-plan-v2\",1],[\"1a27ba1773a-10ced-1e935\",\"1a27bc42922-10ced-1ea2c\",1],[\"5121990af417845a14295086fb22161c561906a0765cc2788af1bc5ad576ff89\",\"4fa0f46424a7352e3a35dccd17875d430e9264531cbd7e2898337e2c0f32d0f2\",1],[\"ccf4cbc1ed78de1003818e1aaf9e0ddba3583efaaac35c34ce1e6b1c0a2c4e3c\",\"5ef87dc0de24ddd26df646af19e9c9452c887b02a5e3001964110d1718edc6ef\",1],[\"heptatorch.common2019.join-spatial.complete-content-addressed-archive.v1\",\"heptatorch.add2281.entry-allocation.complete-content-addressed-archive.v1\",1],[\"12568\",\"7029\",2],[\"8344\",\"4052\",1],[\"1177899869\",\"972601066\",2],[\"387195698\",\"614944810\",1],[\"all_current119_build_files_archived\",\"all_current129_build_files_archived\",1],[\"declared_external_duplicate_inputs\",\"declared_external_inputs\",4],[\"declared_external_duplicate_input_files\",\"declared_external_input_files\",1],[\"external_duplicate_inputs_rechecked\",\"external_inputs_rechecked\",1],[\"all_external_duplicate_inputs_unchanged\",\"all_external_inputs_unchanged\",1]]")
_scoped=_parent.decode()
for _before,_after,_count in _edits:
 assert _scoped.count(_before)==_count
 _scoped=_scoped.replace(_before,_after)
_inverse=_scoped
for _before,_after,_count in reversed(_edits):
 assert _inverse.count(_after)==_count
 _inverse=_inverse.replace(_after,_before)
assert _inverse.encode()==_parent
assert sys.argv[1].split("# BEGIN_EXACT_SCOPED_ARCHIVE_WRITER\n",1)[1]==_scoped
# BEGIN_EXACT_SCOPED_ARCHIVE_WRITER
import hashlib,io,json,lzma,os,stat,sys,tarfile,tempfile,time,traceback,fcntl
from pathlib import Path
os.umask(0o077)
ROOT=Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1")
ROOT.mkdir(exist_ok=False)
(ROOT/"writer.py").write_text(sys.argv[1])
payload=sys.stdin.buffer.read();(ROOT/"authority-input.json").write_bytes(payload)
authority=json.loads(payload)
PLAN=Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-plan-v2")
def digest(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def inspect(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 h=hashlib.sha256()
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b)
 assert stamp(a)==stamp(p.lstat()),str(p)
 return dict(bytes=a.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),physical=stamp(a))
def exact(p,w):
 v=inspect(p);assert v=={k:w[k]for k in("bytes","sha256","mode","physical")},str(p);return v
s=json.loads(authority["status"]);streams=json.loads(authority["streams"])
assert s["job_id"]=="1a27bc42922-10ced-1ea2c" and s["state"]=="succeeded" and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for channel in("stdout","stderr"):
 q=streams[channel]
 assert q["offset"]==0 and q["eof"] and q["size"]==q["next_offset"]==s["log_bytes"][channel]["seen"]==s["log_bytes"][channel]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
assert streams["stderr"]["size"]==0
mb=(PLAN/"manifest.json").read_bytes()
assert digest(mb)=="4fa0f46424a7352e3a35dccd17875d430e9264531cbd7e2898337e2c0f32d0f2"
m=json.loads(mb);prep=(PLAN/"preparation-report.json").read_bytes()
assert digest(prep)=="5ef87dc0de24ddd26df646af19e9c9452c887b02a5e3001964110d1718edc6ef"
p=json.loads(prep);assert p["status"]=="PASS_COMPLETE_CONTENT_ADDRESSED_INPUT_PLAN" and not p["missing_inputs"]
exact(PLAN/"manifest.json",p["manifest"])
assert m["schema"]=="heptatorch.add2281.entry-allocation.complete-content-addressed-archive.v1"
assert len(m["files"])==m["original_file_count"]==7029
assert len(m["objects"])==m["unique_object_count"]==4052
assert m["original_file_bytes"]==972601066 and m["unique_object_bytes"]==614944810
assert not m["missing_inputs"]and not m["native_executed"]and not m["Torch_executed"]
assert m["all_current129_build_files_archived"] and m["all_original_native_and_pure_results_bound"]
files=m["files"];objects=m["objects"]
assigned=[]
for key,obj in objects.items():
 assert len(key)==64 and key==obj["sha256"] and obj["file_indices"]
 assert obj["source"] in [files[i]["path"]for i in obj["file_indices"]]
 for i in obj["file_indices"]:
  assert 0<=i<len(files)and files[i]["sha256"]==key and files[i]["bytes"]==obj["bytes"];assigned.append(i)
assert sorted(assigned)==list(range(len(files)))
lock=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock")
la=lock.lstat();assert stat.S_ISREG(la.st_mode)and la.st_nlink==1 and la.st_size==0 and stat.S_IMODE(la.st_mode)==0o644 and la.st_dev==2067 and la.st_ino==5111881
lockfd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW)
assert stamp(os.fstat(lockfd))==stamp(la)
fcntl.flock(lockfd,fcntl.LOCK_SH)
def census():
 for r in m["roots"]:
  root=Path(r["path"])
  if not r["observed_exists"]:
   assert not root.exists(),str(root);continue
  assert root.is_dir()and not root.is_symlink()
  paths=set()
  for q in root.rglob("*"):
   if q.is_dir():assert not q.is_symlink();continue
   assert not q.is_symlink();paths.add(str(q))
  assert paths==set(r["files"])|set(r.get("excluded_duplicate_files",[])),str(root)
def verify_inputs():
 census()
 for w in files:exact(w["path"],w)
 for name,w in m["declared_external_inputs"].items():exact(name,w)
census()
reserve=8<<30
free=os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize
required=reserve+2*m["unique_object_bytes"]+max(o["bytes"]for o in objects.values())+len(mb)+(64<<20)
assert free>=required,dict(free=free,required=required)
report=dict(status="RUNNING_COMPLETE_CAS_ARCHIVE",manifest_sha256=digest(mb),original_files=len(files),
 original_bytes=m["original_file_bytes"],unique_objects=len(objects),unique_bytes=m["unique_object_bytes"],
 declared_external_input_files=len(m["declared_external_inputs"]),
 original_native_tests_reexecuted=False,Torch_executed=False,full_pytorch_rewrite_complete=False,
 reserve_bytes=reserve,free_before=free,capacity_required=required)
def progress(): (ROOT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
progress()
SCHEMA="""HeptaTorch Add2281 entry-allocation complete file payload archive, schema v1.
control/manifest.json is the exact path-to-object manifest. Every entry in files
has its full original absolute path, SHA-256, byte length, mode, physical identity
and roles. objects/<sha256> contains its complete bytes, once per unique payload.
All 7,029 selected source, raw, build, supervisor, failed-attempt and producer
paths are represented; only byte-identical payloads are deduplicated.
declared_external_inputs lists all separately pinned original35/private-v2
reference installation files and observed external interpreter/system inputs.
They are verified separately and are not represented as embedded payloads.
The original opened application inputs and complete wheel are embedded where
selected by the exact manifest. No numerical result is transferred between builds.
Object tar modes are fixed transport metadata; original file modes and nanosecond
identity observations are retained in the manifest. Reconstruct only into a fresh
user-selected destination, mapping an original absolute path to a path beneath
that destination. Never extract manifest paths directly into the live filesystem.
"""
controls={"control/manifest.json":mb,"control/preparation-report.json":prep,
 "control/writer.py":(ROOT/"writer.py").read_bytes(),
 "control/authority-input.json":payload,"control/SCHEMA.txt":SCHEMA.encode()}
(ROOT/"SCHEMA.txt").write_text(SCHEMA)
def info(name,size):
 t=tarfile.TarInfo(name);t.size=size;t.mode=0o444;t.uid=0;t.gid=0;t.uname="";t.gname="";t.mtime=0;return t
class HashReader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.count=0
 def read(self,n):
  b=self.f.read(n);self.h.update(b);self.count+=len(b);return b
tarpath=ROOT/"all-original-paths.tar"
archive=ROOT/"all-original-paths.tar.xz"
started=time.monotonic()
try:
 with tarfile.open(tarpath,"x",format=tarfile.PAX_FORMAT)as t:
  for name,b in sorted(controls.items()):t.addfile(info(name,len(b)),io.BytesIO(b))
  for ordinal,(key,obj) in enumerate(sorted(objects.items()),1):
   src=Path(obj["source"])
   assert src.stat().st_size==obj["bytes"]
   row=next(files[i]for i in obj["file_indices"]if files[i]["path"]==str(src))
   assert stamp(src.lstat())==row["physical"]
   with src.open("rb")as f:
    hr=HashReader(f);t.addfile(info("objects/"+key,obj["bytes"]),hr)
    assert hr.count==obj["bytes"]and hr.h.hexdigest()==key and f.read(1)==b""
   assert stamp(src.lstat())==row["physical"]
   if ordinal%2000==0:print(json.dumps(dict(phase="archive_objects",objects=ordinal)),flush=True)
 report.update(phase="verify_every_original_path_against_complete_tar_object");progress()
 seen=set();path_count=0;byte_count=0
 with tarfile.open(tarpath,"r:")as t:
  for member in t:
   assert member.isfile()and member.name not in seen and member.mode==0o444 and member.uid==0 and member.gid==0 and member.mtime==0
   assert not member.linkname
   seen.add(member.name);src=t.extractfile(member);assert src is not None
   if member.name in controls:
    assert src.read()==controls[member.name]and member.size==len(controls[member.name]);continue
   assert member.name.startswith("objects/")and member.name.count("/")==1
   key=member.name[8:];obj=objects[key];assert member.size==obj["bytes"]
   with tempfile.TemporaryFile(dir=ROOT)as spool:
    h=hashlib.sha256();length=0
    while b:=src.read(1<<20):spool.write(b);h.update(b);length+=len(b)
    assert length==obj["bytes"]and h.hexdigest()==key
    for i in obj["file_indices"]:
     row=files[i];p=Path(row["path"]);assert stamp(p.lstat())==row["physical"]
     spool.seek(0);h2=hashlib.sha256();total=0
     with p.open("rb")as original:
      while b:=spool.read(1<<20):
       assert original.read(len(b))==b,row["path"];h2.update(b);total+=len(b)
      assert original.read(1)==b""
     assert total==row["bytes"]and h2.hexdigest()==row["sha256"]and stamp(p.lstat())==row["physical"]
     assert stat.S_IMODE(p.lstat().st_mode)==row["mode"]
     path_count+=1;byte_count+=total
 assert seen==set(controls)|{"objects/"+key for key in objects}
 assert path_count==7029 and byte_count==972601066
 verify_inputs()
 report.update(phase="compress_lossless_tar",all_original_paths_compared_byte_for_byte=True,original_path_byte_comparisons=path_count,
  original_path_bytes_compared=byte_count,tar_members=len(seen),tar=inspect(tarpath),
  external_inputs_rechecked=len(m["declared_external_inputs"]));progress()
 with tarpath.open("rb")as original,lzma.open(archive,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,
     filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":32<<20}])as packed:
  while b:=original.read(1<<20):packed.write(b)
 h=hashlib.sha256();unpacked=0
 with lzma.open(archive,"rb")as packed,tarpath.open("rb")as original:
  while b:=packed.read(1<<20):
   assert original.read(len(b))==b;h.update(b);unpacked+=len(b)
  assert original.read(1)==b""
 assert unpacked==report["tar"]["bytes"]and h.hexdigest()==report["tar"]["sha256"]
 exact(tarpath,report["tar"])
 report.update(phase="split_and_compare_all_archive_chunks",archive=inspect(archive),xz_complete_tar_byte_readback=True);progress()
 parts=ROOT/"parts";parts.mkdir()
 chunk_rows=[];total=0;rehash=hashlib.sha256()
 with archive.open("rb")as src:
  i=0
  while b:=src.read(6<<20):
   part=parts/("part-%03d.xz.chunk"%i);part.write_bytes(b)
   q=part.read_bytes();assert q==b
   chunk_rows.append(dict(name=part.name,path=str(part),bytes=len(q),sha256=digest(q),
    git_blob_sha1=hashlib.sha1(b"blob "+str(len(q)).encode()+b"\0"+q).hexdigest()))
   total+=len(q);rehash.update(q);i+=1
 assert total==report["archive"]["bytes"]and rehash.hexdigest()==report["archive"]["sha256"]
 with archive.open("rb")as src:
  for row in chunk_rows:
   b=Path(row["path"]).read_bytes();assert src.read(len(b))==b
  assert src.read(1)==b""
 dump(ROOT/"chunks.json",chunk_rows)
 verify_inputs()
 assert controls["control/writer.py"]==(ROOT/"writer.py").read_bytes()
 assert controls["control/authority-input.json"]==(ROOT/"authority-input.json").read_bytes()
 assert mb==(PLAN/"manifest.json").read_bytes()and prep==(PLAN/"preparation-report.json").read_bytes()
 assert os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=reserve
 report.update(status="PASS_COMPLETE_CAS_ARCHIVE_ALL_ORIGINAL_PATH_BYTES_AND_XZ_READBACK",
  phase="complete",chunks=len(chunk_rows),chunks_manifest=inspect(ROOT/"chunks.json"),
  all_archived_inputs_and_root_populations_unchanged=True,all_external_inputs_unchanged=True,
  archive_chunks_rejoin_byte_for_byte=True,missing_inputs=[],elapsed_seconds=time.monotonic()-started)
except BaseException as ex:
 report.update(status="FAIL",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc());raise
finally:
 progress();fcntl.flock(lockfd,fcntl.LOCK_UN);os.close(lockfd)
print(json.dumps({k:report[k]for k in("status","original_files","original_bytes","unique_objects","unique_bytes","tar_members","archive","chunks","elapsed_seconds")},sort_keys=True),flush=True)
