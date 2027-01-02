import sys
sys.argv=["RESTORE_AND_REPLAY_COMPLETE113.v1.py","--carrier","/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/postbackward-complete-proof-carrier-v1","--output","/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/postbackward-complete-proof-replay-v1"]
#!/usr/bin/env python3
"""Restore complete source proofs and independently replay both complete113 transformations."""
import argparse,base64,hashlib,json,re,resource,signal,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,w=None):
 s=p.stat();assert p.is_file()and not p.is_symlink()and s.st_nlink==1;b=p.read_bytes();assert p.stat()==s
 if w:assert all(pin(b)[k]==v for k,v in w.items()if k in pin(b))
 return b
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def bodies(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",raw,re.M))
 return{m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))]for i,m in enumerate(ms)}
def main():
 import zlib
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--carrier",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();a.output.mkdir(exist_ok=False)
 ix=read(a.carrier/"INDEX.json",{"bytes":10378,"sha256":"3ef5ed4c536c33c55d7a7547cbdb1881141364c719f9922536325710f6e08853"});index=json.loads(ix);checks=[]
 for row in index["sources"]:
  parts=[];offset=0
  for n,p in enumerate(row["parts"]):
   assert p["serial"]==n and p["offset"]==offset
   b=read(a.carrier/Path(p["transport"]["path"]).name,p["transport"]);assert b.endswith(b"\n")
   decoded=base64.b64decode(b[:-1],validate=True);assert pin(decoded)==p["decoded"];offset+=len(decoded);parts.append(decoded)
  packed=b"".join(parts);assert pin(packed)==row["compressed"]
  z=zlib.decompressobj();raw=z.decompress(packed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==row["complete"]
  rel=json.loads(raw);parent=Path(rel["parent_package"]);candidate=Path(rel["candidate_package"]);rows=rel["all113"]
  assert len(rows)==113 and len({r["path"]for r in rows})==113
  old={r["path"]:read(parent/r["path"],r["before"])for r in rows};rebuilt=dict(old)
  assert {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(old)
  assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(old)
  runtime="source82/tools/current_runtime/source/runtime.hepta";rt=old[runtime]
  for c in rel["runtime"]["changes"]:
   before=c["before"].encode();after=c["after"].encode();assert pin(before)==c["before_pin"]and pin(after)==c["after_pin"]
   assert rt.count(before)==1 and before.splitlines()[0]==after.splitlines()[0]
   assert after.replace(c["blocks"].encode(),b"").replace(c["after_line"].encode(),c["before_line"].encode())==before
   rt=rt.replace(before,after,1)
  assert pin(rt)==rel["runtime"]["after"];rebuilt[runtime]=rt
  for u in rel["units"]:
   assert old[u["path"]]==u["before"].encode()and pin(u["before"].encode())==u["before_pin"]
   after=u["after"].encode();undo=after
   for ext in u["new_externals"]:assert undo.count(ext.encode())==1;undo=undo.replace(ext.encode(),b"",1)
   for c in reversed(rel["runtime"]["changes"]):
    if c["after"].encode()in undo:undo=undo.replace(c["after"].encode(),c["before"].encode(),1)
   assert undo==old[u["path"]]and pin(after)==u["after_pin"];rebuilt[u["path"]]=after
  for m in rel["metadata"]:
   assert old[m["path"]]==m["before"].encode()and pin(m["before"].encode())==m["before_pin"]
   rebuilt[m["path"]]=m["after"].encode();assert pin(rebuilt[m["path"]])==m["after_pin"]
  protected=rel.get("protected_dc48_bridge_and_4a_contiguous_complete_bodies",[])
  of=bodies(old[runtime]);nf=bodies(rt)
  for p in protected:assert p["before"]==p["after"]and of[p["name"]]==nf[p["name"]]==p["before"].encode()and pin(of[p["name"]])==p["before_pin"]==p["after_pin"]
  ef=rel["entry"];eb=ef["before"].encode();ea=ef["after"].encode()
  assert read(parent.parent/"ENTRY.py",ef["before_pin"])==eb and read(candidate.parent/"ENTRY.py",ef["after_pin"])==ea
  oldline=re.search(rb"^EXPECTED_PROFILE = [^\n]*\n",eb,re.M).group();newline=re.search(rb"^EXPECTED_PROFILE = [^\n]*\n",ea,re.M).group()
  assert ea.replace(newline,oldline,1)==eb
  for r in rows:
   assert pin(rebuilt[r["path"]])==r["after"]and read(candidate/r["path"],r["after"])==rebuilt[r["path"]]
   assert (old[r["path"]]==rebuilt[r["path"]])is r["unchanged"]
  assert all(read(parent/k)==v for k,v in old.items())
  assert old["tools/current_runtime/build.py"]==rebuilt["tools/current_runtime/build.py"]
  assert json.loads(old["PROFILE.json"])["original14_limits"]==json.loads(rebuilt["PROFILE.json"])["original14_limits"]
  put(a.output/(row["label"]+"-COMPLETE_SOURCE_INVERSE.json"),raw)
  checks.append(dict(label=row["label"],complete_proof=pin(raw),all113_forward_and_actual_readback_equal=True,all113_parent_after_equal=True,all64_original_source_files_bound=True,protected_bodies=len(protected),entry_profile_pin_only_inverse=True,changed_paths=[r["path"]for r in rows if not r["unchanged"]]))
 report=dict(schema="heptatorch.lowp-contiguous.complete-source-proof-independent-replay.v1",status="PASS_TWO_COMPLETE113_FORWARD_AND_REVERSE_SOURCE_RELATIONS",proofs=checks,original_index=pin(ix),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,limits=dict(CPU_seconds=10,wall_seconds=15,address_space_bytes=268435456),native_or_HIA_VM_execution=False)
 assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15
 b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put(a.output/"REPORT.json",b);print(json.dumps(dict(status=report["status"],report=pin(b),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],checks=checks)))
if __name__=="__main__":main()
