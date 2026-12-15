#!/usr/bin/env python3
"""Strict raw F32 AD-leaf20 comparison; identity equality is within each runtime only."""
from pathlib import Path
import argparse,hashlib,itertools,json,resource,struct,sys,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,need,sha,dump,module
NATIVE_READER=(11859,'de6127da9cefaf214acbe7317baa8bc159169534899e324492bc092a9db49001')
REFERENCE_READER=(31409,'4891829662ca9fadbb8dc4de097e390c1795f20f6b9c01badb9a9d475fcd66c0')
SUPPORT=(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191')
PLAN=(14316,'77d2d102d32ce405b85bbe2998c5aee6e6b1756237239b96ddb898fa9720cd30')
CORE=(16887,'62664b09dd69bfe415c1e5412936bfcc2438ecb2ce728ba3415decd25b464ff0')
FIELDS=('shape','strides','numel','storage_offset','storage_bytes','version','requires_grad',
        'is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last',
        'dtype','element_width','is_view','base_is_none')
RELATION_FIELDS=('same_tensor','same_storage','left_version','right_version')
SOURCE_SHA='20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f'
ELF_SHA='2a153c1cb2546d8a3a06f4df8e61e3a42b035824ed0394b2857688e518c08c49'
EXPECTED_COUNTS=dict(cases=20,upstream_errors=0,checkpoints=670,timeline_snapshots=2670,timeline_fields=45390,
 relationships=5165,relationship_fields=20660,saved_events=200,saved_snapshot_fields=2040,saved_scalar_fields=240,
 mismatch_accesses=80,tensor_identity_relations=2670,storage_identity_relations=2670,
 saved_identity_relations=120,public_unpacks=80,public_unpack_fields=240,
 private_only_phases=40,storage_lifetime_relations=690,backward_calls=70,gradient_accesses=70)
def exact(a,b):
    return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def pinned(inputs,path,pair):
    return inputs.read(path,dict(bytes=pair[0],sha256=pair[1]))
def compare_rows(plan,cases,refs,core,reference_reader):
    recipes=plan['cases'];need(plan['case_count']==len(recipes)==len(cases)==len(refs)==20,
                             'all20 original AD leaf rows, never shrink the population')
    differences=[];rows=[];weak=[];mismatch_exceptions=[];raw_identities=[]
    counts={key:0 for key in EXPECTED_COUNTS}
    gradient_counts=dict(observations=0,present=0,absent=0,snapshot_fields=0,
                         public_identity_relations=0,public_relation_fields=0,
                         binding_identity_relations=0,binding_relation_fields=0,
                         gradient_access_fields=0,backward_leaf_fields=0)
    def equal(case,label,role,field,native,reference):
        if not exact(native,reference):
            differences.append(dict(case_id=case,label=label,role=role,field=field,native=native,reference=reference))
    for recipe,case,reference in zip(recipes,cases,refs):
        case_id=recipe['case_id'];order=plan['release_order'][case_id]
        need(case['recipe']==reference['recipe']==recipe and case['case_id']==reference['case_id']==case_id
             and case['release_order']==reference['release_order']==order,
             'whole original20 plan, case order and release order')
        need(case['status']=='PASS_NATIVE_ADLEAF_OWNER_ONLY'and case['child_exit']==0
             and len(case['controls'])==31,
             'all original31 controls per lifetime and terminal were independently replayed')
        counts['cases']+=1
        if reference['status']!='ok':
            counts['upstream_errors']+=1
            differences.append(dict(case_id=case_id,label=reference['stage'],role=None,
                field='upstream_outcome',native=case['status'],reference=reference))
            rows.append(dict(case_id=case_id,release_order=order,upstream_status=reference['status'],
                             differences=sum(d['case_id']==case_id for d in differences)))
            continue
        expected_states=reference_reader.lifecycle_states(recipe,order)
        states=tuple(x[0]for x in expected_states)
        native_states={r['label']:r for r in case['timeline']}
        need(tuple(native_states)==states and len(native_states)==len(case['timeline']),
             'all original common checkpoints and release roles')
        physical={r['label']:r for r in case['physical']}
        need(len(physical)==len(case['physical'])and set(states)<=set(physical),
             'unique complete physical checkpoints')
        controls={r['label']:r for r in case['controls']}
        need(len(controls)==len(case['controls'])==31,'all distinct unchanged native controls')
        original=physical['created-noAD']['roles']['original'];rid=reference['original_identity']
        def original_node(p):
            return p['node']==case['original_node']and p['incarnation']==case['original_incarnation']
        def node_identity(p):
            return p['node'],p['incarnation']
        def gradient_node(p,state):
            if not p['gradient_present']:return None
            q=state['audit']['retained_nodes'][str(p['gradient_node'])]
            need(q['incarnation']==p['gradient_uid'],'actual gradient node and incarnation are retained')
            return q
        def relation(p,q):
            return dict(same_tensor=node_identity(p)==node_identity(q),
                        same_storage=p['storage']==q['storage'],
                        left_version=p['version'],right_version=q['version'])
        def reference_relation(image,identity,snapshot):
            return dict(same_tensor=image['identity']['tensor_impl']==identity['tensor_impl'],
                        same_storage=image['identity']['storage_impl']==identity['storage_impl'],
                        left_version=image['snapshot']['version'],right_version=snapshot['version'])
        def gradient_image(label,role,p,reference_image,state,reference_state):
            gradient_counts['observations']+=1
            q=gradient_node(p,state)
            equal(case_id,label,role,'gradient_present',q is not None,reference_image['present'])
            if q is None:
                gradient_counts['absent']+=1
                return None
            gradient_counts['present']+=1
            if not reference_image['present']:return q
            snap=core.snapshot17(q)
            need(set(snap)==set(reference_image['snapshot'])==set(FIELDS),'all17 actual gradient fields')
            for field in FIELDS:
                equal(case_id,label,role,'gradient.'+field,snap[field],reference_image['snapshot'][field])
                gradient_counts['snapshot_fields']+=1
            # Only simultaneous within-runtime TensorImpl/node+UID and Storage relations are compared.
            for name in sorted(reference_state['snapshots']):
                if name not in state['roles']:continue
                actual=relation(q,state['roles'][name])
                wanted=reference_relation(reference_image,reference_state['identities'][name],
                                          reference_state['snapshots'][name])
                for field in RELATION_FIELDS:
                    equal(case_id,label,role+'->'+name,'gradient_relation.'+field,actual[field],wanted[field])
                    gradient_counts['public_relation_fields']+=1
                gradient_counts['public_identity_relations']+=1
            return q
        def original_storage_expired(state):
            return str(original['storage'])not in state['audit']['tables']['2']
        equal(case_id,'lifecycle',None,'checkpoint_labels',list(states),
              [s['label']for s in reference['timeline']])
        reference_states={s['label']:s for s in reference['timeline']}
        need(len(reference_states)==len(reference['timeline'])==len(states),'complete reference lifecycle')
        for label,names,saved_names in expected_states:
            rs=reference_states[label];ns=native_states[label];np=physical[label];counts['checkpoints']+=1
            need(sorted(ns['snapshots'])==names and sorted(np['roles'])==names
                 and sorted(np['audit']['saved'])==saved_names,'exact native planned roles and Saved ownership')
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
            for pair,reference_values in rs['relations'].items():
                if pair not in ns['relations']:continue
                native_values=ns['relations'][pair]
                need(set(native_values)==set(reference_values)==set(RELATION_FIELDS),
                     'all four values in the original left/right direction')
                counts['relationships']+=1
                for field in RELATION_FIELDS:
                    equal(case_id,label,pair,field,native_values[field],reference_values[field])
                    counts['relationship_fields']+=1
            original_roles={name for name,p in np['roles'].items()if original_node(p)}
            equal(case_id,label,None,'original_alias_gradient_binding_roles',
                  sorted(original_roles),sorted(rs['gradient_bindings']))
            bindings={}
            for role,image in rs['gradient_bindings'].items():
                if role not in original_roles:continue
                bindings[role]=gradient_image(label,role,np['roles'][role],image,np,rs)
            for a,b in itertools.combinations(sorted(bindings),2):
                ga,gb=bindings[a],bindings[b]
                ra,rb=rs['gradient_bindings'][a],rs['gradient_bindings'][b]
                if ga is None or gb is None or not ra['present']or not rb['present']:continue
                actual=relation(ga,gb);wanted=reference_relation(ra,rb['identity'],rb['snapshot'])
                for field in RELATION_FIELDS:
                    equal(case_id,label,a+'--'+b,'gradient_binding_relation.'+field,actual[field],wanted[field])
                    gradient_counts['binding_relation_fields']+=1
                gradient_counts['binding_identity_relations']+=1
            equal(case_id,label,None,'original_Storage_expired',original_storage_expired(np),rs['storage_expired'])
            counts['storage_lifetime_relations']+=1
            if label in ('Saved-only-original-with-grad','Saved-only-second-with-real-grad'):
                retained=np['audit']['retained_nodes'];p=retained[str(case['original_node'])]
                need(not original_roles and original_node(p)and p['saved_private']>0
                     and p['gradient_present']==1 and gradient_node(p,np)is not None,
                     'real Saved-only private original and owned gradient; other public gradient/seed roles may remain')
                equal(case_id,label,None,'original_public_aliases_absent_in_Saved_only',[],
                      sorted(name for name,facts in rs['identities'].items()
                             if facts['tensor_impl']==rid['tensor_impl']))
                counts['private_only_phases']+=1
        events=(
            ('save','first','saved-first','saved-first'),
            ('save','twin','saved-twin','saved-twin'),
            ('check','first','checked-first','saved-twin'),
            ('check','first','check-private-AD-original','Saved-only-original-with-grad'),
            ('check','first','check-after-AD-toggle','current-requires-grad-false'),
            ('after-mutation-check','first','stale-Version-first-2','stale-Version-first-2'),
            ('after-mutation-check','first','stale-Version-first-3','stale-Version-first-3'),
            ('after-mutation-check','twin','stale-Version-twin-2','stale-Version-twin-2'),
            ('after-mutation-check','twin','stale-Version-twin-3','stale-Version-twin-3'),
            ('save','current','save-current-Version','save-current-Version'))
        equal(case_id,'saved-events',None,'action_order',[(a,n,l)for a,n,l,_ in events],
              [(e['action'],e['name'],e['label'])for e in reference['saved_events']])
        need(len(reference['saved_events'])==len(events),'all ten actual Saved observations')
        native_events={e['label']:e for e in case['saved_events']}
        need(len(native_events)==len(case['saved_events'])==13,'all13 original native save/check/unpack/release events')
        for event,(action,name,label,physical_label)in zip(reference['saved_events'],events):
            counts['saved_events']+=1
            if action=='after-mutation-check':
                control=controls[physical_label]
                need(control['error']==6 and control['whole_owner_unchanged']is True,
                     'unchanged Version error and complete Owner rollback')
                equal(case_id,label,name,'saved_access_refused',True,event['outcome']=='exception')
                if event['outcome']=='exception':
                    equal(case_id,label,name,'exception_type','RuntimeError',event['error']['type'])
                    mismatch_exceptions.append(dict(case_id=case_id,label=label,original_error=event['error']))
                else:
                    differences.append(dict(case_id=case_id,label=label,role=name,field='returned_after_mutation',
                        native={'status':6,'whole_owner_unchanged':True},reference=event))
                counts['mismatch_accesses']+=1
                continue
            ps=physical[physical_label];saved=ps['audit']['saved'][name]
            p=ps['audit']['retained_nodes'][str(case['original_node'])]
            native_snapshot=core.snapshot17(p)
            reference_snapshot=event['saved_snapshot']if action=='save'else event['snapshot']
            need(set(native_snapshot)==set(reference_snapshot)==set(FIELDS),'complete17 positive Saved access')
            for field in FIELDS:
                equal(case_id,physical_label,name,field,native_snapshot[field],reference_snapshot[field])
                counts['saved_snapshot_fields']+=1
            words=struct.unpack('<24Q',bytes.fromhex(saved['metadata_hex']))
            native_saved_identity=words[4]==case['original_node']and words[5]==case['original_incarnation']
            facts=event['saved_identity']if action=='save'else event['identity']
            equal(case_id,physical_label,name,'Saved_retains_original_TensorImpl_or_node_UID',
                  native_saved_identity,facts['tensor_impl']==rid['tensor_impl'])
            counts['saved_identity_relations']+=1
            ne=native_events[label];need(ne['action']==action and ne['saved']==saved['token'],
                                        'exact positive native Saved event and actual retained row')
            if action=='save':
                source=ps['roles'][event['source']]
                for field,actual,wanted in (
                    ('captured_version',saved['row'][4],event['captured_version']),
                    ('same_storage_as_source',saved['row'][2]==source['storage'],event['same_storage_as_source']),
                    ('same_tensor_impl_as_source',words[4]==source['node']and words[5]==source['incarnation'],
                     event['same_tensor_impl_as_source'])):
                    equal(case_id,physical_label,name,field,actual,wanted);counts['saved_scalar_fields']+=1
            else:
                equal(case_id,label,name,'checked_version',p['version'],event['version'])
                counts['saved_scalar_fields']+=1
            gradient_image(physical_label,'Saved:'+name,p,event['gradient_binding'],ps,reference_states[physical_label])
        accesses=(('unpacked','first','unpacked-same-original'),('revived','first','revived-same-AD-node'),
                  ('toggled','first','unpack-current-metadata'),('last','current','republish-final-original'))
        equal(case_id,'public-unpacks',None,'all_four_accesses',list(accesses),
              [(a['name'],a['saved'],a['label'])for a in reference['public_accesses']])
        need(len(reference['public_accesses'])==4,'all four original public accesses')
        for access,(role,saved,label)in zip(reference['public_accesses'],accesses):
            ps=physical[label];p=ps['roles'][role];facts=access['identity']
            equal(case_id,label,role,'raw_unpack_version',p['version'],access['version'])
            equal(case_id,label,role,'raw_unpack_original_TensorImpl_or_node_UID',
                  original_node(p),facts['tensor_impl']==rid['tensor_impl'])
            equal(case_id,label,role,'raw_unpack_original_Storage',p['storage']==original['storage'],
                  facts['storage_impl']==rid['storage_impl'])
            ne=native_events[label]
            need(ne['action']=='unpack'and ne['public']==p['token']and ne['original_uid']==p['incarnation'],
                 'full native publication event is same current node and UID')
            gradient_image(label,'unpack:'+role,p,access['gradient_binding'],ps,reference_states[label])
            counts['public_unpacks']+=1;counts['public_unpack_fields']+=3
        expected_backwards=([('original','backward-before-save')]if recipe['save_phase']=='after-backward'else[])
        expected_backwards+=[('unpacked','backward-after-unpack'),('revived','accumulate-existing-grad'),('revived','rebuild-grad')]
        equal(case_id,'backward',None,'all_actual_backward_calls',expected_backwards,
              [(x['source'],x['label'])for x in reference['backward_calls']])
        need(len(reference['backward_calls'])==len(expected_backwards),'complete original real backward call count')
        for call,(role,label)in zip(reference['backward_calls'],expected_backwards):
            position=states.index(label);need(position>0,'backward has complete preceding checkpoint')
            for side,at in (('before',states[position-1]),('after',label)):
                ps=physical[at];p=ps['roles'][role];observed=call[side]
                snap=core.snapshot17(p);need(set(snap)==set(observed['leaf'])==set(FIELDS),'complete17 backward leaf image')
                for field in FIELDS:
                    equal(case_id,label,role,'backward.'+side+'.'+field,snap[field],observed['leaf'][field])
                    gradient_counts['backward_leaf_fields']+=1
                equal(case_id,label,role,'backward.'+side+'.same_original_node_UID',
                      original_node(p),observed['identity']['tensor_impl']==rid['tensor_impl'])
                gradient_image(at,'backward:'+side+':'+role,p,observed['gradient_binding'],ps,reference_states[at])
            equal(case_id,label,role,'retain_graph',False,call['retain_graph'])
            equal(case_id,label,role,'create_graph',False,call['create_graph'])
            counts['backward_calls']+=1
        expected_gets=([('prior_grad','original','public-prior-grad')]if recipe['save_phase']=='after-backward'else[])
        expected_gets+=[('grad','unpacked','get-real-grad'),('same_grad','revived','revived-same-grad'),
                       ('rebuilt_grad','revived','get-rebuilt-grad')]
        equal(case_id,'gradient-access',None,'all_actual_gradient_gets',expected_gets,
              [(x['name'],x['source'],x['label'])for x in reference['gradient_accesses']])
        need(len(reference['gradient_accesses'])==len(expected_gets),'complete original .grad publication count')
        for access,(role,source,label)in zip(reference['gradient_accesses'],expected_gets):
            ps=physical[label];q=ps['roles'][role];leaf=ps['roles'][source];bound=gradient_node(leaf,ps)
            need(bound is not None and node_identity(bound)==node_identity(q),'actual published .grad is the leaf-owned node')
            snap=core.snapshot17(q)
            for field in FIELDS:
                equal(case_id,label,role,'gradient_get.'+field,snap[field],access['snapshot'][field])
                gradient_counts['gradient_access_fields']+=1
            for other in sorted(reference_states[label]['snapshots']):
                actual=relation(q,ps['roles'][other])
                image=dict(identity=access['identity'],snapshot=access['snapshot'])
                wanted=reference_relation(image,reference_states[label]['identities'][other],
                                          reference_states[label]['snapshots'][other])
                for field in RELATION_FIELDS:
                    equal(case_id,label,role+'->'+other,'gradient_get_relation.'+field,actual[field],wanted[field])
                    gradient_counts['public_relation_fields']+=1
                gradient_counts['public_identity_relations']+=1
            counts['gradient_accesses']+=1
        final=physical[states[-1]]
        need(not final['roles']and not final['audit']['retained_nodes']and not final['audit']['saved'],
             'all original leaf/gradient/Saved public and private ownership released')
        equal(case_id,'final',None,'original_Storage_expired',original_storage_expired(final),reference['final_storage_expired'])
        counts['storage_lifetime_relations']+=1
        weak.append(dict(case_id=case_id,
            checkpoints=[dict(label=s['label'],known_public_weak_liveness=s['known_public_weak_liveness'],
                              known_holder_weak_liveness=s['known_holder_weak_liveness'],
                              storage_expired=s['storage_expired'])for s in reference['timeline']],
            final_tensor_weak_liveness=reference['final_tensor_weak_liveness'],
            final_holder_weak_liveness=reference['final_holder_weak_liveness'],
            final_storage_expired=reference['final_storage_expired']))
        raw_identities.append(dict(case_id=case_id,original_identity=rid,
            public_checkpoints=[dict(label=s['label'],identities=s['identities'],
                                     gradient_bindings=s['gradient_bindings'])for s in reference['timeline']],
            saved_events=reference['saved_events'],public_accesses=reference['public_accesses'],
            gradient_accesses=reference['gradient_accesses'],backward_calls=reference['backward_calls'],
            native_original_node=case['original_node'],native_original_UID=case['original_incarnation'],
            numeric_addresses_not_compared_between_runtimes=True))
        rows.append(dict(case_id=case_id,release_order=order,upstream_status=reference['status'],
                         differences=sum(d['case_id']==case_id for d in differences)))
    need(counts['cases']==20,'all20 remain in the denominator')
    if not differences:
        need(counts==EXPECTED_COUNTS,'entire original20 comparison population')
        need(gradient_counts['backward_leaf_fields']==2380
             and gradient_counts['gradient_access_fields']==1190,
             'every whole17 before/after leaf image and public gradient image')
    report=dict(schema='heptatorch.saved-adleaf60001.full17-native-reference.v1',
        status='PASS_FINITE_RAW_SAVED_ADLEAF20'if not differences else'FAIL_FINITE_RAW_SAVED_ADLEAF20',
        counts=counts,gradient_counts=gradient_counts,difference_count=len(differences),case_results=rows,
        native_source_sha256=SOURCE_SHA,native_elf_sha256=ELF_SHA,
        normalize_version=False,normalize_layout=False,normalize_alias_direction=False,
        native_record_replayed=True,reference_record_replayed=True,
        original_weak_liveness_observations=weak,original_raw_identity_observations=raw_identities,
        original_mismatch_exceptions=mismatch_exceptions,
        weak_python_objects_have_no_claimed_native_identity_equivalence=True,
        runtime_numeric_addresses_compared=False,raw_TensorImpl_identity_compared_as_within_run_relations=True,
        native_original_UID_saved_private_retention_and_gradient_ownership_checked=True,
        public_unpack_explicit_detach=False,error_messages_preserved_without_cross_runtime_string_equivalence=True,
        original20_plan_unchanged=True,all620_native_controls_preserved=True,
        actual_gradient_fields_and_simultaneous_identity_relations_compared=True,
        native_executed=False,Torch_executed=False,full_SavedVariable_or_autograd_qualification=False,
        old228_or_noAD16_or_detached219_qualification_transferred=False)
    return report,differences
def compare(native_root,reference_root,repository,native_reader_path,reference_reader_path,inputs):
    need(isinstance(ELF_SHA,str)and len(ELF_SHA)==64,'actual same-run ELF required, template cannot execute')
    native_root=Path(native_root).resolve(strict=True);reference_root=Path(reference_root).resolve(strict=True)
    pinned(inputs,HERE/'reader_support.py',SUPPORT)
    pinned(inputs,native_reader_path,NATIVE_READER);pinned(inputs,reference_reader_path,REFERENCE_READER)
    native_reader=module(native_reader_path,'saved60001_native_original_reader',NATIVE_READER[1],inputs)
    reference_reader=module(reference_reader_path,'saved60001_reference_original_reader',REFERENCE_READER[1],inputs)
    need(tuple(reference_reader.FIELDS)==FIELDS,'entire frozen seventeen-field definition')
    native_proof=native_reader.read_all(native_root,inputs)
    refs,reference_proof=reference_reader.read_all(reference_root,repository,inputs)
    need(native_proof['source_sha256']==SOURCE_SHA and native_proof['elf_sha256']==ELF_SHA
         and native_proof['native_executed']is False and native_proof['Torch_executed']is False,
         'complete original own-source/native replay')
    plan=json.loads(pinned(inputs,native_root/'source/fixed-inputs.json',PLAN))
    core_path=native_root/'source/native/adleaf_core.py';pinned(inputs,core_path,CORE)
    core=module(core_path,'saved60001_original_snapshot_projection',CORE[1],inputs)
    cases=[inputs.json(native_root/r['case_id']/'case.json')for r in plan['cases']]
    result,differences=compare_rows(plan,cases,refs,core,reference_reader)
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
        dump(out/'failure.json',dict(schema='heptatorch.saved-adleaf60001.comparison-reader-failure.v1',
            traceback=traceback.format_exc(),complete_inputs_so_far=inputs.rows,
            native_executed=False,Torch_executed=False))
        raise
if __name__=='__main__':raise SystemExit(main())
