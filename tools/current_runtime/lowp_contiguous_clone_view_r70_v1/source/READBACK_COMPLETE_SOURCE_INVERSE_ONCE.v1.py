#!/usr/bin/env python3
"""Restore the complete frozen source inverse and independently compare every parent/candidate file."""
import argparse,base64,hashlib,json,resource,signal,time,zlib
from pathlib import Path
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def need(ok,m):
 if not ok:raise ValueError(m)
def read(p,expected):
 b=p.read_bytes();need(all(pin(b)[k]==expected[k]for k in("bytes","sha256","git_blob_sha")),"whole file identity "+str(p));return b
def main():
 a=argparse.ArgumentParser(allow_abbrev=False)
 for k in("transport","parent","candidate","output"):a.add_argument("--"+k,type=Path,required=True)
 x=a.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 started=time.monotonic();cpu=time.process_time();x.output.mkdir()
 index_raw=read(x.transport/"INDEX.json",{"bytes":4330,"sha256":"16c476a0ae183cfeb97a51967d7e2d7d6e9bd6f1fc25032357b60533c1151bc4","git_blob_sha":"d021e564b06adf0dc692cdd3b9f318a087bc3a54"});index=json.loads(index_raw)
 chunks=[];offset=0
 for i,row in enumerate(index["parts"]):
  raw=read(x.transport/row["path"],row);part=json.loads(raw)
  need(row["index"]==part["index"]==i and row["offset"]==part["offset"]==offset,"ordered complete parts")
  b=base64.b64decode(part["data_base64"],validate=True)
  need(pin(b)==row["decoded"]==part["decoded"],"decoded part identity")
  chunks.append(b);offset+=len(b)
 packed=b"".join(chunks);need(pin(packed)==index["whole_zlib"],"complete zlib identity")
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index["whole_decoded_json"],"complete decompression Adler/EOF and raw SHA/Git")
 relation=json.loads(raw)
 need(len(relation["all113"])==113,"exact113 file mapping")
 before_names={r["path"]for r in relation["all113"]}
 for base in(x.parent/"package",x.candidate/"package"):
  observed={p.relative_to(base).as_posix()for p in base.rglob("*")if p.is_file()}
  need(observed==before_names,"complete ordinary113 membership")
 for row in relation["all113"]:
  before=read(x.parent/"package"/row["path"],row["before"]);after=read(x.candidate/"package"/row["path"],row["after"])
  need((before==after)==row["unchanged"],"actual complete equality marker")
 for row in relation["units"]+relation["metadata"]:
  before=read(x.parent/"package"/row["path"],row["before_pin"]);after=read(x.candidate/"package"/row["path"],row["after_pin"])
  need(before==row["before"].encode()and after==row["after"].encode(),"full captured before and after unit/metadata")
 row=relation["entry"];before=read(x.parent/"ENTRY.py",row["before_pin"]);after=read(x.candidate/"ENTRY.py",row["after_pin"])
 need(before==row["before"].encode()and after==row["after"].encode(),"full entry body")
 row=relation["runtime"];old=read(x.parent/"package/source82/tools/current_runtime/source/runtime.hepta",row["before"]);new=read(x.candidate/"package/source82/tools/current_runtime/source/runtime.hepta",row["after"])
 helper=row["appended_helper"].encode();need(new.endswith(helper),"full helper append")
 rev=new[:-len(helper)]
 for item in reversed(row["changes"]):
  before=item["before"].encode();after=item["after"].encode();need(rev.count(after)==1,"exact whole function replacement")
  rev=rev.replace(after,before,1)
 need(rev==old,"entire16419917-byte runtime reverse")
 out=x.output/"COMPLETE_SOURCE_INVERSE.json"
 with out.open("xb")as f:need(f.write(raw)==len(raw),"full restored inverse write")
 need(read(out,index["whole_decoded_json"])==raw,"complete restored inverse readback")
 report={"schema":"heptatorch.lowp-contiguous.complete-inverse-independent-readback.v1","status":"PASS_ALL8_TRANSPORT_ALL113_PAIRS_AND_RUNTIME_UNIT_ENTRY_INVERSES","source_relation":pin(raw),"transport_index":pin(index_raw),"all113_file_pairs_read":113,"full_unit_pairs_read":len(relation["units"]),"full_metadata_pairs_read":len(relation["metadata"]),"full_runtime_reverse":True,"original_limits":{"CPU_seconds":10,"wall_seconds":15,"AS_bytes":268435456},"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started,"native_or_VM_executed":False}
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original pure readback resource gate")
 data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();p=x.output/"REPORT.json"
 with p.open("xb")as f:need(f.write(data)==len(data),"full report write")
 need(p.read_bytes()==data,"full report readback")
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
 import sys
 sys.argv=[sys.argv[0],"--transport","/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/inverse-transport-v1","--parent","/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/source","--candidate","/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/result-v1","--output","/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/inverse-readback-v1"]
 main()
