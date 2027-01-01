#!/usr/bin/env python3
"""Read every complete fixed MOV32 runtime65 original; reconstruct all64 objects and the exact ordered request."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,stat,struct,time,zipfile,zlib
TRANSPORT=(40068,"9de1d1bfe364f5a7e4925931cf5cc77c7d630249763e91a1a0d746fbe2fa106a")
ARCHIVE=(16024631,"65367bd5acc2a7581c5ab04fc010753738384314f5eda805c7c057baa1300355")
MANIFEST=(125659,"80b9d38d71b648c5d37e1d5345a8075eb8d484f68027c5bea1156033ca88fcdb")
IMAGE=(16441344,"dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def eq(b,w):
 if type(w)is tuple:assert(len(b),pin(b)["sha256"])==w
 else:assert all(pin(b)[k]==w[k]for k in("bytes","sha256"))
 return b
def canon(n):
 p=PurePosixPath(n);assert n and p.as_posix()==n and not p.is_absolute()and ".."not in p.parts and "\\"not in n;return n
def main():
 start=time.monotonic();p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.transport.absolute();out=a.output.absolute();assert not out.exists()
 tb=eq((root/"TRANSPORT.json").read_bytes(),TRANSPORT);t=json.loads(tb);mb=eq((root/"MANIFEST.json").read_bytes(),MANIFEST);m=json.loads(mb)
 assert t["status"]=="PASS"and len(t["parts"])==82 and t["decoded_files"]==207 and len(m["files"])==206
 pieces=[];offset=0;carriers=[]
 for r in t["parts"]:
  raw=eq((root/canon(r["name"])).read_bytes(),r["carrier"]);v=json.loads(raw)
  assert v["schema"]=="heptatorch.exact.binary-part.v1"and v["offset"]==r["offset"]==offset
  b=base64.b64decode(v["base64"],validate=True);assert base64.b64encode(b).decode()==v["base64"]and len(b)==v["part_bytes"]and pin(b)["sha256"]==v["part_sha256"]
  eq(b,r["raw"]);assert len(b)==min(196608,ARCHIVE[0]-offset);pieces.append(b);offset+=len(b);carriers.append({"name":r["name"],**pin(raw)})
 archive=eq(b"".join(pieces),ARCHIVE);eq(archive,t["zip"]);eq(mb,t["manifest"]);end=archive.rfind(b"PK\x05\x06")
 assert end>=0 and end+22+int.from_bytes(archive[end+20:end+22],"little")==len(archive)
 rows={r["name"]:r for r in m["files"]};assert len(rows)==206
 bodies={};verified=[];decoded=0
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  infos=z.infolist();assert len(infos)==len({i.filename for i in infos})==207 and set(i.filename for i in infos)==set(rows)|{"MANIFEST.json"}
  for i in infos:
   canon(i.filename);assert stat.S_ISREG(i.external_attr>>16)and not i.is_dir()and not i.flag_bits&1 and i.compress_type==zipfile.ZIP_DEFLATED
   off=i.header_offset;assert archive[off:off+4]==b"PK\x03\x04";ns,es=struct.unpack_from("<HH",archive,off+26);off+=30+ns+es
   d=zlib.decompressobj(-15);b=d.decompress(archive[off:off+i.compress_size],i.file_size+1);b+=d.flush()
   assert d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC and z.read(i)==b
   if i.filename=="MANIFEST.json":assert b==mb
   else:eq(b,rows[i.filename])
   bodies[i.filename]=b;decoded+=len(b);verified.append({"name":i.filename,**pin(b),"CRC32":i.CRC})
 assert decoded==t["decoded_bytes"]==91440497
 r=json.loads(bodies["REPORT.json"]);j=json.loads(bodies["cold/build.json"])
 assert r["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and r["exit_code"]==0 and r["stdout_EOF"]is True and r["stderr_EOF"]is True and r["elapsed_seconds"]<=600
 assert r["aggregate_cgroup_enforced"]is False and r["hard_resource_qualification"]is False
 assert j["status"]=="PASS_NATIVE_BUILD_ONLY"and j["objects_reused"]is False and j["all_inputs_unchanged"]is True
 assert j["functions"]==j["complete_core_bodies_matched"]==4540 and j["blocks"]==44496 and j["instructions"]==210296
 assert len(j["units"])==64 and len(j["processes"])==65 and j["compiler_sha256"]=="fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"
 objects=[]
 for u,proc in zip(j["units"],j["processes"][:64]):
  n=u["name"];assert re_name(n)and proc["name"]==n
  src=bodies["cold/"+n+".hepta"];obj=bodies["cold/"+n+".o"];err=bodies["cold/"+n+".stderr"]
  eq(src,dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"]));assert pin(src)["sha256"]==u["source_sha256"]
  eq(obj,dict(bytes=u["object_bytes"],sha256=u["object_sha256"]));eq(obj,dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"]))
  assert obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62)and len(obj)<=j["limits"]["object_bytes"]and not err;objects.append(obj)
 for proc in j["processes"]:
  assert proc["started"]is True and proc["exit_code"]==0 and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True and proc["stderr_bytes"]==0 and proc["elapsed_seconds"]<=120 and not proc.get("timed_out",False)
 req=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 assert req==bodies["cold/link.request.bin"]and len(req)<=j["limits"]["link_bytes"]
 eq(req,dict(bytes=j["processes"][-1]["input_bytes"],sha256=j["processes"][-1]["input_sha256"]))
 image=eq(bodies["cold/heptatorch"],IMAGE);eq(image,dict(bytes=j["native_bytes"],sha256=j["native_sha256"]));eq(image,r["products"]["image"])
 assert image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",image,16)==(2,62)and len(image)<=16777216 and not bodies["cold/link.stderr"]
 eq(bodies["cold/toolchain/stack-module-compiler"],(716800,"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"))
 eq(bodies["cold/toolchain/stack-linker-session"],(450560,"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"))
 out.mkdir(parents=True);result={"schema":"heptatorch.mov32.runtime65.independent-complete-custody.v1","status":"PASS","archive":pin(archive),"transport":pin(tb),"manifest":pin(mb),"all82_parts":carriers,"all207_complete_members":verified,"decoded_bytes":decoded,"all64_complete_object_source_terminal_joins":True,"whole64_ordered_link_request":pin(req),"whole_actual_image":pin(image),"actual_image_headroom_bytes":16777216-len(image),"native_tools_or_image_reexecuted":False,"whole_machine_semantic_equivalence":False,"aggregate_cgroup_qualification":False,"runtime_qualified":False,"full_SOURCE_admission":None,"elapsed_seconds":time.monotonic()-start}
 raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with(out/"REPORT.json").open("xb")as f:f.write(raw)
 assert(out/"REPORT.json").read_bytes()==raw
 print(json.dumps({"status":"PASS","report":pin(raw),"image":pin(image),"complete_members":207},sort_keys=True),flush=True)
def re_name(n):return type(n)is str and n and all(c.isalnum()or c=="_"for c in n)
if __name__=="__main__":main()
