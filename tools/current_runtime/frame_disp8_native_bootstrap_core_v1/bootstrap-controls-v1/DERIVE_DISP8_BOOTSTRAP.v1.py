#!/usr/bin/env python3
"""Explicit new disp8 compiler bootstrap binding; retain the original 17-process algorithms and resources."""
import ast,hashlib,json
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
A=B/'source/compact-constant-emitter-v1'
D=B/'source/frame-disp8-compiler-v1'
C=D/'bootstrap-controls-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 with (C/n).open('xb') as f:assert f.write(b)==len(b)
 assert (C/n).read_bytes()==b;return pin(b)
def main():
 C.mkdir(parents=True,exist_ok=True)
 raw=(A/'controls/RUN_MOV32_NATIVE_BOOTSTRAP_COMPONENT.v2.py').read_bytes()
 assert len(raw)==17135 and hashlib.sha256(raw).hexdigest()=='f111815d5dbc507317a9df0b8cdc9151cdce746ad03f335e9673f87ecb02fa46'
 old=raw.decode();new=old;steps=[]
 def edit(a,b):
  nonlocal new
  count=new.count(a);assert count>0 and a!=b,(a,b)
  new=new.replace(a,b);steps.append({'before':a,'after':b,'occurrences':count})
 edit('Bounded new native bootstrap of the MOV32 ABI3 compiler; fixed historical tools remain untouched.','Bounded new native bootstrap of the MOV32 plus RBP disp8 ABI3 compiler; fixed historical tools remain untouched.')
 edit('mov32-source-v2/',str(D/'derived-source-v1')+'/')
 edit('mov32-independent-v2/',str(D/'independent-proof-v1')+'/')
 replacements=[
  ('491392,"74008f4fbdf48128788ce1403c5db5e4210c4dad349fd4cd1594ff655767dce8"','492654,"d4eacb7bbce4d8a370e956cdf8fd40d8239f8c559c05fe4f4b08b15fcd405bcb"'),
  ('162712,"3292b252ffa0707f535071255b075e372db5b5800a5dc153503ac50add3f7248"','163974,"6cf7b5891eda91435f35739a4ee7586599f45b0d96a16cc3881f0aedfb49e141"'),
 ]
 replacements=replacements+[
  ('68879,"083ffc5a0c0b522d47f77e8fe0d731c7f4cfe5728714062b185419978f9c637b"','68782,"4d8ba6a5513b2833a3cef2dd6e08f44360da53831f1789291d4be74334288239"'),
  ('32541,"4cbf0ebf51754877927d7238bc77d9f662735882691df4bc1c5fe4b812e37756"','34077,"a3e014c32ec654088c27b464537ac121e1d014dea9bbe328ad9ab4e417e31656"'),
  ('199514,"3a845b2bc5e9200372deae16312533b0ec5670311dd0d867f76ba630f2ea4952"','637693,"164235cdfb6897dad9975b77b22661f39454029b844ca36a2628d7450a9adb80"')]
 for a,b in replacements:edit(a,b)
 edit('assert proof["u64_population"]==1<<64 and proof["compiler_qualified"] is False','assert proof["domain_population"]==1<<256 and proof["short_population"]==1<<44 and proof["new_compiler_qualified"] is False\n  assert proof["phase_case_count"]==39456 and proof["complete_functions"]==128 and proof["only_changed_HIA_function"]=="f20"\n  assert proof["nonpinned_positive_passed"]==1 and proof["independent_full_HIA_lowering_equal"] is True\n  assert source["changed_authoring_functions"]==["mem"] and source["changed_HIA_functions"]==["f20"] and source["whole_128_HIA_ABIs_preserved"] is True')
 edit('heptatorch.mov32.new-native-bootstrap.v2','heptatorch.frame-disp8.new-native-bootstrap.v1')
 edit('"mov32-generation-"','"disp8-generation-"')
 edit('PASS_NATIVE_MOV32_BOOTSTRAP_COMPONENT','PASS_NATIVE_MOV32_DISP8_BOOTSTRAP_COMPONENT')
 edit('whole_128_source_functions_preserved_except_bound_emitter=True','whole_128_MOV32_source_functions_preserved_except_mem=True,original_MOV32_constant_emitter_preserved=True')
 old_ast=ast.parse(old);new_ast=ast.parse(new)
 old_defs={n.name:ast.dump(n,include_attributes=False) for n in old_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 new_defs={n.name:ast.dump(n,include_attributes=False) for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 assert old_defs.keys()==new_defs.keys() and all(v==new_defs[k] for k,v in old_defs.items() if k!='main')
 original_pins=ast.literal_eval(next(n.value for n in old_ast.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in n.targets)))
 actual_pins=ast.literal_eval(next(n.value for n in new_ast.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in n.targets)))
 assert len(original_pins)==len(actual_pins)==14
 rows=[]
 for name,w in actual_pins.items():
  path=A/name;body=path.read_bytes();assert (len(body),hashlib.sha256(body).hexdigest())==w
  rows.append({'key':name,'actual_input_path':str(path),**pin(body),'unchanged_original_input':name in original_pins and original_pins[name]==w})
 assert sum(r['unchanged_original_input'] for r in rows)==8
 trial=new
 for e in reversed(steps):
  assert trial.count(e['after'])==e['occurrences'];trial=trial.replace(e['after'],e['before'])
 assert trial==old
 p=put('RUN_DISP8_NATIVE_BOOTSTRAP.v1.py',new.encode())
 q=put('COMPLETE_BOOTSTRAP_CONTROLLER_INVERSE.json',enc({'schema':'heptatorch.disp8.native-bootstrap-controller.complete-inverse.v1','before':pin(raw),'after':p,'before_complete_utf8':old,'after_complete_utf8':new,'edits':steps,'all_non_main_helpers_and_complete_Run_class_AST_unchanged':True,'original17_native_processes':True,'original60_per_process_CPU_and_wall':True,'original600_total_CPU_and_wall':True,'original4GiB_AS':True,'original_output_and_link_request_caps_unchanged':True,'all_actual_wait_CPU_EOF_reaping_and_input_stability_predicates_unchanged':True,'native_executed_by_derivation':False,'compiler_qualified':False,'runtime_qualified':False,'full_SOURCE_admission':None}))
 r=put('CONTROL_INPUTS.json',enc({'schema':'heptatorch.disp8.bootstrap.fixed-inputs.v1','controller':p,'original_basis':pin(raw),'complete_inputs':rows,'count':14,'original_unchanged':8,'new_candidate_source_proof':6,'output':str(D/'native-bootstrap-v1'),'argv':['/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3','-I','-S','-B',str(C/'RUN_DISP8_NATIVE_BOOTSTRAP.v1.py'),'--root',str(A),'--output',str(D/'native-bootstrap-v1')],'native_executed':False}))
 print(json.dumps({'status':'PASS_COMPLETE_BOOTSTRAP_BINDINGS_AND_INVERSE','controller':p,'relation':q,'inputs':r,'actual_native_processes':0},sort_keys=True))
if __name__=='__main__':main()
