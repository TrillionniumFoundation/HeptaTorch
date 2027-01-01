#!/usr/bin/env python3
"""Capture the complete finished task directory; preserve failures without execution."""
import argparse,base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,traceback,zipfile,zlib
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_size","st_uid","st_gid","st_nlink","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
 need(p.read_bytes()==b,"whole written readback")
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular original")
 return{k:getattr(s,k)for k in FIELDS}
def read_stable(p):
 before=physical(p);b=p.read_bytes();need(before==physical(p)and len(b)==before["st_size"],"whole stable original");return b,before
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.nice(max(0,19-os.nice(0)))
 def expired(*x):raise TimeoutError("90-second archive-only bound")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,90);start,cpu=time.monotonic(),time.process_time();report=dict(status="FAIL",native_executed=False,source_VM_executed=False,Torch_executed=False,original_results_modified=False)
 try:
  need(a.source.is_absolute()and a.output.is_absolute()and a.source!=a.output and a.source not in a.output.parents,"separate immutable source and new output")
  paths=sorted(p for p in a.source.rglob("*")if p.is_file());need(paths and all(not p.is_symlink()for p in a.source.rglob("*")),"no symlinks")
  inventory=[];wanted={}
  archive=a.output/"ORIGINAL_TASK_FILES.zip"
  with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
   for p in paths:
    b,meta=read_stable(p);rel=p.relative_to(a.source).as_posix();name="original/"+rel
    row=dict(path=rel,member=name,content=pin(b),original_physical=meta);inventory.append(row);wanted[name]=row["content"]
    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=meta["st_mode"]<<16;info.create_system=3;z.writestr(info,b,compresslevel=9)
   index=enc(dict(schema="heptatorch.sgd-duplicate.complete-original-files.v1",source_root=str(a.source),files=inventory,source_files=len(inventory),source_bytes=sum(x["content"]["bytes"]for x in inventory)))
   wanted["inventory/ORIGINAL_FILES.json"]=pin(index);z.writestr("inventory/ORIGINAL_FILES.json",index,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  raw=archive.read_bytes();archive_pin=pin(raw);need(paths==sorted(p for p in a.source.rglob("*")if p.is_file()),"same complete population after archive")
  for row,p in zip(inventory,paths):
   b,meta=read_stable(p);need(meta==row["original_physical"]and pin(b)==row["content"],"all original bytes and nine fields unchanged")
  checks=[];end=0
  with zipfile.ZipFile(archive)as z:
   infos=z.infolist();need(len(infos)==len(wanted)and len({x.filename for x in infos})==len(infos)and set(wanted)==set(z.namelist()),"whole ZIP member population")
   for info in infos:
    need(info.header_offset==end and info.compress_type==8 and not(info.flag_bits&9),"complete contiguous original deflate members")
    h=struct.unpack_from("<4s5H3L2H",raw,info.header_offset);need(h[0]==b"PK\x03\x04"and h[3]==8,"original local header")
    offset=info.header_offset+30+h[-2]+h[-1];compressed=raw[offset:offset+info.compress_size];end=offset+info.compress_size
    decoder=zlib.decompressobj(-15);body=decoder.decompress(compressed)+decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(body)==info.file_size,"complete deflate EOF")
    need(binascii.crc32(body)&0xffffffff==info.CRC and pin(body)==wanted[info.filename]and z.read(info)==body,"whole CRC/SHA/Git/independent ZIP read")
    checks.append(dict(member=info.filename,header_offset=info.header_offset,compressed_offset=offset,compressed_bytes=info.compress_size,crc32=info.CRC,content=pin(body)))
   need(end==z.start_dir and z.testzip()is None,"complete local payloads and central directory")
  parts=[];partroot=a.output/"parts";partroot.mkdir();chunk=393216
  for i,offset in enumerate(range(0,len(raw),chunk)):
   piece=raw[offset:offset+chunk];body=enc(dict(schema="heptatorch.complete-file-part.v1",index=i,offset=offset,content=pin(piece),data_base64=base64.b64encode(piece).decode()));name="parts/part-%04d.json"%i;put(a.output/name,body);parts.append(dict(path=name,index=i,offset=offset,decoded=pin(piece),content=pin(body)))
  carrier=dict(schema="heptatorch.sgd-duplicate.complete-carrier.v1",archive=archive_pin,original_files=len(inventory),original_bytes=sum(x["content"]["bytes"]for x in inventory),zip_members=len(checks),zip_expanded_bytes=sum(x["content"]["bytes"]for x in checks),parts=parts,original_files_index=pin(index),complete_zip_members=checks,original_nine_fields_preserved_in_index=True,source_population_before_after_equal=True,source_bytes_and_nine_fields_before_after_equal=True,external_runtime_and_site_not_embedded=True)
  put(a.output/"CARRIER_INDEX.json",enc(carrier));put(a.output/"ORIGINAL_FILES.json",index)
  report.update(status="PASS_COMPLETE_TASK_FILES_CRC_SHA_GIT_EOF",archive=archive_pin,original_files=len(inventory),original_bytes=carrier["original_bytes"],zip_members=len(checks),zip_expanded_bytes=carrier["zip_expanded_bytes"],parts=len(parts),index=pin((a.output/"CARRIER_INDEX.json").read_bytes()),all_originals_unchanged=True,all_deflate_CRC_SHA_Git_EOF=True)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(a.output/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

