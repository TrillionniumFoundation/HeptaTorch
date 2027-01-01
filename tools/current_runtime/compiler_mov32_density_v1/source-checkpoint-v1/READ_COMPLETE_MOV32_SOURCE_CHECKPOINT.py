#!/usr/bin/env python3
"""Read all immutable source-checkpoint parts and verify every complete original and census inverse."""
from pathlib import Path,PurePosixPath
import argparse,ast,base64,hashlib,io,json,stat,time,zipfile,zlib
TRANSPORT=(22616,"b13b2ef66d3cf1809a0e21f55b79b037ecf2c3c528e820427b5efacc1d4d6cc2")
MANIFEST=(73467,"e9863d0e1f9d3866f9dcbb1968e1fc3946d2c96b3e555c59bf17b79d7b401bf2")
ARCHIVE=(8952661,"ef31b9336857f1d0583886e63e4b167fa2d39bda391250f6e0d1a80d1884d895")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def check(b,expected):
 if isinstance(expected,tuple):assert (len(b),pin(b)["sha256"])==expected
 else:assert all(pin(b)[k]==v for k,v in expected.items() if k in pin(b))
 return b
def canonical(name):
 p=PurePosixPath(name);assert p.as_posix()==name and not p.is_absolute() and ".." not in p.parts and "\\" not in name
 return name
def main():
 started=time.monotonic();p=argparse.ArgumentParser(description=__doc__);p.add_argument("--transport",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.transport.resolve(strict=True);out=a.output.absolute();assert not out.exists()
 tb=check((root/"TRANSPORT.json").read_bytes(),TRANSPORT);t=json.loads(tb)
 mb=check((root/"MANIFEST.json").read_bytes(),MANIFEST);m=json.loads(mb);assert t["manifest"]==pin(mb)
 assert len(t["parts"])==46 and m["file_count"]==len(m["files"])==138 and t["complete_ZIP_members"]==139
 stream=bytearray();records=[]
 for i,row in enumerate(t["parts"]):
  assert row["ordinal"]==i and row["offset"]==len(stream)
  raw=check((root/canonical(row["name"])).read_bytes(),row);v=json.loads(raw)
  assert v["schema"]=="heptatorch.complete.raw-base64-part.v1" and v["archive"]==t["archive"]
  assert v["ordinal"]==i and v["offset"]==len(stream) and v["raw"]==row["raw"]
  b=base64.b64decode(v["base64"],validate=True);assert base64.b64encode(b).decode()==v["base64"]
  check(b,v["raw"]);assert len(b)==min(196608,ARCHIVE[0]-len(stream))
  stream.extend(b);records.append({"name":row["name"],**pin(raw)})
 archive=check(bytes(stream),ARCHIVE);check(archive,t["archive"]);assert archive[:4]==b"PK\x03\x04"
 eocd=archive.rfind(b"PK\x05\x06");assert eocd>=0 and eocd+22+int.from_bytes(archive[eocd+20:eocd+22],"little")==len(archive)
 with zipfile.ZipFile(io.BytesIO(archive),"r") as z:
  infos=z.infolist();names=[i.filename for i in infos]
  assert len(names)==len(set(names))==139 and set(names)==set(m["files"])|{"MANIFEST.json"}
  verified=[];decoded=0
  for info in infos:
   canonical(info.filename);assert not info.is_dir() and stat.S_ISREG(info.external_attr>>16) and info.flag_bits&1==0
   b=z.read(info);assert len(b)==info.file_size;decoded+=len(b)
   if info.filename=="MANIFEST.json":assert b==mb
   else:check(b,m["files"][info.filename])
   verified.append({"name":info.filename,**pin(b),"CRC32":info.CRC})
  assert decoded==t["complete_decoded_bytes"]
  source_relation=json.loads(z.read("mov32-source-v2/COMPLETE_SOURCE_RELATION.json"))
  for field,path in [("old_authoring_complete","original-abi3-source-v1/compiler/authoring.txt"),("new_authoring_complete","mov32-source-v2/compiler/authoring.txt"),("old_HIA_complete","original-abi3-source-v1/compiler/source.hepta"),("new_HIA_complete","mov32-source-v2/compiler/source.hepta")]:
   assert source_relation[field].encode()==z.read(path)
  old=source_relation["old_authoring_complete"];new=source_relation["new_authoring_complete"]
  before=source_relation["old_function"];after=source_relation["new_function"]
  assert old.count(before)==new.count(after)==1 and old.replace(before,after)==new and new.replace(after,before)==old
  assert len(ast.parse(old).body)==len(ast.parse(new).body)==128
  p=json.loads(z.read("mov32-independent-v2/COMPLETE_PROOF.json"))
  assert p["old_complete_instruction"]==before and p["new_complete_instruction"]==after
  assert p["theorem"]["u64_population"]==1<<64
  regions=p["theorem"]["regions"];assert regions[0]["lo"]==0 and regions[-1]["hi"]==(1<<64)-1
  assert sum(r["population"] for r in regions)==1<<64 and all(x["hi"]+1==y["lo"] for x,y in zip(regions,regions[1:]))
  assert len(p["negative_controls"])==14 and all(r["rejected_by_actual_semantic_checker"] is True for r in p["negative_controls"])
  assert p["native_executed"] is False and p["compiler_qualified"] is False
  c=z.read("census-v1/COMPLETE_CENSUS.json.zlib");want=t["strict_original_census_zlib_inverse"];check(c,want["compressed"])
  decoder=zlib.decompressobj();h=hashlib.sha256();n=0
  for offset in range(0,len(c),65536):
   b=decoder.decompress(c[offset:offset+65536],want["decoded_bytes"]+1-n)
   n+=len(b);h.update(b);assert n<=want["decoded_bytes"] and not decoder.unconsumed_tail
  b=decoder.flush();n+=len(b);h.update(b)
  assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
  assert n==want["decoded_bytes"] and h.hexdigest()==want["decoded_sha256"]
  for directory,status in m["original_terminal_statuses"].items():
   terminal=json.loads(z.read(directory+"/TERMINAL.json"))
   assert terminal["status"]==status and terminal["wait_returned"] is True and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True
   for stream_name in ["stdout","stderr"]:check(z.read(directory+"/"+stream_name),terminal[stream_name])
 out.mkdir(parents=True)
 report={"schema":"heptatorch.mov32-source-checkpoint.independent-complete-read.v1","status":"PASS","archive":pin(archive),"transport":pin(tb),"manifest":pin(mb),
         "parts_complete":records,"members_complete":verified,"decoded_bytes":decoded,"complete_source_inverse":True,
         "complete_census_decoded_bytes":n,"complete_census_decoded_sha256":h.hexdigest(),"strict_single_zlib_EOF":True,
         "native_executed":False,"model_reexecuted":False,"source_proof_reexecuted":False,"compiler_qualified":False,
         "elapsed_seconds":time.monotonic()-started}
 b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(b)
 print(json.dumps({"status":"PASS","report":pin(b),"parts":46,"originals":138,"archive":pin(archive)},sort_keys=True))
if __name__=="__main__":main()
