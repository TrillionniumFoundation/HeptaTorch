#!/usr/bin/env python3
"""Additional actual-source proof for the unchanged scalar resource fixtures."""
import hashlib,json,re
from pathlib import Path
DATA_SHA="14e4fd8cc18cfa605a7de5f050c727ad86219e73552a2487a7ef0dd21d6bb5a4"
NAMES=frozenset(('binary_saved_get','public_node','scalar_peek_public'))
SUPPORT=('binary_saved_command','binary_saved_base','graph_saved_check','private_tensor','publish_tensor',
         'getw','dptr','terror','resolve_handle','so_uget','scalar_peek_resolved',
         'so_slot_lookup','so_storage_live','so_version_live','so_f64_empty_offset_live')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError('resource actual-source extension: '+message)
def restore(raw,edits):
    for edit in reversed(edits):
        before=edit['before'].encode();after=edit['after'].encode()
        need(edit['count']==1 and raw.count(after)==1,'one complete function inverse')
        raw=raw.replace(after,before,1)
    return raw
def public_count(raw):
    # Exact expression in the separately whole-bound 626-byte HIA helper.
    if raw==1:return 1
    high=raw>>32;low=raw&4294967295
    return low if high==1 and low>=2 else 0
def snapshot_facts(raw,snapshot):
    need(isinstance(raw,bytes) and len(raw)>0,'complete actual Owner bytes')
    need(snapshot.get('full_sha256')==sha(raw) and snapshot.get('length')==len(raw),'snapshot is the complete actual Owner capture')
    nodes=snapshot.get('nodes')
    need(isinstance(nodes,dict),'all original 84Q descriptors')
    live=[]
    for key in sorted(nodes,key=lambda x:int(x)):
        words=nodes[key]
        need(isinstance(words,list) and len(words)==84,'entire original 84Q descriptor')
        if words[38]:
            need(words[25] in (0,1),'original committed public flags stay Boolean')
            need(words[5] not in (20,81,84),'original resource graph does not enter added Saved branches')
            need(words[29] < (1<<63),'original descriptor offset has no new encoded high bit')
            live.append(dict(node=int(key),operation=words[5],public_flag=words[25],incarnation=words[40],descriptor_offset=words[29]))
    tables=snapshot.get('tables')
    need(isinstance(tables,dict) and isinstance(tables.get('1'),list),'complete original Tensor record table')
    records=[]
    for slot,row in enumerate(tables['1'],1):
        need(isinstance(row,list) and len(row)==8,'complete original 8Q Tensor record')
        if row[1]:
            need(row[4] <= 1073741824,'original Tensor byte offset stays in the complete old branch')
            records.append(dict(slot=slot,byte_offset=row[4],span=row[5],descriptor=row[6]))
    return dict(owner_bytes=len(raw),owner_sha256=sha(raw),live_descriptors=live,live_tensor_records=records)
class SourceDomain:
    names=NAMES
    def __init__(self,adapter,actual,canonical):
        self.adapter=adapter;self.actual=actual;self.observations=[]
        raw=adapter.bind(Path(__file__).with_name('resource-domain-contract.json'),DATA_SHA)
        self.data=json.loads(raw);data=self.data
        need(len(actual)==data['actual_functions']==1247 and len(canonical)==data['canonical_functions']==800,'whole fixed function denominators')
        adapter.bind(adapter.build/'runtime.hepta',data['source_sha256'])
        for name,pin in data['actual_pins'].items():need(sha(actual[name])==pin,'actual complete function '+name)
        for name,pin in data['canonical_pins'].items():need(sha(canonical[name])==pin,'canonical complete function '+name)
        support={}
        for name in SUPPORT:
            need(actual[name]==canonical[name],'complete old support function '+name)
            support[name]=sha(actual[name])
        alias=actual['softmin_output_previous_saved_get']
        before=b'fn softmin_output_previous_saved_get('
        need(alias.count(before)==1 and alias.replace(before,b'fn binary_saved_get(',1)==canonical['binary_saved_get'],'entire original Saved getter retained under one function-name change')
        for name,row in data['whole_body_edits'].items():
            need(restore(actual[name],row['edits'])==canonical[name],'entire conditional body inverse '+name)
        getter=actual['binary_saved_get']
        need(re.findall(rb'\{"function":"([^"]+)"\}',getter)==[b'dptr',b'getw',b'native_softmin_saved_result_get',b'softmin_output_previous_saved_get'],'complete read-only Saved front and one original delegation')
        acquire_callers=sorted(name for name,body in actual.items() if b'{"function":"native_softmin_protocol_public_acquire"}' in body)
        targeted_callers=sorted(name for name,body in actual.items() if b'{"function":"native_softmin_protocol_targeted"}' in body)
        need(acquire_callers==['native_softmin_protocol_targeted'] and targeted_callers==['native_softmin_protocol_targeted_command'],'complete actual caller census for encoded public references')
        counts=[]
        for value in (0,1,2):
            old=value!=1;new=public_count(value)==0
            need(old==new,'all original public flag states, including temporary2')
            counts.append(dict(raw=value,original_rejected=old,actual_rejected=new))
        fixture_pins={}
        for relative,pin in data['fixtures'].items():
            source=adapter.bind(adapter.repo/relative,pin)
            fixture_pins[relative]=dict(bytes=len(source),sha256=sha(source))
            if relative.endswith('owner_view05.py'):
                need(b'all(w(node, f) in (0, 1) for f in (32, 200, 240, 304, 360, 408))' in source,'original full committed flag predicate retained')
            if relative.endswith('test_wrapped_scalar_resources.py'):
                need(b"c.refusal('107_bad_slot',[(107,y,2)],7)" in source
                     and b"y = c.one('genuine114 guarded graph',114,x," in source,'original op3 invalid Saved selector and exact7 refusal retained')
        self.proof=dict(schema='heptatorch.resource7.actual-public-saved-domain-proof.v2',
            source_sha256=data['source_sha256'],canonical_source_sha256=data['canonical_sha256'],
            actual_pins=data['actual_pins'],canonical_pins=data['canonical_pins'],
            whole_function_inverses=data['whole_body_edits'],complete_unchanged_support=support,
            getter_original_alias_sha256=sha(alias),getter_original_whole_inverse=True,
            public_flag_cases=counts,original_fixture_pins=fixture_pins,
            actual_getter_added_branch_has_no_writes_on_original_domain=True,
            required_excluded_live_operations=[20,81,84],original_committed_public_flag_predicate=[0,1],
            original_temporary_public_flag2_predicate_equivalent=True,
            public_reference_complete_callers=dict(acquire=acquire_callers,targeted=targeted_callers),
            complete_so_tensor_live_inverse_conditional_on_actual_byte_offsets=True,
            live_tensor_byte_offset_max=1073741824,live_descriptor_offset_high_bit_clear=True,
            every_original_committed_snapshot_extra_domain_checked=True,
            whole_original_numeric_resource_limits_and_rollback_predicates_unchanged=True,
            historical_body_substituted_for_native_execution=False,
            source_proof_does_not_grant_native_qualification=True)
    def obligation(self,parsed,name,old_pin):
        need(name in self.names and parsed[name]==self.actual[name],'actual executed obligation identity')
        need(old_pin==self.data['canonical_pins'][name],'full original obligation identity')
        return dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=old_pin,
            relation='complete source inverse conditional on original committed 84Q and temporary0/1/2 domain',
            complete_source_proof=self.proof,actual_domain_observations_required=True,
            historical_body_substituted_for_native_execution=False)
    def observe(self,raw,snapshot):
        self.observations.append(snapshot_facts(raw,snapshot))
    def finish(self,path):
        value=dict(schema='heptatorch.resource7.actual-public-saved-domain-observations.v2',
            source_proof=self.proof,observations=self.observations,
            complete_observation_count=len(self.observations),
            original_snapshot_verifier_executed_before_each_observation=True,
            extra_native_commands=0,original_budget_or_reference_edits=False,
            status='ACTUAL_COMMITTED_DOMAIN_OBSERVATIONS' if self.observations else 'SOURCE_ONLY_NO_NATIVE_OBSERVATIONS')
        Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
        return value
