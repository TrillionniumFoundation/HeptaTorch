#!/usr/bin/env python3
"""Restore all428 source/diagnostic files without running their controllers."""
import argparse,base64,hashlib,io,json,resource,signal,struct,zipfile,zlib
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);q=a.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.signal(signal.SIGALRM,lambda*x:(_ for _ in ()).throw(TimeoutError("30s")));signal.alarm(30)
 ir=(HERE/"preservation-v1/INDEX.json").read_bytes();need(pin(ir)["git_blob_sha"]=="d1191c68ef77305e8b8af2486943ef7594091412","fixed index");idx=json.loads(ir)
 cr=(HERE/"preservation-v1/CENSUS.json").read_bytes();need(pin(cr)==idx["census"],"complete census");c=json.loads(cr);raw=bytearray()
 for i,w in enumerate(idx["parts"]):
  b=(HERE/"preservation-v1"/w["name"]).read_bytes();need(pin(b)=={k:w[k]for k in("bytes","sha256","git_blob_sha")},"whole part");x=json.loads(b);v=base64.b64decode(x["base64"],validate=True);need(x["index"]==i and x["offset"]==len(raw)and pin(v)==x["body"],"ordered part");raw+=v
 raw=bytes(raw);need(pin(raw)==idx["archive"]==c["archive"],"wholeZIP inverse");rows=c["files"];need(len(rows)==c["file_count"]==428,"complete428")
 with zipfile.ZipFile(io.BytesIO(raw),"r")as z:
  need(z.namelist()==[r["name"]for r in rows]and len(set(z.namelist()))==428,"unique ordered population")
  for r,i in zip(rows,z.infolist()):
   n=PurePosixPath(i.filename);need(not n.is_absolute()and ".."not in n.parts and not i.is_dir()and i.compress_type==8,"ordinary deflate member")
   h=struct.unpack_from("<IHHHHHIIIHH",raw,i.header_offset);need(h[0]==0x04034B50 and h[2]&9==0 and h[3]==8,"local header")
   start=i.header_offset+30+h[-2]+h[-1];d=zlib.decompressobj(-15);body=d.decompress(raw[start:start+i.compress_size])+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and body==z.read(i),"DEFLATE EOF/CRC")
   need(len(body)==i.file_size and zlib.crc32(body)==i.CRC and pin(body)==r["content"],"whole member")
  need(q.output.is_absolute()and not q.output.exists(),"new absolute identity");q.output.mkdir(parents=True)
  for r in rows:
   p=q.output/r["name"];p.parent.mkdir(parents=True,exist_ok=True);b=z.read(r["name"])
   with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only restore")
   need(p.read_bytes()==b,"whole reread")
 need(sum(r["content"]["bytes"]for r in rows)==40259063,"all decoded bytes");signal.alarm(0)
 print(json.dumps(dict(status="PASS_COMPLETE428_RESTORATION_ONLY",files=428,decoded_bytes=40259063,archive=pin(raw),candidate_package=str(q.output/"source-v1/package"),old_model_status="FAIL",native_candidate_executed=False,qualification_inherited=False),sort_keys=True))
if __name__=="__main__":main()
