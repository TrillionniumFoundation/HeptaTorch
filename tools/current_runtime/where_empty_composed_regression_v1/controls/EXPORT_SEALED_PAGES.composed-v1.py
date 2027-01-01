#!/usr/bin/env python3
"""Export exact sealed JSON files into bounded UTF-8 readback pages; never execute a model."""
import argparse,base64,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
 if w is not None:assert pin(b)=={k:w[k]for k in("bytes","sha256")}
 return b,fields(a)
def write(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 body,identity=read(p);assert body==b
 return dict(path=str(p),**pin(b),new_physical_fields=identity,whole_EOF=True)
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("label");a=ap.parse_args()
assert a.label in("controls","half-scalar")or(a.label.isdecimal()and 0<=int(a.label)<=21)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,)*2);signal.alarm(30);start=time.monotonic();cpu=time.process_time()
kind=a.label if a.label in("controls","half-scalar")else"case-"+a.label
T=ROOT/"transport"/("controls-v1"if a.label=="controls"else"half-scalar-original-provider-v3"if a.label=="half-scalar"else kind)
C=ROOT/"actual"/("controls-composed-v1"if a.label=="controls"else"boundary-half-tensor-float-scalar-composed-v1"if a.label=="half-scalar"else"case-composed-v1-"+a.label)
index_raw,index_physical=read(T/"INDEX.json");index=json.loads(index_raw)
assert index["status"]=="PASS_COMPLETE_CASE_AND_PROCESS_BODY_CUSTODY"and index["whole_report_request_stdout_terminal_role_binding"]is True
if a.label=="controls":assert index["kind"]=="controls"and index["actual_original_case_status"]=="PASS_ALL13_GUARDS_256_CASTS_AND2_SEMANTIC_MUTANTS"
elif a.label=="half-scalar":assert index["kind"]=="half-scalar-original-provider"and index["actual_original_case_status"]=="PASS_ORIGINAL_ROUND_F16_PUBLIC_HALF_SCALAR_BOUNDARY"
else:assert index["case"]==int(a.label)and index["actual_original_case_status"]=="PASS_FIXED_FINITE_PUBLIC_SOURCE_VM_CASE"
inputs=[("INDEX.json",index_raw,index_physical)];archive=[];offset=0
for i,row in enumerate(index["parts"]):
 assert row["file"]=="PART%03d.json"%i
 raw,physical=read(T/row["file"],row);p=json.loads(raw);b=base64.b64decode(p["data_base64"],validate=True)
 assert base64.b64encode(b).decode()==p["data_base64"]and p["index"]==i and p["offset"]==offset and p["decoded"]==pin(b)==row["decoded"]and p["whole_archive"]==index["archive"]
 offset+=len(b);archive.append(b);inputs.append((row["file"],raw,physical))
assert pin(b"".join(archive))==index["archive"];del archive
report_raw,report_physical=read(C/"REPORT.json",index["original_report"]);inputs.append(("REPORT.json",report_raw,report_physical))
out=ROOT/"transfer-pages"/kind;out.mkdir(parents=True,exist_ok=False);records=[]
for name,raw,physical in inputs:
 assert all(x<128 for x in raw),"frozen JSON is ASCII, safe byte-page boundaries"
 pages=[]
 for i,offset in enumerate(range(0,len(raw),60000)):
  part=raw[offset:offset+60000];p=out/(name+".%04d.txt"%i);row=write(p,part);row.update(index=i,offset=offset);pages.append(row)
 rebuilt=b"".join(read(Path(p["path"]),p)[0]for p in pages);assert rebuilt==raw
 records.append(dict(role=name,source_path=str(T/name if name!="REPORT.json"else C/name),**pin(raw),git_blob_sha=git(raw),source_physical_fields=physical,pages=pages,complete_page_reassembly_equal=True))
manifest=dict(schema="heptatorch.where.exact-sealed-file-readback-pages.v1",status="PASS_EXACT_ASCII_PAGE_REASSEMBLY",label=a.label,source_model_case_kind=kind,files=records,files_count=len(records),source_index=pin(index_raw),source_report=pin(report_raw),source_archive=index["archive"],page_max_bytes=60000,all_original_case_payloads_remain_in_complete_archive=True,source_model_or_native_executed=False,cgroup_or_SOURCE_qualification=False,program=pin(Path(__file__).read_bytes()),wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();write(out/"MANIFEST.json",raw);signal.alarm(0)
print(json.dumps(dict(status=manifest["status"],label=a.label,manifest=pin(raw),files=len(records),pages=sum(len(r["pages"])for r in records),source_index=pin(index_raw),source_archive=index["archive"]),sort_keys=True),flush=True)
