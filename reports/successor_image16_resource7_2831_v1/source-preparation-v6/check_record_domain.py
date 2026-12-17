from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import sys

ROOT=Path('/tmp/heptatorch-resource7-source-v6')
PATH=ROOT/'repository/tools/current_runtime/successor_image16_v1/resource_record_domain.py'
spec=importlib.util.spec_from_file_location('tested_original_record_domain',PATH)
domain=importlib.util.module_from_spec(spec);sys.modules[spec.name]=domain;spec.loader.exec_module(domain)
actual_raw=Path('/tmp/root-runtime-recovery-c10d-v3/base-originals/cold-a-v1/aggregate.hepta').read_bytes()
canonical_raw=(ROOT/'repository/tools/current_runtime/source/runtime.hepta').read_bytes()
actual,old=domain.functions(actual_raw),domain.functions(canonical_raw)
g=domain.guard();rejected=[]
def reject(name,fn):
 try:fn()
 except (ValueError,AssertionError,KeyError,TypeError) as e:rejected.append({'name':name,'error':str(e)});return
 raise AssertionError('negative control admitted: '+name)
def changed(name,before,after):
 bodies=dict(actual);raw=bodies[name];assert raw.count(before)==1
 bodies[name]=raw.replace(before,after,1);return bodies
def record(name,before,after):
 reject(name,lambda:domain.record_paths(changed('so_audit_records',before,after),old,g))
record('tag_guard_admits_original3',b'rn_geom_tag:u64 = const() {"value":4}',b'rn_geom_tag:u64 = const() {"value":3}')
record('original_tag_ceiling_changed',b'rnoh_max:u64 = const() {"value":3}',b'rnoh_max:u64 = const() {"value":2}')
record('wrong_complete_row_word',b'v552:u64 = const() {"value":32}',b'v552:u64 = const() {"value":24}')
record('original_kind_and_slot_swapped',b'b59(rnoh_s,rnoh_kind,rnoh_index,rnoh_row)',b'b59(rnoh_s,rnoh_index,rnoh_kind,rnoh_row)')
record('original_refusal_boolean_reversed',b'rnoh_bad:bool = compare.gt(rnoh_tag,rnoh_max)',b'rnoh_bad:bool = compare.lt(rnoh_tag,rnoh_max)')
record('new_write_in_prefix',b'  rnoh_max:u64 = const()',b'  illegal:u64 = call(rnoh_s,rnoh_row,rnoh_kind) {"function":"putw"}\n  rnoh_max:u64 = const()')
def typed(name,before,after):
 reject(name,lambda:domain.typed_paths(changed('typed_descriptor',before,after),old,g))
typed('F64_selector_reaches_original_dtype',b'v1:u64 = const() {"value":4}',b'v1:u64 = const() {"value":3}')
typed('original_ctor_arguments_swapped',b'call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype)',b'call(legacy_s,legacy_rank,legacy_shape,legacy_own,legacy_requires,legacy_dtype)')
typed('original_ctor_return_replaced',b'  ret(v17)\n',b'  zero_bad:u64 = const() {"value":0}\n  ret(zero_bad)\n')
typed('new_ctor_prefix_side_effect',b'  v17:u64 = call(',b'  illegal:u64 = call(legacy_s,legacy_shape,legacy_rank) {"function":"putw"}\n  v17:u64 = call(')
changed_alias=dict(actual);changed_alias['f64ad_previous_typed_descriptor']=changed_alias['f64ad_previous_typed_descriptor'].replace(b'{"value":7}',b'{"value":8}',1)
reject('whole_original_ctor_alias_changed',lambda:domain.typed_paths(changed_alias,old,g))
bad=dict(actual);bad['so_audit_records']=bad['so_audit_records'].replace(b'v551:u64 = const() {"value":9}',b'v551:u64 = const() {"value":8}',1)
reject('untouched_original_scanner_block_changed',lambda:domain.record_inverse(bad,old))
empty={'source_sha256':domain.SOURCE,'length':0,'full_sha256':domain.sha(b''),'tables':{},'nodes':{},'pointer':0,'header':{'slots':0,'next':1}}
public={'source_sha256':domain.SOURCE,'length':512,'full_sha256':'1'*64,'tables':{'6':[[1,1,0x102000001,0,3,0,0,0],[1,0,0,0,0,0,0,0]]},'nodes':{},'pointer':1<<63,'header':{'slots':2}}
private=copy.deepcopy(public);private['tables']['6'][0][3:5]=[1,0]
positive={name:domain.certify_snapshot(s) for name,s in [('empty',empty),('whole_public_Hold_row',public),('whole_private_Hold_row',private)]}
for name,mutate in [
 ('geometry_tag4',lambda s:s['tables']['6'][0].__setitem__(4,4)),
 ('invalid_private_flag',lambda s:s['tables']['6'][0].__setitem__(3,2)),
 ('unread_trailing_word',lambda s:s['tables']['6'][0].__setitem__(7,1)),
 ('dead_payload',lambda s:s['tables']['6'][1].__setitem__(2,1)),
 ('incomplete_row',lambda s:s['tables']['6'][0].pop()),
 ('missing_slot',lambda s:s['tables']['6'].pop()),
 ('wrong_source',lambda s:s.__setitem__('source_sha256','0'*64)),
]:
 state=copy.deepcopy(public);mutate(state);reject(name,lambda state=state:domain.certify_snapshot(state))
baseline=domain.record_paths(actual,old,g);typed_baseline=domain.typed_paths(actual,old,g)
report={'schema':'heptatorch.resource-record-domain.actual-semantic-controls.v1','status':'PASS','rejected':rejected,
        'negative_count':len(rejected),'positive_snapshot_domains':positive,'positive_count':len(positive),
        'record_partitions':len(baseline['partitions']),'typed_partitions':len(typed_baseline['complete_partitions']),
        'first12_controls_bypass_outer_whole_source_pins':True,'full_record_inverse_checked_separately':True,
        'certificate_controls_use_explicit_synthetic_snapshots':True,'synthetic_snapshots_are_not_validated_original_Owners':True,
        'native_or_Torch_executed':False,'original7_qualified':False,
        'producer_sha256':hashlib.sha256(PATH.read_bytes()).hexdigest()}
assert len(rejected)==19
out=ROOT/'record-domain-controls-v1';out.mkdir();(out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','negative_count','positive_count','record_partitions','typed_partitions','native_or_Torch_executed')},sort_keys=True))
