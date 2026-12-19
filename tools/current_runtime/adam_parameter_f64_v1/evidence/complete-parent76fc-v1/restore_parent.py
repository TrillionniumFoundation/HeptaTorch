#!/usr/bin/env python3
"""Restore and independently verify the entire fixed7313 parent; no producer or compiler is run."""
import argparse,base64,hashlib,json,re,stat,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary transport input")
 b=p.read_bytes();c=p.lstat();need(pin(b)==want and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"complete stable pinned transport");return b
def inflate(b,want):
 d=zlib.decompressobj(31);raw=d.decompress(b)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==want,"complete single gzip CRC EOF and whole SHA")
 return raw
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,"complete restored bytes")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 ir=read(a.package/"parent76fc/index.json",dict(bytes=17643,sha256="c666bc4d1d0e63f5ba839c5fcb3a05965b5ee24553636e22bc179d2c36b2eea2"));index=json.loads(ir)
 chunks=[];position=0
 for row in index["chunks"]:
  need(row["path"].startswith("parent76fc/part-") and Path(row["path"]).name.endswith(".b64") and ".." not in Path(row["path"]).parts,"exact closed chunk paths")
  encoded=read(a.package/row["path"],row["encoded"]);raw=base64.b64decode(encoded.strip(),validate=True)
  need(base64.b64encode(raw)+b"\n"==encoded and pin(raw)==row["decoded"] and row["offset"]==position,"every complete canonical chunk")
  chunks.append(raw);position+=len(raw)
 packed=b"".join(chunks)
 need(pin(packed)==index["archive"]==dict(bytes=2127966,sha256="52bac2a8378001b0c6a8683a618c3a3014dbc91b2d9fd4ab8379c1fcd7b5b68a"),"complete parent archive")
 raw=inflate(packed,index["uncompressed"]);obj=json.loads(raw)
 need(obj["scope"]=="parent76fc" and len(obj["records"])==index["record_count"]==2,"whole two original records")
 recovered={}
 for row in obj["records"]:
  name=row["relative"];need(name in ("aggregate.hepta.gz","report.json") and name not in recovered,"exact original population")
  value=row["content"].encode() if row["encoding"]=="utf-8" else base64.b64decode(row["content"],validate=True)
  need(pin(value)=={k:row["original"][k] for k in ("bytes","sha256")} and row["original"]["mode"]==0o644,"whole original bytes and mode")
  recovered[name]=value
 need(pin(recovered["aggregate.hepta.gz"])==dict(bytes=1932878,sha256="559c1361ac474986a310fa32ef4285266e21a485ef3d34ceae90fc3837d781f4"),"original76fc full gzip")
 source=inflate(recovered["aggregate.hepta.gz"],dict(bytes=11900931,sha256="3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"))
 names=re.findall(rb"^fn ([^(]+)\(",source,re.M);need(len(names)==len(set(names))==3700,"entire current function census")
 a.output.mkdir(parents=True,exist_ok=False)
 for name,value in recovered.items():save(a.output/"originals"/name,value)
 save(a.output/"aggregate.hepta",source)
 report=dict(status="PASS_COMPLETE_FIXED_PARENT_RESTORE_ONLY",source=pin(source),functions=3700,archive=index["archive"],whole_original_records=2,all_output_bytes_reread=True,original_physical_identities_are_archived_metadata_only=True,compiler_executed=False,Torch_executed=False,native_executed=False,new_numerical_qualification=False)
 save(a.output/"restoration-report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps(report),flush=True)
if __name__=="__main__":main()
