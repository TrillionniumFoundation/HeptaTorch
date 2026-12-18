#!/usr/bin/env python3
"""Freeze a completed data-only replay, preserving every original output."""
import gzip,hashlib,json,lzma,os,shutil,stat,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
SOURCE=Path("/tmp/heptatorch-native108-original2954-pure-replay-c10d-v1")
OUT=Path("/tmp/heptatorch-native108-original2954-pure-replay-custody-c10d-v1")
def need(ok,message):
 if not ok:raise AssertionError(message)
def digest_file(path):
 h=hashlib.sha256();n=0
 with path.open("rb") as stream:
  for chunk in iter(lambda:stream.read(1048576),b""):h.update(chunk);n+=len(chunk)
 return dict(bytes=n,sha256=h.hexdigest())
def physical(path):
 st=path.lstat();need(stat.S_ISREG(st.st_mode)and not path.is_symlink()and st.st_nlink==1,"regular one-link file")
 return {name:getattr(st,name)for name in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def save(path,value):
 path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def files(root):
 result=[]
 for path in sorted(root.rglob("*")):
  need(not path.is_symlink(),"no source symlink")
  if path.is_file():physical(path);result.append(path)
  else:need(path.is_dir(),"no special source inode")
 return result
def main(payload):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated archive-only Python")
 need(not OUT.exists(),"one new preservation identity")
 OUT.mkdir();started=time.monotonic()
 scope=dict(schema="heptatorch.overlap108.original2954.complete-pure-replay-custody.v1",status="RUNNING",Torch_executed=False,native_executed=False,HIA_interpreted=False,replay_reexecuted=False,source_directory=str(SOURCE))
 try:
  need(shutil.disk_usage(OUT).free>=20*(1<<30),"original 20 GiB preservation floor")
  code=payload["source"].encode();need(hashlib.sha256(code).hexdigest()==payload["source_sha256"],"whole executed archiver source")
  (OUT/"executed.py").write_bytes(code)
  report_path=SOURCE/"report.json";need(digest_file(report_path)==dict(bytes=2288,sha256="76217387c64e5aa5edcc20dd8c447d487f32a4a35cf358712f1a5511f7e21030"),"whole completed replay report")
  report=json.loads(report_path.read_text())
  need(report["status"]=="PASS_ALL108_COMPLETE_ORIGINAL_PYTHON_OBSERVER_OWNER_AND_WIRE_PURE_REPLAY" and report["cases"]==108 and report["backwards"]==324 and report["frames"]==4536 and report["Owner_observations"]==14472,"exact completed replay population")
  need(not report["native_executed"]and not report["Torch_executed"]and not report["HIA_interpreted"],"replay scope unchanged")
  control=OUT/"control";control.mkdir()
  for name,text in payload["metadata"].items():
   need(PurePosixPath(name).name==name and name not in(".",".."),"single fixed metadata basename")
   target=control/name;target.write_bytes(text.encode());target.chmod(0o600)
  terminal=json.loads((control/"terminal.original.json").read_text())
  need(terminal["job_id"]=="1a2877c4a06-774e-440a"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and not terminal["timed_out"]and terminal["output_complete"]and terminal["output_durable"],"authoritative unique replay terminal")
  streams_sdk=json.loads((control/"streams.original-sdk.json").read_text())
  need(not streams_sdk["isError"],"whole SDK stream result")
  streams=json.loads(streams_sdk["content"][0]["text"])
  need(streams["job_id"]==terminal["job_id"]and streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stdout"]["offset"]==streams["stderr"]["offset"]==0,"complete original streams")
  for name,n in(("stdout",446),("stderr",0)):
   raw=bytes.fromhex(streams[name]["bytes_hex"])
   need(raw==streams[name]["text"].encode()and len(raw)==streams[name]["size"]==streams[name]["next_offset"]==n,"entire terminal stream bytes")
   (control/name).write_bytes(raw)
  request=json.loads((control/"request.json").read_text())
  need(request["args"][-1]==request["stdin"]==(SOURCE/"executed.py").read_text(),"exact original replay source and launch input")
  source_files=files(SOURCE)
  all_inputs=[("pure-replay/"+str(p.relative_to(SOURCE)),p)for p in source_files]
  all_inputs += [("control/"+p.name,p)for p in files(control)]
  all_inputs.append(("preservation/executed.py",OUT/"executed.py"))
  records={}
  for name,path in all_inputs:
   before=physical(path);identity=digest_file(path);need(physical(path)==before,"stable full source read")
   records[name]=dict(**identity,mode=stat.S_IMODE(before["st_mode"]),physical=before,source=str(path))
  manifest=dict(schema="heptatorch.complete-file-custody-manifest.v1",all_source_files_included=True,source_file_count=len(source_files),files=records)
  manifest_path=OUT/"complete-file-manifest.json";save(manifest_path,manifest)
  manifest_identity=digest_file(manifest_path)
  (OUT/"complete-file-manifest.json.gz").write_bytes(gzip.compress(manifest_path.read_bytes(),compresslevel=6,mtime=0))
  all_inputs.append(("preservation/complete-file-manifest.json",manifest_path))
  expected={**records,"preservation/complete-file-manifest.json":dict(**manifest_identity,mode=stat.S_IMODE(manifest_path.stat().st_mode))}
  archive=OUT/"HeptaTorch_Overlap108_Original2954_CompletePureReplay_v1.zip"
  with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED,allowZip64=True)as packed:
   for name,path in all_inputs:
    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|expected[name]["mode"])<<16
    info.compress_type=zipfile.ZIP_STORED
    with path.open("rb")as src,packed.open(info,"w",force_zip64=True)as dst:shutil.copyfileobj(src,dst,1048576)
  with zipfile.ZipFile(archive)as check:
   entries=check.infolist();need(len(entries)==len(expected)and {e.filename for e in entries}==set(expected),"all files exactly once in archive")
   for entry in entries:
    record=expected[entry.filename];need(stat.S_ISREG(entry.external_attr>>16)and stat.S_IMODE(entry.external_attr>>16)==record["mode"]and entry.file_size==record["bytes"],"full member mode and extent")
    h=hashlib.sha256();n=0
    with check.open(entry)as stream:
     for part in iter(lambda:stream.read(1048576),b""):h.update(part);n+=len(part)
    need(n==record["bytes"]and h.hexdigest()==record["sha256"],"whole member SHA/ZIP CRC/EOF")
  zip_identity=digest_file(archive)
  compressed=Path(str(archive)+".xz")
  with archive.open("rb")as src,lzma.open(compressed,"xb",format=lzma.FORMAT_XZ,preset=6)as dst:shutil.copyfileobj(src,dst,1048576)
  h=hashlib.sha256();n=0
  with lzma.open(compressed,"rb")as stream:
   for chunk in iter(lambda:stream.read(1048576),b""):h.update(chunk);n+=len(chunk)
  need(dict(bytes=n,sha256=h.hexdigest())==zip_identity,"complete XZ CRC/EOF and exact inner ZIP bytes")
  need([str(p.relative_to(SOURCE))for p in files(SOURCE)]==[str(p.relative_to(SOURCE))for p in source_files],"source file population unchanged")
  for name,path in all_inputs[:-1]:
   record=records[name];need(physical(path)==record["physical"]and digest_file(path)=={k:record[k]for k in("bytes","sha256")},"complete input physically and bytewise unchanged")
  scope.update(status="PASS_COMPLETE_PURE_REPLAY_ORIGINALS_ARCHIVE_READBACK",archive=dict(path=str(compressed),**digest_file(compressed)),inner_zip=dict(path=str(archive),**zip_identity),manifest=dict(path=str(manifest_path),**manifest_identity),manifest_gzip=dict(path=str(OUT/"complete-file-manifest.json.gz"),**digest_file(OUT/"complete-file-manifest.json.gz")),file_count=len(expected),source_file_count=len(source_files),total_member_bytes=sum(r["bytes"]for r in expected.values()),all_original_replay_outputs_included=True,all_modes_and_SHA256_verified=True,all_original_inputs_physically_unchanged=True,ZIP_CRC_EOF_verified=True,XZ_CRC_EOF_verified=True,complete_inner_ZIP_hash_matched=True,elapsed_seconds=time.monotonic()-started)
  save(OUT/"summary.json",scope);print(json.dumps(scope,sort_keys=True),flush=True)
 except BaseException as error:
  scope.update(status="FAIL_COMPLETE_PURE_REPLAY_ORIGINALS_ARCHIVE",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
  save(OUT/"failure.json",scope);print(json.dumps(scope,sort_keys=True),flush=True);raise
main(json.load(sys.stdin))
