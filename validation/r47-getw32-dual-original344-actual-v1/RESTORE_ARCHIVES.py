"""Verify and optionally restore the exact archived JSON bytes, without running HIA."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def safe(name):
 p=Path(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts,"relative archive member");return p
def read(root,name):
 p=root/safe(name);need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular member");raw=f.read();b=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(b,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"unchanged complete member");return raw
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path);args=parser.parse_args()
 root=Path(__file__).resolve().parent;m=json.loads(read(root,"ARCHIVE_MANIFEST.json"));need(m["schema"]=="r47.getw32.dual344.selected-complete-record-archive.v1","archive schema")
 need(len(m["records"])==8 and m["original_bytes"]==29436438,"fixed complete record population")
 expected={p["file"]for r in m["records"]for p in r["parts"]};actual={str(p.relative_to(root))for p in(root/"archives").rglob("*")if p.is_file()}
 need(expected==actual,"complete archive membership")
 total=0;results=[];names=set()
 for r in m["records"]:
  need(r["name"]not in names,"unique record");names.add(r["name"]);chunks=[];offset=0
  for p in r["parts"]:
   raw=read(root,p["file"]);need(pin(raw)=={k:p[k]for k in("bytes","sha256")}and p["offset"]==offset,"exact ordered raw slice");offset+=len(raw);chunks.append(raw)
  text=b"".join(chunks);need(len(text)==r["base64_bytes"],"whole base64 length")
  packed=base64.b64decode(text,validate=True);need(pin(packed)==r["compressed"],"whole compressed identity")
  n=r["original"]["bytes"];need(0<n<=16777216,"bounded original record");z=zlib.decompressobj();raw=z.decompress(packed,n+1)
  need(len(raw)==n and z.eof and not z.unused_data and not z.unconsumed_tail,"complete one-stream decode")
  need(pin(raw)=={k:r["original"][k]for k in("bytes","sha256")},"whole original JSON identity")
  dest=safe(r["restore_path"])
  if args.output is not None:
   target=args.output.absolute()/dest;need(not any(q.is_symlink()for q in(target,*target.parents)),"ordinary restore path");target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
   need(target.read_bytes()==raw,"whole restored record")
  total+=len(raw);need(total<=67108864,"bounded total");results.append(dict(name=r["name"],restore_path=str(dest),**pin(raw)))
 need(total==m["original_bytes"],"complete original byte total")
 print(json.dumps(dict(status="PASS_COMPLETE_ARCHIVED_ORIGINAL_BYTES",records=results,original_bytes=total,restored=args.output is not None,native_executed=False,compiler_executed=False,model_executed=False),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
