#!/usr/bin/env python3
"""Lossless preservation of complete current Adam source and old/failed diagnostics."""
import base64,hashlib,io,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/"preservation-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phy(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"unique regular file");return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phy(p);b=p.read_bytes();need(phy(p)==a and len(b)==a[6],"whole stable physical body");return b,a
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only carrier")
 need(read(p)[0]==b,"whole carrier reread")
 return pin(b)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.signal(signal.SIGALRM,lambda *x:(_ for _ in ()).throw(TimeoutError("30s complete preservation")));signal.alarm(30)
 start,cpu=time.monotonic(),time.process_time();O.mkdir(exist_ok=False)
 files=[p for p in sorted(R.rglob("*"))if p.is_file()and O not in p.parents]
 need(all(not p.is_symlink()for p in files),"no source symlink")
 rows=[];archive=O/"COMPLETE_SOURCE_DIAGNOSTICS.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for p in files:
   b,physical=read(p);name=p.relative_to(R).as_posix();row=dict(name=name,content=pin(b),physical=physical);rows.append(row)
   i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compresslevel=6)
 whole,archive_physical=read(archive)
 with zipfile.ZipFile(io.BytesIO(whole),"r")as z:
  need(z.namelist()==[x["name"]for x in rows],"exact ordered member population")
  for row,i in zip(rows,z.infolist()):
   original,physical=read(R/row["name"]);body=z.read(i);need(body==original and physical==row["physical"]and pin(body)==row["content"],"whole archived source/report unchanged")
   need(i.CRC==zlib.crc32(body)and i.file_size==len(body),"CRC and EOF")
 census=dict(schema="heptatorch.adam-rankn-state.complete-source-diagnostics-census.v1",source_root=str(R),files=rows,file_count=len(rows),decoded_bytes=sum(x["content"]["bytes"]for x in rows),archive=pin(whole),full_CRC_EOF_and_each_original_after_equal=True,original_records_modified=False,includes_complete_113_candidate_package=True,source_candidate_runtime_sha256="76a721789847af543e218545cbe4a002e5c5cef87e158b4045d0641c184fda0f",model_v1_actual_status="FAIL_HIGH_RANK_BIND_PUBLIC_NODE_REJECTION",native76a_started=False)
 cp=put(O/"CENSUS.json",enc(census));parts=[]
 for i,off in enumerate(range(0,len(whole),196608)):
  body=whole[off:off+196608];d=dict(schema="heptatorch.lossless-complete-artifact-part.v1",index=i,offset=off,body=pin(body),base64=base64.b64encode(body).decode());p=O/("part-%04d.json"%i);parts.append(dict(name=p.name,**put(p,enc(d))))
 rebuilt=b"".join(base64.b64decode(json.loads((O/x["name"]).read_bytes())["base64"],validate=True)for x in parts)
 need(rebuilt==whole,"complete ordered carrier inverse")
 index=dict(schema="heptatorch.adam-rankn-state.complete-source-diagnostics-transport.v1",archive=pin(whole),census=cp,parts=parts,complete_decoded_byte_inverse_equal=True,payload_original_files=len(rows),payload_original_bytes=census["decoded_bytes"])
 ip=put(O/"INDEX.json",enc(index))
 report=dict(status="PASS_COMPLETE_SOURCE_AND_ACTUAL_DIAGNOSTICS_CARRIER",archive=pin(whole),census=cp,index=ip,original_files=len(rows),original_decoded_bytes=census["decoded_bytes"],parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=20,wall_seconds=30,AS_bytes=536870912),model_v1_failed=True,new_native_executed=False)
 need(report["CPU_seconds"]<=20 and report["wall_seconds"]<30,"actual preservation resource bounds")
 put(O/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
