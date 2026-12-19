#!/usr/bin/env python3
"""Bind both complete3837 deltas and original-admit status proof to unchanged projection/capacity producers."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,os,re,stat,sys
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12564779,sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")
SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
ORIGINAL_SOURCE_PROOF=dict(bytes=267121,sha256="7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce")
ORIGINAL_PROJECTION=dict(bytes=11416416,sha256="640663eeba7134096daf50e620e2367bbc0251678c4f81d22cab8714d4430b7e")
ADAPTER_LOCK=dict(bytes=2889,sha256="7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede")
# Physical inputs are resolved from explicit command-line arguments.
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
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('basis','source-root','parent-source','parent-original-projection','adapter','canonical-source','component','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--source-proof-bytes',type=int,required=True);p.add_argument('--source-proof-sha256',required=True)
 a=p.parse_args();need(a.source_proof_bytes>0 and re.fullmatch('[0-9a-f]{64}',a.source_proof_sha256) is not None,'explicit complete actual source gate identity')
 BASIS=a.basis.resolve(strict=True);SOURCE_ROOT=a.source_root.resolve(strict=True);OLD_SOURCE=a.parent_source.resolve(strict=True);OLD_PROJECT=a.parent_original_projection.resolve(strict=True)
 ADAPTER=a.adapter.resolve(strict=True);CANONICAL=a.canonical_source.resolve(strict=True);COMPONENT=a.component.resolve(strict=True)
 PROOF=dict(bytes=a.source_proof_bytes,sha256=a.source_proof_sha256)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={}
 def read(path,want=None,mode=0o644,physical=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,"whole ordinary fixed input")
  raw=path.read_bytes();need(ident(s)==ident(path.lstat())and len(raw)==s.st_size,"whole stable input")
  if want is not None:need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"whole fixed identity "+str(path))
  if physical is not None:need(ident(s)==physical,"same physical whole source-gate input")
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,"unchanged physical source input")
  ledger[key]=row;return raw
 own_lock=json.loads(read(HERE/"source-lock.json"))
 need(len(own_lock["files"])==7 and not any(p.is_symlink()for p in HERE.rglob("*"))and{p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={r["path"]for r in own_lock["files"]}|{"source-lock.json"},"complete closed8 portable preparation source package")
 for row in own_lock["files"]:read(HERE/row["path"],row)
 portable_basis=read(HERE/'basis-current-prepare.py');portable_current=read(HERE/'prepare.py');portable_inverse=json.loads(read(HERE/'portable-prepare-inverse.json'))
 need(pin(portable_basis)==portable_inverse['original']and pin(portable_current)==portable_inverse['derived'],'whole portable preparation source identities')
 restored_portable=portable_current
 for edit in reversed(portable_inverse['changes']):
  before_text=edit['before'].encode();after_text=edit['after'].encode();need(restored_portable.count(after_text)==edit['count'],'whole portable preparation inverse count');restored_portable=restored_portable.replace(after_text,before_text)
 need(restored_portable==portable_basis,'whole complete original projection preparation restored')
 derivation=json.loads(read(HERE/"prepare-inverse.json"));basis_prepare=read(HERE/"basis-prepare-reshape113.py");actual_prepare=read(HERE/"basis-current-prepare.py");whole=basis_prepare
 need(pin(whole)==derivation["original"]and pin(actual_prepare)==derivation["derived"],"whole preparation source identities")
 for e in derivation["changes"]:
  x=e["before"].encode();y=e["after"].encode();need(whole.count(x)==e["count"],"complete preparation forward edit");whole=whole.replace(x,y)
 need(whole==actual_prepare,"complete preparation forward equal")
 for e in reversed(derivation["changes"]):
  x=e["before"].encode();y=e["after"].encode();need(whole.count(y)==e["count"],"complete preparation inverse edit");whole=whole.replace(y,x)
 need(whole==basis_prepare,"complete preparation reverse equal")
 proof=json.loads(read(SOURCE_ROOT/"source-admission.json",PROOF))
 need(proof["status"]=="PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE"and proof["source"]==SOURCE and proof["parent"]==PARENT and proof["functions"]==3837 and proof["unchanged_functions"]==3834 and proof["whole_parent_source_inverse"]and proof["whole_component_projections"],"complete new source gate")
 for path,row in proof["inputs"].items():read(Path(path),row,row["mode"],row["physical"])
 need(proof["source_checks"]==dict(calls=42849,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3837,highest_ssa_slot=1504)and proof["parent_source_checks"]["calls"]==42822,"entire source checks and exactly27 additional calls")
 read(SOURCE_ROOT/"parent-admission.json",proof["parent_original_admission"]);read(SOURCE_ROOT/"grafted/graft-report.json",proof["graft_report"])
 current=read(SOURCE_ROOT/"grafted/aggregate.hepta",SOURCE);parent=read(OLD_SOURCE,PARENT);original=read(OLD_PROJECT,ORIGINAL_PROJECTION)
 old=read(COMPONENT/"reshape/before-to_command.hepta",dict(bytes=2740,sha256="58abe2d4cae82373fa968a25e6a82f52b0c4e8700f47b967a0bc5209b08bd2f4"))
 new=read(COMPONENT/"reshape/to_command.hepta",dict(bytes=3914,sha256="027946daa80541c19f167a5d47a2daeed718277564bc35404d9a7b4c9e4440dd"))
 fill_old=read(COMPONENT/"fill/before-admit.hepta",dict(bytes=1697,sha256="a1e710184c5696a8d1d1b2655f332f1c210ce5e27c415a8d98bd1ec4755931eb"))
 fill_new=read(COMPONENT/"fill/admit.hepta",dict(bytes=3662,sha256="424f17927e1b889078102d866945dfa308a72af8ec04df9c06c7e66d12c273bf"))
 helper=read(COMPONENT/"fill/f32savedfill3836_metadata.hepta",dict(bytes=4691,sha256="4b4be5b9258af5ad422b14e6292f35c27ec60d716835cfa1e69fb0bb2b73bf21"))
 need(parent.count(old)==current.count(new)==original.count(old)==1 and parent.count(fill_old)==current.count(fill_new)==original.count(fill_old)==1,"unique complete actual target bodies")
 need(parent.replace(old,new,1).replace(fill_old,fill_new,1)+helper==current and current.endswith(helper)and current[:-len(helper)].replace(new,old,1).replace(fill_new,fill_old,1)==parent,"entire two-target plus one-helper whole parent inverse")
 expected_original=original.replace(old,new,1).replace(fill_old,fill_new,1)+helper
 need(expected_original.endswith(helper)and expected_original[:-len(helper)].replace(new,old,1).replace(fill_new,fill_old,1)==original,"entire original projection complete source-delta inverse")
 status_path=HERE/"old_admit_readonly.py";status_raw=read(status_path)
 spec=importlib.util.spec_from_file_location("joint3837_complete_old_admission_status",status_path);status_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(status_module)
 status_proof=status_module.prove(current);save(out/"old-admit-status-proof.json",encode(status_proof))
 need(status_proof["proof"]["old_admit_cannot_leave_error_state_before_fallback"]and len(status_proof["negative_controls"])==7,"complete old admission no stale terror proof and all controls")
 old_lock=read(ADAPTER/"source-lock.json",ADAPTER_LOCK);lock=json.loads(old_lock)
 need(not any(p.is_symlink()for p in ADAPTER.rglob("*"))and{p.relative_to(ADAPTER).as_posix()for p in ADAPTER.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(lock["files"])==13,"whole original14 projection source closure")
 files={r["path"]:read(ADAPTER/r["path"],r)for r in lock["files"]};files["source-lock.json"]=old_lock
 policy_raw=files["policy.json"];policy=json.loads(policy_raw);need(encode(policy)==policy_raw,"entire original policy encoding")
 need({k:policy["source"][k]for k in("bytes","sha256")}==PARENT and{k:policy["original_projection"][k]for k in("bytes","sha256")}==ORIGINAL_PROJECTION,"actual original policy identities")
 derived=copy.deepcopy(policy);derived["source"].update(SOURCE);derived["source"]["functions"]=3837;derived["original_projection"].update(pin(expected_original));derived["original_projection"]["functions"]=3631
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
 report=dict(schema="heptatorch.joint3837.projection-policy-whole-inverse.v1",status="PASS_POLICY_FULL_SOURCE_AND_PROJECTION_INVERSES_ONLY",source=SOURCE,parent=PARENT,source_proof=PROOF,original_projection=ORIGINAL_PROJECTION,expected_successor_original_projection=pin(expected_original),original_adapter_lock=ADAPTER_LOCK,derived_adapter_lock=pin(new_lock_raw),whole_policy_inverse=dict(original=pin(policy_raw),derived=pin(derived_raw),changes=policy_edits),whole_lock_inverse=dict(original=pin(old_lock),derived=pin(new_lock_raw),only_changed_row="policy.json"),unchanged_12_files=[dict(path=n,**pin(raw))for n,raw in files.items()if n not in("policy.json","source-lock.json")],all_original_budgets_unchanged=derived["budgets"]==policy["budgets"],old_admission_status_proof=pin((out/"old-admit-status-proof.json").read_bytes()),old_admission_status_source=pin(status_raw),whole_component_projections=True,capacity_preflight_pending=True,native_executed=False,Torch_executed=False,inputs=ledger)
 for path,row in list(ledger.items()):read(Path(path),row,row["mode"],row["physical"])
 save(out/"adaptation.json",encode(report))
 argv=[sys.executable,"-I","-S","-B",str(target/"run_supervised.py"),"--source",str(SOURCE_ROOT/"grafted/aggregate.hepta"),"--basis",str(BASIS),"--canonical-source",str(CANONICAL),"--expected-source-lock-sha256",pin(new_lock_raw)["sha256"],"--output",str(out/"actual-preflight")]
 save(out/"original-supervisor-request.json",encode(dict(argv=argv,outer_timeout_seconds=3600,original_phase_seconds=1200)))
 print(json.dumps({k:report[k]for k in("status","source","expected_successor_original_projection","derived_adapter_lock")},sort_keys=True),flush=True);os.execv(sys.executable,argv)
if __name__=="__main__":main()
