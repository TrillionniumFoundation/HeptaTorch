from pathlib import Path
import hashlib,io,json,stat,sys,tarfile
root=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src")
meta=json.loads(sys.stdin.read());out=root/"evidence2019-builds-v1";out.mkdir(exist_ok=False)
for name,raw in meta.items():
 p=out/"authority"/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(raw)
for scope in ("source","profile","repair37","build-v2-a","build-v2-b","reference24"):
 status=json.loads(meta[scope+"/status.raw.json"]);stream=json.loads(meta[scope+"/streams.raw.json"])
 assert status["state"]=="succeeded" and status["exit_code"]==0 and status["output_complete"] and status["output_durable"] and not any(status["log_truncated"].values())
 for channel in ("stdout","stderr"):
  row=stream[channel]
  assert row["offset"]==0 and row["eof"] and row["next_offset"]==row["size"]==status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]
  assert bytes.fromhex(row["bytes_hex"])==row["text"].encode()
for scope in ("build-v1-a","build-v1-b"):
 status=json.loads(meta[scope+"/status.raw.json"]);stream=json.loads(meta[scope+"/streams.raw.json"])
 assert status["state"]=="failed" and status["exit_code"]==1 and status["output_complete"] and status["output_durable"]
 assert "fresh complete36-unit combined native build" in stream["stderr"]["text"]
 for channel in ("stdout","stderr"):
  row=stream[channel]
  assert row["offset"]==0 and row["eof"] and row["next_offset"]==row["size"]==status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]
  assert bytes.fromhex(row["bytes_hex"])==row["text"].encode()
identities={"source_sha256":"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6","native_sha256":"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"}
for name in ("common216-v2-a","common216-v2-b"):
 candidate=json.loads((root/name/"candidate.json").read_bytes())
 assert candidate["status"]=="PASS_NATIVE_BUILD_ONLY" and candidate["functions"]==2019 and candidate["units"]==37 and candidate["runtime_qualified"] is False
 assert len(candidate["complete_native_artifacts"]["artifacts"])==117
 for key in identities:assert candidate[key]==identities[key]
 assert hashlib.sha256((root/name/"native/runtime.hepta").read_bytes()).hexdigest()==identities["source_sha256"]
 assert hashlib.sha256((root/name/"native/heptatorch").read_bytes()).hexdigest()==identities["native_sha256"]
def fields(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def census(sources):
 rows={}
 for name,base in sources.items():
  assert base.exists() and (base.is_file() or base.is_dir()),str(base)
  paths=[base] if base.is_file() else sorted(base.rglob("*"))
  assert paths,str(base)
  for p in paths:
   info=p.lstat()
   if stat.S_ISDIR(info.st_mode):continue
   assert stat.S_ISREG(info.st_mode),str(p)
   raw=p.read_bytes();assert fields(info)==fields(p.lstat()) and len(raw)==info.st_size
   key=name if p==base else str(Path(name)/p.relative_to(base))
   assert key not in rows
   rows[key]=dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),physical_metadata=list(fields(info)))
 return rows
def archive(name,sources):
 before=census(sources)
 manifest=dict(schema="heptatorch.common2019.complete-actual-archive.v1",files=before,
  source_sha256=identities["source_sha256"],native_sha256=identities["native_sha256"],
  functions=2019,units=37,native_artifacts_per_complete_build=117,
  all_full_child213_214_215_and_common1988_ancestors_stored_separately=True,
  code_and_profiles_commit="126eec811c1bd44dfda083722333d72d56f3fbda",
  qualification="BUILDS_ONLY_NUMERICAL_AND_FINAL_COLDPAIR_STILL_RUNNING",native_executed=False,runtime_qualified=False,complete_final_coldpair_qualified=False,automatic_backward=False,full_pytorch_rewrite_complete=False)
 raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
 (out/(name+"-manifest.json")).write_bytes(raw)
 path=out/(name+".tar.xz")
 with tarfile.open(path,"x:xz",preset=9) as tar:
  for key,row in before.items():tar.add(row["path"],arcname=key,recursive=False)
  member=tarfile.TarInfo("archive-manifest.json");member.size=len(raw);member.mode=0o644;tar.addfile(member,io.BytesIO(raw))
 assert census(sources)==before
 with tarfile.open(path,"r:xz") as tar:
  names=tar.getnames();assert len(names)==len(set(names))==len(before)+1 and set(names)==set(before)|{"archive-manifest.json"}
  for key,row in before.items():
   member=tar.getmember(key);assert member.isfile()
   data=tar.extractfile(member).read();assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
  assert tar.extractfile("archive-manifest.json").read()==raw
 data=path.read_bytes()
 receipt=dict(status="PASS_COMPLETE_ACTUAL_ARCHIVE_MEMBER_ROUNDTRIP",path=str(path),bytes=len(data),
  sha256=hashlib.sha256(data).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest(),
  files=len(before),uncompressed_bytes=sum(v["bytes"] for v in before.values()),manifest_sha256=hashlib.sha256(raw).hexdigest())
 (out/(name+"-receipt.json")).write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
 print(json.dumps(receipt,sort_keys=True),flush=True)
common={"authority":out/"authority","source-package":root/"tools/current_runtime/typed_view_vjp_combined_v1",
 "profiles-and-reader":root/"tests/typed_view_vjp_combined_v1","independent-full24-core":root/"tests/original24_combined_scope_v1"}
archive("cold-builds-and-failed-attempt",dict(common,complete2019_a=root/"common216-v2-a",complete2019_b=root/"common216-v2-b",
 failed_outer_a=root/"common216-a",failed_outer_b=root/"common216-b",failed_attempt_authoring=root/"failed216-v1-sources",
 complete_source_composition=root/"combined216-source-v1"))
