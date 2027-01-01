#!/usr/bin/env python3
"""Capture the complete MOV32 source-only checkpoint and strict original census inverse."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,stat,time,zipfile,zlib,base64
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def facts(s):return {k:getattr(s,k) for k in FIELDS}
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)
 with p.open("rb") as f:b=f.read();c=os.fstat(f.fileno())
 assert facts(a)==facts(c)==facts(p.lstat())
 return b,facts(a)
def save(p,o):
 b=(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb") as f:f.write(b)
 return pin(b)
def main():
 started=time.monotonic();p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute();assert not out.exists()
 allowed=["controls","fixed-upstream","fixed-heptatorch","census-v1","census-v1-process",
          "original-abi2-source-v1","original-abi2-source-v1-process","original-abi3-source-v1","original-abi3-source-v1-process",
          "mov32-source-v1","mov32-source-v1-process","mov32-source-v2","mov32-source-v2-process",
          "mov32-independent-v1","mov32-independent-v1-process","mov32-independent-v2","mov32-independent-v2-process",
          "original-compiler-linker-source-v1","original-compiler-linker-source-v1-process"]
 names=[];records={}
 for directory in allowed:
  q=root/directory;assert q.is_dir()
  for f in sorted(q.rglob("*")):
   if f.is_file():
    n=f.relative_to(root).as_posix();assert "__pycache__" not in n and not f.is_symlink()
    names.append(n)
 assert len(names)==len(set(names))
 for name in names:
  b,s=read(root/name);records[name]={**pin(b),"nine_fields":s}
 expected_status={
  "census-v1-process":"PASS","original-abi2-source-v1-process":"PASS","original-abi3-source-v1-process":"PASS",
  "mov32-source-v1-process":"FAIL","mov32-source-v2-process":"PASS","mov32-independent-v1-process":"FAIL",
  "mov32-independent-v2-process":"PASS","original-compiler-linker-source-v1-process":"PASS"}
 terminals={}
 for directory,status in expected_status.items():
  t=json.loads((root/directory/"TERMINAL.json").read_text())
  assert t["status"]==status and t["wait_returned"] is True and t["stdout_EOF"] is True and t["stderr_EOF"] is True
  assert t["actual_resources_pass"] is True
  for name in ["stdout","stderr"]:
   b,_=read(root/directory/name);assert all(pin(b)[k]==t[name][k] for k in ["bytes","sha256"])
  terminals[directory]=t
 cp=root/"census-v1/COMPLETE_CENSUS.json.zlib";compressed,_=read(cp)
 assert (len(compressed),pin(compressed)["sha256"])==(7320226,"92d6f9781f2b82e2088d4f785af51b662cdf534688140245b6e82d4c86c06ef7")
 d=zlib.decompressobj();h=hashlib.sha256();size=0
 for pos in range(0,len(compressed),65536):
  block=d.decompress(compressed[pos:pos+65536],38777149-size)
  h.update(block);size+=len(block)
  assert size<=38777148 and not d.unconsumed_tail
 tail=d.flush();h.update(tail);size+=len(tail)
 assert d.eof and not d.unused_data and not d.unconsumed_tail
 assert size==38777148 and h.hexdigest()=="f952bf763049aeb93ee6c2d6b79e0f6ac8d8b4c07d7999cdad645c17af463bd7"
 out.mkdir(parents=True)
 manifest={"schema":"heptatorch.mov32-source-checkpoint.complete-capsule.v1","files":records,"file_count":len(records),
           "decoded_member_bytes":sum(v["bytes"] for v in records.values()),
           "original_census_zlib_complete_inverse":{"compressed":pin(compressed),"decoded_bytes":size,"decoded_sha256":h.hexdigest(),"strict_single_zlib_EOF":True},
           "original_terminal_statuses":{n:t["status"] for n,t in terminals.items()},
           "new_compiler_native_executed":False,"new_compiler_qualified":False,"whole_pytorch_rewrite_complete":False}
 mb=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(out/"MANIFEST.json").write_bytes(mb)
 archive=out/"COMPLETE_SOURCE_CHECKPOINT.zip"
 with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name in ["MANIFEST.json",*names]:
   b=mb if name=="MANIFEST.json" else read(root/name)[0]
   if name!="MANIFEST.json":assert pin(b)=={k:records[name][k] for k in ["bytes","sha256","git_blob_sha"]}
   info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|0o400)<<16
   info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
 complete=archive.read_bytes();assert complete[:4]==b"PK\x03\x04"
 with zipfile.ZipFile(archive,"r") as z:
  assert z.namelist()==["MANIFEST.json",*names]
  assert len(z.infolist())==len(names)+1
  for info in z.infolist():
   b=z.read(info);assert len(b)==info.file_size
   if info.filename=="MANIFEST.json":assert b==mb
   else:assert pin(b)=={k:records[info.filename][k] for k in ["bytes","sha256","git_blob_sha"]}
 parts=out/"parts";parts.mkdir();rows=[]
 for i,off in enumerate(range(0,len(complete),196608)):
  b=complete[off:off+196608];name=f"parts/part-{i:04d}.json"
  row={"schema":"heptatorch.complete.raw-base64-part.v1","archive":pin(complete),"ordinal":i,"offset":off,"raw":pin(b),"base64":base64.b64encode(b).decode("ascii")}
  body=(json.dumps(row,sort_keys=True,indent=2)+"\n").encode();(out/name).write_bytes(body)
  assert base64.b64decode(row["base64"],validate=True)==b
  rows.append({"name":name,**pin(body),"ordinal":i,"offset":off,"raw":pin(b)})
 transport={"schema":"heptatorch.mov32.complete-source-transport.v1","archive":pin(complete),"parts":rows,"manifest":pin(mb),
            "complete_ZIP_members":len(names)+1,"complete_decoded_bytes":len(mb)+sum(r["bytes"] for r in records.values()),
            "all_members_CRC_SHA_EOF_verified":True,"strict_original_census_zlib_inverse":manifest["original_census_zlib_complete_inverse"]}
 save(out/"TRANSPORT.json",transport)
 for name,row in records.items():
  b,s=read(root/name);assert s==row["nine_fields"] and pin(b)=={k:row[k] for k in ["bytes","sha256","git_blob_sha"]}
 report={"schema":"heptatorch.mov32-source-checkpoint.actual-capture.v1","status":"PASS","archive":pin(complete),
         "transport":pin((out/"TRANSPORT.json").read_bytes()),"manifest":pin(mb),"parts":len(rows),"source_files":len(names),
         "all_complete_originals_physically_unchanged":True,"strict_original_census_zlib_inverse":manifest["original_census_zlib_complete_inverse"],
         "all_ZIP_members_CRC_SHA_EOF":True,"original_terminal_statuses":manifest["original_terminal_statuses"],
         "native_executed":False,"new_compiler_qualified":False,"elapsed_seconds":time.monotonic()-started}
 save(out/"REPORT.json",report)
 inventory=[]
 for name in ["MANIFEST.json","TRANSPORT.json","REPORT.json",*(r["name"] for r in rows)]:
  b,s=read(out/name);inventory.append({"name":name,"original_path":str(out/name),**pin(b),"original_nine_fields":s})
 save(out/"DELIVERY_INVENTORY.json",{"schema":"heptatorch.complete-local-file-inventory.v1","files":inventory})
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
