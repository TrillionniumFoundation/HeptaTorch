"""Explicit whole-source derivation from the original complete110 controller."""
from pathlib import Path
import ast, hashlib, json

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'logical-not-source110-v1'

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b)

def main():
 original=(OLD/'LOGICAL_NOT_DERIVE.py').read_bytes();current=original;edits=[]
 def edit(a,b):
  nonlocal current
  a,b=a.encode(),b.encode();assert a!=b and current.count(a)==1
  at=current.index(a);after=current[:at]+b+current[at+len(a):]
  edits.append(dict(offset=at,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(current),whole_after=pin(after)));current=after
 edit('expected_functions={"rankn_logical_not_common_tensor","rankn_logical_not_value"}',
      'expected_functions={"rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value"}\n copy_functions={"retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid","gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"}')
 edit('patch["schema"]=="r54.smallint-logical-not.two-whole-functions.v1"','patch["schema"]=="r54.copy112-complex-logical-not.three-whole-functions.v1"')
 edit('"exact two original functions and three source files"','"exact three reviewed functions and three source files"')
 edit('prepared["schema"]=="r54.smallint-logical-not.complete110.v1"','prepared["schema"]=="r54.copy112-complex-logical-not.complete110.v1"')
 edit('prepared["unchanged_functions"]==4468','prepared["unchanged_functions"]==4467')
 edit('and len(patch["functions"]["rankn_logical_not_value"]["edits"])==1,"original three function edits")',
      'and len(patch["functions"]["rankn_logical_not_fill"]["edits"])==1\n      and len(patch["functions"]["rankn_logical_not_value"]["edits"])==2,"exact reviewed five internal function edits")\n need(patch["preserved_copy_functions"]==prepared["preserved_copy_functions"]\n      and set(patch["preserved_copy_functions"])==copy_functions\n      and patch["copy_seven_patch"]==prepared["copy_seven_patch"]=={"bytes":503568,"sha256":"c6ed583a153facb0ad09a68b15c1f3266bebaf703b7e962d533f1dca4181e1cc"},"complete reviewed seven-copy preservation witnesses")')
 text=current.decode();start=text.index(' need(parent["schema"]==');end=text.index(' inputs={};groups={};input_rows={}',start)
 edit(text[start:end],''' need(parent["schema"]=="r54.copy112-autograd.complete110-materialization-proof.v1"
      and parent["status"]=="PASS_COMPLETE110_SOURCE_PREPARATION_ONLY"and parent["all_outputs_whole_readback"]is True
      and parent["source_members"]==110 and parent["changed_members"]==6 and parent["unchanged_members"]==104
      and parent["original64_gate_executed"]is True and parent["original_limits"]==q["limits"]
      and parent["whole_reads"]==230 and len(parent["whole_input_rows"])==115 and len(parent["runtime_input_readback"])==345,
      "entire actual six-file copy-seven parent materialization")
 need(parent["source_index"]==q["source_index"]and parent["origin_index"]==q["origin_index"]
      and parent["member_path_map"]==q["member_map"]and parent["derivation"]==q["parent_source_relation"],"all four actual parent bindings")
 need(parent["models_executed"]is False and parent["source_compiler_linker_native_executed"]is False
      and all(parent[k]is None for k in("full_SOURCE_admission","full_PyTorch_qualification")),"no qualification inherited from parent materialization")
 need(composition["schema"]=="r54.copy112-autograd.complete110-source-relation.v1"
      and composition["status"]=="PASS_COMPLETE110_SOURCE_RELATION_ONLY"and composition["members"]==mapping["members"]
      and composition["all110_reverse_equal"]is True and composition["all104_unchanged"]is True
      and composition["all28_client_bytes_unchanged"]is True and composition["unchanged_function_count"]==4463
      and set(composition["actual_changed_functions"])==copy_functions
      and composition["current_summary"]==prepared["baseline"]and composition["original_limits"]==q["limits"]
      and composition["native_executed"]is False and composition["full_SOURCE_admission"]is None,
      "complete actual copy-seven source relation and original populations")
''')
 edit('sum(len(b)for b in inputs.values())==32994456','sum(len(b)for b in inputs.values())==q["before_member_bytes"]')
 edit('len(e["edits"])==2,"two complete function replacements in each physical source"','len(e["edits"])==3,"three complete function replacements in each physical source"')
 edit('sum(len(b)for b in modified.values())==32997704','sum(len(b)for b in modified.values())==q["after_member_bytes"]')
 edit('"only two original function definitions change"','"only three reviewed function definitions change"')
 edit('"complete physical two-function endpoints"','"complete physical three-function endpoints"')
 before=' need(patch["functions"]["rankn_logical_not_common_tensor"]["before_utf8"].split("block geometry",1)[1]=='
 at=current.decode().index(before)
 edit(before,''' for n,e in patch["preserved_copy_functions"].items():
  body=e["whole_utf8"].encode()
  need(pin(body)==e["pin"]and body==before_parsed["definitions"][n]==after_parsed["definitions"][n],"every complete copy-seven after body remains exact")
 need(patch["functions"]["rankn_logical_not_fill"]["before_utf8"].split("  v79:u64",1)[1]==patch["functions"]["rankn_logical_not_fill"]["after_utf8"].split("  v79:u64",1)[1],"entire fill Bool-store error and loop suffix retained")
'''+before)
 edit('before_external==old["external_calls"]==26477 and after_external==q["after_external_calls"]==26479',
      'before_external==old["external_calls"]==prepared["before_external_calls"]==26562 and after_external==q["after_external_calls"]==prepared["after_external_calls"]==26562')
 edit('unchanged_function_count=4468,actual_changed_functions=actual_changed,native_executed=False',
      'unchanged_function_count=4467,actual_changed_functions=actual_changed,preserved_copy_functions=patch["preserved_copy_functions"],copy_seven_patch=patch["copy_seven_patch"],native_executed=False')
 edit('original731=None,additional244=None,actual_comparison=None',
      'original731=None,additional244=None,original_copy112=None,public_api112=None,actual_comparison=None')
 for suffix in ['source-relation','origin','input','member-relation','materialization-proof']:
  edit('r54.logical-not.complete110-'+suffix+'.v1','r54.copy112-complex-logical-not.complete110-'+suffix+'.v1')
 edit('r54.logical-not.complete-metadata-inverse.v1','r54.copy112-complex-logical-not.complete-metadata-inverse.v1')
 edit('r54.logical-not.complete-cold-continuation.unbound.v1','r54.copy112-complex-logical-not.complete-cold-continuation.unbound.v1')
 ast.parse(current);reverse=current
 for e in reversed(edits):
  assert pin(reverse)==e['whole_after'];a=e['before_utf8'].encode();b=e['after_utf8'].encode();o=e['offset']
  assert reverse[o:o+len(b)]==b;reverse=reverse[:o]+a+reverse[o+len(b):];assert pin(reverse)==e['whole_before']
 assert reverse==original
 put(HERE/'COMPLEX_COPY_DERIVE.py',current)
 put(HERE/'prepared/DERIVE_WHOLE_INVERSE.json',enc(dict(schema='r54.copy112-complex-logical-not.derive-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=edits)))
 print(json.dumps(dict(status='PASS_DERIVE_WHOLE_INVERSE_ONLY',steps=len(edits),derive=pin(current))))

if __name__=='__main__':main()
