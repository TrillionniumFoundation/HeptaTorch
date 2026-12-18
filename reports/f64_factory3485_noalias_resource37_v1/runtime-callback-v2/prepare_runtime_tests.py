from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole evidence')
def change(text,before,after):
 need(text.count(before)==1,'one exact control interface anchor');return text.replace(before,after,1)
old_main=(ROOT/'new_main.txt').read_text()
new_main=old_main.replace('==198','==204').replace('all198','all204').replace('new_noalias32_refusals','new_noalias38_refusals')
new_main=change(new_main,'restored,proof=adapter.verify(current,reader)','restored,proof=adapter.runtime_callback(reader).verify(current,reader)')
(ROOT/'new_main.txt').write_text(new_main)
old_controls=(ROOT/'new_controls.txt').read_text()
new_controls=change(old_controls,'["source_relation","caller_actual_canonical_inverse","whole_canonical800_inverse_exact"]','["source_relation","caller_actual_canonical_inverse","whole_actual_to_original800_source_chain_verified"]')
needle='  ("original35-promoted",["full_original35_qualified"],True)]'
replacement='''  ("original35-promoted",["full_original35_qualified"],True),
  ("runtime-callback-code-replaced",["source_relation","actual_runtime_callback","sha256"],"0"*64),
  ("runtime-callback-ref-replaced",["source_relation","actual_runtime_callback_commit"],"0"*40),
  ("runtime-callback-comparison-omitted",["source_relation","complete_actual_runtime_callback_report_equal"],False),
  ("runtime-callback-input-omitted",["source_relation","all_four_actual_runtime_callback_inputs_bound"],False),
  ("runtime-numerical-bodies-omitted",["source_relation","caller_actual_canonical_inverse","all_68_original_numerical_bodies_byte_identical"],False),
  ("runtime-native-qualification-inferred",["source_relation","caller_actual_canonical_inverse","native_execution_performed"],True)]'''
new_controls=change(new_controls,needle,replacement).replace('len(rows)==32','len(rows)==38').replace('all32 new','all38 new')
(ROOT/'new_controls.txt').write_text(new_controls)
write(ROOT/'control-interface-inverse.json',enc(dict(old_main=pin(old_main.encode()),new_main=pin(new_main.encode()),old_controls=pin(old_controls.encode()),new_controls=pin(new_controls.encode()),main_before=old_main,main_after=new_main,controls_before=old_controls,controls_after=new_controls,whole_file_inverse_exact=True,original32_BF36_noalias11_controls_unchanged=True,previous32_conditions_preserved_with_one_exact_callback_field_mapping=True,new_callback_refusals=6,compiler_executed=False,native_executed=False,Torch_executed=False)))
raw=(ROOT/'derive_tests.py').read_text()
new=change(raw,'inputs=190','inputs=196')
new=change(new,"with zipfile.ZipFile('/tmp/heptatorch-entry3485-resource37-complete-readback-v1/actual-v1/complete-originals.zip') as z:\n supervisor=z.read('tree/tree/run_desktop_resource.py')","supervisor=(ROOT/'basis-run_desktop_resource.py').read_bytes()")
(ROOT/'derive_tests.py').write_text(new)
write(ROOT/'deriver-interface-inverse.json',enc(dict(before=raw,after=new,whole_file_inverse_exact=True)))
print(json.dumps(dict(status='PASS_ACTUAL_CALLBACK_TEST_INTERFACE_PREPARATION_ONLY',new_refusals=38,original32_36_11_unchanged=True,gate_inputs=204,compiler_executed=False,native_executed=False,Torch_executed=False),sort_keys=True))
