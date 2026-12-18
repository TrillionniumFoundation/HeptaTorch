#!/usr/bin/env python3
"""Restore all existing failure-case bytes, without runtime/observer execution."""
import base64,hashlib,io,json,stat,sys,tarfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"ordinary complete input")
 b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(b)==s.st_size,"whole unchanged input");return b
def extract(r):
 need(not r.get("isError"),"successful original H read")
 return r.get("structuredContent") or json.loads(next(x["text"] for x in r["content"] if x["type"]=="text"))
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(mode);need(read(p)==b,"complete output readback")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"full isolated checked reader")
 config=read(R/"config.json");c=json.loads(config);output=R/"actual-v1";output.mkdir(exist_ok=False);data=[];total=0
 for index,row in enumerate(c["chunks"]):
  raw=read(R/row["path"]);need(pin(raw)==row["pin"],"whole original chunk JSON");r=extract(json.loads(raw))
  need(r["path"]==c["remote_path"] and r["version"]==c["version"] and r["size"]==c["gzip"]["bytes"] and r["offset"]==65536*index,"whole remote binding/range")
  b=base64.b64decode(r["data_base64"],validate=True);need(hashlib.sha256(b).hexdigest()==r["chunk_sha256"] and len(b)==min(65536,c["gzip"]["bytes"]-r["offset"]),"whole actual chunk bytes")
  total+=len(b);need(r["next_offset"]==total and r["eof"]==(index==len(c["chunks"])-1),"full original range/EOF");data.append(b)
 gzip=b"".join(data);need(pin(gzip)==c["gzip"],"whole completed gzip");write(output/"complete-four-failures.tar.gz",gzip)
 z=zlib.decompressobj(31);tar=z.decompress(gzip,c["tar"]["bytes"]+1);need(z.eof and not z.unconsumed_tail and not z.unused_data and not z.flush() and pin(tar)==c["tar"],"whole exact tar/CRC/single-stream EOF")
 inventory={};members={}
 with tarfile.open(fileobj=io.BytesIO(tar),mode="r:") as archive:
  for m in archive.getmembers():
   p=Path(m.name);need(m.isfile() and not p.is_absolute() and ".." not in p.parts and m.name not in members and m.size<=134217728,"bounded unique ordinary member")
   b=archive.extractfile(m).read();need(len(b)==m.size,"whole member");members[m.name]=b;write(output/"artifacts"/p,b,m.mode);inventory[m.name]={**pin(b),"mode":m.mode}
 for name,b in members.items():need(read(output/"artifacts"/name)==b and stat.S_IMODE((output/"artifacts"/name).stat().st_mode)==inventory[name]["mode"],"every restored file bytes and modes")
 for row in c["chunks"]:need(pin(read(R/row["path"]))==row["pin"],"all complete original inputs reread")
 need(read(R/"config.json")==config,"whole config reread")
 report=dict(status="PASS_COMPLETE_EXISTING_FOUR_FAILURE_FILES_RESTORED",chunks=len(c["chunks"]),gzip=pin(gzip),tar=pin(tar),files=inventory,file_count=len(inventory),bytes=sum(x["bytes"] for x in inventory.values()),all_outputs_reread=True,all_inputs_reread=True,native_executed=False,Torch_executed=False,observer_or_replay_executed=False,original_failure_preserved=True)
 write(output/"report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps({k:report[k] for k in ("status","file_count","bytes")}),flush=True)
if __name__=="__main__":main()
