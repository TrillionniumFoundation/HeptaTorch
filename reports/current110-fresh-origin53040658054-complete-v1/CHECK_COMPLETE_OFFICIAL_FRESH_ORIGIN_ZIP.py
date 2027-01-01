#!/usr/bin/env python3
import base64,hashlib,json,os,resource,signal,stat,struct,sys,time,zipfile,zlib
from pathlib import Path,PurePosixPath

ROOT=Path("/tmp/heptatorch-fresh-origin53040658054-readback-v1")
ZIP=ROOT/"ORIGINAL_ARTIFACT.zip"
EXPECTED_BYTES=11902703
EXPECTED_SHA="e0ec76fffad7ba766e978e5aa7c9b1c9781dc04aa87ab7cdf93e0c470dded490"
def need(ok,why):
 if not ok: raise ValueError(why)
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def entity(s):
 return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def write_json(p,obj):
 b=(json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()
 with p.open("xb") as f: f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def main():
 t=time.monotonic()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90))
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
 signal.alarm(120)
 before=entity(ZIP.lstat())
 need(stat.S_ISREG(before["st_mode"]),"ZIP regular file")
 raw=ZIP.read_bytes()
 need(pin(raw)=={"bytes":EXPECTED_BYTES,"sha256":EXPECTED_SHA},"official complete ZIP digest")
 e=raw.rfind(b"PK\x05\x06",max(0,len(raw)-65557))
 need(e>=0 and e+22<=len(raw),"EOCD")
 sig,disk,central_disk,on_disk,total,cd_size,cd_offset,comment=struct.unpack_from("<4s4H2IH",raw,e)
 need(e+22+comment==len(raw),"complete ZIP EOF")
 need(disk==central_disk==0 and on_disk==total and total<65535,"single disk non-ZIP64 census")
 need(cd_offset+cd_size==e,"complete central directory span")
 out=ROOT/"complete-members";out.mkdir(exist_ok=False)
 files=[];dirs=[];seen=set();headers=set();selected=[]
 with zipfile.ZipFile(ZIP,"r") as z:
  infos=z.infolist()
  need(len(infos)==total,"EOCD member count")
  for info in infos:
   name=info.filename
   need(name and "\x00" not in name and "\\" not in name and not name.startswith("/"),"safe member path")
   norm=name[:-1] if name.endswith("/") else name
   pure=PurePosixPath(norm)
   need(str(pure)==norm and all(x not in ("",".","..") for x in pure.parts),"canonical member path")
   need(name not in seen and info.header_offset not in headers,"unique paths and headers")
   seen.add(name);headers.add(info.header_offset)
   mode=(info.external_attr>>16)&65535
   need(stat.S_IFMT(mode) in (0,stat.S_IFREG,stat.S_IFDIR),"regular/directory member only")
   need(not(info.flag_bits&1) and info.compress_type in (0,8),"unencrypted stored/deflate")
   h=info.header_offset
   need(0<=h and h+30<=cd_offset and raw[h:h+4]==b"PK\x03\x04","local header")
   fields=struct.unpack_from("<4s5H3I2H",raw,h)
   flags,method,nlen,xlen=fields[2],fields[3],fields[-2],fields[-1]
   need(flags==info.flag_bits and method==info.compress_type,"local/central flags and method")
   encoded=raw[h+30:h+30+nlen]
   need(encoded.decode("utf-8" if flags&2048 else "cp437")==name,"local/central filename")
   start=h+30+nlen+xlen;end=start+info.compress_size
   need(end<=cd_offset,"compressed member before central directory")
   p=out.joinpath(*pure.parts)
   if info.is_dir():
    need(info.file_size==0,"empty directory");p.mkdir(parents=True,exist_ok=True);dirs.append(name)
    continue
   p.parent.mkdir(parents=True,exist_ok=True)
   sha=hashlib.sha256();crc=0;n=0
   with z.open(info,"r") as f,p.open("xb") as w:
    while True:
     b=f.read(1048576)
     if not b: break
     n+=len(b);need(n<=info.file_size,"member expanded length")
     sha.update(b);crc=zlib.crc32(b,crc);w.write(b)
    w.flush();os.fsync(w.fileno())
   need(n==info.file_size and crc==info.CRC,"member whole size and CRC")
   row={"name":name,"bytes":n,"sha256":sha.hexdigest(),"crc32":format(crc,"08x"),
        "compressed_bytes":info.compress_size,"compression":info.compress_type,
        "header_offset":h,"body_offset":start,"body_end":end,
        "flag_bits":info.flag_bits,"external_attr":info.external_attr,
        "whole_member_EOF":True,"CRC_verified":True}
   files.append(row)
   if name.endswith("REPORT.json") or name.endswith("READINESS.json") or name.endswith("SOURCE_INDEX.json") or name.endswith("BINDING.json"):
    selected.append(row)
 need(entity(ZIP.lstat())==before and pin(ZIP.read_bytes())==pin(raw),"whole ZIP final stable entity and bytes")
 transport=ROOT/"original-zip-transport";transport.mkdir(exist_ok=False)
 parts=[]
 chunk=196608
 for i,offset in enumerate(range(0,len(raw),chunk)):
  b=raw[offset:offset+chunk]
  obj={"schema":"heptatorch-exact-official-zip-part-v1","artifact_id":18365299989,
       "run_id":53040658054,"index":i,"offset":offset,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
       "full_zip_bytes":len(raw),"full_zip_sha256":EXPECTED_SHA,"is_final_part":offset+len(b)==len(raw),
       "base64":base64.b64encode(b).decode("ascii")}
  name="part-%04d.json"%i
  parts.append({"name":name,**write_json(transport/name,obj),"index":i,"offset":offset,"decoded_bytes":len(b),"decoded_sha256":obj["sha256"]})
 report={"schema":"heptatorch-existing-fresh-origin-ci-official-artifact-readback-v1",
         "status":"PASS_COMPLETE_OFFICIAL_ZIP_AND_EVERY_ORIGINAL_MEMBER",
         "run_id":53040658054,"attempt":1,"head_sha":"6494132b7515fc587a609c150dd7dcf75587f4ce",
         "artifact_id":18365299989,"zip":pin(raw),"zip_entity":before,
         "ZIP_EOF":True,"central_directory_complete":True,"all_member_CRC_and_SHA256_verified":True,
         "directory_count":len(dirs),"file_count":len(files),"expanded_bytes":sum(x["bytes"] for x in files),
         "directories":dirs,"files":files,"selected_original_reports":selected,"transport_parts":parts,
         "elapsed_seconds":time.monotonic()-t,
         "readback_limits":{"cpu":90,"alarm":120,"address_space":1073741824},
         "new_SOURCE_or_native_or_model_execution":False,
         "prior_SOURCE_identity_inherited":False,"full_SOURCE_admission":None,"full_pytorch_rewrite_complete":False}
 rp=write_json(ROOT/"COMPLETE_ORIGINAL_ZIP_READBACK.json",report)
 print(json.dumps({"status":report["status"],"report":rp,"file_count":len(files),
                   "expanded_bytes":report["expanded_bytes"],"selected":selected,"elapsed_seconds":report["elapsed_seconds"]}))
if __name__=="__main__": main()
