#!/usr/bin/env python3
"""Derive a new exact-parent source gate; keep every original source check."""
import ast,hashlib,json
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/precision/public-cat-stack-f32-v1')
O=D/'variable-parents-v3'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create')
 need(p.read_bytes()==b,'whole readback')
def main():
 old=(D/'variable-parents-v2/PREPARE_COMPLETE113_VARIABLE.py').read_bytes()
 need(pin(old)=={'bytes':9425,'sha256':'53e9cd37f60fb619b8b6d289ffe7cfe794ab33b44da50ab09e8b0cae7e334697','git_blob_sha':'36082649b02d8e2438137fcffe51b9281b6c2bad'},'whole frozen original source controller')
 edits=[];s=old.decode()
 def edit(b,a):
  nonlocal s
  need(s.count(b)==1,'one exact controller fragment');s=s.replace(b,a);edits.append(dict(before=b,after=a))
 edit("PARENT_PROFILE={'bytes': 40450, 'sha256': 'f60fd8a1381c34e76572b05d8c36b073788e970f0e10d0ff4a4d8c239037c806'}","PARENT_PROFILE={'bytes':42287,'sha256':'3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d'}")
 edit("PARENT_RUNTIME={'bytes': 16108734, 'sha256': '78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b'}","PARENT_RUNTIME={'bytes':16112053,'sha256':'99e64d3b6f4fa49f0dd5dac390c635ac4fea54540704af701066a4aae551334b'}")
 edit("ENTRY_PIN={'bytes': 11421, 'sha256': 'e9a6c939c9a816d191d1e6cd474b3a8a82fcba0a8a479bdd4c49a169993a24c6'}","ENTRY_PIN={'bytes':11421,'sha256':'1145d195d05b0c8ffcfef74a15d42ecbba469b2eba86931ca6a919b05304151d'}")
 edit("'heptatorch.cat-stack-variable-parents.complete113-source.v2'","'heptatorch.cat-stack-variable-parents.address-space.complete113-source.v3'")
 edit("   need(calls(n)==calls(b)+[v.encode()for v in extra],'complete original calls plus exact scoped read suffix')","""   need(calls(b)==[v.encode()for v in x['old_calls']]and calls(n)==[v.encode()for v in x['new_calls']],'whole declared old/new call sequences')
   expected_calls=calls(b);insertions=patch['call_insertions_by_function'][x['name']]
   need(insertions==[{'index':5,'function':'object_address'}]and extra==['object_address'],'only original logical-to-physical mapper added')
   expected_calls=expected_calls[:5]+[b'object_address']+expected_calls[5:]
   need(calls(n)==expected_calls,'all original calls retained in exact order')
   edited=b
   for e in x['exact_edits']:edited=replace(edited,e['before'].encode(),e['after'].encode())
   need(edited==n,'every complete body edit applied exactly')
   for e in reversed(x['exact_edits']):edited=replace(edited,e['after'].encode(),e['before'].encode())
   need(edited==b,'every complete body edit reversed exactly')""")
 edit("'current4634-cat-stack-variable-parents-v2'","'current4634-cat-stack-variable-parents-address-space-v3'")
 edit("'schema':'heptatorch.cat-stack-variable-parents.scoped-source.v2'","'schema':'heptatorch.cat-stack-variable-parents.address-space.scoped-source.v3'")
 edit("'only_added_calls_four_scoped_metadata_reads':True","'only_added_call_existing_object_address':True,'original_logical_count_read_unchanged':True")
 edit("'heptatorch.cat-stack-variable-parents.complete113-source-inverses.v2'","'heptatorch.cat-stack-variable-parents.address-space.complete113-source-inverses.v3'")
 new=s.encode();inverse=s
 for e in reversed(edits):
  need(inverse.count(e['after'])==1,'unique inverse fragment');inverse=inverse.replace(e['after'],e['before'])
 need(inverse.encode()==old,'whole controller inverse');ast.parse(new);compile(new,'PREPARE_COMPLETE113_ADDRESS.py','exec')
 put(O/'PREPARE_COMPLETE113_ADDRESS.py',new)
 rel=dict(schema='heptatorch.cat-stack-address-space.full-controller-inverse.v3',before=old.decode(),after=new.decode(),before_pin=pin(old),after_pin=pin(new),exact_edits=edits,whole_inverse_observed=True,original_ENTRY_load_check_recheck_preserved=True,all113_and_original64_checks_preserved=True,all_original14_caps_unchanged=True,original10CPU15wall20outer256MiB_unchanged=True,source_or_native_not_executed_by_this_deriver=True)
 put(O/'COMPLETE_CONTROLLER_RELATION.json',enc(rel));print(json.dumps(dict(status='PASS_COMPLETE_CONTROLLER_DERIVATION_ONLY',controller=pin(new),relation=pin(enc(rel)),edits=len(edits)),sort_keys=True))
if __name__=='__main__':main()
