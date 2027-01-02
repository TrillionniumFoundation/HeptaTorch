#!/usr/bin/env python3
import base64,hashlib,json,os,resource,signal,stat,struct,sys,time,zipfile,zlib
from pathlib import Path,PurePosixPath
sys.dont_write_bytecode=True
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15)
current=os.getpriority(os.PRIO_PROCESS,0)
if current<19:os.nice(19-current)
assert os.getpriority(os.PRIO_PROCESS,0)==19
ROOT=Path("/home/qq/HeptaTorch-work/source-mean-clone-retained-gradient-final-r75-v1/essential-relations-custody-v1")
ROWS=json.loads("[{\"name\":\"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-clone-retained-gradient-final-r75-v1/result-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json\",\"expected\":{\"bytes\":1139470,\"git_blob_sha\":\"7c70441997ed2f61f7a1b46510cc27ce0d490768\",\"sha256\":\"580b5f96ea015693be3eaacd32224b548d6100aa2927e521f8a7546f2fd03b25\"}},{\"name\":\"COMPLETE_RUNTIME_UNIT_RELATION.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-clone-retained-gradient-final-r75-v1/result-v1/COMPLETE_RUNTIME_UNIT_RELATION.json\",\"expected\":{\"bytes\":3343806,\"git_blob_sha\":\"13b4f56257eadd193d34e004cb9663a489a1541d\",\"sha256\":\"1b2a13b521b42d3d70de4ce7737bcaa454225d40735d70ab3f021937c48fa1c3\"}}]")
assert not ROOT.exists() and not ROOT.is_symlink()
assert all(not p.is_symlink() for p in ROOT.parents)
ROOT.mkdir(parents=True,exist_ok=False)
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ver(s):
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=Path(p);assert all(not q.is_symlink() for q in (p,*p.parents))
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)
  chunks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   chunks.append(b)
  b=b"".join(chunks);z=os.fstat(fd);assert ver(a)==ver(z)==ver(p.lstat())
  return b,ver(a),stat.S_IMODE(a.st_mode)
 finally:os.close(fd)
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode)
 assert read(p)[0]==b
def js(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
members=[]
zpath=ROOT/"CORE_ORIGINALS.zip"
with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False) as z:
 for row in ROWS:
  n=row["name"];q=PurePosixPath(n);assert str(q)==n and not q.is_absolute() and ".." not in q.parts
  b,v,m=read(row["path"]);p=pin(b)
  if row["expected"] is not None:assert p==row["expected"],n
  info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|m)<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  members.append({"name":n,"path":row["path"],"content":p,"mode":m,"version":v,"crc32":zlib.crc32(b)&0xffffffff})
zraw,zver,zmode=read(zpath)
with zipfile.ZipFile(zpath,"r") as z:
 assert z.namelist()==[r["name"] for r in members]
 for r,info in zip(members,z.infolist()):
  assert not info.is_dir() and info.compress_type==8 and info.flag_bits&1==0
  b=z.read(info);assert pin(b)==r["content"] and (zlib.crc32(b)&0xffffffff)==r["crc32"] and (info.external_attr>>16)==(stat.S_IFREG|r["mode"])
  at=info.header_offset
  sig,_,flags,method,_,_,crc,cs,us,nl,xl=struct.unpack_from("<IHHHHHIIIHH",zraw,at)
  assert sig==0x04034b50 and flags==info.flag_bits and method==8 and crc==info.CRC and cs==info.compress_size and us==info.file_size
  data_at=at+30+nl+xl;de=zlib.decompressobj(-15);recovered=de.decompress(zraw[data_at:data_at+cs])+de.flush()
  assert de.eof and not de.unused_data and not de.unconsumed_tail and recovered==b
  old,v,m=read(r["path"]);assert pin(old)==r["content"] and v==r["version"] and m==r["mode"]
parts=[]
for i,at in enumerate(range(0,len(zraw),48000)):
 b=zraw[at:at+48000];text=base64.b64encode(b)+b"\n";name=f"parts/part{i:04d}.b64"
 write(ROOT/name,text)
 assert base64.b64decode(text,validate=False)==b
 parts.append({"path":name,"offset":at,"decoded":pin(b),"encoded":pin(text)})
index={"schema":"heptatorch.final-mean-clone-held.essential-relations.index.v1","archive":pin(zraw),"members":members,"parts":parts,"original_members":len(members),"original_bytes":sum(r["content"]["bytes"] for r in members),"source_job":"1a2d7cba6c6-2493-3062","install_jobs":["1a2d7caa71c-2493-3042","1a2d7cb5fb8-2493-305b"],"SOURCE_reexecuted":False,"native_executed":False,"HIA_VM_executed":False,"Torch_executed":False}
raw=js(index);write(ROOT/"INDEX.json",raw)
report={"status":"PASS_COMPLETE_SELECTED_ORIGINALS_ZIP_CRC_SHA_GIT_MODE_RAW_DEFLATE_EOF_AND_INPUT_UNCHANGED","archive":pin(zraw),"index":pin(raw),"members":len(members),"bytes":index["original_bytes"],"parts":len(parts),"new_SOURCE_or_native_or_VM_or_Torch":False,"limits":{"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19},"CPU_seconds":time.process_time()}
report_raw=js(report);write(ROOT/"REPORT.json",report_raw)
print(json.dumps({"status":report["status"],"report":pin(report_raw),"index":pin(raw),"archive":pin(zraw),"parts":len(parts),"members":len(members),"bytes":index["original_bytes"]},sort_keys=True))
