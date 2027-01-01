#!/usr/bin/env python3
"""Recover only the already observed, immutable 28-case reference capsule."""
import argparse,base64,hashlib,io,json,os,pathlib,resource,signal,time,zipfile
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"entire recovered output")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=pathlib.Path,required=True);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 begun=time.monotonic();src=a.root/"frozen-reference";dst=a.root/"reference";need(not dst.exists(),"new reference entity directory")
 indexraw=(src/"INDEX.json").read_bytes();need(pin(indexraw)==dict(bytes=30257,sha256="094f2af98f4a7b97db263390f02a973d27f0f189637df2a59e8be58e79f9b6b9",git_blob_sha="af68a9b95754be1b1a66652cbef2bfd72c5d852f"),"whole fixed reference index")
 idx=json.loads(indexraw);parts=[];offset=0
 for r in idx["parts"]:
  raw=(src/r["path"]).read_bytes();need(pin(raw)=={k:r[k] for k in ("bytes","sha256","git_blob_sha")},"whole original transport")
  q=json.loads(raw);body=base64.b64decode(q["content_base64"],validate=True);need(q["offset"]==offset and pin(body)==q["chunk"] and q["whole_ZIP"]==idx["ZIP"],"part offset/chunk/whole")
  parts.append(body);offset+=len(body)
 whole=b"".join(parts);need(pin(whole)==idx["ZIP"] and len(whole)==94313,"whole reference ZIP")
 census=[]
 with zipfile.ZipFile(io.BytesIO(whole)) as z:
  names=z.namelist();need(len(names)==37 and names==[r["path"] for r in idx["members"]] and len(set(names))==37,"complete37 names")
  for r in idx["members"]:
   rel=pathlib.PurePosixPath(r["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"safe complete original member")
   b=z.read(r["path"]);need(pin(b)=={k:r[k] for k in ("bytes","sha256","git_blob_sha")} and z.getinfo(r["path"]).CRC==r["zip_crc32"],"full member CRC/SHA/Git/EOF")
   put(dst/r["path"],b);census.append(dict(path=r["path"],**pin(b)))
 put(dst/"COMPLETE_ORIGINAL.zip",whole)
 report=dict(schema="heptatorch.rankn-sgd.fixed28-reference-byte-recovery.v1",status="PASS_COMPLETE37_REFERENCE_CONTENT_ONLY",index=pin(indexraw),ZIP=pin(whole),members=census,old_physical_identity_recovered=False,Torch_rerun=False,native_executed=False,elapsed_seconds=time.monotonic()-begun)
 put(dst/"RECOVERY_REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(enc(report)),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()
