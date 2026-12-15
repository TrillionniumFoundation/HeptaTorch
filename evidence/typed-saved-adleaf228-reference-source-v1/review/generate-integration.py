#!/usr/bin/env python3
"""Derive worker/custody/reader from the frozen raw220 reference without importing Torch."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parent;O=R/'generated'
def sh(raw):return hashlib.sha256(raw).hexdigest()
def read(n):return (R/'parent'/n).read_text()
def fn(s,name):
 m=re.search(r'^def '+re.escape(name)+r'\(',s,re.M);assert m,name
 e=re.search(r'^(?:def |class |if __name__)',s[m.end():],re.M)
 return s[m.start():m.end()+e.start()if e else len(s)].rstrip()+'\n'
def replace_fn(s,name,new):
 old=fn(s,name);assert s.count(old)==1;return s.replace(old,new.rstrip()+'\n',1)
def generic(s):
 return s.replace('typed-saved-original220','typed-saved-adleaf228').replace('typed_saved_original220','typed_saved_adleaf228').replace('saved-original220','saved-adleaf228').replace('all16','all20').replace('original16','original20').replace('fixed16','fixed20').replace('full16','full20').replace('COMPLETE16','COMPLETE20')
def dump(n,t):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t)
obs=(O/'reference/reference-observer.py').read_bytes();plan=(O/'reference/fixed-inputs.json').read_bytes()
op='e70bdfe1ea57396fc8975ecfbea11c4707dba5d160f2938379f7d724c2097bc5';pp='500decb9edfd9f0c4cfaee12d6066842b517bf3fc0aebb3dca82c791f9899e5d'
worker=generic(read('reference/reference.py')).replace(op,sh(obs)).replace(pp,sh(plan))
worker=worker.replace('==16','==20').replace('cases=16,lifetimes=16','cases=20,lifetimes=20')
worker=worker.replace('saved_events=0,public_accesses=0','saved_events=0,public_accesses=0,backward_calls=0,gradient_accesses=0')
worker=worker.replace("and len(value['public_accesses'])==row['public_accesses'],","and len(value['public_accesses'])==row['public_accesses']\n                         and len(value['backward_calls'])==row['backward_calls']\n                         and len(value['gradient_accesses'])==row['gradient_accesses'],")
worker=worker.replace("counts['public_accesses']+=row['public_accesses']","counts['public_accesses']+=row['public_accesses']\n            counts['backward_calls']+=row['backward_calls'];counts['gradient_accesses']+=row['gradient_accesses']")
worker=worker.replace("torch_version=torch.__version__,python=", "torch_version=torch.__version__,torch_git_version=torch.version.git_version,python=")
dump('reference/reference.py',worker)
collector=generic(read('reference/collect.py')).replace(op,sh(obs)).replace(pp,sh(plan)).replace('== 16','== 20')
dump('reference/collect.py',collector)
dump('reference/reference_support.py',read('reference/reference_support.py'))
dump('reader/reader_support.py',read('reader/reader_support.py'))
pins={n:dict(bytes=len((O/'reference'/n).read_bytes()),sha256=sh((O/'reference'/n).read_bytes()))for n in ('collect.py','fixed-inputs.json','reference-observer.py','reference.py','reference_support.py')}
source_line='SOURCES = '+repr({n:(p['bytes'],p['sha256'])for n,p in pins.items()})
reader=generic(read('reader/reference_records.py'))
reader=re.sub(r'^SOURCES = .*$',lambda m:source_line,reader,count=1,flags=re.M)
reader=reader.replace('==16','==20').replace('== 16','== 20').replace('cases=16,lifetimes=16','cases=20,lifetimes=20')
reader=reader.replace('saved_events=0,public_accesses=0','saved_events=0,public_accesses=0,backward_calls=0,gradient_accesses=0')
reader=reader.replace("and len(value['public_accesses'])==ledger['public_accesses'],'entire original row and ledger')","and len(value['public_accesses'])==ledger['public_accesses']\n             and len(value['backward_calls'])==ledger['backward_calls']\n             and len(value['gradient_accesses'])==ledger['gradient_accesses'],'entire original row and ledger')")
reader=reader.replace("counts['saved_events']+=ledger['saved_events'];counts['public_accesses']+=ledger['public_accesses']","counts['saved_events']+=ledger['saved_events'];counts['public_accesses']+=ledger['public_accesses']\n        counts['backward_calls']+=ledger['backward_calls'];counts['gradient_accesses']+=ledger['gradient_accesses']")
reader=reader.replace("'cases','errors','snapshots','fields','saved_events','public_accesses'","'cases','errors','snapshots','fields','saved_events','public_accesses','backward_calls','gradient_accesses'")
validator='''def lifecycle_states(recipe,release_order):
    roles={};saved=set();states=[]
    def at(label,add=None,drop=None,save=None,release=None):
        if add is not None:roles[add]=None
        if drop is not None:del roles[drop]
        if save is not None:saved.add(save)
        if release is not None:saved.remove(release)
        states.append((label,sorted(roles),sorted(saved)))
    at('created-noAD',add='original');at('requires-grad-leaf');at('seed-created',add='seed')
    if recipe['save_phase']=='after-backward':
        at('backward-before-save');at('public-prior-grad',add='prior_grad')
    at('saved-first',save='first');at('saved-twin',save='twin')
    at('unpacked-same-original',add='unpacked')
    at('backward-after-unpack');at('get-real-grad',add='grad')
    at('release-original',drop='original');at('Saved-only-original-with-grad',drop='unpacked')
    at('revived-same-AD-node',add='revived');at('revived-same-grad',add='same_grad')
    at('accumulate-existing-grad');at('cleared-grad-old-public-survives')
    at('rebuild-grad');at('get-rebuilt-grad',add='rebuilt_grad')
    at('current-requires-grad-false');at('unpack-current-metadata',add='toggled')
    at('current-requires-grad-true');at('stale-saved-current-original')
    at('release-stale-first',release='first');at('release-stale-twin',release='twin')
    at('save-current-Version',save='current');at('drop-revived',drop='revived')
    at('Saved-only-second-with-real-grad',drop='toggled');at('republish-final-original',add='last')
    if release_order=='saved-last':
        at('last-public-first',drop='last');at('last-Saved-reclaims-leaf',release='current')
    else:
        at('last-Saved-first',release='current');at('last-public-reclaims-leaf',drop='last')
    for name in list(roles):at('release-'+name,drop=name)
    return states


def validate_identity(facts):
    need(set(facts)=={'tensor_impl','storage_impl','python_id'}
         and all(type(x)is int and x>0 for x in facts.values()),'three exact raw identity facts')


def validate_grad_image(facts):
    need(type(facts)is dict and type(facts.get('present'))is bool,'actual optional gradient binding')
    if not facts['present']:
        need(set(facts)=={'present'},'absent gradient has no synthesized data')
    else:
        need(set(facts)=={'present','snapshot','identity'},'whole present gradient observation')
        validate_snapshot(facts['snapshot'],0);validate_identity(facts['identity'])


def validate_observation(value,recipe,release_order):
    need(value['case_id']==recipe['case_id']and value['dtype']==recipe['dtype']==0 and value['recipe']==recipe
         and value['release_order']==release_order and value['status']in ('ok','error'),
         'exact original20 recipe, release order and actual outcome')
    for key in ('no_model_expectation_used','actual_SavedVariable','public_unpack_returns_actual_saved_tensor',
                'saved_holder_backward_never_called','does_not_claim_hooks_nonleaf_or_general_autograd',
                'native_error_controls_are_separate'):
        need(value[key]is True,('explicit finite raw AD identity boundary',key))
    need(value['public_unpack_explicit_detach']is False and value['candidate_executed']is False
         and value['holder_kind']=='save_for_backward_without_leaf_input_edge'
         and type(value['backward_executed'])is bool,'raw unpack and actual independent Saved holder')
    states=lifecycle_states(recipe,release_order)
    all_roles={n for _,names,_ in states for n in names}
    timeline=value['timeline'];need(len(timeline)<=len(states),'bounded original20 lifecycle')
    known_roles=set();known_holders=set()
    for item,(label,names,saved)in zip(timeline,states):
        need(item['label']==label and sorted(item['snapshots'])==names and sorted(item['identities'])==names
             and item['saved_owners']==saved,'exact original public and Saved roles at this checkpoint')
        known_roles.update(names);known_holders.update(saved)
        need(set(item['known_holder_weak_liveness'])==known_holders
             and all(type(x)is bool for x in item['known_holder_weak_liveness'].values()),
             'complete actual Saved-holder graph weak liveness')
        need(set(item['known_public_weak_liveness'])==known_roles
             and all(type(x)is bool for x in item['known_public_weak_liveness'].values())
             and type(item['storage_expired'])is bool,'actual weak liveness and storage lifetime without outcome assumptions')
        for name,snap in item['snapshots'].items():
            validate_snapshot(snap,0);validate_identity(item['identities'][name])
        pairs={a+'--'+b:(a,b)for a,b in itertools.combinations(names,2)}
        need(set(item['relations'])==set(pairs),'every directed public alias/Version pair')
        for key,(a,b)in pairs.items():
            relation=item['relations'][key]
            need(set(relation)=={'same_tensor','same_storage','left_version','right_version'}
                 and type(relation['same_tensor'])is bool and type(relation['same_storage'])is bool,
                 'all four directed relationship fields')
            need(relation['left_version']==item['snapshots'][a]['version']
                 and relation['right_version']==item['snapshots'][b]['version']
                 and relation['same_tensor']==(item['identities'][a]['python_id']==item['identities'][b]['python_id'])
                 and relation['same_storage']==(item['identities'][a]['storage_impl']==item['identities'][b]['storage_impl']),
                 'mechanical equality of simultaneously observed identities and Versions')
        expected_bindings={n for n in names if item['identities'][n]['tensor_impl']==value['original_identity']['tensor_impl']}
        need(set(item['gradient_bindings'])==expected_bindings,'actual .grad observed for every current original alias')
        for binding in item['gradient_bindings'].values():validate_grad_image(binding)
    if timeline:
        first=timeline[0]['snapshots']['original']
        need(first['shape']==recipe['shape']and first['strides']==recipe['strides']
             and first['storage_offset']==recipe['offset']*recipe['width']
             and first['physical_hex']==recipe['physical_hex'],'complete original input geometry and bytes')
        validate_identity(value['original_identity'])
        need(value['original_identity']==timeline[0]['identities']['original'],'original identity captured before AD enable and saves')
    if value['status']=='ok':
        need(len(timeline)==len(states)and value['stage']=='complete','whole AD leaf lifecycle including both Saved-only phases')
    else:
        need(type(value['error'])is dict and all(type(value['error'][k])is str for k in ('type','message','traceback')),
             'complete original error preserved')
        for snap in value.get('error_snapshots',{}).values():validate_snapshot(snap,0)
    expected_events=[('save','first','saved-first'),('save','twin','saved-twin'),
        ('check','first','checked-first'),('check','first','check-private-AD-original'),
        ('check','first','check-after-AD-toggle'),
        ('after-mutation-check','first','stale-Version-first-2'),
        ('after-mutation-check','first','stale-Version-first-3'),
        ('after-mutation-check','twin','stale-Version-twin-2'),
        ('after-mutation-check','twin','stale-Version-twin-3'),
        ('save','current','save-current-Version')]
    events=value['saved_events']
    need(len(events)<=len(expected_events)
         and [(e['action'],e['name'],e['label'])for e in events]==expected_events[:len(events)],
         'full Saved access order without prescribing version-error outcomes')
    for event in events:
        if event['action']=='save':
            validate_snapshot(event['saved_snapshot'],0)
            validate_identity(event['saved_identity']);validate_identity(event['source_identity'])
            validate_grad_image(event['gradient_binding'])
            need(event['captured_version']==event['saved_snapshot']['version']
                 and all(type(event[k])is bool for k in ('same_storage_as_source','same_tensor_impl_as_source','same_python_as_source')),
                 'raw captured Version and identity relations')
            need(event['same_storage_as_source']==(event['saved_identity']['storage_impl']==event['source_identity']['storage_impl'])
                 and event['same_tensor_impl_as_source']==(event['saved_identity']['tensor_impl']==event['source_identity']['tensor_impl'])
                 and event['same_python_as_source']==(event['saved_identity']['python_id']==event['source_identity']['python_id']),
                 'only direct equality of simultaneously recorded original identities')
            need(event['holder_needs_input_grad']==[True,False]
                 and event['holder_declared_clear_saved_tensors_on_access']is False
                 and len(event['holder_next_edges'])==1,'declared non-clearing holder and actual input flags/edge census')
            validate_identity(event['holder_trigger_identity'])
            edge=event['holder_next_edges'][0];validate_identity(edge['variable_identity'])
            need(type(edge['input_nr'])is int and edge['input_nr']>=0 and type(edge['node_type'])is str
                 and edge['variable_identity']==event['holder_trigger_identity']
                 and edge['same_tensor_impl_as_source']is False and edge['same_python_as_source']is False
                 and edge['variable_identity']['tensor_impl']!=event['source_identity']['tensor_impl']
                 and edge['variable_identity']['python_id']!=event['source_identity']['python_id'],
                 'actual holder graph edge owns only the independent trigger')
        elif event['action']=='check':
            validate_snapshot(event['snapshot'],0);validate_identity(event['identity'])
            validate_grad_image(event['gradient_binding'])
            need(event['version']==event['snapshot']['version'],'unmodified check Version')
        else:
            need(event['outcome']in ('exception','returned'),'actual mutation-check outcome retained')
            if event['outcome']=='returned':
                validate_snapshot(event['snapshot'],0);validate_identity(event['identity'])
            else:
                need(all(type(event['error'][k])is str for k in ('type','message','traceback')),
                     'full original mismatch exception')
    access_order=[('unpacked','first','unpacked-same-original'),('revived','first','revived-same-AD-node'),
                  ('toggled','first','unpack-current-metadata'),('last','current','republish-final-original')]
    accesses=value['public_accesses']
    need(len(accesses)<=len(access_order)
         and [(a['name'],a['saved'],a['label'])for a in accesses]==access_order[:len(accesses)],
         'four raw public unpack requests in order')
    states_by_label={s['label']:s for s in timeline}
    for access in accesses:
        validate_identity(access['identity']);validate_grad_image(access['gradient_binding'])
        need(type(access['version'])is int and access['version']>=0
             and access['public_unpack_explicit_detach']is False,'unmodified public access')
        if access['label']in states_by_label:
            state=states_by_label[access['label']]
            need(access['identity']==state['identities'][access['name']]
                 and access['version']==state['snapshots'][access['name']]['version'],
                 'raw public access and immediately recorded checkpoint agree')
    backwards=value['backward_calls']
    expected_backward=([('original','backward-before-save')]if recipe['save_phase']=='after-backward'else[])
    expected_backward+=[('unpacked','backward-after-unpack'),('revived','accumulate-existing-grad'),('revived','rebuild-grad')]
    need(len(backwards)<=len(expected_backward)
         and [(b['source'],b['label'])for b in backwards]==expected_backward[:len(backwards)]
         and value['backward_executed']==bool(backwards),'every actual successful backward call, in original order')
    for call in backwards:
        need(call['retain_graph']is False and call['create_graph']is False,'exact explicit backward flags')
        for side in ('before','after'):
            part=call[side];validate_snapshot(part['leaf'],0)
            validate_identity(part['identity']);validate_grad_image(part['gradient_binding'])
    gradient_access=value['gradient_accesses']
    expected_gradient=([('prior_grad','original','public-prior-grad')]if recipe['save_phase']=='after-backward'else[])
    expected_gradient+=[('grad','unpacked','get-real-grad'),('same_grad','revived','revived-same-grad'),
                       ('rebuilt_grad','revived','get-rebuilt-grad')]
    need(len(gradient_access)<=len(expected_gradient)
         and [(g['name'],g['source'],g['label'])for g in gradient_access]==expected_gradient[:len(gradient_access)],
         'every actual public .grad access')
    for access in gradient_access:
        validate_identity(access['identity']);validate_snapshot(access['snapshot'],0)
        if access['label']in states_by_label:
            state=states_by_label[access['label']]
            need(access['identity']==state['identities'][access['name']]
                 and access['snapshot']==state['snapshots'][access['name']],
                 'gradient access equals its complete immediate observation')
    if value['status']=='ok':
        need(len(events)==10 and len(accesses)==4
             and len(backwards)==len(expected_backward)and len(gradient_access)==len(expected_gradient)
             and set(value['final_tensor_weak_liveness'])==all_roles,'complete fixed AD leaf events and public roles')
    need(set(value['final_holder_weak_liveness'])<= {'first','twin','current'}
         and all(type(x)is bool for x in value['final_holder_weak_liveness'].values()),
         'actual final Saved-holder graph weak liveness')
    if value['status']=='ok':need(set(value['final_holder_weak_liveness'])=={'first','twin','current'},'all three holder graph lifetimes')
    need(set(value['final_tensor_weak_liveness'])<=all_roles
         and all(type(x)is bool for x in value['final_tensor_weak_liveness'].values())
         and (value['final_storage_expired']is None or type(value['final_storage_expired'])is bool),
         'actual final weak liveness, not an expected lifetime outcome')
'''
reader=reader[:reader.index('def validate_observation(')]+validator
reader=reader.replace("and report['torch_version'] == '2.15.0+cpu' and report['python'] == str(python),", "and report['torch_version'] == '2.15.0+cpu'\n         and report['torch_git_version'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'\n         and report['python'] == str(python),")
for n in ('record','ordinary_absolute','process','validate_snapshot'):
 assert fn(reader,n)==fn(read('reader/reference_records.py'),n),n
dump('reader/reference_records.py',reader)
summary=generic(read('reader/summarize_reference.py')).replace('==16','==20')
summary=summary.replace("actual_identity_checkpoints=[", "actual_backward_calls=row['backward_calls'],actual_gradient_accesses=row['gradient_accesses'],\n             actual_identity_checkpoints=[")
summary=summary.replace("'known_public_weak_liveness','storage_expired'", "'known_public_weak_liveness','storage_expired','gradient_bindings'")
summary=summary.replace("'known_public_weak_liveness','storage_expired','gradient_bindings'","'known_public_weak_liveness','storage_expired','gradient_bindings','known_holder_weak_liveness'")
summary=summary.replace("final_tensor_weak_liveness=row['final_tensor_weak_liveness'],", "final_tensor_weak_liveness=row['final_tensor_weak_liveness'],\n             final_holder_weak_liveness=row['final_holder_weak_liveness'],")
summary=summary.replace("failures=[r['case_id']for r in rows if r['status']!='ok']","lifetime_failures=[r['case_id']for r in rows if r['final_storage_expired']is not True or any(r['final_tensor_weak_liveness'].values())or any(r['final_holder_weak_liveness'].values())]\n    failures=[r['case_id']for r in rows if r['status']!='ok' or r['case_id']in lifetime_failures]")
summary=summary.replace("observation_errors=failures,Version_normalized=False,fields_normalized=False,","observation_errors=failures,terminal_release_failures=lifetime_failures,Version_normalized=False,fields_normalized=False,")
dump('reader/summarize_reference.py',summary)
# Complete sources always remain self-contained. No generated runtime manifest embeds its own SHA.
files={p.relative_to(O).as_posix():p.read_text()for p in O.rglob('*')if p.is_file()and p.name!='workflow.yml'}
parents={n:read(n)for n in files}
deriv=dict(schema='saved-adleaf228-reference8-whole-inverse-v1',parents=parents,files=files,
 all_before_after=[dict(name=n,before=parents[n],after=files[n])for n in files if parents[n]!=files[n]],
 unchanged=[n for n in files if parents[n]==files[n]],
 original20_plan_bytes_exact=(O/'reference/fixed-inputs.json').read_bytes()==(R/'native/fixed-inputs.json').read_bytes(),
 reader_helpers_unchanged=['record','ordinary_absolute','process','validate_snapshot'],
 actual_Torch=None,actual_HIA=None)
(R/'reference8-derivation.json').write_text(json.dumps(deriv,indent=2)+'\n')
print(json.dumps({'files':{n:dict(bytes=len(t.encode()),sha256=sh(t.encode()))for n,t in files.items()},'unchanged':deriv['unchanged']}))

