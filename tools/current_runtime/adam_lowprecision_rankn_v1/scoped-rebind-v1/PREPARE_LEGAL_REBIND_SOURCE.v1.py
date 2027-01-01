#!/usr/bin/env python3
"""Prepare a new exact two-callee view-root repair; do not execute a model."""
import ast, hashlib, json, re
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
M=H/'metadata-transpose-first-refusal-v1'
S=H/'metadata-rebind-second-refusal-v1'
P=M/'actual-source-v4/result/package'
R='source82/tools/current_runtime/source/runtime.hepta'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 raw=(P/R).read_bytes();assert pin(raw)==dict(bytes=16105630,sha256='d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395')
 text=raw.decode();defs={m.group(1):m.group(0)for m in re.finditer(r'^fn ([^(]+)\([^\n]*\n.*?^end\n',text,re.M|re.S)};assert len(defs)==4633
 name='adam_rankn_lowp_view_private_base_v1'
 helper='''fn adam_rankn_lowp_view_private_base_v1(start_s:mutbuf,start_node:u64,start_generation:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64,start_generation:u64)
  inherited:u64 = call(start_s,start_node,start_generation) {"function":"rankn_adview_common_private_base"}
  start_zero:u64 = const() {"value":0}
  inherited_ok:bool = compare.ne(inherited,start_zero)
  branch inherited_ok done(inherited) status(start_s,start_node,start_generation)
block status(status_s:mutbuf,status_node:u64,status_generation:u64)
  status_zero:u64 = const() {"value":0}
  prior_status:u64 = call(status_s,status_zero) {"function":"f64selection_low_state_word_r43_v1"}
  prior_ok:bool = compare.eq(prior_status,status_zero)
  branch prior_ok plain(status_s,status_node,status_generation) no()
block plain(plain_s:mutbuf,plain_node:u64,plain_generation:u64)
  plain_result:u64 = call(plain_s,plain_node) {"function":"adam_rankn_lowp_plain_v1"}
  plain_one:u64 = const() {"value":1}
  plain_ok:bool = compare.eq(plain_result,plain_one)
  branch plain_ok private(plain_s,plain_node,plain_generation) no()
block private(private_s:mutbuf,private_node:u64,private_generation:u64)
  private_result:u64 = call(private_s,private_node,private_generation) {"function":"rankn_previous_private_tensor"}
  ret(private_result)
block done(done_value:u64)
  ret(done_value)
block no()
  no_zero:u64 = const() {"value":0}
  ret(no_zero)
end
'''
 changed={};relations=[]
 a='"function":"rankn_adview_common_private_base"';b='"function":"'+name+'"'
 for n in ('to_view_base_node','to_view_base_release'):
  before=defs[n];assert before.count(a)==1;after=before.replace(a,b);assert after.replace(b,a)==before
  changed[n]=after;relations.append(dict(source=n,target=n,before=before,after=after,edits=[dict(before=a,after=b,occurrences=1)]))
 context_names=['rankn_adview_common_private_base','scanad3845_view_state','adam_rankn_lowp_plain_v1','adam_rankn_lowp_basic_v1','adam_rankn_lowp_counts_v1','owned_rankn_adam_geometry','rankn_previous_private_tensor','f64selection_low_state_word_r43_v1','to_view_sync_requires']
 patch=dict(schema='heptatorch.lowp-view-root.scoped-rebind-patch.v1',parent_runtime=pin(raw),changed=changed,additions={name:helper},relations=relations,clone_relations=[],placements={name:'scan3920v1_01.hepta'},context_complete_bodies={n:defs[n]for n in context_names},retired_unused_imports={'scan3920v1_04.hepta':['rankn_adview_common_private_base']},scope='Only two view base callers. Old common and scanad dtype guard unchanged; old success first; status0 then complete lowp plain and original generation/private identity.',native_VM_Torch_executed=False)
 pp=S/'patch-v1/PATCH.json';write(pp,dump(patch));patchpin=pin(pp.read_bytes());write(S/'patch-v1'/f'{name}.hepta',helper.encode())
 source=M/'CONSTRUCT_SCOPED_METADATA113.v4.py';original=source.read_bytes();assert pin(original)==dict(bytes=13445,sha256='9e809fb4caaeda9134dca088b3462a391c03105be3d8f10d3d91817a1544e743')
 value=original.decode();edits=[]
 def edit(a,b):
  nonlocal value
  count=value.count(a);assert count>0,(a,count);value=value.replace(a,b);edits.append(dict(before=a,after=b,occurrences=count))
 edit('Apply scoped metadata/audit and 60014 lookup repairs to the exact fb49 complete113.','Apply two scoped view-root callee repairs to the exact d42 complete113.')
 edit("PARENT_PROFILE=dict(bytes=33807,sha256='b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0')","PARENT_PROFILE=dict(bytes=36380,sha256='b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34')")
 edit("PARENT_ENTRY=dict(bytes=11421,sha256='84dcaa627c5daa7f3700430dfdba9d2ec5872bb81b2e7e383df6121a422666d2')","PARENT_ENTRY=dict(bytes=11421,sha256='a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73')")
 edit("PARENT_RUNTIME=dict(bytes=16095469,sha256='fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80')","PARENT_RUNTIME=dict(bytes=16105630,sha256='d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395')")
 edit("PATCH_PIN=dict(bytes=89965,sha256='91f4cf363e92183b6292c5ec204af7c1b4427c195497a4df9ba09e34463373c9')","PATCH_PIN="+repr(patchpin))
 edit("NAME='current4633-adam-lowp-transposed-moment-scoped-metadata-v4'","NAME='current4634-adam-lowp-transposed-moment-view-root-v1'")
 edit("CHANGED={'scanad3845_previous_descriptor_valid','halfclone2806_global_dtype_audit','rankn_strided60014_command','adam_rankn_lowp_owner_audit_v1'}","CHANGED={'to_view_base_node','to_view_base_release'}")
 edit("ADDED={'adam_rankn_lowp_descriptor_fallback_v1','adam_rankn_lowp_dtype_fallback_v1','adam_rankn_lowp_strided_lookup_v1','adam_rankn_lowp_binding_count_v1','adam_rankn_lowp_binding_census_v1','adam_rankn_lowp_binding_leaf_v1'}","ADDED={'adam_rankn_lowp_view_private_base_v1'}")
 edit("TOUCHED={'scan3920v1_03.hepta','scan3920v1_11.hepta','f32_f64_fill_joint_partition_r40_v1_extra_1.hepta'}","TOUCHED={'scan3920v1_01.hepta','scan3920v1_04.hepta'}")
 edit("len(defs)==4627","len(defs)==4633")
 edit("'exact four old and six new bodies'","'exact two old and one new body'")
 edit("len(patch['clone_relations'])==3,'three complete scoped clones'","len(patch['clone_relations'])==0,'no copied source bodies'")
 old="{'adam_rankn_lowp_descriptor_fallback_v1':'scan3920v1_03.hepta','adam_rankn_lowp_dtype_fallback_v1':'scan3920v1_11.hepta','adam_rankn_lowp_strided_lookup_v1':'f32_f64_fill_joint_partition_r40_v1_extra_1.hepta','adam_rankn_lowp_binding_count_v1':'scan3920v1_11.hepta','adam_rankn_lowp_binding_census_v1':'scan3920v1_11.hepta','adam_rankn_lowp_binding_leaf_v1':'scan3920v1_11.hepta'},'fixed six helper placements'"
 edit(old,"{'adam_rankn_lowp_view_private_base_v1':'scan3920v1_01.hepta'},'one exact helper placement'")
 old="    for n in sorted(required):\n"
 new="    if u=='scan3920v1_04.hepta':\n     retired='rankn_adview_common_private_base';C.need(retired in imports and retired not in required,'exact obsolete import after sole callee replacement');imports.remove(retired)\n    for n in sorted(required):\n"
 edit(old,new)
 edit("'only three complete source units changed'","'only two complete source units changed'")
 edit("'exact six changed source members'","'exact five changed source members'")
 edit("all4627_old_ABI_headers_unchanged=True,all4623_other_old_bodies_unchanged=True","all4633_old_ABI_headers_unchanged=True,all4631_other_old_bodies_unchanged=True")
 edit("all_other61_units_byte_identical=True","all_other62_units_byte_identical=True")
 edit("descriptor_new_domain='complete existing highrank lowprecision plain validator only; old fallback first and state status==0',dtype_audit_new_domain='complete existing highrank lowprecision Owner/binding validator only; old audit first'","view_root_new_domain='only two view callers; full original common first; status0 and complete existing lowp plain then exact original generation/private identity',release_order_unchanged=True,old_common_and_scanad_view_state_unchanged=True")
 edit("cloned_binding_census_preserves_UID_flag_dtype_distinct_overflow_and_exact_counter_checks=True","all_view_held_root_dtype_storage_version_UID_checks_unchanged=True")
 edit("exact_fb49_entry","exact_d42_entry")
 edit("heptatorch.lowp-transposed-moment.","heptatorch.lowp-view-root.")
 edit("PASS_COMPLETE113_SCOPED_METADATA_SOURCE_ONLY","PASS_COMPLETE113_SCOPED_VIEW_ROOT_SOURCE_ONLY")
 assertion="  C.need(nd['rankn_descriptor_valid']==defs['rankn_descriptor_valid'] and nd['publicinspect_lookup_v1']==defs['publicinspect_lookup_v1'],'global descriptor and all public lookup bodies byte-identical')\n"
 edit(assertion,assertion+"  for n in ('rankn_adview_common_private_base','scanad3845_view_state','adam_rankn_lowp_plain_v1','adam_rankn_lowp_owner_audit_v1'):C.need(nd[n]==defs[n],'complete shared predicates unchanged')\n")
 inverse=value
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['occurrences'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse.encode()==original
 ast.parse(value);newfile=S/'CONSTRUCT_SCOPED_VIEW_ROOT113.v1.py';write(newfile,value.encode())
 outer=M/'RUN_SCOPED_METADATA_SOURCE_ONCE.v4.py';oldouter=outer.read_text();assert pin(oldouter.encode())==dict(bytes=3162,sha256='eb7e7e1b92e9036e16deecd2491543cc8a040a22097c90c76c5ef6e47ff8739b')
 ov=oldouter;oe=[]
 for a,b in [('metadata-transpose-first-refusal-v1/actual-source-v4','metadata-rebind-second-refusal-v1/actual-source-v1'),('metadata-transpose-first-refusal-v1/CONSTRUCT_SCOPED_METADATA113.v4.py','metadata-rebind-second-refusal-v1/CONSTRUCT_SCOPED_VIEW_ROOT113.v1.py'),('actual-source-planner-v1/result/package','metadata-transpose-first-refusal-v1/actual-source-v4/result/package'),('actual-source-planner-v1/result/ENTRY.py','metadata-transpose-first-refusal-v1/actual-source-v4/result/ENTRY.py'),('metadata-transpose-first-refusal-v1/patch-v4/PATCH.json','metadata-rebind-second-refusal-v1/patch-v1/PATCH.json')]:
  n=ov.count(a);assert n>0;ov=ov.replace(a,b);oe.append(dict(before=a,after=b,occurrences=n))
 inv=ov
 for e in reversed(oe):assert inv.count(e['after'])==e['occurrences'];inv=inv.replace(e['after'],e['before'])
 assert inv==oldouter;ast.parse(ov);write(S/'RUN_SCOPED_VIEW_ROOT_SOURCE_ONCE.v1.py',ov.encode())
 write(S/'SOURCE_CONTROL_INVERSES.v1.json',dump(dict(constructor=dict(before=original.decode(),after=value,edits=edits),outer=dict(before=oldouter,after=ov,edits=oe),full_forward_inverse=True,all_original_limits_unchanged=True)))
 report=dict(status='PASS_PREPARED_TWO_SCOPED_VIEW_ROOT_CALLEES',parent=pin(raw),patch=patchpin,constructor=pin(value.encode()),outer=pin(ov.encode()),old_body_callee_edits=2,new_helpers=1,whole_source_not_yet_checked=True,native_VM_Torch_executed=False)
 write(S/'patch-v1/REPORT.json',dump(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
