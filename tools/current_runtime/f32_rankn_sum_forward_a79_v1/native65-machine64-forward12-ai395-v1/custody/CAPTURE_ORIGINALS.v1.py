#!/usr/bin/env python3
"""Capture complete completed a79 source/build/machine/application originals without rerunning them."""
import base64,binascii,hashlib,json,os,stat,struct,time,zipfile,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1")
OUT=ROOT/"complete-originals-custody-v1"
EXCLUDE={"complete-originals-custody-v1","custody-process-v1"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular unshared original");return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 before=phys(p);b=p.read_bytes();need(phys(p)==before,"physical original stable while reading");return b,before
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
def names():
 result=[]
 for p in ROOT.rglob("*"):
  rel=p.relative_to(ROOT)
  if rel.parts[0]in EXCLUDE:continue
  need(not p.is_symlink(),"no symlink in original population")
  if p.is_file():result.append(rel.as_posix())
 return sorted(result)
start=time.monotonic();cpu=time.process_time();population=names();need(population and not OUT.exists(),"new complete custody")
need(json.loads((ROOT/"native65/REPORT.json").read_bytes())["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY","actual completed65")
need(json.loads((ROOT/"machine-v1/controls/result/REPORT.json").read_bytes())["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY","actual completed64")
need(json.loads((ROOT/"forward12-v1/application-v1/TERMINAL.json").read_bytes())["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL","actual completed forward12")
OUT.mkdir();archive=OUT/"ORIGINALS.zip";originals=[];unique={}
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False)as z:
 for name in population:
  p=ROOT/name;b,before=read(p);content=pin(b);key=content["git_blob_sha"];member="objects/"+key
  if key not in unique:
   zi=zipfile.ZipInfo(member,(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|0o644)<<16;zi.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);unique[key]=dict(member=member,content=content)
  else:need(unique[key]["content"]==content,"all duplicate content identities")
  originals.append(dict(path=name,content=content,mode=stat.S_IMODE(p.stat().st_mode),physical_decimal_strings=before,member=member))
 index=dict(schema="heptatorch.a79.complete-originals-index.v1",original_root=str(ROOT),files=originals,original_files=len(originals),original_bytes=sum(r["content"]["bytes"]for r in originals),unique_members=len(unique),unique_bytes=sum(r["content"]["bytes"]for r in unique.values()),native_execution_repeated=False,previous_unknown1435_not_requalified=True)
 ir=enc(index);zi=zipfile.ZipInfo("INDEX.json",(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|0o644)<<16;zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,ir,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
put(OUT/"INDEX.json",ir)
a=archive.read_bytes();ap=pin(a);expected={r["member"]:r["content"]for r in unique.values()};expected["INDEX.json"]=pin(ir);verified=0
with zipfile.ZipFile(archive)as z:
 entries=z.infolist();need(len(entries)==len(expected)and set(z.namelist())==set(expected),"whole exact ZIP member population")
 for entry in entries:
  off=entry.header_offset;header=struct.unpack_from("<IHHHHHIIIHH",a,off);need(header[0]==0x04034b50 and header[3]==8 and not header[2]&1,"original deflate local header")
  pos=off+30+header[-2]+header[-1];compressed=a[pos:pos+entry.compress_size];d=zlib.decompressobj(-15);b=d.decompress(compressed,entry.file_size+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==entry.file_size,"full raw DEFLATE EOF")
  need(binascii.crc32(b)&0xffffffff==entry.CRC and z.read(entry)==b and pin(b)==expected[entry.filename],"all CRC bytes hashes and independent ZIP decoding")
  verified+=1
need(names()==population,"complete unchanged original file population")
for row in originals:
 b,p=read(ROOT/row["path"]);need(pin(b)==row["content"]and p==row["physical_decimal_strings"],"all complete original bytes and physical identities after capture")
parts=[];width=196608;count=(len(a)+width-1)//width
for i,off in enumerate(range(0,len(a),width)):
 b=a[off:off+width];q=dict(schema="heptatorch.a79.complete-originals-transport-part.v1",index=i,count=count,offset=off,archive=ap,chunk=pin(b),data_base64=base64.b64encode(b).decode())
 raw=enc(q);p=OUT/"parts"/("%04d.json"%i);put(p,raw);parts.append(dict(path=p.relative_to(OUT).as_posix(),content=pin(raw),index=i,offset=off,decoded=pin(b)))
restored=b"".join(base64.b64decode(json.loads((OUT/r["path"]).read_bytes())["data_base64"],validate=True)for r in parts)
need(restored==a and pin(restored)==ap,"whole actual part inverse")
report=dict(schema="heptatorch.a79.complete-originals-capture.v1",status="PASS_COMPLETE_ORIGINALS_BYTE_CUSTODY",archive=ap,index=pin(ir),original_files=len(originals),original_bytes=index["original_bytes"],unique_members=len(unique),ZIP_members=verified,unique_bytes=index["unique_bytes"],parts=parts,all_originals_after_equal=True,all_raw_DEFLATE_EOF_CRC_hashes_equal=True,part_inverse_equal=True,native_or_Torch_or_compiler_or_linker_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
rr=enc(report);put(OUT/"REPORT.json",rr);print(json.dumps({k:report[k]for k in("status","archive","index","original_files","original_bytes","unique_members","ZIP_members","CPU_seconds","wall_seconds")}),flush=True)
