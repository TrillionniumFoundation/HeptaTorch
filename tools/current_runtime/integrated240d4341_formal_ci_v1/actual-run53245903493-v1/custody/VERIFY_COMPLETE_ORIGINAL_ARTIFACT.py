#!/usr/bin/env python3
"""Stream every byte of one fixed original CI ZIP; never execute its members."""
import hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/heptatorch-ci53245903493-complete-v1")
OUT=ROOT/"complete"
ZIP=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-ci53245903493-original-input-v1/integrated240d-53245903493-original-artifact-18444481654.zip")
EXPECTED={"bytes":24552329,"sha256":"493ede0404373b3cc0e298a5502b1a3176bf52bff12ac93b4e1d02c4f8896961"}
COUNT=397
DECODED=130480266
CHUNK=65536
def need(v,m):
 if not v:raise ValueError(m)
def ident(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular source archive")
 return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def hashes(size):
 g=hashlib.sha1();g.update(b"blob "+str(size).encode()+b"\0");return hashlib.sha256(),g
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def stream_pin(p):
 before=ident(p);size=before[4];h,g=hashes(size);n=0
 with p.open("rb")as f:
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==before,"same opened input")
  while True:
   b=f.read(CHUNK)
   if not b:break
   n+=len(b);need(n<=size,"whole file bounded EOF");h.update(b);g.update(b)
 need(n==size and ident(p)==before,"whole stable EOF")
 return {"bytes":n,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest()}
def read_exact(f,n):
 b=f.read(n);need(len(b)==n,"exact original compressed span");return b
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(90)
start,cpu=time.monotonic(),time.process_time();original=ident(ZIP);archive=stream_pin(ZIP)
need(all(archive[k]==v for k,v in EXPECTED.items()),"entire actual GitHub artifact digest")
need(not OUT.exists(),"new materialization");OUT.mkdir();rows=[]
with zipfile.ZipFile(ZIP)as z,ZIP.open("rb")as f:
 info=z.infolist();need(len(info)==COUNT and sum(i.file_size for i in info)==DECODED and len({i.filename for i in info})==COUNT,"whole fixed original population")
 for i in info:
  q=PurePosixPath(i.filename)
  need(not q.is_absolute()and ".."not in q.parts and q.as_posix()==i.filename and "\\"not in i.filename and "\0"not in i.filename and not i.is_dir(),"ordinary original member")
  mode=i.external_attr>>16;need(stat.S_ISREG(mode)and i.compress_type==8 and not(i.flag_bits&1),"ordinary DEFLATE body")
  f.seek(i.header_offset);header=read_exact(f,30);h=struct.unpack("<IHHHHHIIIHH",header)
  need(h[0]==0x04034B50 and h[3]==8 and not(h[2]&1),"unambiguous local header")
  name=read_exact(f,h[-2]);read_exact(f,h[-1])
  need(name.decode("utf-8"if h[2]&0x800 else "cp437")==i.filename,"same local and central member name")
  need(f.tell()+i.compress_size<=EXPECTED["bytes"],"bounded original compressed span")
  dest=OUT.joinpath(*q.parts);dest.parent.mkdir(parents=True,exist_ok=True)
  d=zlib.decompressobj(-15);sha,git=hashes(i.file_size);n=0;crc=0;remaining=i.compress_size
  with dest.open("xb")as target:
   while remaining:
    encoded=read_exact(f,min(CHUNK,remaining));remaining-=len(encoded)
    while encoded:
     before=len(encoded);body=d.decompress(encoded,CHUNK);encoded=d.unconsumed_tail
     need(not d.unused_data,"no raw DEFLATE suffix")
     need(body or len(encoded)<before,"decoder makes bounded progress")
     n+=len(body);need(n<=i.file_size and n<=DECODED,"bounded whole member")
     need(target.write(body)==len(body),"complete original member write")
     sha.update(body);git.update(body);crc=zlib.crc32(body,crc)
   while True:
    body=d.decompress(b"",CHUNK)
    if not body:break
    n+=len(body);need(n<=i.file_size,"bounded final decoded member")
    need(target.write(body)==len(body),"complete decoder final output")
    sha.update(body);git.update(body);crc=zlib.crc32(body,crc)
   need(d.eof and not d.unused_data and not d.unconsumed_tail and n==i.file_size and crc==i.CRC,"complete raw DEFLATE EOF original size CRC")
   target.flush();os.fsync(target.fileno())
  # A second independent ZIP reader checks every decoded byte and its own CRC.
  with z.open(i)as independent,dest.open("rb")as actual:
   compared=0
   while True:
    b=independent.read(CHUNK);a=actual.read(CHUNK);need(a==b,"full independent ZIP CRC and exact member bytes")
    if not b:break
    compared+=len(b)
   need(compared==i.file_size,"complete second reader EOF")
  dest.chmod(stat.S_IMODE(mode));need(stat.S_IMODE(dest.stat().st_mode)==stat.S_IMODE(mode),"original archive mode")
  hp={"bytes":n,"sha256":sha.hexdigest(),"git_blob_sha":git.hexdigest()}
  need(stream_pin(dest)==hp,"whole restored SHA Git and EOF readback")
  rows.append({"path":i.filename,"zip_CRC32":i.CRC,"compressed_bytes":i.compress_size,"external_attributes":i.external_attr,**hp})
need(ident(ZIP)==original and stream_pin(ZIP)==archive,"complete archive unchanged")
need(sum(r["bytes"]for r in rows)==DECODED,"whole decoded original bytes")
used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=60 and wall<=90,"whole original60CPU90wall budget")
report={"schema":"heptatorch.integrated240d-ci53245903493.complete-artifact-readback.stream-v1","status":"PASS_WHOLE_ZIP_AND_ALL397_ORIGINAL_MEMBERS","run_id":53245903493,"artifact_id":18444481654,"attempt":1,"actual_head":"a4e1554f4725edb98b9979d4bf8cb30694b83446","archive":archive,"file_count":len(rows),"decoded_bytes":DECODED,"every_member_CRC_SHA_GitSHA_single_DEFLATE_EOF_and_archive_mode_checked":True,"all_originals_unchanged":True,"actual_workflow_status":"SUCCESS","CI_retried":False,"compiler_or_native_or_VM_reexecuted":False,"files":rows,"CPU_seconds":used,"wall_seconds":wall,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"stream_chunk_bytes":CHUNK,"historical_prior_reader_executions_inherited":False}
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
rp=Path("/workspace/library-files/heptatorch-execution-cp175/source/ci53245903493-original-v1/COMPLETE_ARTIFACT_READBACK.json")
with rp.open("xb")as f:need(f.write(b)==len(b),"whole result report")
need(rp.read_bytes()==b,"whole report inverse");signal.alarm(0)
print(json.dumps({"status":report["status"],"file_count":COUNT,"decoded_bytes":DECODED,"report":pin(b),"CPU_seconds":used,"wall_seconds":wall},sort_keys=True),flush=True)
