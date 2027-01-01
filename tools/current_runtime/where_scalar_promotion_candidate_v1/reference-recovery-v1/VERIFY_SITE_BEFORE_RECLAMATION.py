#!/usr/bin/env python3
"""Verify every installed file before authorized reclamation; this phase performs no deletion."""
import hashlib,json,os,stat,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent;SITE=ROOT/"site"
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(p):
 s=p.stat();return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def fp(p):
 a=ident(p);h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 assert ident(p)==a
 return {"bytes":n,"sha256":h.hexdigest(),"identity":a,"allocated_bytes":p.stat().st_blocks*512}
started=time.monotonic();assert SITE.resolve()==Path("/tmp/heptatorch-shared-torch-recovery-v1/site") and SITE.is_dir() and not SITE.is_symlink()
manifest=(ROOT/"INSTALLED_SITE_MANIFEST.json").read_bytes();assert pin(manifest)=={"bytes":2611252,"sha256":"45d75916f77b987353041091948b1c729e09b9ffbd2ec671543a8edc3a202df3"};expected=json.loads(manifest)
closure=(ROOT/"REINSTALLATION_AND_CONSUMER_CLOSURE.json").read_bytes();assert pin(closure)=={"bytes":10765,"sha256":"39cca94ecb653400d43f84654d7d32242bff09106492a902b5c1295bab92feba"}
assert len(json.loads(closure)["wheels"])==10 and json.loads(closure)["status"]=="PASS10_EXACT_REMOTE_WHEEL_URLS_AND_FIXED_HIA_NO_SITE_CONSUMERS"
actual={}
for p in sorted(SITE.rglob("*")):
 assert not p.is_symlink(),str(p)
 if p.is_file():actual[p.relative_to(SITE).as_posix()]=p
assert set(actual)==set(expected["all_files"]) and len(actual)==15566
verified={}
for name,p in actual.items():
 observed=fp(p);assert {"bytes":observed["bytes"],"sha256":observed["sha256"]}==expected["all_files"][name],name;verified[name]=observed
assert sum(x["bytes"] for x in verified.values())==795770976
report={"schema":"heptatorch.exact-site-predeletion-full-verification.v1","status":"PASS_ALL15566_ORIGINAL_INSTALLED_FILES_BEFORE_AUTHORIZED_REMOVAL","site":str(SITE),"site_identity":ident(SITE),"manifest":pin(manifest),"reinstallation_and_no_site_consumer_closure":pin(closure),"verified_files":verified,"file_count":len(verified),"file_bytes":sum(x["bytes"] for x in verified.values()),"allocated_file_bytes":sum(x["allocated_bytes"] for x in verified.values()),"site_deleted":False,"models_executed":False,"wall_seconds":time.monotonic()-started,"program":pin(Path(__file__).read_bytes())}
raw=enc(report);(ROOT/"SITE_PREDELETION_COMPLETE_VERIFICATION.json").write_bytes(raw);print(json.dumps({"status":report["status"],"report":pin(raw),"files":len(verified),"file_bytes":report["file_bytes"],"allocated_file_bytes":report["allocated_file_bytes"],"wall_seconds":report["wall_seconds"]}),flush=True)
