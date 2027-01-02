#!/usr/bin/env python3
"""Restore both exact completed-execution archives into fresh physical identities."""
import argparse,base64,hashlib,io,json,os,resource,signal,time,zipfile
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def expected(r):return{k:r[k]for k in("bytes","sha256","git_blob_sha")}
def physical(p):
 s=p.stat();return[str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(45);assert os.nice(0)==19
cpu=time.process_time();start=time.monotonic();tr=(a.input/"TRANSPORT.json").read_bytes();q=json.loads(tr)
assert q["schema"]=="heptatorch.f32-view-lowrank.complete-two-archive-transport.v1"
a.output.mkdir(exist_ok=False);all_inputs=[];all_outputs=[];archive_reports=[]
for ar in q["archives"]:
 data=bytearray();input_rows=[]
 for row in ar["carriers"]:
  pth=a.input/row["path"];assert pth.is_file()and not pth.is_symlink();st=physical(pth);raw=pth.read_bytes();assert physical(pth)==st and pin(raw)==expected(row)
  c=json.loads(raw);assert c["schema"]=="heptatorch.exact-archive-carrier.v1"and c["offset"]==len(data)==row["archive_offset"]
  b=base64.b64decode(c["data_base64"],validate=True);assert len(b)==c["decoded_bytes"]==row["decoded_bytes"]and hashlib.sha256(b).hexdigest()==c["decoded_sha256"]==row["decoded_sha256"]
  data.extend(b);assert len(data)<=ar["ZIP"]["bytes"];input_rows.append(dict(path=str(pth),content=pin(raw),physical_decimal_strings=st))
 assert pin(data)==ar["ZIP"]
 zip_path=a.output/"archives"/(ar["id"]+".zip");put(zip_path,bytes(data))
 with zipfile.ZipFile(io.BytesIO(data))as z:
  infos=z.infolist();assert len(infos)==ar["original_files"]+1 and len({x.filename for x in infos})==len(infos)and z.testzip()is None
  index_raw=z.read("INDEX.json");assert pin(index_raw)==expected(ar["INDEX"]);ix=json.loads(index_raw)
  assert len(ix["files"])==ar["original_files"]and sum(x["content"]["bytes"]for x in ix["files"])==ar["original_bytes"]
  names=["INDEX.json"]+["originals/"+x["path"]for x in ix["files"]];assert {x.filename for x in infos}==set(names)
  put(a.output/ar["id"]/"INDEX.json",index_raw)
  for x in ix["files"]:
   rel=PurePosixPath(x["path"]);assert not rel.is_absolute()and ".."not in rel.parts and str(rel)==x["path"]
   b=z.read("originals/"+x["path"]);assert pin(b)==x["content"]
   out=a.output/ar["id"]/"originals"/x["path"];put(out,b);all_outputs.append(dict(path=str(out),content=pin(b),new_physical_decimal_strings=physical(out)))
 all_inputs.extend(input_rows);archive_reports.append(dict(id=ar["id"],ZIP=pin(data),INDEX=pin(index_raw),files=ar["original_files"],original_bytes=ar["original_bytes"]))
for row in all_inputs:
 pth=Path(row["path"]);assert physical(pth)==row["physical_decimal_strings"]and pin(pth.read_bytes())==row["content"]
for row in all_outputs:
 pth=Path(row["path"]);assert physical(pth)==row["new_physical_decimal_strings"]and pin(pth.read_bytes())==row["content"]
assert(a.input/"TRANSPORT.json").read_bytes()==tr
assert len(all_outputs)==q["complete_original_files"]and sum(x["content"]["bytes"]for x in all_outputs)==q["complete_original_bytes"]
report=dict(schema="heptatorch.f32-view-lowrank.whole-originals-restoration.v1",status="PASS_TWO_COMPLETE_ARCHIVES_ALL_ORIGINAL_BYTES_RESTORED",transport=pin(tr),archives=archive_reports,original_files=len(all_outputs),original_bytes=sum(x["content"]["bytes"]for x in all_outputs),input_files=all_inputs,restored_files=all_outputs,original_physical_identity_inherited=False,new_native_execution=False,limits=dict(CPU_seconds=30,wall_seconds=45,AS_bytes=268435456,nice=19),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
assert report["CPU_seconds"]<=30 and report["wall_seconds"]<=45
put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","original_files","original_bytes","CPU_seconds","wall_seconds")}),flush=True)
