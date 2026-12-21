#!/usr/bin/env python3
"""Recover the complete saved first-public-reader corpus from pinned references."""
import argparse,base64,hashlib,json,lzma,shutil,stat,tarfile
from pathlib import Path,PurePosixPath
ARCHIVE="526478db809390b851481319e1feebb18336fd90c53ed96b3d94be1e77553b36"
MANIFEST="66ac450f785c087c3f1de69bb41c06aa7060627635c999bebd59e7b618550155"
BASE="f93315515f8fa53f491769191ee77ca287b8a7be32bace7842bb6c9232ddf5bf"
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(p):
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return n,h.hexdigest()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--recovery",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--restore-all",action="store_true");a=ap.parse_args();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);P=Path(__file__).resolve().parent;B=a.recovery.resolve(strict=True)
 bmraw=(B/"manifest.json").read_bytes();req(sha(bmraw)==BASE,"fixed complete base manifest");bm=json.loads(bmraw);baseexpected={r["original"]:r for r in bm["files"]};br={r["original"]:r for r in json.loads((B/"restored-input-map.json").read_bytes())["files"]};req(set(br)==set(baseexpected),"complete base paths")
 for path,r in br.items():
  e=baseexpected[path];req((r["bytes"],r["sha256"],r["mode"])==(e["bytes"],e["sha256"],e["mode"])and Path(r["restored"]).resolve(strict=True).is_relative_to(B),"complete base content mapping")
 idx=json.loads((P/"recorded-replay-index.json").read_bytes());req(idx["archive"]["sha256"]==ARCHIVE and idx["manifest"]["sha256"]==MANIFEST,"fixed saved replay")
 A=O/"records.tar.xz";hh=hashlib.sha256();off=0
 with A.open("xb")as out:
  for r in idx["parts"]:
   q=PurePosixPath(r["path"]);req(q.parts[0]=="replay-transport"and len(q.parts)==2 and str(q)==r["path"],"part path");b=(P/r["path"]).read_bytes()
   req(len(b)==r["bytes"]and sha(b)==r["sha256"]and b.endswith(b"\n"),"whole encoded replay part");raw=base64.b64decode(b[:-1],validate=True);req(base64.b64encode(raw)+b"\n"==b and len(raw)==r["decoded_bytes"]and sha(raw)==r["decoded_sha256"]and r["offset"]==off,"decoded replay part")
   out.write(raw);hh.update(raw);off+=len(raw)
 req(off==idx["archive"]["bytes"]and hh.hexdigest()==ARCHIVE,"whole replay archive")
 seen=set();m=None;payload={};(O/"blobs").mkdir()
 with lzma.open(A,"rb")as z:
  with tarfile.open(fileobj=z,mode="r|")as tar:
   for member in tar:
    req(member.isfile()and member.name not in seen and member.mode==0o600,"regular unique replay member");seen.add(member.name);f=tar.extractfile(member)
    if member.name=="manifest.json":
     req(m is None,"one manifest");b=f.read();req(len(b)==idx["manifest"]["bytes"]and sha(b)==MANIFEST,"whole saved replay manifest");m=json.loads(b);(O/"manifest.json").write_bytes(b);payload={r["sha256"]:r for r in m["payloads"]};continue
    req(m is not None and member.name.startswith("blobs/")and member.name[6:]in payload,"listed replay payload");h=member.name[6:];p=O/"blobs"/h
    with p.open("xb")as out:shutil.copyfileobj(f,out,1048576)
    req(whole(p)==(payload[h]["bytes"],h),"whole replay payload")
  req(z.read()==b"","complete replay EOF")
 req(m is not None and seen=={"manifest.json"}|{"blobs/"+h for h in payload},"all replay payloads")
 if a.restore_all:req(shutil.disk_usage(O).free>m["logical_bytes"]+20971520,"enough free output space")
 checked={};count=0;logical=0;restored=[]
 for r in m["files"]:
  q=PurePosixPath(r["path"]);req(not q.is_absolute()and".."not in q.parts and str(q)==r["path"],"safe replay name");ref=r["reference"]
  if ref["kind"]=="base":req(ref["original"]in br,"bound base original");p=Path(br[ref["original"]]["restored"]).resolve(strict=True)
  elif ref["kind"]=="transport_archive":p=B/"originals.tar.xz"
  elif ref["kind"]=="base_manifest":p=B/"manifest.json"
  else:req(ref["kind"]=="payload"and r["sha256"]in payload,"payload reference");p=O/"blobs"/r["sha256"]
  if str(p)not in checked:checked[str(p)]=whole(p)
  req(checked[str(p)]==(r["bytes"],r["sha256"])and 0<=r["mode"]<=0o777,"every logical replay byte and mode")
  if a.restore_all:
   t=O/"restored"/r["path"];t.parent.mkdir(parents=True,exist_ok=True);req(not t.exists(),"new replay identity");shutil.copyfile(p,t);t.chmod(r["mode"]);s=t.stat();req(whole(t)==(r["bytes"],r["sha256"])and stat.S_IMODE(s.st_mode)==r["mode"]and s.st_nlink==1,"restored whole replay");restored.append((s.st_dev,s.st_ino))
  count+=1;logical+=r["bytes"]
 req(count==idx["logical_files"]==m["logical_files"]==5752 and logical==idx["logical_bytes"]==m["logical_bytes"]==570771081,"complete logical replay population")
 req(not a.restore_all or len(set(restored))==count,"separate restored logical files")
 out={"status":"PASS_COMPLETE_SAVED_PUBLIC_REPLAY_CUSTODY","logical_files":count,"logical_bytes":logical,"payload_blobs":len(payload),"base_content_references_checked":True,"every_saved_replay_byte_recoverable":True,"old_physical_identity_transferred":False,"full_replay_copies_restored":a.restore_all,"native_executed":False,"compiler_executed":False,"torch_executed":False,"new_numerical_runner_execution":False,"source33_qualified":False,"original35_qualified":False,"strict_pair_qualified":False,"default_promoted":False}
 (O/"report.json").write_bytes(enc(out));print(json.dumps(out,sort_keys=True))
if __name__=="__main__":main()
