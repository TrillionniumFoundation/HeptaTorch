#!/usr/bin/env python3
"""Restore exact where controls and an archived case00 fixture in a fresh ai395 root."""
import ast,base64,hashlib,io,json,os,resource,signal,stat,sys,time,zipfile,zlib
from pathlib import Path,PurePosixPath
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("bounded source restoration60s")));signal.alarm(60)
start=time.monotonic();cpu=time.process_time();raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576
P=json.loads(raw);root=Path(P["root"]);assert str(root)=="/tmp/heptatorch-where-ai395-continuation-cp166-v1" and not root.exists()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 assert p.is_absolute() and not any(q.is_symlink() for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
 if w is not None:assert pin(b)=={k:w[k]for k in("bytes","sha256")},str(p)
 return b,fields(a)
def put(name,b):
 q=PurePosixPath(name);assert str(q)==name and not q.is_absolute()and".."not in q.parts and"\\"not in name
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 rb,physical=read(p);assert rb==b
 return dict(path=name,**pin(b),git_blob_sha=git(b),new_physical_fields=physical,whole_EOF=True)
mem=dict(line.split(":",1)for line in Path("/proc/meminfo").read_text().splitlines());fs=os.statvfs("/tmp")
available=int(mem["MemAvailable"].split()[0])*1024;free=fs.f_bavail*fs.f_frsize
assert available>=4294967296 and free>=536870912,(available,free)
parents=[]
for role,path,w in[("runtime",Path(P["old_runtime"]),P["parent_runtime"]),("manifest",Path(P["old_runtime"]).parent/"manifest.json",P["parent_manifest"]),("profile",Path(P["parent_package"])/"PROFILE.json",P["parent_profile"])]:
 b,identity=read(path,w);parents.append(dict(role=role,path=str(path),**pin(b),new_host_observation=identity,whole_EOF=True))
del b
root.mkdir(mode=0o700);rows=[]
for name,row in P["sources"].items():
 body=row["whole_utf8"].encode();assert pin(body)=={k:row[k]for k in("bytes","sha256")}and git(body)==row["git_blob_sha"]
 if name.endswith(".py"):ast.parse(body,filename=str(root/name))
 rows.append(put(name,body))
relation=json.loads((root/"CONTROLS_PORTABILITY_RELATION.json").read_bytes())
for r in relation["changes"]:
 a=r["before"]["whole_utf8"];b=r["after"]["whole_utf8"];s=a
 for e in r["edits"]:assert s.count(e["before"])==1;s=s.replace(e["before"],e["after"])
 assert s==b
 for e in reversed(r["edits"]):assert s.count(e["after"])==1;s=s.replace(e["after"],e["before"])
 assert s==a and (root/"controls"/r["name"]).read_text()==b
idx=json.loads((root/"historical-case00/INDEX.json").read_bytes());chunks=[];offset=0
for i,row in enumerate(idx["parts"]):
 p=root/"historical-case00"/row["file"];body,_=read(p,row);d=json.loads(body);part=base64.b64decode(d["data_base64"],validate=True)
 assert base64.b64encode(part).decode()==d["data_base64"]and d["index"]==i and d["offset"]==offset and pin(part)==d["decoded"]==row["decoded"]and d["whole_archive"]==idx["archive"]
 chunks.append(part);offset+=len(part)
archive=b"".join(chunks);assert pin(archive)==idx["archive"]==dict(bytes=300001,sha256="da52f0ecea4ad31d27dc575ba255afbcb1d98d9b3cea9ada9ae992b2f18d28de")
expected={r["path"]:r for r in idx["files"]};assert len(expected)==idx["files_count"]==53
fixtures={};verified=[];total=0
with zipfile.ZipFile(io.BytesIO(archive))as z:
 assert z.namelist()==sorted(expected)and len(z.namelist())==len(set(z.namelist()))
 for e in z.infolist():
  q=PurePosixPath(e.filename);assert not e.is_dir()and not(e.flag_bits&1)and not stat.S_ISLNK(e.external_attr>>16)and not q.is_absolute()and".."not in q.parts
  body=z.read(e);row=expected[e.filename];assert pin(body)=={k:row[k]for k in("bytes","sha256")}
  if row.get("compression")=="gzip":
   d=zlib.decompressobj(31);decoded=d.decompress(body,67108865);assert len(decoded)<=67108864 and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b""
   assert pin(decoded)==row["decoded"];del decoded
  elif "decoded"in row:assert pin(body)==row["decoded"]
  if e.filename in("case/REPORT.json","case/complete-common-before.bin.gz"):fixtures[e.filename]=body
  total+=len(body);verified.append(dict(path=e.filename,**pin(body),CRC32=f"{e.CRC:08x}",whole_CRC_SHA_EOF=True))
 assert z.testzip()is None
assert total==idx["decoded_member_bytes"]==1963552 and len(fixtures)==2
assert pin(fixtures["case/REPORT.json"])==dict(bytes=53051,sha256="bc9ed1d76183170f18ae77b380f1cc93f30d845cc97cc993bd6cf98d5d606c06")
fixture_rows=[put("actual/case-recovery-v1-00/"+n.split("/",1)[1],b)for n,b in fixtures.items()]
for row in parents:
 rb,fields_after=read(Path(row["path"]),row);assert fields_after==row["new_host_observation"]
program=sys.orig_argv[-1].encode();assert sys.orig_argv[-2]=="-c";put("controls/PREPARE_REMOTE_ROOT.py",program)
report=dict(schema="heptatorch.where.actual-ai395-source-input-restoration.v1",status="PASS_EXACT_SOURCE_INPUTS_AND_COMPLETE_HISTORICAL_CASE00_RESTORATION",host="ai395",new_root=str(root),Python=sys.version,python=sys.executable,exact_stdin=pin(raw),parent_package_borrowed_read_only=True,parent_observations=parents,parent_observations_unchanged=True,files=rows,file_count=len(rows),complete_two_controller_forward_inverse=True,all_Python_AST=True,historical_case00_archive=pin(archive),historical_case00_all53_members=verified,historical_case00_fixture_copies=fixture_rows,original_historical_physical_identities_not_inherited=True,remaining_public_indices=list(range(15,22)),controls_population=dict(guards=13,cast_words_per_side=256,semantic_mutants=2),limits_unchanged=relation["source_model_limits"],old_case15_SIGKILL_not_erased=True,original_VM_or_native_executed=False,source_or_native_qualification=False,MemAvailable_before_bytes=available,tmp_available_before_bytes=free,prelaunch_snapshot_is_not_hard_resource_enforcement=True,program=pin(program),wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
encoded=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put("RESTORATION_REPORT.json",encoded);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=pin(encoded),files=report["file_count"],historical_members=53,wall_seconds=report["wall_seconds"],CPU_seconds=report["CPU_seconds"]),sort_keys=True),flush=True)
