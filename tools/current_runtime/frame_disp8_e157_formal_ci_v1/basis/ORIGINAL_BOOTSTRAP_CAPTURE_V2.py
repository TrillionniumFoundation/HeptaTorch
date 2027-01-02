#!/usr/bin/env python3
"""Preserve all complete originals of the already completed17 native producer processes; never execute them."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,os,stat,struct,time,zipfile,zlib
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
EXPECTED_REPORT=(47758,"b9f003e9753cf332dcf7c391546864f84c3177106dab73e2d20709a409d33980")
EXPECTED_COMPILER=(716800,"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def facts(s):return {k:getattr(s,k)for k in FIELDS}
def canonical(n):
 p=PurePosixPath(n);assert n and p.as_posix()==n and not p.is_absolute() and ".."not in p.parts and "\\"not in n and "\0"not in n
 return n
def read(p):
 assert not any(q.is_symlink()for q in(p,*p.parents))
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 with p.open("rb")as f:b=f.read();c=os.fstat(f.fileno())
 assert len(b)==a.st_size and facts(a)==facts(c)==facts(p.lstat())
 return b,facts(a)
def equal(b,e):assert all(pin(b)[k]==e[k]for k in("bytes","sha256"));return b
def put(p,x):
 b=x if type(x)is bytes else(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b;return pin(b)
def main():
 started=time.monotonic();p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.absolute();out=a.output.absolute();assert root.is_dir() and not out.exists()
 raw,_=read(root/"native-bootstrap-v1/REPORT.json");assert(len(raw),pin(raw)["sha256"])==EXPECTED_REPORT
 report=json.loads(raw);assert report["status"]=="PASS_NATIVE_MOV32_BOOTSTRAP_COMPONENT" and report["actual_native_processes"]==report["native_process_attempts"]==len(report["processes"])==17
 assert report["self_hosted_generation1_equals_generation2"]is True and report["all_fixed_inputs_physically_unchanged"]is True
 assert report["all_actual_CPU_seconds_including_parent"]<=600 and report["elapsed_seconds"]<=600
 assert report["RLIMIT_AS_bytes"]==4294967296 and report["per_process_CPU_and_wall_seconds"]==60
 names=set()
 for directory in("native-bootstrap-v1","original-tool-linker-source-v1","original-tool-linker-source-v1-process","native17-capture-v1-process"):
  base=root/directory;assert base.is_dir()
  for f in base.rglob("*"):
   assert not f.is_symlink()
   if f.is_file():names.add(canonical(f.relative_to(root).as_posix()))
 for name,e in report["inputs_before_after"].items():
  names.add(canonical(name));b,s=read(root/name);equal(b,e);assert s==e["nine_fields"]
 for name in("controls/RUN_MOV32_NATIVE_BOOTSTRAP_COMPONENT.py","controls/RUN_MOV32_NATIVE_BOOTSTRAP_COMPONENT.v2.py",
             "controls/RUN_MOV32_NATIVE_BOOTSTRAP_COMPONENT.v2.COMPLETE_RELATION.json","controls/RECOVER_ORIGINAL_TOOL_LINKER_SOURCE.py",
             "controls/RECOVER_ORIGINAL_TOOL_LINKER_SOURCE.COMPLETE_RELATION.json","mov32-source-v2/COMPLETE_SOURCE_RELATION.json","controls/CAPTURE_COMPLETE_MOV32_NATIVE17.py","controls/CAPTURE_COMPLETE_MOV32_NATIVE17.v2.py","controls/CAPTURE_COMPLETE_MOV32_NATIVE17.v2.COMPLETE_RELATION.json"):
  names.add(name)
 rows={}
 for name in sorted(names):
  b,s=read(root/name);rows[name]={**pin(b),"nine_fields":s}
 evidence=[]
 for i,proc in enumerate(report["processes"],1):
  d=Path(proc["directory"]);assert d.parent==root/"native-bootstrap-v1/processes" and d.name.startswith(f"{i:02d}-")
  files={f.name for f in d.iterdir()};assert files=={"REQUEST.json","START.json","TERMINAL.json","actual-exe.bin","stdin.bin","stdout.bin","stderr.bin"}
  request_raw,_=read(d/"REQUEST.json");equal(request_raw,proc["request"]);request=json.loads(request_raw)
  start=json.loads(read(d/"START.json")[0]);terminal=json.loads(read(d/"TERMINAL.json")[0])
  assert terminal==proc
  assert request["CPU_seconds"]==request["wall_seconds"]==60 and request["outer_total_seconds"]==600 and request["RLIMIT_AS_bytes"]==4294967296
  assert proc["status"]=="PASS" and proc["exit_code"]==0 and proc["timed_out"]is False and proc["wait_returned"]is True
  assert proc["stdout_EOF"]is True and proc["stderr_EOF"]is True and proc["process_group_observed_absent"]is True
  assert proc["actual_resource_pass"]is True and proc["total_CPU_seconds"]<=60 and proc["elapsed_seconds"]<=60
  assert start["pid"]==proc["pid"] and start["owned_process_group"]==proc["pid"] and start["new_process_identity"]is True
  for role,name in(("actual_executable","actual-exe.bin"),("stdin","stdin.bin")):
   b,s=read(d/name);equal(b,request[role]);assert s==request[role]["nine_fields"]
  for role in("stdout","stderr"):equal(read(d/(role+".bin"))[0],proc["streams"][role])
  assert not read(d/"stderr.bin")[0]
  evidence.append({"ordinal":i,"directory":d.relative_to(root).as_posix(),"terminal":pin(read(d/"TERMINAL.json")[0]),"complete_request_executable_input_stream_join":True})
 products=[]
 for item in report["generations"]:
  f=Path(item["image"]["path"]);b,s=read(f);equal(b,item["image"]);assert s==item["image"]["nine_fields"]
  products.append({"label":item["label"],**pin(b)})
 a1=read(root/"native-bootstrap-v1/products/mov32-generation-1-compiler")[0];a2=read(root/"native-bootstrap-v1/products/mov32-generation-2-compiler")[0]
 assert a1==a2 and(len(a2),pin(a2)["sha256"])==EXPECTED_COMPILER
 for key in("original_tool_linker","original_compiler_linker","original_compiler_reproduced_exactly"):
  item=report[key];b,s=read(Path(item["path"]));equal(b,item);assert s==item["nine_fields"]
 out.mkdir(parents=True)
 manifest={"schema":"heptatorch.mov32-native17.complete-original-capsule.v1","files":rows,"file_count":len(rows),"decoded_member_bytes":sum(r["bytes"]for r in rows.values()),
           "original_native_report":pin(raw),"original_actual_processes":17,"complete_process_role_joins":evidence,"generation_images":products,
           "original_generation1_equals_generation2":True,"new_native_executed_during_capture":False,"runtime_image_measured":False,
           "aggregate_cgroup_qualification":False,"compiler_qualified":False,"full_pytorch_rewrite_complete":False}
 mb=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();put(out/"MANIFEST.json",mb)
 archive=out/"COMPLETE_NATIVE17_ORIGINALS.zip"
 with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name in["MANIFEST.json",*rows]:
   b=mb if name=="MANIFEST.json"else read(root/name)[0]
   if name!="MANIFEST.json":equal(b,rows[name])
   inf=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));inf.create_system=3;inf.external_attr=(stat.S_IFREG|0o400)<<16;inf.compress_type=zipfile.ZIP_DEFLATED;z.writestr(inf,b)
 complete=archive.read_bytes()
 eocd=complete.rfind(b"PK\x05\x06");assert eocd>=0 and eocd+22+int.from_bytes(complete[eocd+20:eocd+22],"little")==len(complete)
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();assert len(infos)==len(rows)+1 and z.namelist()==["MANIFEST.json",*rows]
  for info in infos:
   off=info.header_offset;assert complete[off:off+4]==b"PK\x03\x04"
   ns,es=struct.unpack_from("<HH",complete,off+26);off+=30+ns+es
   d=zlib.decompressobj(-15);b=d.decompress(complete[off:off+info.compress_size],info.file_size+1);b+=d.flush()
   assert d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==info.file_size and zlib.crc32(b)&0xffffffff==info.CRC and z.read(info)==b
   if info.filename=="MANIFEST.json":assert b==mb
   else:equal(b,rows[info.filename])
 parts=[]
 for i,offset in enumerate(range(0,len(complete),196608)):
  b=complete[offset:offset+196608];name=f"parts/part-{i:04d}.json"
  row={"schema":"heptatorch.complete.raw-base64-part.v1","archive":pin(complete),"ordinal":i,"offset":offset,"raw":pin(b),"base64":base64.b64encode(b).decode()}
  body=(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();put(out/name,body)
  assert base64.b64decode(row["base64"],validate=True)==b
  parts.append({"name":name,**pin(body),"ordinal":i,"offset":offset,"raw":pin(b)})
 transport={"schema":"heptatorch.mov32-native17.complete-transport.v1","archive":pin(complete),"manifest":pin(mb),"parts":parts,
            "complete_ZIP_members":len(rows)+1,"complete_decoded_bytes":len(mb)+sum(r["bytes"]for r in rows.values()),"strict_all_member_CRC_SHA_DEFLATE_EOF":True}
 put(out/"TRANSPORT.json",transport)
 for name,row in rows.items():
  b,s=read(root/name);equal(b,row);assert s==row["nine_fields"]
 result={"schema":"heptatorch.mov32-native17.actual-capture.v1","status":"PASS","archive":pin(complete),"manifest":pin(mb),"transport":pin(read(out/"TRANSPORT.json")[0]),
         "complete_original_files":len(rows),"parts":len(parts),"original_processes":17,"complete_request_executable_input_stream_joins":True,
         "all_original_nine_fields_unchanged":True,"all_CRC_SHA_single_DEFLATE_EOF":True,"native_executed_during_capture":False,
         "new_runtime65_started":False,"compiler_qualified":False,"elapsed_seconds":time.monotonic()-started}
 put(out/"REPORT.json",result)
 inv=[]
 for name in["MANIFEST.json","TRANSPORT.json","REPORT.json",*(r["name"]for r in parts)]:
  b,s=read(out/name);inv.append({"name":name,"original_path":str(out/name),**pin(b),"original_nine_fields":s})
 put(out/"DELIVERY_INVENTORY.json",{"schema":"heptatorch.complete-local-file-inventory.v1","files":inv})
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
