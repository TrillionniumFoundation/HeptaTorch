#!/usr/bin/env python3
"""Strict raw SavedOriginal220 comparison; runtime identities are compared only as within-run relations."""
from pathlib import Path
import argparse,hashlib,itertools,json,resource,struct,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump,module
NATIVE_READER=(11842,'0fafc0f3e3345e51042b3e2e034525ce7f7450f46af7dc4b0045c131250a8b49')
REFERENCE_READER=(25837,'8707e6cb9c044b822fe6457f3dc2425fca3162758deecb695d94ea2a3201223e')
SUPPORT=(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191')
PLAN=(18487,'500decb9edfd9f0c4cfaee12d6066842b517bf3fc0aebb3dca82c791f9899e5d')
CORE=(15188,'c966732a07a970a1a6b9b83d44378f3e7f41d20099af47a1138c3058cf0f8328')
FIELDS=('shape','strides','numel','storage_offset','storage_bytes','version','requires_grad',
        'is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last',
        'dtype','element_width','is_view','base_is_none')
RELATION_FIELDS=('same_tensor','same_storage','left_version','right_version')
SOURCE_SHA='fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa'
ELF_SHA=None
STATES=('created','saved-first','saved-second','first-unpack','second-unpack',
        'released-original-public','released-first-public','only-two-Saved-retain-original',
        'republished-original','same-republished-original','released-twin','mutated-original',
        'release-stale-Version-Saved','resaved-current','drop-revived',
        'only-one-Saved-retains-original','republished-again-same-node-UID')
TAILS={'saved-last':('last-public-release','last-Saved-reclaims-original'),
       'tensor-last':('Saved-release-public-survives','last-public-reclaims-original')}
EVENTS=(
 ('save','old',None,'saved-first'),
 ('save','twin',None,'saved-second'),
 ('check','old','checked-first','saved-second'),
 ('check','old','check-Saved-only','only-two-Saved-retain-original'),
 ('after-mutation-check','old','Version-mismatch-check','Version-mismatch-check'),
 ('after-mutation-check','old','Version-mismatch-unpack','Version-mismatch-unpack'),
 ('save','current',None,'resaved-current'),
 ('check','current','check-after-GC-rollback','only-one-Saved-retains-original'))
ACCESSES=(('first','old','first-unpack'),('second','twin','second-unpack'),
          ('revived','old','republished-original'),('again','twin','same-republished-original'),
          ('final','current','republished-again-same-node-UID'))
EXPECTED_COUNTS=dict(cases=16,upstream_errors=0,checkpoints=304,timeline_snapshots=392,timeline_fields=6664,
 relationships=160,relationship_fields=640,saved_events=128,saved_snapshot_fields=1632,saved_scalar_fields=144,
 mismatch_accesses=32,tensor_identity_relations=392,storage_identity_relations=392,
 saved_identity_relations=96,public_unpacks=80,public_unpack_fields=240,
 private_only_phases=32,storage_lifetime_relations=320)
def exact(a,b):
    return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def pinned(inputs,path,pair):
    return inputs.read(path,dict(bytes=pair[0],sha256=pair[1]))
def compare_rows(plan,cases,refs,core):
    recipes=plan['cases'];need(len(recipes)==len(cases)==len(refs)==16,'all16 original rows, never shrink the population')
    differences=[];rows=[];weak=[];mismatch_exceptions=[];raw_identities=[]
    counts={key:0 for key in EXPECTED_COUNTS}
    def equal(case,label,role,field,native,reference):
        if not exact(native,reference):
            differences.append(dict(case_id=case,label=label,role=role,field=field,native=native,reference=reference))
    for recipe,case,reference in zip(recipes,cases,refs):
        case_id=recipe['case_id'];order=plan['release_order'][case_id]
        need(case['recipe']==reference['recipe']==recipe and case['case_id']==reference['case_id']==case_id
             and case['release_order']==reference['release_order']==order,'whole original plan, case order and release order')
        need(case['status']=='PASS_NATIVE_ORIGINAL_TENSOR_AND_EIGHT_OWNER_TABLES_ONLY'
             and case['child_exit']==0,'all native controls and terminal were independently replayed')
        counts['cases']+=1
        if reference['status']!='ok':
            counts['upstream_errors']+=1
            differences.append(dict(case_id=case_id,label=reference['stage'],role=None,
                field='upstream_outcome',native=case['status'],reference=reference))
        native_states={r['label']:r for r in case['timeline']}
        states=STATES+TAILS[order]
        need(tuple(native_states)==states and len(native_states)==len(case['timeline'])==19,'all19 original native checkpoints')
        physical={r['label']:r for r in case['physical']}
        need(len(physical)==len(case['physical']) and set(states)<=set(physical),'unique complete physical checkpoints')
        controls={r['label']:r for r in case['controls']}
        original=physical['created']['roles']['original'];rid=reference.get('original_identity')
        def original_node(p):
            return p['node']==case['original_node'] and p['incarnation']==case['original_incarnation']
        equal(case_id,'lifecycle',None,'checkpoint_labels',list(states),[s['label']for s in reference['timeline']])
        for rs in reference['timeline']:
            label=rs['label'];ns=native_states[label];np=physical[label];counts['checkpoints']+=1
            equal(case_id,label,None,'public_roles',sorted(ns['snapshots']),sorted(rs['snapshots']))
            equal(case_id,label,None,'saved_owner_roles',sorted(np['audit']['saved']),rs['saved_owners'])
            for role,reference_snapshot in rs['snapshots'].items():
                if role not in ns['snapshots']:continue
                native_snapshot=ns['snapshots'][role]
                need(set(native_snapshot)==set(reference_snapshot)==set(FIELDS),'all17 fields, without normalization')
                counts['timeline_snapshots']+=1
                for field in FIELDS:
                    equal(case_id,label,role,field,native_snapshot[field],reference_snapshot[field])
                    counts['timeline_fields']+=1
                p=np['roles'][role];facts=rs['identities'][role]
                equal(case_id,label,role,'same_original_TensorImpl_or_node_UID',
                      original_node(p),facts['tensor_impl']==rid['tensor_impl'])
                equal(case_id,label,role,'same_original_Storage',
                      p['storage']==original['storage'],facts['storage_impl']==rid['storage_impl'])
                counts['tensor_identity_relations']+=1;counts['storage_identity_relations']+=1
            equal(case_id,label,None,'directed_pair_keys',sorted(ns['relations']),sorted(rs['relations']))
            for pair,reference_relation in rs['relations'].items():
                if pair not in ns['relations']:continue
                native_relation=ns['relations'][pair]
                need(set(native_relation)==set(reference_relation)==set(RELATION_FIELDS),'all four values in the original left/right direction')
                counts['relationships']+=1
                for field in RELATION_FIELDS:
                    equal(case_id,label,pair,field,native_relation[field],reference_relation[field])
                    counts['relationship_fields']+=1
            retained=np['audit']['retained_nodes']
            equal(case_id,label,None,'original_Storage_expired',not bool(retained),rs['storage_expired'])
            counts['storage_lifetime_relations']+=1
            if label in ('only-two-Saved-retain-original','only-one-Saved-retains-original'):
                need(not np['roles'] and set(retained)=={str(case['original_node'])}
                     and original_node(retained[str(case['original_node'])]),'real Saved-only private node and original UID')
                equal(case_id,label,None,'public_roles_empty_during_Saved_only',[],sorted(rs['snapshots']))
                counts['private_only_phases']+=1
        equal(case_id,'saved-events',None,'action_order',[(a,n,l)for a,n,l,_ in EVENTS],
              [(e['action'],e['name'],e.get('label'))for e in reference['saved_events']])
        for event,(action,name,label,physical_label) in zip(reference['saved_events'],EVENTS):
            counts['saved_events']+=1
            if action=='after-mutation-check':
                control=controls[physical_label]
                need(control['error']==6 and control['whole_owner_unchanged']is True,
                     'unchanged native Version error and complete Owner rollback')
                equal(case_id,label,name,'saved_access_refused',True,event['outcome']=='exception')
                if event['outcome']=='exception':
                    equal(case_id,label,name,'exception_type','RuntimeError',event['error']['type'])
                    mismatch_exceptions.append(dict(case_id=case_id,label=label,original_error=event['error']))
                else:
                    differences.append(dict(case_id=case_id,label=label,role=name,field='returned_after_mutation',
                        native={'status':6,'whole_owner_unchanged':True},reference=event))
                counts['mismatch_accesses']+=1
                continue
            pstate=physical[physical_label];saved=pstate['audit']['saved'][name]
            p=pstate['audit']['retained_nodes'][str(case['original_node'])]
            native_snapshot=core.snapshot17(p)
            reference_snapshot=event['saved_snapshot'] if action=='save' else event['snapshot']
            need(set(native_snapshot)==set(reference_snapshot)==set(FIELDS),'complete17 positive Saved access')
            for field in FIELDS:
                equal(case_id,physical_label,name,field,native_snapshot[field],reference_snapshot[field])
                counts['saved_snapshot_fields']+=1
            words=struct.unpack('<24Q',bytes.fromhex(saved['metadata_hex']))
            native_saved_identity=words[4]==case['original_node'] and words[5]==case['original_incarnation']
            facts=event['saved_identity']if action=='save'else event['identity']
            equal(case_id,physical_label,name,'Saved_retains_original_TensorImpl_or_node_UID',
                  native_saved_identity,facts['tensor_impl']==rid['tensor_impl'])
            counts['saved_identity_relations']+=1
            if action=='save':
                source=pstate['roles'][event['source']]
                equal(case_id,physical_label,name,'captured_version',saved['row'][4],event['captured_version'])
                equal(case_id,physical_label,name,'same_storage_as_source',saved['row'][2]==source['storage'],event['same_storage_as_source'])
                equal(case_id,physical_label,name,'same_tensor_impl_as_source',
                      words[4]==source['node']and words[5]==source['incarnation'],event['same_tensor_impl_as_source'])
                counts['saved_scalar_fields']+=2
            else:
                equal(case_id,label,name,'checked_version',p['version'],event['version'])
                counts['saved_scalar_fields']+=1
        equal(case_id,'public-unpacks',None,'all_five_accesses',list(ACCESSES),
              [(a['name'],a['saved'],a['label'])for a in reference['public_accesses']])
        for access,(role,saved,label) in zip(reference['public_accesses'],ACCESSES):
            p=physical[label]['roles'][role];facts=access['identity']
            equal(case_id,label,role,'raw_unpack_version',p['version'],access['version'])
            equal(case_id,label,role,'raw_unpack_original_TensorImpl_or_node_UID',
                  original_node(p),facts['tensor_impl']==rid['tensor_impl'])
            equal(case_id,label,role,'raw_unpack_original_Storage',p['storage']==original['storage'],
                  facts['storage_impl']==rid['storage_impl'])
            counts['public_unpacks']+=1;counts['public_unpack_fields']+=3
        final=physical[states[-1]]
        equal(case_id,'final',None,'original_Storage_expired',not bool(final['audit']['retained_nodes']),reference['final_storage_expired'])
        counts['storage_lifetime_relations']+=1
        weak.append(dict(case_id=case_id,
            checkpoints=[dict(label=s['label'],known_public_weak_liveness=s['known_public_weak_liveness'],
                              storage_expired=s['storage_expired'])for s in reference['timeline']],
            final_tensor_weak_liveness=reference['final_tensor_weak_liveness'],final_storage_expired=reference['final_storage_expired']))
        raw_identities.append(dict(case_id=case_id,original_identity=rid,
            public_checkpoints=[dict(label=s['label'],identities=s['identities'])for s in reference['timeline']],
            saved_events=reference['saved_events'],public_accesses=reference['public_accesses'],
            native_original_node=case['original_node'],native_original_UID=case['original_incarnation'],
            numeric_addresses_not_compared_between_runtimes=True))
        rows.append(dict(case_id=case_id,release_order=order,upstream_status=reference['status'],
                         differences=sum(d['case_id']==case_id for d in differences)))
    need(counts['cases']==16,'all16 remain in the denominator')
    if not differences:need(counts==EXPECTED_COUNTS,'entire original16 comparison population')
    report=dict(schema='heptatorch.original-saved220.full17-native-reference.v1',
        status='PASS_FINITE_RAW_SAVEDORIGINAL16'if not differences else'FAIL_FINITE_RAW_SAVEDORIGINAL16',
        counts=counts,difference_count=len(differences),case_results=rows,
        native_source_sha256=SOURCE_SHA,native_elf_sha256=ELF_SHA,
        normalize_version=False,normalize_layout=False,normalize_alias_direction=False,
        native_record_replayed=True,reference_record_replayed=True,
        original_weak_liveness_observations=weak,original_raw_identity_observations=raw_identities,
        original_mismatch_exceptions=mismatch_exceptions,
        weak_python_objects_have_no_claimed_native_identity_equivalence=True,
        runtime_numeric_addresses_compared=False,raw_TensorImpl_identity_compared_as_within_run_relations=True,
        native_original_UID_and_saved_private_retention_checked=True,
        public_unpack_explicit_detach=False,error_messages_preserved_without_cross_runtime_string_equivalence=True,
        original16_plan_unchanged=True,all336_native_controls_preserved=True,
        native_executed=False,Torch_executed=False,full_SavedVariable_or_autograd_qualification=False,
        detached219_qualification_transferred=False)
    return report,differences
def compare(native_root,reference_root,repository,native_reader_path,reference_reader_path,inputs):
    need(isinstance(ELF_SHA,str)and len(ELF_SHA)==64,'actual same-run ELF required, template cannot execute')
    native_root=Path(native_root).resolve(strict=True);reference_root=Path(reference_root).resolve(strict=True)
    pinned(inputs,HERE/'reader_support.py',SUPPORT)
    pinned(inputs,native_reader_path,NATIVE_READER);pinned(inputs,reference_reader_path,REFERENCE_READER)
    native_reader=module(native_reader_path,'saved220_native_original_reader',NATIVE_READER[1],inputs)
    reference_reader=module(reference_reader_path,'saved220_reference_original_reader',REFERENCE_READER[1],inputs)
    need(tuple(reference_reader.FIELDS)==FIELDS,'entire frozen seventeen-field definition')
    native_proof=native_reader.read_all(native_root,inputs)
    refs,reference_proof=reference_reader.read_all(reference_root,repository,inputs)
    need(native_proof['source_sha256']==SOURCE_SHA and native_proof['elf_sha256']==ELF_SHA
         and native_proof['native_executed']is False and native_proof['Torch_executed']is False,
         'complete original own-source/native replay')
    plan=json.loads(pinned(inputs,native_root/'source/fixed-inputs.json',PLAN))
    core_path=native_root/'source/native/original_core.py';pinned(inputs,core_path,CORE)
    core=module(core_path,'saved220_original_snapshot_projection',CORE[1],inputs)
    cases=[inputs.json(native_root/r['case_id']/'case.json')for r in plan['cases']]
    result,differences=compare_rows(plan,cases,refs,core)
    for row in result['case_results']:
        raw=inputs.read(native_root/row['case_id']/'case.json')
        row['original_native_case']=dict(bytes=len(raw),sha256=sha(raw))
    return result,differences,native_proof,reference_proof
def main():
    p=argparse.ArgumentParser()
    for name in ('native','reference','repository','native-reader','reference-reader','output'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                         'isolated full record comparison')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    out=a.output.resolve();need(not out.exists(),'new independent comparison output')
    out.mkdir(parents=True);inputs=Inputs()
    inputs.read(Path(__file__).resolve(strict=True))
    try:
        result,differences,native_proof,reference_proof=compare(a.native,a.reference,a.repository,
            a.native_reader,a.reference_reader,inputs)
        result['complete_inputs']=inputs.recheck()
        dump(out/'native-proof.json',native_proof);dump(out/'reference-proof.json',reference_proof)
        dump(out/'differences.json',differences);dump(out/'report.json',result)
        print(json.dumps({k:result[k]for k in ('status','counts','difference_count')},sort_keys=True))
        return int(bool(differences))
    except BaseException:
        dump(out/'failure.json',dict(schema='heptatorch.saved220.comparison-reader-failure.v1',
            traceback=traceback.format_exc(),complete_inputs_so_far=inputs.rows,
            native_executed=False,Torch_executed=False))
        raise
if __name__=='__main__':raise SystemExit(main())
