#!/usr/bin/env python3
"""Preserve exact source and original reports; no source gate, native, model or reference execution."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,traceback,zipfile,zlib
from pathlib import Path
R=Path("/home/qq/HeptaTorch-work/polynomial-a79-integration-r68-v1")
D=R/"delivery-v1"
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
start=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(all(not x.is_symlink()for x in(p,*p.parents)),"no symlink")
 with p.open("rb")as f:s=os.fstat(f.fileno());b=f.read();t=os.fstat(f.fileno())
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 v=tuple(getattr(s,k)for k in fields);need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and v==tuple(getattr(t,k)for k in fields)==tuple(getattr(p.lstat(),k)for k in fields),"stable full ordinary file")
 return b,[str(x)for x in v],stat.S_IMODE(s.st_mode)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive write")
 need(p.read_bytes()==b,"full output readback")
need(not D.exists(),"new custody output");D.mkdir();report=dict(status="STARTED",schema="heptatorch.a79-polynomial.complete-custody.v1",native_model_or_source_gate_executed=False)
rc=1
try:
 need(os.nice(0)==19,"nice19")
 core_names=["RESTORATION_REPORT.json","REQUEST.remote.v1.json","REMOTE_COMPOSITION_REPORT.json","result/REPORT.json","frozen/FROZEN_INPUTS.json","construction-v2/COMPOSE_COMPLETE113_CLIENT16.v2.py","construction-v2/REPORT.json","construction-v2/ABI_GUARD_REPORT.json","result-v2/REPORT.json","result-v2/COMPLETE_SOURCE_CLIENT_RELATION.json","source-gate-v2/REPORT.json","source-gate-v2/ORIGINAL_SOURCE_REPORT.json"]
 source_names=[str(p.relative_to(R))for p in sorted((R/"result-v2/package").rglob("*"))if p.is_file()]+["result-v2/ENTRY.py","result-v2/CLIENT16_MANIFEST.json"]+[str(p.relative_to(R))for p in sorted((R/"result-v2/client").rglob("*.py"))]
 need(len(source_names)==131,"full113 plus ENTRY manifest and16 client")
 collections={}
 for label,names in(("core",core_names),("source",source_names)):
  need(len(names)==len(set(names)),"unique full custody paths");snap=[];zp=D/(label+".zip")
  with zipfile.ZipFile(zp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
   for name in names:
    p=R/name;b,v,mode=read(p);info=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16
    z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    snap.append(dict(path=name,content=pin(b),physical=v,mode=mode))
  zb=zp.read_bytes()
  zpin=pin(zb)
  with zipfile.ZipFile(zp,"r")as z:
   need(z.namelist()==names,"exact ZIP member order")
   for row,info in zip(snap,z.infolist()):
    need(info.filename==row["path"]and info.compress_type==8 and not info.flag_bits&1,"original lossless ZIP member")
    b=z.read(info);need(pin(b)==row["content"]and zlib.crc32(b)&0xffffffff==info.CRC,"complete member bytes CRC")
    pos=info.header_offset;need(zb[pos:pos+4]==b"PK\x03\x04","complete local header")
    nlen,xlen=struct.unpack_from("<HH",zb,pos+26);off=pos+30+nlen+xlen;raw=zb[off:off+info.compress_size];de=zlib.decompressobj(-15);again=de.decompress(raw)+de.flush()
    need(de.eof and not de.unused_data and not de.unconsumed_tail and again==b,"complete raw-DEFLATE EOF")
    after,v,mode=read(R/row["path"]);need(after==b and v==row["physical"]and mode==row["mode"],"all originals unchanged")
  pages=[];pd=D/label/"pages";pd.mkdir(parents=True)
  for i,off in enumerate(range(0,len(zb),32768)):
   block=zb[off:off+32768];raw=enc(dict(schema="heptatorch.lossless32k.base64-page.v1",index=i,offset=off,content=pin(block),base64=base64.b64encode(block).decode()))
   name="part-%04d.json"%i;put(pd/name,raw);pages.append(dict(path=name,encoded=pin(raw),offset=off,decoded=pin(block)))
  index=dict(schema="heptatorch.a79-polynomial.complete-capsule.v1",label=label,archive=zpin,members=snap,member_count=len(snap),decoded_bytes=sum(x["content"]["bytes"]for x in snap),pages=pages,all_original_bytes_after_equal=True,full_crc_sha_git_deflate_EOF=True,all_historical_failures_unchanged=True)
  raw=enc(index);put(D/label/"INDEX.json",raw)
  collections[label]=dict(archive=zpin,index=pin(raw),parts=len(pages),member_count=len(snap),decoded_bytes=index["decoded_bytes"])
 elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(elapsed<=90 and used<=60,"original custody bounds")
 report.update(status="PASS_COMPLETE_TWO_ARCHIVES_AND_ALL_ORIGINAL_READBACKS",collections=collections,CPU_seconds=used,wall_seconds=elapsed)
 rc=0
except BaseException:report.update(status="FAIL_CUSTODY_ONLY",error=traceback.format_exc(),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
signal.alarm(0);put(D/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);raise SystemExit(rc)
