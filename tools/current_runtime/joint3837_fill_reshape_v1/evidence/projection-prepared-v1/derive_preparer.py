#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent
BASIS=ROOT.parent/'reshape113-projection-preparation-v1/prepare.py'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
old=BASIS.read_bytes();text=old.decode();edits=[]
def edit(a,b,count=1):
 global text
 assert text.count(a)==count,(a,text.count(a));text=text.replace(a,b);edits.append(dict(before=a,after=b,count=count))
edit('Bind the one complete reshape113 delta to the unchanged original projection/capacity producers.','Bind both complete3837 deltas and original-admit status proof to unchanged projection/capacity producers.')
edit('import argparse,copy,hashlib,json,os,re,stat,sys','import argparse,copy,hashlib,importlib.util,json,os,re,stat,sys\nHERE=Path(__file__).resolve().parent')
edit('SOURCE=dict(bytes=12565953,sha256="fb41d01e61a7b513afccb5dcae34b9957e5bb4055aa9c7af83e213468a0f1a4f")','SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")')
edit('PROOF=dict(bytes=260202,sha256="03dd1e55825350c5c3f90d36e40af46dc95a8543534e667021b773eeb0fc04a2")','PROOF=dict(bytes=267121,sha256="7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce")')
edit('/tmp/HeptaTorch-f64-untracked-reshape113-source-H-v1/actual/source','/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source')
edit('COMPONENT=Path("/tmp/HeptaTorch-f64-untracked-reshape113-source-H-v1/package/component")','COMPONENT=Path("/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/package")')
edit(' proof=json.loads(read(SOURCE_ROOT/"source-admission.json",PROOF))',''' own_lock=json.loads(read(HERE/"source-lock.json"))
 need(len(own_lock["files"])==4 and not any(p.is_symlink()for p in HERE.rglob("*"))and{p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={r["path"]for r in own_lock["files"]}|{"source-lock.json"},"complete closed5 preparation source package")
 for row in own_lock["files"]:read(HERE/row["path"],row)
 derivation=json.loads(read(HERE/"prepare-inverse.json"));basis_prepare=read(HERE/"basis-prepare-reshape113.py");actual_prepare=read(HERE/"prepare.py");whole=basis_prepare
 need(pin(whole)==derivation["original"]and pin(actual_prepare)==derivation["derived"],"whole preparation source identities")
 for e in derivation["changes"]:
  x=e["before"].encode();y=e["after"].encode();need(whole.count(x)==e["count"],"complete preparation forward edit");whole=whole.replace(x,y)
 need(whole==actual_prepare,"complete preparation forward equal")
 for e in reversed(derivation["changes"]):
  x=e["before"].encode();y=e["after"].encode();need(whole.count(y)==e["count"],"complete preparation inverse edit");whole=whole.replace(y,x)
 need(whole==basis_prepare,"complete preparation reverse equal")
 proof=json.loads(read(SOURCE_ROOT/"source-admission.json",PROOF))''')
edit('proof["functions"]==3836 and proof["unchanged_functions"]==3835 and proof["whole_parent_source_inverse"]','proof["functions"]==3837 and proof["unchanged_functions"]==3834 and proof["whole_parent_source_inverse"]and proof["whole_component_projections"]')
edit('dict(calls=42824,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3836,highest_ssa_slot=1504)','dict(calls=42849,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3837,highest_ssa_slot=1504)')
edit('"entire source checks and exactly two calls"','"entire source checks and exactly27 additional calls"')
edit('COMPONENT/"before-to_command.hepta"','COMPONENT/"reshape/before-to_command.hepta"')
edit('COMPONENT/"to_command.hepta"','COMPONENT/"reshape/to_command.hepta"')
start=' need(parent.count(old)==current.count(new)==original.count(old)==1 and parent.replace(old,new,1)==current and current.replace(new,old,1)==parent,"entire new source and whole target inverse")\n expected_original=original.replace(old,new,1);need(expected_original.replace(new,old,1)==original,"entire original projection one-body inverse")'
after=''' fill_old=read(COMPONENT/"fill/before-admit.hepta",dict(bytes=1697,sha256="a1e710184c5696a8d1d1b2655f332f1c210ce5e27c415a8d98bd1ec4755931eb"))
 fill_new=read(COMPONENT/"fill/admit.hepta",dict(bytes=3662,sha256="424f17927e1b889078102d866945dfa308a72af8ec04df9c06c7e66d12c273bf"))
 helper=read(COMPONENT/"fill/f32savedfill3836_metadata.hepta",dict(bytes=4691,sha256="4b4be5b9258af5ad422b14e6292f35c27ec60d716835cfa1e69fb0bb2b73bf21"))
 need(parent.count(old)==current.count(new)==original.count(old)==1 and parent.count(fill_old)==current.count(fill_new)==original.count(fill_old)==1,"unique complete actual target bodies")
 need(parent.replace(old,new,1).replace(fill_old,fill_new,1)+helper==current and current.endswith(helper)and current[:-len(helper)].replace(new,old,1).replace(fill_new,fill_old,1)==parent,"entire two-target plus one-helper whole parent inverse")
 expected_original=original.replace(old,new,1).replace(fill_old,fill_new,1)+helper
 need(expected_original.endswith(helper)and expected_original[:-len(helper)].replace(new,old,1).replace(fill_new,fill_old,1)==original,"entire original projection complete source-delta inverse")
 status_path=HERE/"old_admit_readonly.py";status_raw=read(status_path)
 spec=importlib.util.spec_from_file_location("joint3837_complete_old_admission_status",status_path);status_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(status_module)
 status_proof=status_module.prove(current);save(out/"old-admit-status-proof.json",encode(status_proof))
 need(status_proof["proof"]["old_admit_cannot_leave_error_state_before_fallback"]and len(status_proof["negative_controls"])==7,"complete old admission no stale terror proof and all controls")'''
edit(start,after)
edit('derived["source"].update(SOURCE);derived["original_projection"].update(pin(expected_original))','derived["source"].update(SOURCE);derived["source"]["functions"]=3837;derived["original_projection"].update(pin(expected_original));derived["original_projection"]["functions"]=3631')
edit('schema="heptatorch.f64.reshape113.projection-policy-whole-inverse.v1"','schema="heptatorch.joint3837.projection-policy-whole-inverse.v1"')
edit('capacity_preflight_pending=True,native_executed=False','old_admission_status_proof=pin((out/"old-admit-status-proof.json").read_bytes()),old_admission_status_source=pin(status_raw),whole_component_projections=True,capacity_preflight_pending=True,native_executed=False')
new=text.encode();reverse=text
for e in reversed(edits):
 assert reverse.count(e['after'])==e['count'];reverse=reverse.replace(e['after'],e['before'])
assert reverse.encode()==old
ast.parse(new)
save(ROOT/'basis-prepare-reshape113.py',old);save(ROOT/'prepare.py',new)
save(ROOT/'prepare-inverse.json',(json.dumps(dict(schema='heptatorch.joint3837.prepare-whole-inverse.v1',original=pin(old),derived=pin(new),changes=edits,whole_forward_equal=True,whole_reverse_equal=True,original_phase1200_outer3600_unchanged=True),sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(before=pin(old),after=pin(new),edits=len(edits)),sort_keys=True))
