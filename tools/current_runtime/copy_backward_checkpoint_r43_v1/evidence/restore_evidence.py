#!/usr/bin/env python3
"""Restore a complete pinned evidence archive; this grants no native qualification."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).absolute().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def clean(p):
 need(p.is_absolute()and".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def relative(root,n):
 p=PurePosixPath(n);need(isinstance(n,str)and n and not p.is_absolute()and str(p)==n and".."not in p.parts and"\\"not in n,"canonical member");return clean(root/n)
def read(p,e):
 clean(p);s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary one-link file");b=p.read_bytes();t=p.stat()
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(s,k)==getattr(t,k)for k in fields)and pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input identity");return b
def stream(v):
 blocks=[]
 for part in v["parts"]:
  b=read(relative(HERE,part["path"]),part);need(b.endswith(b"\n")and b"\n"not in b[:-1],"canonical base64");blocks.append(b[:-1])
 compressed=base64.b64decode(b"".join(blocks),validate=True);need(pin(compressed)==v["compressed"],"compressed stream pin")
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=d.decompress(compressed,max_length=v["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and pin(raw)==v["decoded"],"one pinned complete stream");return raw
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--inputs-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 index_raw=(HERE/"EVIDENCE.json").read_bytes();need(hashlib.sha256(index_raw).hexdigest()==a.inputs_sha256,"evidence index pin");index=json.loads(index_raw);need(index["schema"]=="heptatorch.complete-evidence-archive.r43.v1","schema")
 output=clean(a.output.absolute());need(not output.exists()and output!=HERE and HERE not in output.parents and output not in HERE.parents,"new separate output");output.mkdir(parents=True,mode=0o700)
 members=json.loads(stream(index["members"]));need(len(members)==index["files"],"complete member count");raw=stream(index["archive"]);restored={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
  rows=archive.getmembers();need([r.name for r in rows]==sorted(members),"exact sorted archive membership")
  for r in rows:
   e=members[r.name];need(r.isfile()and r.size==e["bytes"]and r.mode==e["mode"]and r.uid==r.gid==0 and r.mtime==0 and r.uname==r.gname==""and set(r.pax_headers)<=set(["path"]),"ordinary deterministic archive member")
   b=archive.extractfile(r).read();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole member pin")
   dest=relative(output,r.name);dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
   with os.fdopen(os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,e["mode"]),"wb")as f:need(f.write(b)==len(b),"short write")
   os.chmod(dest,e["mode"]);need(read(dest,e)==b,"whole restored readback");restored[r.name]=pin(b)
 need(sorted(x.relative_to(output).as_posix()for x in output.rglob("*")if x.is_file())==sorted(members),"restored complete membership")
 need(sum(r["bytes"]for r in restored.values())==index["bytes"],"restored complete bytes")
 print(json.dumps({"status":"PASS_ALL_EVIDENCE_MEMBERS_RESTORED","files":len(members),"bytes":index["bytes"],"native_executed":False,"runtime_qualified":False,"evidence_inputs":{"bytes":len(index_raw),"sha256":a.inputs_sha256},"output":str(output)},sort_keys=True),flush=True)
if __name__=="__main__":main()
