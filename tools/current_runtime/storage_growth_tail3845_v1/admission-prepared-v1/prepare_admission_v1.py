#!/usr/bin/env python3
"""Derive the complete3845 physical reader from its complete3844 predecessor."""
from pathlib import Path
import ast,hashlib,importlib.util,json
W=Path(__file__).resolve().parent;OLD=Path('/run/heptatorch-root-float-cumprod3844-v1/admission-v1/package');OUT=W/'admission-package-v1'
spec=importlib.util.spec_from_file_location('admission_whole_edits',W/'prepare_native_v1.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
pin,encode,save,edit=M.pin,M.encode,M.save,M.edit
def main():
 assert not OUT.exists()
 before=(OLD/'admission.py').read_bytes()
 original_derivation=''' expected,old,current,edits=derive.derived(parent_source_raw)
 need(candidate==expected and len(current)==3844 and all(current[n]==b for n,b in old.items()if n!=derive.NAME),'whole fixed3840 inverse and all3839 untouched bodies')
 preparation=json.loads(R(source_root/'preparation.json'))
 need(preparation['source']==SOURCE and preparation['parent']==PARENT and preparation['edits']==edits
      and preparation['functions']==3844 and preparation['unchanged_functions']==3839
      and preparation['whole_parent_inverse']and preparation['whole_basis_inverses'],'entire actual HIA derivation record')
 for name in edits:need(R(source_root/'functions'/(name+'.hepta'))==current[name],'each whole changed/helper body')
 for name in{row['basis']for row in edits.values()}:need(R(source_root/'originals'/(name+'.hepta'))==old[name],'each whole original HIA basis body')
'''
 current_derivation=''' expected,old,current=derive.derive(parent_source_raw)
 need(candidate==expected and len(current)==3845 and derive.TARGET=='storage_capacity'
      and derive.HELPER=='storagegrowth3845_increment' and all(current[n]==b for n,b in old.items()if n!=derive.TARGET),
      'whole fixed3844 inverse and all3843 untouched bodies')
 preparation=json.loads(R(source_root/'preparation.json',dict(bytes=1197,sha256='09fc468f4418d2dd2b1c22c045ca9e1c1748b20ba790a8542f31e66a711b1354')))
 need(preparation['source']==SOURCE and preparation['parent']==PARENT
      and preparation['edits']==[dict(before=derive.BEFORE,after=derive.AFTER)]
      and preparation['functions']==3845 and preparation['unchanged_functions']==3843
      and preparation['whole_parent_inverse']and preparation['whole_function_inverse']
      and preparation['Owner_transaction_implementation_unchanged'],'entire actual HIA derivation record')
 for name in(derive.TARGET,derive.HELPER):need(R(source_root/'functions'/(name+'.hepta'))==current[name],'each whole changed/helper body')
 need(R(source_root/'originals'/(derive.TARGET+'.hepta'))==old[derive.TARGET],'whole original storage-capacity body')
'''
 timing_old=" need(encode(dict(parent,audit=dict(process_attempts=0,Torch_import_attempts=0)))==parent_raw,'entire original standalone3840 admission reproduced byte for byte')\n"
 timing_new=" Q=module(HERE/'parent_reproduction.py','storagegrowth3845_parent_reproduction')\n parent_reproduction=Q.compare_parent(parent,parent_raw)\n"
 selected_old=" need(len(canonical)==800 and set(canonical)<=set(compiled)and all(compiled[n]==old[n]for n in canonical),'every original800 name and whole current parent body retained')\n"
 selected_new=" need(len(canonical)==800 and set(canonical)<=set(compiled)and derive.TARGET in canonical,'every original800 selected name retained')\n need(all(compiled[n]==old[n]for n in canonical if n!=derive.TARGET),'all799 other selected current parent bodies retained')\n need(compiled[derive.TARGET]==current[derive.TARGET]and current[derive.TARGET].replace(derive.AFTER.encode(),derive.BEFORE.encode(),1)==old[derive.TARGET],\n      'explicit whole selected storage-capacity body inverse; no old numeric qualification transfer')\n"
 old_math="      and source_gate['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_AFTER_31_UNIT_REPAIR','all full source checks independently reexecuted')\n"
 new_math="      and source_gate['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_AFTER_31_UNIT_REPAIR'\n      and source_gate['whole_current_parent_selected800_unchanged']is False\n      and source_gate['selected800_changed_functions']==[derive.TARGET] and source_gate['selected800_changed_body_whole_inverse']\n      and source_gate['complete3844_parent_inverse'] and source_gate['unchanged_other_parent_functions']==3843,\n      'all full source checks independently reexecuted and selected changed body explicit')\n"
 edits=[('Complete physical admission of cumprod3844 with the whole3840 parent gate.','Complete physical admission of storagegrowth3845 with the whole3844 parent gate.',1),
 ("SOURCE=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')","SOURCE=dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')",1),
 ("PARENT=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')","PARENT=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')",1),
 ("NATIVE=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f')","NATIVE=dict(bytes=13402112,sha256='033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67')",1),
 ("PARENT_ADMISSION=dict(bytes=6499520,sha256='33fa1abf371a5583679f64c43bbaf481875b976c0a7fdfdb0d32f7112c7ed422')","PARENT_ADMISSION=dict(bytes=9835129,sha256='328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1')",1),
 ("GUARD=dict(bytes=19573,sha256='97d449aa13451573aa93ce1c73057b08ff8e805aacfda30cde9df9c5b22c01af')","GUARD=dict(bytes=19332,sha256='d6fa8cf28860eb47f3935a292b55004d331a40aac9c69cb4474ad5a13e1bd47e')",1),
 ('heptatorch.cumprod3844.complete-physical-binding.v1','heptatorch.storagegrowth3845.complete-physical-binding.v1',1),
 ("HERE/'basis3840/admission.py'","HERE/'basis3844/admission.py'",1),(timing_old,timing_new,1),
 ("len(runtime_names)==31","len(runtime_names)==37",1),('complete current31 production sources','complete current37 production sources',1),
 ("HERE/'basis3840/basis3838/basis3837/basis-lock.json'","HERE/'basis3844/basis3840/basis3838/basis3837/basis-lock.json'",1),
 ('PASS_COMPLETE_3844_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY','PASS_COMPLETE_3845_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY',1),
 ("roots['previous_source_root']/'grafted/aggregate.hepta'","roots['previous_source_root']/'aggregate.hepta'",2),
 (original_derivation,current_derivation,1),
 (" G,function_pins=L.explicit_functions("," F=module(HERE/'basis3844/basis3840/admission.py','storagegrowth3845_original_source_helpers')\n G,function_pins=F.explicit_functions(",1),
 ('candidate,D,L.original_adapter_controls','candidate,D,F.original_adapter_controls',1),
 ("'full3844'","'full3845'",2),("'original3638'","'original3639'",2),("'retained3640'","'retained3641'",2),
 ('[3844,3638,3640]','[3845,3639,3641]',1),(selected_old,selected_new,1),
 ("source_gate['external_calls']==30931","source_gate['external_calls']==30961",1),(old_math,new_math,1),
 ('complete_dependency_refined_repacked3844_v1','complete_dependency_refined_repacked3845_v1',1),
 ('heptatorch.cumprod3844-retain800.paired-native.v1','heptatorch.storagegrowth3845-retain800.paired-native.v1',1),
 (" need(set(pair['inputs'])==set(map(str,expected_inputs))and len(expected_inputs)==31,'all31 whole paired producer inputs')", " expected_inputs|={p for p in(runtime/'source-package').rglob('*')if p.is_file()}\n need(set(pair['inputs'])==set(map(str,expected_inputs))and len(expected_inputs)==42,'all42 whole paired producer inputs')",1),
 ('heptatorch.cumprod3844.complete-read-only-physical-admission.v1','heptatorch.storagegrowth3845.complete-read-only-physical-admission.v1',1),
 ('external_call_sites=30931','external_call_sites=30961',1),
 ('unchanged_parent_functions=3839,','unchanged_parent_functions=3843,\n     selected800_changed_functions=[derive.TARGET],selected800_changed_body_whole_inverse=True,\n     parent_reexecution=parent_reproduction,',1),
 ("roots['previous_source_root']/'projection-package'","roots['previous_source_root'].parent/'projection-package'",1)]
 current,jinv=edit(before,edits);ast.parse(current)
 ebefore=(OLD/'source_evidence.py').read_bytes()
 eedits=[('SOURCE=dict(bytes=12608599,sha256="7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb")','SOURCE=dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6")',1),
 ('ORIGINAL_PROJECTED=dict(bytes=11460236,sha256="fe1a7f30cb1e52b3dc6f0aefb12f58ec026c6fc49ee6cb93415c8988a13e5683")','ORIGINAL_PROJECTED=dict(bytes=11464718,sha256="bceb0d72c1f9207788ac9625e4c35ae0cafa576833fcc82e93948715b038aa12")',1),
 ('PROJECTED=dict(bytes=11467620,sha256="985e92519d736ec0b3519a9c7e3e26178583fbfafa6753c7f4b5594309c3378a")','PROJECTED=dict(bytes=11472102,sha256="89236da63b844f92deb6a35dcab1394e567f94bde591206e3d1364ccd1fbc955")',1),
 ('f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d','b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974',1),
 ('NATIVE=dict(bytes=13398016,sha256="918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f")','NATIVE=dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")',1),
 ('==3640','==3641',3),('==31551','==31564',3),('==30804','==30834',1),('==30931','==30961',2),('external_calls=30931','external_calls=30961',1)]
 ecurrent,einv=edit(ebefore,eedits);ast.parse(ecurrent)
 for p in OLD.rglob('*'):
  if p.is_file():save(OUT/'basis3844'/p.relative_to(OLD),p.read_bytes())
 for p in(W/'runtime-package-v2').rglob('*'):
  if p.is_file():save(OUT/'runtime'/p.relative_to(W/'runtime-package-v2'),p.read_bytes())
 for name,b in [('admission.py',current),('source_evidence.py',ecurrent),('admission-inverse.json',encode(jinv)),('evidence-inverse.json',encode(einv)),('parent_reproduction.py',(W/'parent_reproduction.py').read_bytes())]:save(OUT/name,b)
 report=dict(status='COMPLETE_J_E_INVERSES_DERIVED_NOT_EXECUTED',admission=pin(current),evidence=pin(ecurrent),admission_edits=len(jinv['edits']),evidence_edits=len(einv['edits']),source=dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6'),native=dict(bytes=13402112,sha256='033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67'),all_original_native_object_stack_linker_predicates_preserved=True,new_actual_physical_admission=False)
 save(W/'admission-preparation-v1/report.json',encode(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
