import base64,hashlib,json,os,stat,struct,sys,time,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/r47-half-backward-fill-query-original64-numeric-v1")
OUT=ROOT/"failure-records-v2"
GROUPS=("controls-v1","correction-controls-v1","actual-record-check-v1","original-cold-v1","operator-cold-v1","failure-collection-actual-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def stable(p):
 assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 return b,{"dev":a.st_dev,"ino":a.st_ino,"nlink":a.st_nlink,"mode":a.st_mode,"size":a.st_size,"mtime_ns":a.st_mtime_ns,"ctime_ns":a.st_ctime_ns}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 assert stable(p)[0]==b
 return {"path":str(p),**pin(b)}
def obj(name,x):return put(name,enc(x))
start=time.monotonic();OUT.mkdir(parents=True,exist_ok=False)
rawR,_=stable(ROOT/"original-cold-v1/REPORT.json");assert pin(rawR)=={"bytes":588608,"sha256":"167bc7e5679797a272dea827c7527b74ad4dcd5efd585febe73e631378eba1c1"}
R=json.loads(rawR);Jraw,_=stable(ROOT/"original-cold-v1/cold/build.json");assert pin(Jraw)=={"bytes":52461,"sha256":"c37e24cc1180b0d0e8c3e28cff9d75720860dedbf9da3b4808d3f7b9183e1f95"};J=json.loads(Jraw)
qraw,_=stable(ROOT/"controls-v1/REQUEST.json");Q=json.loads(qraw)
iraw,_=stable(Path(Q["source_index"]["path"]));assert pin(iraw)=={k:Q["source_index"][k]for k in("bytes","sha256")};I=json.loads(iraw)
pr,_=stable(ROOT/"operator-cold-v1/RECEIPT.json");receipt=json.loads(pr)
assert receipt["exit_code"]==1 and receipt["timeout_seconds"]==600 and receipt["memory_max_bytes"]==4294967296
assert receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None and receipt["observation_check"]is True
assert R["status"]=="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD"and J["status"]=="FAIL"
procs=J["processes"];assert len(procs)==len(R["children"])==30 and len(J["units"])==29 and J["units_planned"]==64
assert [p["name"]for p in procs]==["rng03"]+["scan3920v1_%02d"%n for n in range(29)]
for i,p in enumerate(procs):
 assert p["started"]and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
 assert p["exit_code"]==(0 if i<29 else 2)
 src=ROOT/"original-cold-v1/cold"/(p["name"]+".hepta");sr,_=stable(src)
 assert pin(sr)=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]}
 er,_=stable(src.with_suffix(".stderr"));assert er==b""
 ob,_=stable(src.with_suffix(".o"));assert pin(ob)=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]}
 if i<29:
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62
 else:assert ob==b""
 assert R["children"][i]["executable"].endswith("/stack-module-compiler")and R["children"][i]["env"]=={"PATH":""}
assert not (ROOT/"original-cold-v1/cold/heptatorch").exists()and not(ROOT/"original-cold-v1/cold/link.request.bin").exists()
source_prefix="tools/current_runtime/source/units/"
files={};records={};excluded={};raw_total=0
for group in GROUPS:
 for p in sorted((ROOT/group).rglob("*")):
  assert not p.is_symlink()
  if p.is_dir():continue
  b,meta=stable(p);name=p.relative_to(ROOT).as_posix();e={"path":str(p),**pin(b),"physical":meta}
  files[name]=e;raw_total+=len(b)
  keep=True;reason=None
  if p.suffix==".o":keep=False;reason="Complete original compiler stdout retained at host; full bytes verified against original process."
  elif "/cold/toolchain/"in name:keep=False;reason="Original fixed compiler/linker binary retained at host; full bytes read and indexed."
  elif p.suffix==".hepta"and p.name!="scan3920v1_28.hepta":
   source_keys=[k for k in I["source82"]if Path(k).name==p.name and pin(b)=={z:I["source82"][k][z]for z in("bytes","sha256")}]
   assert len(source_keys)==1,("exact source basename and complete content identity",str(p),source_keys)
   e["source_index_member"]=source_keys[0]
   keep=False;reason="Byte-identical immutable source input retained at host and identified by complete source index."
  if keep:
   try:t=b.decode("utf-8")
   except UnicodeDecodeError:raise AssertionError("unclassified binary file "+name)
   records[name]={"identity":e,"whole_utf8":t}
  else:excluded[name]={"identity":e,"reason":reason}
watch_total=0
for path,e in R["watched_inputs"].items():
 b,_=stable(Path(path));assert pin(b)=={k:e[k]for k in("bytes","sha256")};watch_total+=len(b)
archive=enc({"schema":"r47.composed318.failed-original64.metadata-and-selected-originals.v1","root":str(ROOT),"status":"ORIGINAL_COLD_FAIL_PRESERVED","records":records,
 "excluded_raw_members":excluded,"native_execution":None,"behavior_qualification":None})
packed=zlib.compress(archive,9);assert zlib.decompress(packed)==archive
encoded=base64.b64encode(packed).decode()+"\n";parts=[]
for offset in range(0,len(encoded),819200):
 parts.append(put("records/data/%03d.zlib.b64"%(offset//819200),encoded[offset:offset+819200].encode()))
ai=obj("ARCHIVE_INDEX.json",{"schema":"r47.complete-metadata-archive-index.v1","codec":"zlib+base64","decoded":pin(archive),"compressed":pin(packed),"transport":pin(encoded.encode()),"parts":parts,
 "record_count":len(records),"excluded_raw_count":len(excluded),"all_original_file_count":len(files),"all_original_bytes":raw_total,"excluded_raw_bytes":sum(e["identity"]["bytes"]for e in excluded.values()),
 "coverage":"Complete original metadata, controls, receipts, streams, failed unit source included. Successful ELF objects, fixed tool binaries and other source copies remain at their indexed original host paths; they are fully read but not uploaded in this metadata archive."})
fi=obj("PHYSICAL_FILES.json",{"schema":"r47.failed-original64.complete-physical-file-index.v1","root":str(ROOT),"groups":list(GROUPS),"files":files,"original_file_count":len(files),"original_bytes":raw_total})
units=[{"name":p["name"],"exit_code":p["exit_code"],"source":{"bytes":p["input_bytes"],"sha256":p["input_sha256"]},"stdout":{"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]},"stderr":{"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]},"elapsed_seconds":p["elapsed_seconds"],"stdout_EOF":p["stdout_EOF"],"stderr_EOF":p["stderr_EOF"]}for p in procs]
rp=obj("REPORT.json",{"schema":"r47.composed318.failed-original64.collection.v1","status":"PASS_COMPLETE_FAILED_COLD_RECORDS_ONLY","product_status":"FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD",
 "elapsed_seconds":time.monotonic()-start,"source_index":Q["source_index"],"source_gate_pass_does_not_imply_compiler_pass":True,
 "processes":units,"successful_compiles":29,"failed_compiles":1,"unstarted_compiles":34,"link_started":False,"native":None,"native318":None,
 "compiler_limits":J["limits"],"compiler":Q["compiler"],"linker":Q["linker"],"operator_receipt":{"path":str(ROOT/"operator-cold-v1/RECEIPT.json"),**pin(pr)},
 "all_original_files_fully_read":len(files),"all_original_bytes":raw_total,"complete_metadata_records":len(records),"raw_members_retained_at_host":len(excluded),
 "all_watched_inputs_fully_read":len(R["watched_inputs"]),"watched_bytes_read":watch_total,"archive_index":ai,"physical_index":fi,
 "archive_exact_roundtrip":True,"all_original_controls_unmodified":True,"native_or_compiler_reexecuted":False,"historical_source_result_not_transferred":True})
hp=obj("HANDOFF.json",{"schema":"r47.composed318.failed-original64.handoff.v1","status":"ORIGINAL_COLD_FAIL_PRESERVED","report":rp,"archive_index":ai,"physical_index":fi,
 "original_report":{"path":str(ROOT/"original-cold-v1/REPORT.json"),**pin(rawR)},"original_build":{"path":str(ROOT/"original-cold-v1/cold/build.json"),**pin(Jraw)},
 "source_index":Q["source_index"],"failed_unit":units[-1],"native":None,"new318_qualification":None})
print(json.dumps({"handoff":hp,"report":rp,"archive_index":ai,"physical_index":fi,"parts":parts},sort_keys=True))
