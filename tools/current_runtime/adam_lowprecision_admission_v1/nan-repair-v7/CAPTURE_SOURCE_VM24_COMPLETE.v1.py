#!/usr/bin/env python3
"""Lossless custody of one completed new lowp reference identity; no rerun."""
import base64,hashlib,json,os,resource,stat,struct,time,zipfile,zlib
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-admission-v1")
SRC=R;OUT=R/"source-v7-VM24-complete-custody-v1"
ROOTS=("actual-source-v7-v1","actual-operation-VM24-v1","actual-operation-VM24-v2","native-bind-v7-v1")
def selected_names():
 out=[]
 for root in ROOTS:
  for path in (R/root).rglob("*"):
   if path.is_file()and not(root=="actual-source-v7-v1"and path.is_relative_to(R/root/"result/package")):out.append(str(path.relative_to(R)))
 return sorted(out)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));start=time.monotonic()
 OUT.mkdir();names=selected_names();rows=[];bodies={}
 for name in names:
  p=SRC/name;assert not p.is_symlink()
  with p.open("rb")as f:
   before=fields(os.fstat(f.fileno()));b=f.read();after=fields(os.fstat(f.fileno()))
  assert before==after==fields(p.stat())and len(b)==before["st_size"]and stat.S_ISREG(before["st_mode"])
  bodies[name]=b;rows.append(dict(path=name,content=pin(b),physical=before))
 with zipfile.ZipFile(OUT/"COMPLETE_ORIGINAL.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for row in rows:
   zi=zipfile.ZipInfo(row["path"],(2020,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=row["physical"]["st_mode"]<<16;z.writestr(zi,bodies[row["path"]])
 carrier=(OUT/"COMPLETE_ORIGINAL.zip").read_bytes()
 with zipfile.ZipFile(OUT/"COMPLETE_ORIGINAL.zip")as z:
  assert z.namelist()==names and z.testzip()is None
  for info in z.infolist():
   b=z.read(info);assert b==bodies[info.filename]and info.CRC==zlib.crc32(b)&0xffffffff
   at=info.header_offset;assert carrier[at:at+4]==b"PK\x03\x04"
   fn,extra=struct.unpack_from("<HH",carrier,at+26);data_at=at+30+fn+extra;compressed=carrier[data_at:data_at+info.compress_size]
   assert info.compress_type==8 and len(compressed)==info.compress_size
   d=zlib.decompressobj(-15);decoded=d.decompress(compressed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and decoded==b
 assert selected_names()==names
 for row in rows:
  p=SRC/row["path"];assert fields(p.stat())==row["physical"]and p.read_bytes()==bodies[row["path"]]
 nested=[]
 for name,b in bodies.items():
  if name.endswith(".zlib"):
   d=zlib.decompressobj();decoded=d.decompress(b)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
   nested.append(dict(path=name,compressed=pin(b),decoded=pin(decoded),complete_EOF=True))
 parts=[]
 for i,off in enumerate(range(0,len(carrier),196608)):
  part=carrier[off:off+196608];value=dict(schema="heptatorch.complete-original-reference.transport.v1",index=i,offset=off,content=pin(part),whole=pin(carrier),data=base64.b64encode(part).decode())
  raw=enc(value);name="part-%04d.json"%i;(OUT/name).write_bytes(raw);assert (OUT/name).read_bytes()==raw;parts.append(dict(path=name,content=pin(raw),decoded=pin(part),offset=off))
 ix=dict(schema="heptatorch.adam-lowprecision.source-v7-VM24-complete-custody.v1",status="PASS_WHOLE_ORIGINAL_READBACK",source=str(SRC),original_members=rows,members=len(rows),expanded_bytes=sum(x["content"]["bytes"]for x in rows),ZIP=pin(carrier),parts=parts,all_original_files_unchanged=True,CRC_and_whole_readback=True,custody_executed_native_or_models=False,original_experiment_contains_native_execution=False,original_experiment_contains_source_VM=True,source_package_body_excluded_from_this_carrier=True,source113_bound_in_complete_original_source_and_binding_reports=True,source_roots=ROOTS,old23068_failure_not_reclassified=True,nested_complete_zlib=nested,wall_seconds=time.monotonic()-start)
 raw=enc(ix);(OUT/"INDEX.json").write_bytes(raw);assert (OUT/"INDEX.json").read_bytes()==raw;print(json.dumps(dict(status=ix["status"],members=ix["members"],expanded_bytes=ix["expanded_bytes"],ZIP=ix["ZIP"],index=pin(raw),parts=parts)))
if __name__=="__main__":main()
