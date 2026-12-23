#!/usr/bin/env python3
"""Restore the complete retained test/receipt archive, preserving every recorded byte."""
import argparse,base64,hashlib,io,json,lzma,os,stat,sys,tarfile,zlib
from pathlib import Path,PurePosixPath
P=Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");WATCHED={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def clean(p):need(p.is_absolute()and".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary canonical path");return p
def parse(b):
 def unique(items):
  d={}
  for k,v in items:need(k not in d,"duplicate key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def read(p,e=None):
 clean(p);st=p.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular single-link input");ph={k:str(getattr(st,k))for k in F};b=p.read_bytes();need(ph=={k:str(getattr(p.lstat(),k))for k in F},"changed input");value=dict(**pin(b),physical=ph);need(str(p)not in WATCHED or WATCHED[str(p)]==value,"accepted input changed");WATCHED[str(p)]=value
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"input differs")
 return b
def rel(root,name):
 v=PurePosixPath(name);need(isinstance(name,str)and str(v)==name and not v.is_absolute()and".."not in v.parts and"\\"not in name,"member path");return clean(root/name)
def write(p,b):
 clean(p);p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 with os.fdopen(os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb")as f:need(f.write(b)==len(b),"short write");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"full output readback")
def decode(item):
 encoded=read(P/item["path"],item);need(encoded.endswith(b"\n")and b"\n"not in encoded[:-1],"base64 framing");return base64.b64decode(encoded[:-1],validate=True)
a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--output",type=Path,required=True);a.add_argument("--inputs-sha256");args=a.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
raw=read(P/"HISTORY_INPUTS.json");need(args.inputs_sha256 is None or pin(raw)["sha256"]==args.inputs_sha256,"history contract SHA");c=parse(raw);O=clean(args.output.absolute());need(not O.exists(),"absent output");O.mkdir(parents=True,mode=0o700)
mb=decode(c["members_encoded"]);z=zlib.decompressobj();members_raw=z.decompress(mb)+z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(members_raw)==c["members"],"complete members index");members=parse(members_raw);need(len(members)==c["files"],"member count")
compressed=b"".join(decode(r)for r in c["parts"]);need(pin(compressed)==c["compressed"],"archive compression bytes");z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);tarraw=z.decompress(compressed,max_length=c["tar"]["bytes"]+1);need(z.eof and not z.unused_data and pin(tarraw)==c["tar"],"one full pinned XZ stream")
with tarfile.open(fileobj=io.BytesIO(tarraw),mode="r:")as archive:
 entries=archive.getmembers();need([e.name for e in entries]==sorted(members),"full exact archive membership")
 for entry in entries:
  e=members[entry.name];need(entry.isfile()and not entry.pax_headers and entry.mode==0o600 and entry.uid==entry.gid==entry.mtime==0 and entry.uname==entry.gname=="","canonical ordinary member")
  b=archive.extractfile(entry).read();need(pin(b)=={k:e[k]for k in("bytes","sha256")}and entry.size==e["bytes"],"complete member pin");need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob"],"member Git identity");write(rel(O,entry.name),b)
need(sum(e["bytes"]for e in members.values())==c["bytes"],"archive byte total")
for path,expected in list(WATCHED.items()):read(Path(path),expected)
report=dict(status="PASS_COMPLETE_RETAINED_EVIDENCE_RESTORE",files=len(members),bytes=c["bytes"],source_manifest=pin(members_raw),archive=pin(compressed),all_original_member_bytes_verified=True,generated_products_rebuilt_by_public_entry=True,exclusions_record="metadata/excluded-generated-products.json",native_executed=False)
write(O/"RESTORE_REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(report),flush=True)
