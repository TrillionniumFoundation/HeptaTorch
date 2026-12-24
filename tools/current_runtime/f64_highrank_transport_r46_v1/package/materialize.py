#!/usr/bin/env python3
"""Restore the unchanged 174-file F64 publication from 173 original paths and one chunked file."""
import argparse,base64,hashlib,json,os,pathlib,stat,sys
P=pathlib.Path(__file__).resolve().parent
a=argparse.ArgumentParser(allow_abbrev=False)
a.add_argument("--repository",type=pathlib.Path,required=True)
a.add_argument("--output",type=pathlib.Path,required=True)
a.add_argument("--inputs-sha256",required=True)
q=a.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert q.repository.is_absolute() and q.output.is_absolute() and not q.output.exists()
assert not any(p.is_symlink()for p in(q.repository,*q.repository.parents,q.output.parent,*q.output.parent.parents))
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v={**pin(b),"mode":stat.S_IMODE(s.st_mode),"physical":ph};assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def safe(n):
 p=pathlib.Path(n);assert n==p.as_posix()and not p.is_absolute()and".."not in p.parts and"."not in p.parts;return p
raw=read(P/"INPUTS.json");assert hashlib.sha256(raw).hexdigest()==q.inputs_sha256
I=json.loads(raw)
assert{p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(I["files"])|{"INPUTS.json"}
for n,e in I["files"].items():read(P/safe(n),e)
C=json.loads(read(P/"CONTRACT.json"));original_raw=read(P/"ORIGINAL174_PUBLISH_FILES.json",C["original_manifest"])
original=json.loads(original_raw);assert original["file_count"]==174 and original["total_bytes"]==44685345 and original["repository_prefix"]==C["original_namespace"]
files={}
for r in original["files"]:
 n=r["relative"];safe(n);assert r["repository_path"]==C["original_namespace"]+"/"+n and r["mode"]=="100644"and r["type"]=="blob"and n not in files
 files[n]={k:r[k]for k in("bytes","sha256","git_blob_sha1")}
assert files==C["original174"] and len(files)==174
large=C["chunked_relative"];assert large=="package/evidence/public-cold.tar.xz"and files[large]["bytes"]==12966136 and files[large]["git_blob_sha1"]=="406ee54e0591104016066d4791bfa99f757acf37"
source=q.repository/safe(C["original_namespace"])
source_names={p.relative_to(source).as_posix()for p in source.rglob("*")if p.is_file()}
assert source_names==set(files)-{large},"require precisely the 173 unchanged original publication paths"
contents={}
for n in sorted(source_names):
 b=read(source/safe(n),files[n]);assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==files[n]["git_blob_sha1"];contents[n]=b
chunks=[]
for part in C["parts"]:
 encoded_part=read(q.repository/safe(part["repository_path"]),part["encoded"]);chunk=base64.b64decode(encoded_part,validate=False);assert pin(chunk)==part["decoded"];chunks.append(chunk)
large_bytes=b"".join(chunks);assert pin(large_bytes)=={k:files[large][k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(large_bytes)).encode()+b"\0"+large_bytes).hexdigest()==files[large]["git_blob_sha1"]
contents[large]=large_bytes;assert len(contents)==174 and sum(len(b)for b in contents.values())==44685345
q.output.mkdir(parents=True)
destination=q.output/safe(C["original_namespace"])
for n,b in sorted(contents.items()):put(destination/safe(n),b)
assert{p.relative_to(destination).as_posix()for p in destination.rglob("*")if p.is_file()}==set(files)
for n,e in files.items():read(destination/safe(n),e);assert watch[str(destination/safe(n))]["mode"]==0o644
inner=json.loads(read(destination/"package/INPUTS.json",C["inner_inputs"]))
assert{p.relative_to(destination/"package").as_posix()for p in(destination/"package").rglob("*")if p.is_file()}==set(inner["files"])|{"INPUTS.json"}and len(inner["files"])+1==162
for n,e in inner["files"].items():read(destination/"package"/safe(n),e)
for p,e in list(watch.items()):read(p,e)
inputs=put(q.output/"TRANSPORT_ALL_INPUTS.json",encoded(watch))
report=dict(schema="heptatorch.f64-highrank.public-transport.r46.v1",status="PASS_RESTORED_ORIGINAL174_UNCHANGED",original_namespace=C["original_namespace"],source_original_paths=173,chunk_restored_original_paths=1,total_original_paths=174,total_original_bytes=44685345,all_original174_bytes_git_blobs_and_modes_exact=True,inner_package_files=162,inner_inputs=C["inner_inputs"],inner162_bytes_unchanged=True,materialized_repository=str(q.output),materialized_scope=str(destination),missing_large_original_path_was_not_required=True,source_membership_exact173=True,full_source_and_part_bytes_nine_fields_unchanged=True,original_inputs_and_frozen_files_unmodified=True,numerical_cases_reexecuted=False,full_pytorch_rewrite_complete=False,inputs=inputs)
rp=put(q.output/"TRANSPORT_REPORT.json",encoded(report));print(json.dumps(dict(status=report["status"],report=rp,source_original_paths=173,restored_original_paths=174,inner_package_files=162)),flush=True)
