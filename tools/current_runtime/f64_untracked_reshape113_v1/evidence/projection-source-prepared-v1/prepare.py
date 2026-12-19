#!/usr/bin/env python3
"""Bind the one complete reshape113 delta to the unchanged original projection/capacity producers."""
from pathlib import Path
import argparse,copy,hashlib,json,os,re,stat,sys
PARENT=dict(bytes=12564779,sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")
SOURCE=dict(bytes=12565953,sha256="fb41d01e61a7b513afccb5dcae34b9957e5bb4055aa9c7af83e213468a0f1a4f")
PROOF=dict(bytes=260202,sha256="03dd1e55825350c5c3f90d36e40af46dc95a8543534e667021b773eeb0fc04a2")
ORIGINAL_PROJECTION=dict(bytes=11416416,sha256="640663eeba7134096daf50e620e2367bbc0251678c4f81d22cab8714d4430b7e")
ADAPTER_LOCK=dict(bytes=2889,sha256="7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede")
BASIS=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis")
SOURCE_ROOT=Path("/tmp/HeptaTorch-f64-untracked-reshape113-source-H-v1/actual/source")
OLD_SOURCE=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source/aggregate.hepta")
OLD_PROJECT=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-native-H-v1/native/build/reachable/aggregate.hepta")
ADAPTER=Path("/tmp/HeptaTorch-original35-projection-retain800-H-v1/source-package")
CANONICAL=Path("/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository/tools/current_runtime/source/runtime.hepta")
COMPONENT=Path("/tmp/HeptaTorch-f64-untracked-reshape113-source-H-v1/package/component")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encode(x):return (json.dumps(x,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole new output readback")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated checked Python")
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={}
 def read(path,want=None,mode=0o644,physical=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,"whole ordinary fixed input")
  raw=path.read_bytes();need(ident(s)==ident(path.lstat())and len(raw)==s.st_size,"whole stable input")
  if want is not None:need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"whole fixed identity "+str(path))
  if physical is not None:need(ident(s)==physical,"same physical whole source-gate input")
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,"unchanged physical source input")
  ledger[key]=row;return raw
 proof=json.loads(read(SOURCE_ROOT/"source-admission.json",PROOF))
 need(proof["status"]=="PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE"and proof["source"]==SOURCE and proof["parent"]==PARENT and proof["functions"]==3836 and proof["unchanged_functions"]==3835 and proof["whole_parent_source_inverse"],"complete new source gate")
 for path,row in proof["inputs"].items():read(Path(path),row,row["mode"],row["physical"])
 need(proof["source_checks"]==dict(calls=42824,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3836,highest_ssa_slot=1504)and proof["parent_source_checks"]["calls"]==42822,"entire source checks and exactly two calls")
 read(SOURCE_ROOT/"parent-admission.json",proof["parent_original_admission"]);read(SOURCE_ROOT/"grafted/graft-report.json",proof["graft_report"])
 current=read(SOURCE_ROOT/"grafted/aggregate.hepta",SOURCE);parent=read(OLD_SOURCE,PARENT);original=read(OLD_PROJECT,ORIGINAL_PROJECTION)
 old=read(COMPONENT/"before-to_command.hepta",dict(bytes=2740,sha256="58abe2d4cae82373fa968a25e6a82f52b0c4e8700f47b967a0bc5209b08bd2f4"))
 new=read(COMPONENT/"to_command.hepta",dict(bytes=3914,sha256="027946daa80541c19f167a5d47a2daeed718277564bc35404d9a7b4c9e4440dd"))
 need(parent.count(old)==current.count(new)==original.count(old)==1 and parent.replace(old,new,1)==current and current.replace(new,old,1)==parent,"entire new source and whole target inverse")
 expected_original=original.replace(old,new,1);need(expected_original.replace(new,old,1)==original,"entire original projection one-body inverse")
 old_lock=read(ADAPTER/"source-lock.json",ADAPTER_LOCK);lock=json.loads(old_lock)
 need(not any(p.is_symlink()for p in ADAPTER.rglob("*"))and{p.relative_to(ADAPTER).as_posix()for p in ADAPTER.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(lock["files"])==13,"whole original14 projection source closure")
 files={r["path"]:read(ADAPTER/r["path"],r)for r in lock["files"]};files["source-lock.json"]=old_lock
 policy_raw=files["policy.json"];policy=json.loads(policy_raw);need(encode(policy)==policy_raw,"entire original policy encoding")
 need({k:policy["source"][k]for k in("bytes","sha256")}==PARENT and{k:policy["original_projection"][k]for k in("bytes","sha256")}==ORIGINAL_PROJECTION,"actual original policy identities")
 derived=copy.deepcopy(policy);derived["source"].update(SOURCE);derived["original_projection"].update(pin(expected_original))
 changed=[k for k in policy if policy[k]!=derived[k]];need(changed==["source","original_projection"],"only actual full-source and whole projection input identities")
 derived_raw=encode(derived);policy_edits=[];rebuilt=policy_raw
 for name in changed:
  before=json.dumps(policy[name],indent=2).replace("\n","\n  ").encode();after=json.dumps(derived[name],indent=2).replace("\n","\n  ").encode()
  need(rebuilt.count(before)==1,"unique whole policy object");rebuilt=rebuilt.replace(before,after,1);policy_edits.append(dict(before=before.decode(),after=after.decode(),count=1))
 need(rebuilt==derived_raw,"complete policy forward")
 for e in reversed(policy_edits):rebuilt=rebuilt.replace(e["after"].encode(),e["before"].encode(),1)
 need(rebuilt==policy_raw,"complete policy reverse")
 new_lock=copy.deepcopy(lock)
 matches=[r for r in new_lock["files"]if r["path"]=="policy.json"];need(len(matches)==1,"one policy input row");matches[0].update(pin(derived_raw))
 new_lock_raw=encode(new_lock);need(encode(lock)==old_lock,"entire original lock encoding")
 restored=copy.deepcopy(new_lock)
 for row in restored["files"]:
  if row["path"]=="policy.json":row.update(pin(policy_raw))
 need(encode(restored)==old_lock,"entire source lock inverse")
 target=out/"projection-package";target.mkdir()
 for name,raw in files.items():save(target/name,derived_raw if name=="policy.json"else new_lock_raw if name=="source-lock.json"else raw)
 need({p.name for p in target.iterdir()}==set(files),"complete derived14 source closure")
 for name,raw in files.items():
  expected=derived_raw if name=="policy.json"else new_lock_raw if name=="source-lock.json"else raw
  need(read(target/name)==expected,"entire unchanged projection/checker body")
 report=dict(schema="heptatorch.f64.reshape113.projection-policy-whole-inverse.v1",status="PASS_POLICY_FULL_SOURCE_AND_PROJECTION_INVERSES_ONLY",source=SOURCE,parent=PARENT,source_proof=PROOF,original_projection=ORIGINAL_PROJECTION,expected_successor_original_projection=pin(expected_original),original_adapter_lock=ADAPTER_LOCK,derived_adapter_lock=pin(new_lock_raw),whole_policy_inverse=dict(original=pin(policy_raw),derived=pin(derived_raw),changes=policy_edits),whole_lock_inverse=dict(original=pin(old_lock),derived=pin(new_lock_raw),only_changed_row="policy.json"),unchanged_12_files=[dict(path=n,**pin(raw))for n,raw in files.items()if n not in("policy.json","source-lock.json")],all_original_budgets_unchanged=derived["budgets"]==policy["budgets"],capacity_preflight_pending=True,native_executed=False,Torch_executed=False,inputs=ledger)
 for path,row in list(ledger.items()):read(Path(path),row,row["mode"],row["physical"])
 save(out/"adaptation.json",encode(report))
 argv=[sys.executable,"-I","-S","-B",str(target/"run_supervised.py"),"--source",str(SOURCE_ROOT/"grafted/aggregate.hepta"),"--basis",str(BASIS),"--canonical-source",str(CANONICAL),"--expected-source-lock-sha256",pin(new_lock_raw)["sha256"],"--output",str(out/"actual-preflight")]
 save(out/"original-supervisor-request.json",encode(dict(argv=argv,outer_timeout_seconds=3600,original_phase_seconds=1200)))
 print(json.dumps({k:report[k]for k in("status","source","expected_successor_original_projection","derived_adapter_lock")},sort_keys=True),flush=True);os.execv(sys.executable,argv)
if __name__=="__main__":main()
