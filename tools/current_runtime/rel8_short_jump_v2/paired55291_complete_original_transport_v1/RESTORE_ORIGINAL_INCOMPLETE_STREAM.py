#!/usr/bin/env python3
"""Restore only the complete bytes of the original incomplete gzip. No decoding or execution."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
INDEX_PIN={"bytes":71746,"sha256":"6e85034a5c6cfd48942e31635c94e2b774886c1c2f8da6a4f5c57aaf50e97375","git_blob_sha":"d4ff63b4daa6d189d053c04811e591a65d0612aa"}
def need(v,m):
 if not v:raise ValueError(m)
def pairs(xs):
 d={}
 for k,v in xs:need(k not in d,"duplicate JSON member");d[k]=v
 return d
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def stable(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular original transport")
 return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def read(p,want):
 st=stable(p)
 with p.open("rb")as f:
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==st,"same opened transport")
  b=f.read()
 need(stable(p)==st and pin(b)==want,"whole pinned transport and stable EOF")
 return b
def main():
 a=argparse.ArgumentParser();a.add_argument("--transport",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(15)
 start,cpu=time.monotonic(),time.process_time();r=x.transport.resolve();out=x.output.resolve();need(not out.exists(),"new restoration identity");out.mkdir(parents=True)
 manifest=json.loads(read(r/"INDEX.json",INDEX_PIN),object_pairs_hook=pairs)
 need(manifest["schema"]=="heptatorch.paired55291.incomplete-original-compressed-stream-transport.v1"and len(manifest["parts"])==188,"exact original188")
 need(all(manifest[k]is False for k in("gzip_EOF_verified","gzip_CRC_verified","gzip_ISIZE_verified","proof_semantic_qualification")),"incomplete proof boundary")
 total=36864361;sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(total).encode()+b"\0");n=0
 dest=out/"COMPLETE_INSTRUCTION_RELATION.jsonl.gz"
 with dest.open("xb")as w:
  for i,row in enumerate(manifest["parts"]):
   need(row["index"]==i and row["name"]==f"parts/{i:04d}.json"and row["offset"]==i*196608,"complete ordered nonoverlapping parts")
   raw=read(r/row["name"],{"bytes":row["bytes"],"sha256":row["sha256"],"git_blob_sha":row["sha"]})
   j=json.loads(raw,object_pairs_hook=pairs)
   need(j["schema"]=="heptatorch.original-incomplete-gzip.raw-part.v1"and j["encoding"]=="base64"and j["index"]==i and j["offset"]==n and j["total_parts"]==188,"original raw part roles")
   need(j["original_physical"]==manifest["original_physical"]and j["gzip_EOF_verified"]is False and j["original_total_bytes"]==total and j["original_sha256"]==manifest["original_sha256"],"original identity and failure boundary")
   b=base64.b64decode(j["content"],validate=True);need(base64.b64encode(b).decode()==j["content"],"canonical base64")
   need(len(b)==min(196608,total-n)==j["bytes"]==row["content_bytes"]and hashlib.sha256(b).hexdigest()==j["sha256"]==row["content_sha256"],"exact complete chunk")
   need(w.write(b)==len(b),"whole original byte write");sha.update(b);git.update(b);n+=len(b)
 need(n==total and sha.hexdigest()==manifest["original_sha256"]and git.hexdigest()==manifest["original_git_blob_sha"],"entire original incomplete compressed identity")
 actual=hashlib.sha256()
 with dest.open("rb")as f:
  while b:=f.read(65536):actual.update(b)
 need(actual.hexdigest()==sha.hexdigest(),"independent complete written file readback")
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<=15,"original readonly restore budget")
 report={"status":"PASS_EXACT_ORIGINAL_INCOMPLETE_STREAM_BYTES_ONLY","bytes":n,"sha256":sha.hexdigest(),"git_blob_sha":git.hexdigest(),"parts":188,"new_physical_identity":{k:str(getattr(dest.stat(),k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")},"original_physical_identity_inherited":False,"gzip_EOF_verified":False,"gzip_CRC_verified":False,"gzip_ISIZE_verified":False,"model_or_native_executed":False,"original_paired_session_retried":False,"CPU_seconds":used,"elapsed_seconds":elapsed}
 (out/"RESTORE_REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
