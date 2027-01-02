#!/usr/bin/env python3
"""Derive an explicit new source constructor; never executes the constructor."""
import hashlib,json,re
from pathlib import Path
OLD=Path('/workspace/library-files/heptatorch-execution-cp175/precision/public-cat-stack-f32-v1/variable-parents-v3/PREPARE_COMPLETE113_ADDRESS.py')
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 original=OLD.read_bytes();text=original.decode();edits=[]
 def change(before,after):
  nonlocal text
  assert text.count(before)==1,(before[:100],text.count(before))
  text=text.replace(before,after);edits.append(dict(before=before,after=after))
 change("PARENT_PROFILE={'bytes':42287,'sha256':'3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d'}", "PARENT_PROFILE={'bytes':74174,'sha256':'39c5c954780294fa67d7d4d08aa05c77a336a56e57415975caf44508791c5c76'}")
 change("PARENT_RUNTIME={'bytes':16112053,'sha256':'99e64d3b6f4fa49f0dd5dac390c635ac4fea54540704af701066a4aae551334b'}", "PARENT_RUNTIME={'bytes':16210794,'sha256':'42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb'}")
 change("ENTRY_PIN={'bytes':11421,'sha256':'1145d195d05b0c8ffcfef74a15d42ecbba469b2eba86931ca6a919b05304151d'}", "ENTRY_PIN={'bytes':11421,'sha256':'ee0a25ea4110612cdb4a86817af02899560b985983fe37e2deecbe032ccac0e6'}")
 change("'schema':'heptatorch.cat-stack-variable-parents.address-space.complete113-source.v3'", "'schema':'heptatorch.public-f32-sum.dense-avx2.complete113-source.v1'")
 before="""   expected_calls=calls(b);insertions=patch['call_insertions_by_function'][x['name']]
   need(insertions==[{'index':5,'function':'object_address'}]and extra==['object_address'],'only original logical-to-physical mapper added')
   expected_calls=expected_calls[:5]+[b'object_address']+expected_calls[5:]
   need(calls(n)==expected_calls,'all original calls retained in exact order')
"""
 after="""   need(x['name']=='reduce'and extra==['r43_local_getw_scan3920v1_19','is_dense','mse_reduce_order_sum'],'only scoped rank/dense reads and unchanged original cascade helper')
   expected_calls=calls(b)+[v.encode()for v in extra]
   need(calls(n)==expected_calls,'all original static calls retained as complete prefix')
"""
 change(before,after)
 change("  need(seen==set(patch['changed_functions'])and len(seen)==len(patch['changed_functions']),'declared exact function changes');replacement.update(units)\n", """  need(seen==set(patch['changed_functions'])=={'reduce'},'exact one changed original function')
  imp=patch['unit_import'];need(imp['unit']in units and imp['provider']=='mse_reduce_order_sum','same one existing unit and original helper provider')
  need(pin(c['data'][imp['unit']])==patch['original_unit'],'complete original unit pin')
  units[imp['unit']]=replace(units[imp['unit']],imp['before_anchor'].encode(),imp['after_anchor'].encode())
  need(pin(units[imp['unit']])==patch['candidate_unit'],'complete exact candidate unit pin')
  replacement.update(units)
""")
 change("'all4634 original ABI headers unchanged'", "'all4668 original ABI headers unchanged'")
 change("  for path,raw in list(replacement.items()):\n   inverse=raw\n", "  for path,raw in list(replacement.items()):\n   inverse=raw\n   if path==imp['unit']:inverse=replace(inverse,imp['after_anchor'].encode(),imp['before_anchor'].encode())\n")
 change("manifest['name']='current4634-cat-stack-variable-parents-address-space-v3'", "manifest['name']='current4668-public-f32-sum-dense-avx2-v1'")
 oldline=next(x for x in text.splitlines(keepends=True) if x.startswith("  p['source_derivation']="))
 newline="  p['source_derivation']={'schema':'heptatorch.public-f32-sum.dense-avx2.scoped-source.v1','parent_profile':PARENT_PROFILE,'parent_runtime':PARENT_RUNTIME,'parent_source_derivation':c['profile']['source_derivation'],'patch':pin(patch_raw),'generator':pin(Path(__file__).read_bytes()),'changed_functions':['reduce'],'original14_limits_unchanged':True,'all_original_ABI_and_static_call_prefix_preserved':True,'unchanged_existing_helper':'mse_reduce_order_sum','scope':patch['scope'],'same_one_unit_with_one_existing_provider_import':True,'native_qualification_inherited':False}\n"
 change(oldline,newline)
 change("'schema':'heptatorch.cat-stack-variable-parents.address-space.complete113-source-inverses.v3'", "'schema':'heptatorch.public-f32-sum.dense-avx2.complete113-source-inverses.v1'")
 change("'all4634_ABI_headers_unchanged':True", "'all4668_ABI_headers_unchanged':True")
 raw=text.encode();assert raw!=original
 rev=text
 for e in reversed(edits):
  assert rev.count(e['after'])==1,e['after'][:100];rev=rev.replace(e['after'],e['before'])
 assert rev.encode()==original
 compile(raw,str(HERE/'PREPARE_COMPLETE113.py'),'exec')
 relation=dict(schema='heptatorch.public-f32-sum.complete-constructor-derivation.v1',before={'path':str(OLD),**pin(original),'source':original.decode()},after={**pin(raw),'source':text},exact_edits=edits,whole_forward_and_reverse_equal=True,original_budget={'CPU':10,'wall':15,'outer':20,'AS':268435456,'nice':19},original_ENTRY_load_check_recheck_preserved=True,all_source_execution_pending=True)
 for name,b in [('PREPARE_COMPLETE113.py',raw),('COMPLETE_CONSTRUCTOR_RELATION.json',enc(relation))]:
  p=HERE/name
  with p.open('xb')as f:f.write(b)
  assert p.read_bytes()==b
 print(json.dumps({'status':'PASS_SOURCE_CONTROLLER_DERIVATION_ONLY','controller':pin(raw),'edits':len(edits)},sort_keys=True))
if __name__=='__main__':main()
