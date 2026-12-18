import argparse,base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pairs(rows):
 d={}
 for k,v in rows:
  need(k not in d,"duplicate JSON member");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular input");b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable input");return b
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(mode);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode,"complete output bytes/mode")
a=argparse.ArgumentParser();a.add_argument("--config",type=Path,required=True);a.add_argument("--sha256",required=True);q=a.parse_args()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data decoder");cb=read(q.config);need(pin(cb)["sha256"]==q.sha256,"whole config");C=parse(cb);R=Path(C["root"]);out=Path(C["output"])
g=b"";offset=0
for i in range(4):
 n="part-%d.json"%i;b=read(R/n);need(pin(b)==C["parts"][n],"whole original response")
 result=parse(b);need(not result.get("isError"),"original successful response");v=result.get("structuredContent") or parse(next(x["text"] for x in result["content"] if x["type"]=="text"));part=base64.b64decode(v["data_base64"],validate=True)
 need(v["offset"]==offset and v["next_offset"]==offset+len(part) and v["size"]==C["gzip"]["bytes"] and v["version"]==C["version"] and hashlib.sha256(part).hexdigest()==v["chunk_sha256"],"complete stable chunk")
 need(v["eof"]==(i==3) and (len(part)==65536 if i<3 else len(part)==C["gzip"]["bytes"]-3*65536),"exact chunk population and EOF")
 g+=part;offset+=len(part)
need(pin(g)==C["gzip"],"whole gzip")
d=zlib.decompressobj(31);raw=d.decompress(g,C["metadata"]["bytes"]+1);need(not d.unconsumed_tail,"bounded gzip");raw+=d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==C["metadata"],"whole gzip CRC/single stream EOF/raw SHA")
M=parse(raw);need(len(M["files"])==37 and M["all97_actual_products_and_modes_reread"] is True,"complete37 metadata")
outer=parse(M["files"]["report.json"]["text"]);paired=parse(M["files"]["paired/report.json"]["text"])
need(outer["status"]=="PASS_IDENTICAL_SINGLEMUL3400_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS" and outer["source"]==C["source"] and outer["native"]==C["native"],"actual outer full identity")
need(paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and paired["source"]==C["source"] and paired["native"]==C["native"] and paired["partition_units"]==30 and paired["product_count"]==97,"actual paired identity")
need(parse(M["files"]["paired/native-first-products.json"]["text"])==parse(M["files"]["paired/native-second-products.json"]["text"]) and len(parse(M["files"]["paired/native-first-products.json"]["text"]))==97,"complete product tables")
out.mkdir(parents=True,exist_ok=False);put(out/"metadata.json",raw);put(out/"metadata.json.gz",g)
for n,row in M["files"].items():
 rel=Path(n);need(not rel.is_absolute() and ".." not in rel.parts and str(rel)==n,"ordinary metadata path");b=row["text"].encode();need(pin(b)==row["pin"],"complete nested text pin");put(out/"files"/rel,b,row["mode"])
for n,w in C["parts"].items():need(pin(read(R/n))==w,"original response reread")
report=dict(schema="heptatorch.singlemul3400.remote-cold-lossless-decoder.r157.v1",status="PASS_COMPLETE37_ORIGINAL_FILES_AND_GZIP_INVERSE",metadata=C["metadata"],gzip=C["gzip"],source=C["source"],native=C["native"],files=37,units=30,products_per_build=97,all_bytes_and_modes_reconstructed=True,all_inputs_reread=True,native_executed=False,Torch_executed=False,compiler_executed=False,remote_product_physical_scan_repeated_here=False)
rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put(out/"readback-report.json",rb);print(json.dumps(dict(status=report["status"],report=pin(rb),files=37)),flush=True)
