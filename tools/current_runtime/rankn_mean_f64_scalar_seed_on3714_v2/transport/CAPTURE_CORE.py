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
ROOT=Path("/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/custody-core-v1")
ROWS=json.loads("[{\"name\":\"original/controls/COMPOSE_SCALAR_F64_SEED.v2.py\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/controls/COMPOSE_SCALAR_F64_SEED.v2.py\",\"expected\":{\"bytes\":26480,\"sha256\":\"3c7481b393855a8c7795f90fb71be579095d0e0fffa400b5f66f10d4e17d12be\",\"git_blob_sha\":\"a5f8a5124c2ea7c28d5a82d3fdb13a7d55f59a1d\"}},{\"name\":\"original/controls/PATCH.v2.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/controls/PATCH.v2.json\",\"expected\":{\"bytes\":62162,\"sha256\":\"85ba610107668007e7e411d14b409d84ef5b4f502a845f571bf31229d164f21e\",\"git_blob_sha\":\"e1576fd944ae123ce82cb5ec17f3f26922a2277b\"}},{\"name\":\"original/controls/CONSTRUCTOR_FULL_INVERSE.v2.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/controls/CONSTRUCTOR_FULL_INVERSE.v2.json\",\"expected\":{\"bytes\":71674,\"sha256\":\"6dc9b03d4009f4ea48bf0c5a0d1ee6fd748189ee6be6b77075edb3a436753f19\",\"git_blob_sha\":\"92778b6a60c1750370f3da6979ecd63ef846c1ca\"}},{\"name\":\"original/controls/REQUEST_SOURCE.v1.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/controls/REQUEST_SOURCE.v1.json\",\"expected\":{\"bytes\":1270,\"sha256\":\"5e24342c60b3b8912b1d76b57a3a8c4ceb2927353507f88c1fcec45a8d662404\",\"git_blob_sha\":\"319cb0b3930be636709263016c23c7793c9c0ab4\"}},{\"name\":\"original/INSTALLATION_REPORT.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/INSTALLATION_REPORT.json\",\"expected\":{\"bytes\":1359,\"sha256\":\"fae1d186e661e733574d240a6a8479007fc891d58699d613d05e9966554ca2fa\",\"git_blob_sha\":\"8861bc9e7425638776d731c9afd19830202c47ed\"}},{\"name\":\"original/result-v1/REPORT.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/REPORT.json\",\"expected\":{\"bytes\":63949,\"sha256\":\"4f0a096fbb9b08f2999695e789be9baaf6f0f26a7b0f1af7066f23258789b743\",\"git_blob_sha\":\"6b5a227c98e825a1be81205152719a8f554f6e03\"}},{\"name\":\"original/result-v1/ENTRY.py\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/ENTRY.py\",\"expected\":{\"bytes\":11421,\"git_blob_sha\":\"d88c15204f8af21b111efb3c81b821715a3c882e\",\"sha256\":\"ca21ccfc574183e554834879f48215e933a0a23a2f4794bd0e0e8a28a6a6a64c\"}},{\"name\":\"original/result-v1/CLIENT16_MANIFEST.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/CLIENT16_MANIFEST.json\",\"expected\":{\"bytes\":3506,\"git_blob_sha\":\"b5d0b808062ae8c0354c4d470cc60b4cfe13e437\",\"sha256\":\"afd6534266063279cdb45745123f1f17734905f59e13078278a361e7c34f8f0b\"}},{\"name\":\"original/result-v1/package/PROFILE.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/package/PROFILE.json\",\"expected\":{\"bytes\":83002,\"git_blob_sha\":\"6de84db184fa6a99861f82e5fa78d684acfaa7bb\",\"sha256\":\"9c249038e369430f4f1893b2393e84b779c4363e97c502dd1bb840fce5517ca7\"}},{\"name\":\"original/result-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json\",\"expected\":{\"bytes\":1127617,\"git_blob_sha\":\"94204f40081fa6fbe58d817b6795c100514e7b1e\",\"sha256\":\"987e83751b1dcf9a88bb2617cdb6e77a1fd8fc90f848263080d41a9c4ad4309a\"}},{\"name\":\"original/result-v1/COMPLETE_RUNTIME_UNIT_RELATION.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/COMPLETE_RUNTIME_UNIT_RELATION.json\",\"expected\":{\"bytes\":3388610,\"git_blob_sha\":\"99508ec5dc93c778cc743cb87b90e796dca294bc\",\"sha256\":\"ead33a860cc26cfa45ec54dc55805249f3bf3e99085c3775f49b2863ee39078a\"}},{\"name\":\"original/result-v1/COMPLETE64_COMPILER_VALUE_NAMES.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/COMPLETE64_COMPILER_VALUE_NAMES.json\",\"expected\":{\"bytes\":2186341,\"git_blob_sha\":\"e37dff5d13450d9abb355b3e440d6eea656a961d\",\"sha256\":\"dc1587a0f25783079084dc347c96e4aa66b721a03fef05aaeec30ba4437601f4\"}},{\"name\":\"original/result-v1/COMPLETE64_COMPILER_LEXICAL_LINES.json\",\"path\":\"/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/COMPLETE64_COMPILER_LEXICAL_LINES.json\",\"expected\":{\"bytes\":27168,\"git_blob_sha\":\"10dead25e87e382f8a8f19066698efc7e8e9f2a0\",\"sha256\":\"435b4823a90861420032048fe11d55b4732ba6981b0e6353a5cb1e66b9391004\"}},{\"name\":\"h-jobs/install/request.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/request.json\",\"expected\":null},{\"name\":\"h-jobs/install/launch.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/launch.json\",\"expected\":null},{\"name\":\"h-jobs/install/started.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/started.json\",\"expected\":null},{\"name\":\"h-jobs/install/child.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/child.json\",\"expected\":null},{\"name\":\"h-jobs/install/exit.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/exit.json\",\"expected\":null},{\"name\":\"h-jobs/install/exit.witness.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/exit.witness.json\",\"expected\":null},{\"name\":\"h-jobs/install/owner-intent.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/owner-intent.json\",\"expected\":null},{\"name\":\"h-jobs/install/stdout.log\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/stdout.log\",\"expected\":null},{\"name\":\"h-jobs/install/stderr.log\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/stderr.log\",\"expected\":null},{\"name\":\"h-jobs/install/runner.py\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac0dad-2493-2e75/runner.py\",\"expected\":null},{\"name\":\"h-jobs/source/request.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/request.json\",\"expected\":null},{\"name\":\"h-jobs/source/launch.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/launch.json\",\"expected\":null},{\"name\":\"h-jobs/source/started.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/started.json\",\"expected\":null},{\"name\":\"h-jobs/source/child.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/child.json\",\"expected\":null},{\"name\":\"h-jobs/source/exit.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/exit.json\",\"expected\":null},{\"name\":\"h-jobs/source/exit.witness.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/exit.witness.json\",\"expected\":null},{\"name\":\"h-jobs/source/owner-intent.json\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/owner-intent.json\",\"expected\":null},{\"name\":\"h-jobs/source/stdout.log\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/stdout.log\",\"expected\":null},{\"name\":\"h-jobs/source/stderr.log\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/stderr.log\",\"expected\":null},{\"name\":\"h-jobs/source/runner.py\",\"path\":\"/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a2d7ac4217-2493-2e78/runner.py\",\"expected\":null}]")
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
index={"schema":"heptatorch.mean-f64-scalar-seed-on3714.core-originals.index.v1","archive":pin(zraw),"members":members,"parts":parts,"original_members":len(members),"original_bytes":sum(r["content"]["bytes"] for r in members),"source_job":"1a2d7ac4217-2493-2e78","install_job":"1a2d7ac0dad-2493-2e75","SOURCE_reexecuted":False,"native_executed":False,"HIA_VM_executed":False,"Torch_executed":False}
raw=js(index);write(ROOT/"INDEX.json",raw)
report={"status":"PASS_COMPLETE_SELECTED_ORIGINALS_ZIP_CRC_SHA_GIT_MODE_RAW_DEFLATE_EOF_AND_INPUT_UNCHANGED","archive":pin(zraw),"index":pin(raw),"members":len(members),"bytes":index["original_bytes"],"parts":len(parts),"new_SOURCE_or_native_or_VM_or_Torch":False,"limits":{"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19},"CPU_seconds":time.process_time()}
report_raw=js(report);write(ROOT/"REPORT.json",report_raw)
print(json.dumps({"status":report["status"],"report":pin(report_raw),"index":pin(raw),"archive":pin(zraw),"parts":len(parts),"members":len(members),"bytes":index["original_bytes"]},sort_keys=True))
