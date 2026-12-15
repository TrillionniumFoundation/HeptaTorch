"""Native resource cases; expected recovery tensors come only from retained actual Torch."""
import importlib.util
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    if path.read_bytes()!=raw:raise ValueError('whole loaded dependency unchanged')
    return module
native=load(HERE.parent/'rankn_strided_autograd_v1/native.py','strided_resource_native_predicates')
admission=load(HERE.parent/'rankn_strided_autograd_fix_build_v1/admission.py','strided_resource_complete_build')
s,need=native.s,native.s.need
DUMMY=dict(dtype=0,shape=[1]*5,strides=[1]*5,offset=0,storage_elements=1,physical_hex='0000803f')


def alias(source,geometry):
    words=[geometry['dtype'],len(geometry['shape']),geometry['offset'],geometry['storage_elements'],
           *geometry['shape'],*geometry['strides']]
    raw=struct.pack('<'+'Q'*len(words),*words)
    return (147,1,6,source,s.wire.Payload(raw),len(raw),0,0)


def table_state(run,label):
    memory=run.memory(label)
    rows={str(k):memory.live_rows(k) for k in range(1,9)}
    need(memory.slots==64 and memory.pool==524288,'actual fixed resource envelope')
    return memory,dict(slots=memory.slots,pool=memory.pool,whole_owner_bytes=len(memory.raw),
        owner_sha256=s.sha(memory.raw),live={k:len(v) for k,v in rows.items()},
        free={k:memory.slots-len(v) for k,v in rows.items()},
        all_eight_role_tables_observed=True,descriptor_high_water=memory.q(8))


def pressure(run,target,label):
    dummies,aliases,states=[],[],[]
    while True:
        _,state=table_state(run,label+':count-'+str(len(states)))
        states.append(state);free=state['free']['2']
        need(free>=target,'pressure never passes the selected Storage boundary')
        if free==target:break
        if free-target>=2:
            dummies.append(run.call([s.create(DUMMY)],label+':dummy-'+str(len(dummies)))[0]['value'])
        else:
            need(bool(dummies),'owned plain pressure tensor for one-Storage alias')
            aliases.append(run.call([alias(dummies[0],DUMMY)],label+':one-storage-alias')[0]['value'])
    need(state['free']['1']>=3 and state['free']['3']>=3 and state['free']['6']>=3,
         'Tensor, Version and Buffer row tables have independent headroom')
    need(state['descriptor_high_water']<250,'existing descriptor page covers the new gradient')
    return dict(dummies=dummies,aliases=aliases,states=states,target_free_storage=target)


def release_pressure(run,population,label):
    commands=[(147,1,5,h) for h in population['aliases']]
    commands.extend((147,1,5,h) for h in reversed(population['dummies']))
    run.call(commands,label+':release-pressure')


def create_leaf_seed(run,row,label,with_alias=False):
    leaf=run.call([s.create(row['leaf'])],label+':plain-leaf')[0]['value']
    other=run.call([alias(leaf,row['leaf'])],label+':plain-alias')[0]['value'] if with_alias else None
    run.call([(202,1,1,leaf)],label+':enable-leaf')
    seed=run.call([s.create(row['seeds'][0])],label+':seed')[0]['value']
    return leaf,seed,other


def gradient_matches(run,leaf,view,seed,row,actual,label):
    memory=run.memory(label+':complete-recovered-owner')
    state=memory.state(leaf,view,seed,[leaf,view,seed],[leaf,view,seed])
    expected=actual['outcome']['backward'][0]['after']
    differences=native.observer.compare_state(state,expected,label)
    need(not differences,('whole recovered graph equals actual Torch first backward',differences))
    got=run.call([native.command(3,leaf),native.command(5,s.wire.reference(1)),
                  native.command(6,s.wire.reference(1))],label+':public-gradient')
    handle=got[0]['value'];native.check_wire(state['leaf_gradient'],handle,got[1],got[2])
    run.call([native.command(7,handle)],label+':release-public-gradient')
    return state


def clear_all(run,leaf,view,seed,label):
    run.call([native.command(4,leaf),native.command(7,view),native.command(7,leaf),
              (147,1,5,seed)],label+':release-all')
    run.memory(label+':all-reclaimed').population([],[])


def resource_case(run,row,actual,kind,free_storage):
    label=kind+'-storage-free-'+str(free_storage)
    leaf,seed,_=create_leaf_seed(run,row,label)
    view=run.call([native.view_command(leaf,row['view'])],label+':view')[0]['value'] if kind=='backward' else None
    owned=[leaf,seed]+([] if view is None else [view])
    run.memory(label+':before-pressure-owner').population(owned,owned)
    crowded=pressure(run,free_storage,label+':pressure')
    limit=run.limit_address_space(label)
    run.call([native.command(5,leaf)],label+':bounded-query-preflight')
    _,boundary=table_state(run,label+':bounded-before-oom')
    operation=native.view_command(leaf,row['view']) if kind=='forward' else native.command(2,view,seed,1)
    request_sha=s.sha(s.wire.packet([operation]))
    run.call([operation],label+':actual-oom',status=3)
    _,after=table_state(run,label+':after-oom-tables')
    need(after==boundary,'all complete pre/post committed resource observations match')
    restored=run.restore_address_space(label)
    release_pressure(run,crowded,label)
    run.memory(label+':after-pressure-release').population(owned,owned)
    replies=run.call([operation],label+':identical-request-recovery')
    need(s.sha(s.wire.packet([operation]))==request_sha,'identical full recovery request')
    if kind=='forward':
        view=replies[0]['value'];run.call([native.command(2,view,seed,1)],label+':recovered-view-backward')
    else:need(replies[0]['value']==1,'same-child graph backward recovered')
    recovered=gradient_matches(run,leaf,view,seed,row,actual,label)
    clear_all(run,leaf,view,seed,label)
    return dict(id=label,status='PASS_ACTUAL_OOM_AND_IDENTICAL_REQUEST_RECOVERY',
        allocation_domain='Storage row growth under actual child soft RLIMIT_AS',free_storage_before=free_storage,actual_error=3,
        address_space_limit=limit,restored_address_space_limit=restored,bounded_owner_before=boundary,
        whole_committed_owner_rollback=True,pressure=crowded,recovered_request_sha256=request_sha,
        recovered_actual_state=recovered,retained_actual_reference_case=actual['id'],
        all_owners_reclaimed=True,intermediate_allocation_failure_site_instrumented=False)


def version_case(run,row,actual):
    label='changed-shared-version'
    leaf,seed,other=create_leaf_seed(run,row,label,with_alias=True)
    view=run.call([native.view_command(leaf,row['view'])],label+':view')[0]['value']
    before=run.memory(label+':before-mutation').tensor(leaf)
    run.call([(204,1,2,other,2,9,0,0)],label+':mutate-through-plain-alias')
    changed=run.memory(label+':after-mutation');root,current=changed.tensor(leaf),changed.tensor(view)
    need(root['storage']==before['storage'] and root['version_handle']==before['version_handle']
         and root['version']==current['version']==before['version']+1
         and current['version_snapshot']==before['version'],'shared Version changes beyond saved snapshot')
    need(root['bound_gradient_node']==0,'no gradient before changed-Version refusal')
    run.call([native.command(2,view,seed,1)],label+':explicit-current-native-boundary',status=7)
    run.call([(147,1,5,other)],label+':release-plain-alias')
    run.memory(label+':after-alias-release').population([leaf,view,seed],[leaf,view,seed])
    run.call([native.command(7,view)],label+':release-old-view')
    fresh=run.call([native.view_command(leaf,row['view'])],label+':view-at-current-version')[0]['value']
    run.call([native.command(2,fresh,seed,1)],label+':backward-current-view')
    state=run.memory(label+':recovered-owner').state(leaf,fresh,seed,[leaf,fresh,seed],[leaf,fresh,seed])
    expected=actual['outcome']['backward'][0]['after']['leaf_gradient']
    need(all(state['leaf_gradient'][key]==expected[key] for key in native.observer.VALUES),
         'new current-version view produces the complete retained AsStrided gradient')
    clear_all(run,leaf,fresh,seed,label)
    return dict(id=label,status='PASS_DECLARED_NATIVE_VERSION_BOUNDARY_AND_RECONSTRUCTION',
        version_before=before['version'],version_after=root['version'],saved_view_version=current['version_snapshot'],
        actual_error=7,whole_committed_owner_rollback=True,reconstructed_view_gradient=state['leaf_gradient'],
        all_owners_reclaimed=True,upstream_mutation_refusal_equivalence_claimed=False)
