#!/usr/bin/env python3
"""Complete original artifact member-byte custody; no native execution."""
import argparse,base64,hashlib,json,lzma,resource,struct,time,zipfile
from pathlib import Path
MAGIC=b"HTCAP001";CHUNK=524288
ZIP=(73749709,"aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd")
MANIFEST=(4082184,"5dc645d34732c4dd7baed4aeb1c030ee0ef01433dbb2ed75ecdf0e84ce548723")
def need(v,m):
 if not v:raise AssertionError(m)
def enc(x):return (json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fp(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  for b in iter(lambda:f.read(CHUNK),b""):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def fixed(p,e):
 r=fp(p);need((r["bytes"],r["sha256"])==e,"fixed input "+str(p));return r
def write(p,b):
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only readback")
def unique(M):
 u={}
 for n,r in M["members"].items():
  need(n and not n.startswith("/") and ".." not in n.split("/"),"safe original member")
  k=(r["sha256"],r["bytes"]);v=u.setdefault(k,{x:r[x] for x in ("bytes","sha256","git_blob_sha1")}|dict(representative=n,aliases=0))
  need(v["git_blob_sha1"]==r["git_blob_sha1"],"same content identity");v["aliases"]+=1
 return [u[k] for k in sorted(u)]
def pack(a):
 t=time.monotonic();zpath=Path(a.zip);mpath=Path(a.manifest);out=Path(a.output)
 fixed(zpath,ZIP);fixed(mpath,MANIFEST);mr=mpath.read_bytes();M=json.loads(mr);U=unique(M)
 need(not out.exists(),"fresh output directory");out.mkdir();(out/"parts").mkdir()
 c=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3)
 ph=hashlib.sha256();pn=0;payload=out/"COMPLETE_MEMBER_BYTES.xz"
 with payload.open("xb") as f,zipfile.ZipFile(zpath) as z:
  need(set(z.namelist())==set(M["members"])|set(M["directories"]),"complete ZIP membership")
  def emit(b):
   nonlocal pn
   ph.update(b);pn+=len(b);f.write(c.compress(b))
  emit(MAGIC+struct.pack("<Q",len(U)))
  for r in U:
   r["offset"]=pn;emit(struct.pack("<Q",r["bytes"])+bytes.fromhex(r["sha256"]))
   h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(r["bytes"]).encode()+b"\0");n=0
   with z.open(r["representative"]) as m:
    for b in iter(lambda:m.read(CHUNK),b""):n+=len(b);h.update(b);g.update(b);emit(b)
   need(n==r["bytes"] and h.hexdigest()==r["sha256"] and g.hexdigest()==r["git_blob_sha1"],"whole source content identity")
  f.write(c.flush())
 fixed(zpath,ZIP);fixed(mpath,MANIFEST);pp=fp(payload);parts=[];offset=0
 with payload.open("rb") as f:
  while True:
   b=f.read(CHUNK)
   if not b:break
   name="parts/part-%04d.json"%len(parts);E=dict(schema="complete-member-part.v1",index=len(parts),offset=offset,payload=pp,chunk=pin(b),data_base64=base64.b64encode(b).decode())
   raw=enc(E);write(out/name,raw);parts.append(dict(name=name,**pin(raw),offset=offset,chunk=pin(b)));offset+=len(b)
 need(offset==pp["bytes"],"all compressed bytes")
 I=dict(schema="complete-member-custody.v1",artifact=M["artifact"],original_zip=M["zip"],manifest=pin(mr),files=len(M["members"]),decoded_member_bytes=M["decoded_bytes"],unique_count=len(U),unique_member_bytes=sum(r["bytes"] for r in U),container=dict(bytes=pn,sha256=ph.hexdigest(),format="HTCAP001 + u64 count; sorted records u64 length + raw32 SHA256 + exact bytes"),payload=pp,compression="single XZ CRC64, preset3",parts=parts,unique_members=U,note="Lossless original member bytes. Original ZIP representation separately fixed, not reconstructed.")
 write(out/"COMPLETE_ZIP_READBACK.json",mr);write(out/"TRANSPORT.json",enc(I))
 print(json.dumps(dict(status="PASS_PACK",files=I["files"],unique=len(U),parts=len(parts),payload=pp,container=I["container"],elapsed_seconds=time.monotonic()-t)))
def verify(a):
 t=time.monotonic();root=Path(a.root);I=json.loads((root/"TRANSPORT.json").read_bytes());mr=(root/"COMPLETE_ZIP_READBACK.json").read_bytes();need(pin(mr)==I["manifest"],"original manifest");M=json.loads(mr);U=unique(M)
 need([{k:v for k,v in r.items() if k!="offset"} for r in I["unique_members"]]==U,"all unique records and aliases")
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=128<<20);ph=hashlib.sha256();pn=0;dh=hashlib.sha256();dn=0;buf=bytearray();idx=-1;remain=None;h=g=None;pos=16
 def feed(b):
  nonlocal dn,idx,remain,h,g,pos
  dh.update(b);dn+=len(b);buf.extend(b);need(dn<=I["container"]["bytes"],"strict decoded bound")
  if idx==-1:
   if len(buf)<16:return
   need(bytes(buf[:8])==MAGIC and struct.unpack("<Q",buf[8:16])[0]==len(U),"container header");del buf[:16];idx=0
  while idx<len(U):
   r=U[idx]
   if remain is None:
    if len(buf)<40:return
    need(struct.unpack("<Q",buf[:8])[0]==r["bytes"] and bytes(buf[8:40]).hex()==r["sha256"] and I["unique_members"][idx]["offset"]==pos,"exact record order")
    del buf[:40];remain=r["bytes"];h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(remain).encode()+b"\0")
   n=min(len(buf),remain)
   if n:h.update(buf[:n]);g.update(buf[:n]);del buf[:n];remain-=n
   if remain:return
   need(h.hexdigest()==r["sha256"] and g.hexdigest()==r["git_blob_sha1"],"decoded original whole member")
   pos+=40+r["bytes"];idx+=1;remain=None
  need(not buf,"no decoded trailing data")
 for number,r in enumerate(I["parts"]):
  raw=(root/r["name"]).read_bytes();need(pin(raw)=={k:r[k] for k in ("bytes","sha256","git_blob_sha1")},"whole part")
  E=json.loads(raw);b=base64.b64decode(E["data_base64"],validate=True)
  need(base64.b64encode(b).decode()==E["data_base64"],"canonical base64")
  need(E["schema"]=="complete-member-part.v1" and E["index"]==number and E["offset"]==pn==r["offset"] and E["payload"]==I["payload"] and pin(b)==E["chunk"]==r["chunk"],"contiguous exact envelope")
  ph.update(b);pn+=len(b);need(not d.eof,"no following compressed stream")
  feed(d.decompress(b,max_length=CHUNK))
  while not d.needs_input and not d.eof:feed(d.decompress(b"",max_length=CHUNK))
  need(not d.unused_data,"no compressed trailing data")
 need(d.eof and not d.unused_data and d.check==lzma.CHECK_CRC64,"one complete CRC64 XZ stream")
 need(pn==I["payload"]["bytes"] and ph.hexdigest()==I["payload"]["sha256"],"complete compressed hash")
 need(dn==I["container"]["bytes"] and dh.hexdigest()==I["container"]["sha256"] and idx==len(U) and remain is None and not buf,"complete decoded hash and records")
 need(len(U)==I["unique_count"] and sum(r["bytes"] for r in U)==I["unique_member_bytes"],"all unique bytes")
 need(sum(r["aliases"] for r in U)==len(M["members"])==I["files"] and sum(r["bytes"]*r["aliases"] for r in U)==M["decoded_bytes"]==I["decoded_member_bytes"],"all original member bytes")
 R=dict(schema="complete-member-verify.v1",status="PASS_ALL_ORIGINAL_MEMBERS_LOSSLESS",artifact=I["artifact"],original_zip=I["original_zip"],files=I["files"],decoded_member_bytes=I["decoded_member_bytes"],unique_count=len(U),unique_member_bytes=I["unique_member_bytes"],payload=I["payload"],container=I["container"],parts=len(I["parts"]),all_SHA256_and_GitSHA1=True,single_XZ_CRC64_and_EOF=True,max_decode_chunk=CHUNK,no_native_or_model_process=True,elapsed_seconds=time.monotonic()-t)
 write(Path(a.report),enc(R));print(json.dumps(R,sort_keys=True))
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="command",required=True)
 a=s.add_parser("pack");a.add_argument("--zip",required=True);a.add_argument("--manifest",required=True);a.add_argument("--output",required=True)
 a=s.add_parser("verify");a.add_argument("--root",required=True);a.add_argument("--report",required=True)
 a=p.parse_args();resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));(pack if a.command=="pack" else verify)(a)
if __name__=="__main__":main()
