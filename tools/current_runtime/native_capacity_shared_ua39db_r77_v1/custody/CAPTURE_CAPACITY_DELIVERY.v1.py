#!/usr/bin/env python3
"""Read-only complete source/control custody; never executes source or native tools."""
import base64,hashlib,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-native-capacity-on1d83-r76-v1")
OUTPUT=ROOT/"custody-v1"
EXPECTED_PROFILE={"bytes":99198,"sha256":"1428cebd41708ae3446b43e32e448a87c5756f84a33664f6b732ec35eb6886aa"}
LIMITS={"CPU_seconds":60,"wall_seconds":90,"AS_bytes":268435456,"nice":19}

def need(x,m):
 if not x:raise ValueError(m)
def dumps(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def pin(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def physical(s):
 return {n:str(getattr(s,n)) for n in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def fdopen(path):
 need(all(not p.is_symlink() for p in (path,*path.parents)),"symlink path")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 need(stat.S_ISREG(os.fstat(fd).st_mode),"regular file")
 return fd
def full(path,expected=None):
 fd=fdopen(path)
 try:
  a=os.fstat(fd);blocks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   blocks.append(b)
  raw=b"".join(blocks);p=pin(raw)
  need(physical(a)==physical(os.fstat(fd))==physical(path.lstat()),"changed "+str(path))
  if expected:need(all(p[k]==v for k,v in expected.items() if k in p),"content identity "+str(path))
  return raw,p,physical(a),stat.S_IMODE(a.st_mode)
 finally:os.close(fd)
def save(path,raw):
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(full(path)[0]==raw,"readback")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.alarm(90)
 current=os.getpriority(os.PRIO_PROCESS,0)
 if current<19:os.nice(19-current)
 begin=time.monotonic();need(not OUTPUT.exists(),"new custody directory");OUTPUT.mkdir()
 P=json.loads(full(ROOT/"result-v1/package/PROFILE.json",EXPECTED_PROFILE)[0])
 rows=dict(P["files"])
 for k in ("builder","stack_inspector"):rows[P[k]["path"]]={x:P[k][x] for x in ("bytes","sha256")}
 rows["PROFILE.json"]=EXPECTED_PROFILE
 need(len(rows)==113,"all113 source")
 files={"result-v1/package/"+n:p for n,p in rows.items()}
 CM=json.loads(full(ROOT/"result-v1/CLIENT16_MANIFEST.json")[0])
 need(len(CM["files"])==16,"all16 client")
 for n,p in CM["files"].items():files["result-v1/client/"+n]=p
 construction=json.loads(full(ROOT/"result-v1/REPORT.json")[0])
 for n,k in (("COMPLETE_RUNTIME_UNIT_RELATION.json","complete_runtime_unit_relation"),
  ("COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json","complete_source_relationship"),
  ("COMPLETE64_COMPILER_VALUE_NAMES.json","complete_names_census")):
  files["result-v1/"+n]=construction[k]
 for n in ("ENTRY.py","CLIENT16_MANIFEST.json","REPORT.json"):files["result-v1/"+n]=None
 for n in ("PREPARE_CAPACITY_COMPLETE113.v1.py","BASIS.json","PATCH.json","CONSTRUCTOR_COMPLETE_INVERSE.json",
  "RUN_COMPLETE113_SOURCE_ONCE.v1.py","INSTALL_REPORT.json","CAPTURE_CAPACITY_DELIVERY.v1.py"):files[n]=None
 for n in ("REPORT.json","TERMINAL.json","REQUEST.json","stdout.original.bin","stderr.original.bin"):
  files["source-check-v1/"+n]=None
 source_result=json.loads(full(ROOT/"source-check-v1/REPORT.json")[0])
 terminal=json.loads(full(ROOT/"source-check-v1/TERMINAL.json")[0])
 need(source_result["status"]=="PASS_COMPLETE113_ORIGINAL_SOURCE_CHECK" and terminal["exit_code"]==0
  and terminal["stdout_EOF"] and terminal["stderr_EOF"] and not terminal["timed_out"],"original SOURCE terminal")
 for n in ("stdout","stderr"):files["source-check-v1/"+n+".original.bin"]=terminal[n]
 archive=OUTPUT/"complete-source-originals.zip"
 members=[];versions={};total=0
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False) as Z:
  for name,expected in sorted(files.items()):
   path=ROOT/name;fd=fdopen(path)
   try:
    before=os.fstat(fd);versions[name]=physical(before)
    sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(before.st_size).encode()+b"\0");crc=0;seen=0
    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
    info.external_attr=(stat.S_IFREG|stat.S_IMODE(before.st_mode))<<16;info.create_system=3
    with Z.open(info,"w") as w:
     while True:
      block=os.read(fd,65536)
      if not block:break
      sha.update(block);git.update(block);crc=zlib.crc32(block,crc);seen+=len(block);w.write(block)
    need(versions[name]==physical(os.fstat(fd))==physical(path.lstat()) and seen==before.st_size,"capture physical "+name)
    content={"bytes":seen,"sha256":sha.hexdigest(),"git_blob_sha":git.hexdigest()}
    if expected:need(all(content[k]==v for k,v in expected.items() if k in content),"capture pin "+name)
    members.append({"path":name,**content,"crc32":crc&0xffffffff,"mode":stat.S_IMODE(before.st_mode),
     "physical_before":versions[name],"physical_after":physical(os.fstat(fd))})
    total+=seen
   finally:os.close(fd)
 with archive.open("rb") as f:os.fsync(f.fileno())
 with zipfile.ZipFile(archive,"r",allowZip64=False) as Z:
  need([x.filename for x in Z.infolist()]==[r["path"] for r in members],"whole archive membership")
  for row in members:
   zi=Z.getinfo(row["path"]);sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(row["bytes"]).encode()+b"\0");crc=0;seen=0
   with Z.open(zi,"r") as f:
    while True:
     block=f.read(65536)
     if not block:break
     sha.update(block);git.update(block);crc=zlib.crc32(block,crc);seen+=len(block)
   need((seen,sha.hexdigest(),git.hexdigest(),crc&0xffffffff)==(row["bytes"],row["sha256"],row["git_blob_sha"],row["crc32"]),"archive full inverse "+row["path"])
   need(zi.file_size==row["bytes"] and zi.CRC==row["crc32"] and (zi.external_attr>>16)&0o777==row["mode"],"archive complete mode/CRC")
 for name in files:need(physical((ROOT/name).lstat())==versions[name],"source immutable after capture")
 zipraw,zippin,_,_=full(archive)
 parts=[]
 (OUTPUT/"parts").mkdir()
 for i,off in enumerate(range(0,len(zipraw),196608)):
  chunk=zipraw[off:off+196608];raw=(base64.b64encode(chunk).decode()+"\n").encode()
  name=f"parts/part-{i:04d}.b64";save(OUTPUT/name,raw)
  parts.append({"path":name,"offset":off,"decoded":pin(chunk),"encoded":pin(raw)})
 index={"schema":"heptatorch.capacity.complete-source-custody-index.v1","members":members,"member_count":len(members),
  "expanded_bytes":total,"ZIP":zippin,"parts":parts,"input_population_complete":True,
  "full_source113":113,"full_client16":16,"all_member_SHA_Git_CRC_mode_inverse_equal":True,
  "original_SOURCE_execution_not_repeated":True,"native_or_HIA_execution":False}
 index_raw=dumps(index);save(OUTPUT/"INDEX.json",index_raw)
 core=[]
 for name in ("result-v1/COMPLETE_RUNTIME_UNIT_RELATION.json","result-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",
  "result-v1/COMPLETE64_COMPILER_VALUE_NAMES.json","result-v1/REPORT.json","source-check-v1/REPORT.json",
  "source-check-v1/TERMINAL.json","result-v1/package/PROFILE.json","result-v1/ENTRY.py","result-v1/CLIENT16_MANIFEST.json"):
  raw,p,_,mode=full(ROOT/name)
  packed=zlib.compress(raw,9);d=zlib.decompressobj();decoded=d.decompress(packed)+d.flush()
  need(decoded==raw and d.eof and not d.unused_data and not d.unconsumed_tail,"core full zlib reverse")
  core.append({"path":name,**p,"mode":mode,"zlib_bytes":len(packed),"zlib_sha256":hashlib.sha256(packed).hexdigest(),
   "zlib_base64":base64.b64encode(packed).decode()})
 core_raw=dumps({"schema":"heptatorch.capacity.complete-core-files-zlib.v1","files":core,
  "physical_observations_are_original_file_bytes":True,"source_and_native_not_reexecuted":True})
 save(OUTPUT/"COMPLETE_CORE_CARRIER.json",core_raw)
 report={"schema":"heptatorch.capacity.complete-source-capture-report.v1","status":"PASS_COMPLETE_SOURCE_CONTROL_CAPTURE_AND_FULL_ARCHIVE_INVERSE",
  "members":len(members),"expanded_bytes":total,"ZIP":zippin,"INDEX":pin(index_raw),"core_carrier":pin(core_raw),
  "parts":len(parts),"all_original_inputs_unchanged":True,"limits":LIMITS,
  "CPU_seconds_before_final_output":time.process_time(),"wall_seconds_before_final_output":time.monotonic()-begin,
  "HIA_or_native_execution":False,"archive_independent_other_runtime_decode_pending":True}
 save(OUTPUT/"REPORT.json",dumps(report))
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
