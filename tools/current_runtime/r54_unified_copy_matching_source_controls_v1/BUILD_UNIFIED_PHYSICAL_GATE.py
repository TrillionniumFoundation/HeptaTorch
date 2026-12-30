"""Derive a new physical gate with the entire original41736 source retained.

This is a local source builder.  No source gate, model, compiler or native
program runs here.  The produced gate requires genuine prior/current contexts.
"""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
U=H+'/r54-unified-matching-copy-phase64-source110-v1'
N=H+'/r54-smallint-copy-phase64-source-v2'
E=Path('/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge/source110-v1/expected')
ND=Path('/tmp/heptatorch-copy-materialization-prepared-v2/expected')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(directory,name,remote):
 b=(directory/name).read_bytes();return dict(path=remote+'/'+name,**pin(b))
def fixed_read(p,want):
 b=p.read_bytes();need(pin(b)==want,'whole fixed original '+p.name);return b
def main():
 before=fixed_read(D/'inputs/PHYSICAL_GATE.original.py',dict(bytes=41736,sha256='483e6a2109f0e2e2104ec82b5265644b261de70e5aff89f4f607284e640a24ba'))
 r132=fixed_read(Path('/workspace/scratch/d5c0a953b5f8/precision-semantic-recovery-v1/owner-actual-v1/COMPLETE_CURRENT132_TO_PRIOR130_OWNER_RELATION.json'),dict(bytes=126155,sha256='ba1c7cae4a8b2cdc433a12247f85380533cbe9b094d1522b4ca771b977c87b91'))
 r134=fixed_read(Path('/tmp/heptatorch-precision-owner134-actual-v1/COMPLETE_CURRENT134_TO_PRIOR132_OWNER_RELATION.json'),dict(bytes=132689,sha256='58552697cb447695f07f3b00ff00a24d045cb608072efea4b7265f9988165188'))
 full={}
 for raw in(r132,r134):
  for name,r in json.loads(raw)['exact_two_additional_source_rows'].items():
   need(name not in full,'one complete original/current physical body relation');full[name]=r
 need(sorted(full)==['hardswish_inplace_phase64_r46_v1','rankn_to_copy_command','rankn_typed_classify_common_tensor','rankn_typed_classify_layout'],'all four actual Owner source changes')
 ep=dict(source_index=row(E,'SOURCE_INDEX.prepared.json',U),original_index=row(E,'ORIGIN_SOURCE_INDEX.prepared.json',U),member_path_map=row(E,'MEMBER_PATH_MAP.prepared.json',U))
 numeric=dict(source_index=row(ND,'SOURCE_INDEX.json',N),original_index=row(ND,'ORIGIN_SOURCE_INDEX.json',N),member_path_map=row(ND,'MEMBER_PATH_MAP.json',N))
 patch=json.loads((E/'CLIENT_PATCH_WHOLE_INVERSE.json').read_bytes())
 K=dict(endpoint=ep,numeric_endpoint=numeric,derivation=row(E,'COMPLETE110_DERIVATION.json',U),tensor_inverse=row(E,'CLIENT_PATCH_WHOLE_INVERSE.json',U),tensor_manifest=row(E,'MATCHING_CLIENT_CANDIDATE.json',U),tensor_before=patch['original'],tensor_after=patch['candidate'],prior_physical=dict(bytes=15712633,sha256='8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395'),current_physical=dict(bytes=15711275,sha256='1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'),source_relations=dict(original132=pin(r132),current134=pin(r134)))
 need(ep['source_index']['bytes']==43277 and ep['source_index']['sha256']=='378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761','exact frozen unified source index')
 need(numeric['source_index']['bytes']==42021 and numeric['source_index']['sha256']=='7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f','exact actual numeric source index')
 prefix='\nUNIFIED_FINAL_COUNTS=dict(functions=4470,blocks=44359,instructions=211317)\nUNIFIED_CURRENT_COUNTS=dict(UNIFIED_FINAL_COUNTS,external_calls=26477,unit_count=64)\nUNIFIED_BINDING_K=json.loads('+repr(enc(K).decode())+')\nUNIFIED_FULL_FUNCTION_ROWS=json.loads('+repr(enc(full).decode())+')\n'
 addition=(D/'UNIFIED_PHYSICAL_BINDING_ADDITION.py.txt').read_bytes()
 source=before.decode();nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='physical_gate'];need(len(nodes)==2,'both original prior47 and current4470 physical gates retained')
 old_function=ast.get_source_segment(source,nodes[-1]);new_function=old_function;edits=[]
 def replace(a,b):
  nonlocal new_function
  need(new_function.count(a)==1,'one exact complete current physical gate edit')
  old=new_function;at=old.index(a);new_function=old[:at]+b+old[at+len(a):]
  edits.append(dict(offset=at,before=a,after=b,input=pin(old.encode()),output=pin(new_function.encode())))
 replace('def physical_gate(C,fixed,base):','def physical_gate(C,fixed,base):\n previous=unified_previous_context(C)\n previous_gate=ORIGINAL_MATCHING_PHYSICAL_GATE(previous,fixed,base)')
 replace('binding=bind_c8fd_current(C);M,G=C["M"],C["G"]','binding=bind_unified_current(C,previous,previous_gate);M,G=C["M"],C["G"]')
 for a in('R54_FINAL_COUNTS','R54_CURRENT_COUNTS'):
  while a in new_function:
   at=new_function.index(a);old=new_function;b=a.replace('R54_','UNIFIED_');new_function=old[:at]+b+old[at+len(a):]
   edits.append(dict(offset=at,before=a,after=b,input=pin(old.encode()),output=pin(new_function.encode())))
 replace('schema="r54.c8fd.current-physical-source-gates.v1"','schema="r54.unified.current-physical-source-gates.v1"')
 replace('  original_prior47_gate_reexecuted=True,all_current_gate_inputs_physical=True)','  original_prior47_gate_reexecuted=True,all_current_gate_inputs_physical=True,\n  complete_previous_matching_gate=previous_gate,all_previous_matching64_gates_reexecuted=True,\n  four_whole_HIA_function_changes_bound=True,full_SOURCE_admission=None)')
 after=before+prefix.encode()+addition+b'\n\n'+new_function.encode()+b'\n'
 ast.parse(after)
 need(after[:len(before)]==before,'whole original41736 gate source is retained exactly')
 cursor=new_function.encode()
 for step in reversed(edits):
  a,b=step['before'].encode(),step['after'].encode();at=step['offset'];need(pin(cursor)==step['output']and cursor[at:at+len(b)]==b,'entire derived physical-gate reverse stage')
  cursor=cursor[:at]+a+cursor[at+len(b):];need(pin(cursor)==step['input'],'whole derived physical-gate reverse identity')
 need(cursor==old_function.encode(),'entire original4470 physical gate restored')
 control=dict(schema='r54.unified.complete-physical-gate-derivation.v1',before=dict(text=before.decode(),**pin(before)),after=dict(text=after.decode(),**pin(after)),whole_prefix_append=dict(offset=len(before),before='',after=after[len(before):].decode()),current_gate_function_before=dict(text=old_function,**pin(old_function.encode())),current_gate_function_after=dict(text=new_function,**pin(new_function.encode())),current_gate_function_edits=edits,complete_original41736_prefix_unchanged=True,whole_forward_inverse=True)
 check=dict(schema='r54.unified.physical-gate-prepared-contract.v1',controller=pin(after),original_controller=pin(before),fixed=K,new_context_fields=['unified_previous_matching_context','unified_numeric_endpoint','unified_source_lineage_inputs'],whole_original_gate_prefix_retained=True,original_matching_full_gate_is_required_to_execute=True,current64_original14_SSA2047_and_CFG_are_required_to_execute=True,actual_full_gate_execution=None,full_SOURCE_admission=None,H_process_executed=False)
 outputs={'CURRENT_PHYSICAL_GATE.py':after,'WHOLE_UNIFIED_PHYSICAL_GATE_INVERSE.json':enc(control),'PHYSICAL_GATE_INTERFACE.json':enc(check)}
 for name,raw in outputs.items():
  p=D/'prepared'/name
  with p.open('xb')as f:f.write(raw)
  need(p.read_bytes()==raw,'complete physical source output readback')
 print(json.dumps({n:pin(b)for n,b in outputs.items()},sort_keys=True))
if __name__=='__main__':main()
