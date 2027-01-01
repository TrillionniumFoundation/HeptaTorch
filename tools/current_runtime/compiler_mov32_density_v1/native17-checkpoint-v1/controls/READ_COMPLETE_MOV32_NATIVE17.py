#!/usr/bin/env python3
"""Independently read the entire fixed native17 capsule and all original process roles; no native execution."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,struct,time,zipfile,zlib,stat
TRANSPORT=(20805,"621f7a3c8da1564acee3aedd26930ecb4e3069df83e7fc459a4f85760124bd54")
MANIFEST=(106126,"3175bc6ff70d7793bf2dc96f9d08a1de7c326daaf85dbe45cf383adceecf025e")
ARCHIVE=(8312649,"25758d0b4eee1b7dee1e6bae730b7826170390ca25985a82aaa56f2617dddfda")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def eq(b,p):
 if type(p)is tuple:assert(len(b),pin(b)["sha256"])==p
 else:assert all(pin(b)[k]==p[k]for k in("bytes","sha256"))
 return b
def parse(b):
 def pairs(rows):
  d={}
  for k,v in rows:assert k not in d;d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in()).throw(ValueError(v)))
def canon(n):
 p=PurePosixPath(n);assert n and p.as_posix()==n and not p.is_absolute()and ".."not in p.parts and "\\"not in n and "\0"not in n
 return n
def main():
 start=time.monotonic();p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.transport.absolute();out=a.output.absolute();assert not out.exists()
 tb=eq((root/"TRANSPORT.json").read_bytes(),TRANSPORT);t=parse(tb)
 mb=eq((root/"MANIFEST.json").read_bytes(),MANIFEST);m=parse(mb);eq(mb,t["manifest"])
 assert len(t["parts"])==43 and m["file_count"]==len(m["files"])==180 and t["complete_ZIP_members"]==181
 parts=[];offset=0;part_rows=[]
 for i,r in enumerate(t["parts"]):
  assert r["ordinal"]==i and r["offset"]==offset
  raw=eq((root/canon(r["name"])).read_bytes(),r);v=parse(raw)
  assert v["schema"]=="heptatorch.complete.raw-base64-part.v1"and v["archive"]==t["archive"]and v["ordinal"]==i and v["offset"]==offset and v["raw"]==r["raw"]
  b=base64.b64decode(v["base64"],validate=True);assert base64.b64encode(b).decode()==v["base64"]
  eq(b,v["raw"]);assert len(b)==min(196608,ARCHIVE[0]-offset);offset+=len(b);parts.append(b)
  part_rows.append({"name":r["name"],**pin(raw)})
 archive=eq(b"".join(parts),ARCHIVE);eq(archive,t["archive"])
 e=archive.rfind(b"PK\x05\x06");assert e>=0 and e+22+int.from_bytes(archive[e+20:e+22],"little")==len(archive)
 members={};verified=[];total=0
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  infos=z.infolist();assert len(infos)==181 and len({i.filename for i in infos})==181 and set(i.filename for i in infos)==set(m["files"])|{"MANIFEST.json"}
  for i in infos:
   canon(i.filename);assert not i.is_dir()and stat.S_ISREG(i.external_attr>>16)and not i.flag_bits&1 and i.compress_type==zipfile.ZIP_DEFLATED
   off=i.header_offset;assert archive[off:off+4]==b"PK\x03\x04"
   ns,es=struct.unpack_from("<HH",archive,off+26);off+=30+ns+es
   assert off+i.compress_size<=e
   d=zlib.decompressobj(-15);b=d.decompress(archive[off:off+i.compress_size],i.file_size+1);b+=d.flush()
   assert d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC and z.read(i)==b
   if i.filename=="MANIFEST.json":assert b==mb
   else:eq(b,m["files"][i.filename])
   members[i.filename]=b;total+=len(b);verified.append({"name":i.filename,**pin(b),"CRC32":i.CRC})
 assert total==t["complete_decoded_bytes"]
 report=parse(members["native-bootstrap-v1/REPORT.json"]);eq(members["native-bootstrap-v1/REPORT.json"],(47758,"b9f003e9753cf332dcf7c391546864f84c3177106dab73e2d20709a409d33980"))
 assert report["status"]=="PASS_NATIVE_MOV32_BOOTSTRAP_COMPONENT"and report["actual_native_processes"]==report["native_process_attempts"]==len(report["processes"])==17
 assert report["aggregate_cgroup_qualification"]is False and report["compiler_qualified"]is False and report["runtime_qualification_transferred"]is False
 assert report["all_actual_CPU_seconds_including_parent"]<=600 and report["elapsed_seconds"]<=600 and report["per_process_CPU_and_wall_seconds"]==60
 original_root=Path(report["controller"]["path"]).parents[1]
 def body(path):
  name=Path(path).relative_to(original_root).as_posix();return members[canon(name)]
 for name,expected in report["inputs_before_after"].items():eq(members[name],expected)
 exact=[]
 for i,row in enumerate(report["processes"],1):
  base=Path(row["directory"]);assert base.parent==original_root/"native-bootstrap-v1/processes"and base.name.startswith(f"{i:02d}-")
  request=parse(eq(body(base/"REQUEST.json"),row["request"]));terminal=parse(body(base/"TERMINAL.json"));started=parse(body(base/"START.json"))
  assert terminal==row and row["status"]=="PASS"and row["exit_code"]==0 and row["timed_out"]is False and row["wait_returned"]is True
  assert row["stdout_EOF"]is True and row["stderr_EOF"]is True and row["process_group_observed_absent"]is True and row["actual_resource_pass"]is True
  assert row["total_CPU_seconds"]<=60 and row["elapsed_seconds"]<=60 and started["pid"]==row["pid"]==started["owned_process_group"]
  assert request["CPU_seconds"]==request["wall_seconds"]==60 and request["RLIMIT_AS_bytes"]==4294967296 and request["outer_total_seconds"]==600
  assert request["argv"]==[str(base/"actual-exe.bin")]and request["actual_executable"]["path"]==str(base/"actual-exe.bin")and request["stdin"]["path"]==str(base/"stdin.bin")
  eq(body(base/"actual-exe.bin"),request["actual_executable"]);eq(body(base/"stdin.bin"),request["stdin"])
  assert started["executable"]==request["actual_executable"]and started["stdin"]==request["stdin"]
  assert body(request["tool_original"]["path"])==body(base/"actual-exe.bin")
  for role in("stdout","stderr"):eq(body(base/(role+".bin")),row["streams"][role])
  assert body(base/"stderr.bin")==b""
  exact.append({"ordinal":i,"label":row["label"],"complete_terminal":pin(body(base/"TERMINAL.json")),"all_request_exe_stdin_stream_roles_equal":True})
 for g in report["generations"]:
  image=eq(body(g["image"]["path"]),g["image"]);last=Path(g["actual_processes"][-1])
  assert image==body(last/"stdout.bin")
 g1=body(report["generations"][-2]["image"]["path"]);g2=body(report["generations"][-1]["image"]["path"])
 assert g1==g2 and(len(g2),pin(g2)["sha256"])==(716800,"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d")
 for key in("original_tool_linker","original_compiler_linker","original_compiler_reproduced_exactly"):eq(body(report[key]["path"]),report[key])
 out.mkdir(parents=True)
 result={"schema":"heptatorch.mov32-native17.independent-complete-readback.v1","status":"PASS","archive":pin(archive),"transport":pin(tb),"manifest":pin(mb),"complete_parts":part_rows,"complete_members":verified,"decoded_bytes":total,
         "original_process_role_joins":exact,"original_actual_native_processes":17,"original_selfhost_generation1_generation2_equal":True,
         "native_executed_during_readback":False,"old_physical_identity_inherited":False,"new_runtime65_started":False,"compiler_qualified":False,"whole_pytorch_rewrite_complete":False,"elapsed_seconds":time.monotonic()-start}
 raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with(out/"REPORT.json").open("xb")as f:f.write(raw)
 assert(out/"REPORT.json").read_bytes()==raw
 print(json.dumps({"status":"PASS","report":pin(raw),"parts":43,"original_files":180,"original_processes":17},sort_keys=True),flush=True)
if __name__=="__main__":main()
