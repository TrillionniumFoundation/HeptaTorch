#!/usr/bin/env python3
"""Read every complete member of the actual current-release CI artifact."""
import hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ROOT=Path('/dev/shm/heptatorch-disp8-ci53235896912-original-v1')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def identity(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular source archive")
 return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(90)
start,cpu=time.monotonic(),time.process_time();p=ROOT/"disp8-53235896912-original-artifact-18441150107.zip";original=identity(p);raw=p.read_bytes()
need(pin(raw)["bytes"]==127738468 and pin(raw)["sha256"]=="c7e42776790ce8b244fb133eb073ab37c25b18bd13dee50e18bbfc17456ce7a6","entire actual GitHub artifact digest")
out=ROOT/"complete";need(not out.exists(),"new materialization");out.mkdir();rows=[]
with zipfile.ZipFile(p)as z:
 info=z.infolist();need(len(info)==987 and sum(i.file_size for i in info)==421591922 and len({i.filename for i in info})==987,"whole fixed original population")
 for i in info:
  q=PurePosixPath(i.filename);need(not q.is_absolute()and ".."not in q.parts and q.as_posix()==i.filename and "\\"not in i.filename and not i.is_dir(),"ordinary original member")
  mode=i.external_attr>>16;need(stat.S_ISREG(mode)and i.compress_type==8,"ordinary DEFLATE body")
  h=struct.unpack_from("<IHHHHHIIIHH",raw,i.header_offset);need(h[0]==0x04034B50 and h[3]==8 and not(h[2]&1),"unambiguous local header")
  offset=i.header_offset+30+h[-2]+h[-1];d=zlib.decompressobj(-15);body=d.decompress(raw[offset:offset+i.compress_size])+d.flush()
  need(d.eof and not d.unused_data and not d.unconsumed_tail and body==z.read(i),"entire independent DEFLATE EOF and original ZIP CRC")
  need(len(body)==i.file_size and zlib.crc32(body)==i.CRC,"whole original size and CRC")
  dest=out.joinpath(*q.parts);dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb")as f:need(f.write(body)==len(body),"whole create-only original")
  dest.chmod(stat.S_IMODE(mode));need(dest.read_bytes()==body and stat.S_IMODE(dest.stat().st_mode)==stat.S_IMODE(mode),"whole restored bytes and observed archive mode")
  rows.append(dict(path=i.filename,zip_CRC32=i.CRC,compressed_bytes=i.compress_size,external_attributes=i.external_attr,**pin(body)))
need(identity(p)==original and p.read_bytes()==raw,"complete archive unchanged")
report=dict(schema="heptatorch.disp8-ci53235896912.complete-artifact-readback.v1",status="PASS_WHOLE_ZIP_AND_ALL987_ORIGINAL_MEMBERS",run_id=53235896912,artifact_id=18441150107,attempt=1,actual_head="77df86e873204fe73f5d34f0abe52e79dae63c5f",archive=pin(raw),file_count=len(rows),decoded_bytes=sum(r["bytes"]for r in rows),every_member_CRC_SHA_GitSHA_single_DEFLATE_EOF_and_archive_mode_checked=True,all_originals_unchanged=True,actual_workflow_status="FAILURE",CI_retried=False,compiler_or_native_or_VM_reexecuted=False,files=rows,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=536870912,nice=19))
b=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
with(ROOT/"COMPLETE_ARTIFACT_READBACK.json").open("xb")as f:need(f.write(b)==len(b),"complete report")
need((ROOT/"COMPLETE_ARTIFACT_READBACK.json").read_bytes()==b,"full report readback");signal.alarm(0)
print(json.dumps(dict(status=report["status"],file_count=len(rows),decoded_bytes=report["decoded_bytes"],report=pin(b),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"]),sort_keys=True),flush=True)
