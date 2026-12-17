"""Execute the complete unchanged160 retained-view lifecycles on exact2774 v12."""
import gzip
import hashlib
import json
import struct
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cloud_binding as binding
import typed_observer as observer
import matrix_observer as matrix
profile = binding.load(HERE/'profile.py','typed_retainedview2748_exact_profile', '25b1898e9800b2fb1405024cac2b79dbad796aa58296127cd3a999cc25736ed3')

ACTUAL = profile.ACTUAL
ACTUAL_SOURCE = ACTUAL / 'source'


def full_build():
    """Read every current cold product and direct coordinator terminal in full."""
    top = json.loads((profile.CANDIDATE/'paired/report.json').read_bytes())
    binding.need(top['status']=='PASS_TYPED_CLONE_VIEW_CHAIN2774_PAIRED_COLD_BUILD_ONLY'
        and top['functions']==2774 and top['source']['sha256']==profile.SOURCE
        and top['native_sha256']==profile.NATIVE and top['complete_products_identical']
        and top['all_inputs_unchanged'] and top['complete_parent_inverse'], 'exact successful2774 v12 double cold build')
    files = {}
    def take(path,expected=None):
        path=Path(path);actual=binding.identity(path)
        binding.need(expected is None or actual=={k:expected[k] for k in ('bytes','sha256')},
                     'whole actual cold product or source: '+str(path))
        binding.need(files.setdefault(str(path),actual)==actual,'stable whole current cold input')
        return actual
    take(profile.CANDIDATE/'paired/report.json')
    for path,expected in top['inputs'].items():take(path,expected)
    for record in top['child_reports'].values():take(record['path'],record)
    for label,result in top['builds'].items():
        root=Path(result['path']);take(root/'build.json')
        binding.need(binding.inventory(root)==dict(result['artifacts'],**{'build.json':binding.identity(root/'build.json')}),
                     'complete exact cold directory population')
        for name,expected in result['artifacts'].items():take(root/name,expected)
        build=json.loads((root/'build.json').read_bytes())
        binding.need(build['status']=='PASS_NATIVE_BUILD_ONLY' and not build['objects_reused']
            and build['all_inputs_unchanged'] and build['native_sha256']==profile.NATIVE
            and len(build['processes'])==build['units_planned']+1,
            'both actual compiler/linker process populations')
        owner_processes=[process for process in build['processes'] if process.get('name')=='owners']
        binding.need(len(owner_processes)==1 and owner_processes[0]['input_bytes']==19708
            and owner_processes[0]['input_sha256']=='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e',
            'exact actual owners compiler input establishes the successful trial commit contract')
        take(root/'owners.hepta',dict(bytes=19708,
            sha256='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'))
        for process in build['processes']:
            binding.need(process['exit_code']==0,'every native compiler/linker terminal succeeded')
    for process in top['processes']:
        binding.need(process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
            and not process['timed_out'],'all coordinator terminal streams completed')
    return dict(files=files,source=top['source'],native_sha256=top['native_sha256'],
        functions=top['functions'],paired_artifacts=top['paired_artifacts'],
        source_inverse_independently_regenerated=False,parent_qualification_transferred=False)


def reference(output):
    admission=binding.load(HERE/'reference_admission.py','typed2748_complete_reference_admission',
        '9447b9e73101eb9be51bd222f5cfb605b0cb56a5153d55da10a52718610d547d')
    return admission.reference(binding,profile,output,'retainedview160')

def public_gradient_roundtrip(run, after, leaf, public, capture, expected_state):
    # This is a read-only whole-Owner protocol observer. It never changes the
    # child Owner. First publication replaces the private Tensor slot token;
    # descriptor incarnation, data, geometry, Storage and Version are retained.
    import struct
    before=run.owner('before-first-gradient-publication')
    memory=observer.Memory(before['bytes']);base=observer.scope['base']
    gradient=after['leaf_gradient']['native_identity'];node=gradient['node'];old=gradient['token']
    row=memory.row(1,old);descriptor=memory.node(node)
    binding.need(descriptor[24]==old and descriptor[25]==0 and descriptor[50]==1
        and row[7]==0 and gradient['public_count']==0,'exact private bound gradient before first publication')
    slot=old&0xffffff;row_offset=base.BASE+128+(slot-1)*64
    binding.need(all(memory.q(base.BASE+128+(index-1)*64+8)==1 for index in range(1,slot))
        and row[0]==old>>32 and row[0]<0xffffffff,'first public allocation reuses the exact retired Tensor slot')
    page=memory.q(4096+(node>>8)*8)
    descriptor_offset=memory.start+(page&(base.TAG-1))+(node&255)*672
    binding.need(struct.unpack_from('<84Q',before['bytes'],descriptor_offset)==descriptor,
                 'entire actual descriptor address and incarnation before publication')
    new_token=old+(1<<32)
    result=run.call([(60020,1,3,leaf,0,0,0,0)],'publish-leaf-gradient')[0]
    binding.need(result['value']==new_token and not result['payload'],
                 'first publication returns the exact same descriptor with the next public Tensor generation')
    published=run.owner('after-first-gradient-publication')
    expected=bytearray(before['bytes'])
    struct.pack_into('<Q',expected,row_offset,row[0]+1)
    struct.pack_into('<Q',expected,descriptor_offset+192,new_token)
    struct.pack_into('<Q',expected,descriptor_offset+200,1)
    binding.need(published['bytes']==bytes(expected) and published['length']==before['length'],
                 'first publication changes exactly Tensor generation, descriptor token and public permission in the complete Owner')
    public.append(new_token)
    public_state=capture('public-gradient',expected_state)
    now=public_state['leaf_gradient']['native_identity']
    binding.need({k:v for k,v in now.items() if k not in ('token','public_count')}
        =={k:v for k,v in gradient.items() if k not in ('token','public_count')},
        'all gradient descriptor, Storage, Version, geometry, graph and binding identities remain exact')
    again=run.call([(60020,1,3,leaf,0,0,0,0)],'acquire-second-public-gradient-reference')[0]
    binding.need(again['value']==new_token and not again['payload'],'repeated getter preserves the real public gradient handle')
    acquired=run.owner('after-second-public-gradient-reference')
    expected=bytearray(published['bytes']);struct.pack_into('<Q',expected,descriptor_offset+200,(1<<32)|2)
    binding.need(acquired['bytes']==bytes(expected) and acquired['length']==published['length'],
                 'repeat get changes exactly the complete Owner public count from one to two')
    run.call([(147,1,5,new_token,0,0,0,0)],'return-second-public-gradient-reference')
    returned=run.owner('after-return-second-public-gradient-reference')
    binding.need(returned==published,'repeat get/drop restores every original Owner byte and envelope')
    run.call([(147,1,5,new_token,0,0,0,0)],'release-first-public-gradient-reference')
    public.remove(new_token)
    private=run.owner('after-last-public-gradient-reference')
    expected=bytearray(published['bytes']);struct.pack_into('<Q',expected,descriptor_offset+200,0)
    binding.need(private['bytes']==bytes(expected) and private['length']==published['length'],
                 'last public gradient drop preserves the whole private gradient and changes only public permission')
    return dict(old_private_token=old,new_public_token=new_token,node=node,
        descriptor_incarnation=gradient['incarnation'],complete_owner_bytes=before['length'],
        before=hashlib.sha256(before['bytes']).hexdigest(),published=hashlib.sha256(published['bytes']).hexdigest(),
        acquired=hashlib.sha256(acquired['bytes']).hexdigest(),returned=hashlib.sha256(returned['bytes']).hexdigest(),
        final_private=hashlib.sha256(private['bytes']).hexdigest(),whole_owner_contract_verified=True)


def acquire_bound(run,target,family,label,owned,public):
    before=run.owner(label+':before')
    memory=observer.Memory(before['bytes']);node=memory.node(memory.row(1,target)[6])
    binding.need(node[48]>0,'actual bound gradient before public acquire')
    descriptor=memory.node(node[48]);old_token=descriptor[24]
    old=memory.tensor(old_token,require_public=False)
    result=run.call([(family,1,3,target,0,0,0,0)],label)[0]
    token=result['value'];binding.need(token>0 and not result['payload'],'real normal public gradient getter')
    after=run.owner(label+':after')
    current=observer.Memory(after['bytes']);fresh=current.tensor(token)
    ignored={'token','public_count','tensor_row_words','descriptor_words'}
    binding.need({k:v for k,v in old.items() if k not in ignored}=={k:v for k,v in fresh.items() if k not in ignored},
        'public getter preserves all complete gradient values, shape, node, incarnation, Storage, Version and bindings')
    binding.need(fresh['public_count']==old['public_count']+1,'exact native reference increment')
    if old['public_count']:
        binding.need(token==old_token,'existing public gradient keeps same handle')
    else:
        binding.need(token!=old_token and fresh['public_count']==1,'first getter retires private generation and publishes one actual reference')
    base=observer.scope['base'];dpage=memory.q(4096+(old['node']>>8)*8)
    descriptor_at=memory.start+(dpage&(base.TAG-1))+(old['node']&255)*672
    intervals=[(descriptor_at+192,descriptor_at+208)]
    for value in {old_token,token}:
        at=base.BASE+128+((value&0xffffff)-1)*64
        intervals.append((at,at+64))
    a=bytearray(before['bytes']);b=bytearray(after['bytes'])
    # The exact compiled owners.make_trial allocates while the old Owner is
    # live; successful step_impl drops the old buffer and returns the trial.
    # These host intervals are distinct from Tensor/Storage/Version identities.
    length=before['length'];old_pointer=before['pointer'];new_pointer=after['pointer']
    binding.need(type(length) is int and length>0
        and length==after['length']==len(a)==len(b)
        and type(old_pointer) is int and type(new_pointer) is int
        and 0<old_pointer<=(1<<64)-length and 0<new_pointer<=(1<<64)-length,
        'public acquire preserves the complete nonempty representable Owner extent')
    binding.need(old_pointer+length<=new_pointer or new_pointer+length<=old_pointer,
        'successful getter commits a disjoint trial Owner allocated while the old Owner was live')
    original_length=len(a)
    for lo,hi in intervals:
        binding.need(0<=lo<=hi<=original_length,'every declared publication delta interval is bounded')
        a[lo:hi]=bytes(hi-lo);b[lo:hi]=bytes(hi-lo)
        binding.need(len(a)==len(b)==original_length,'whole Owner comparison preserves both exact byte extents')
    binding.need(a==b,'every Owner byte outside exact Tensor rows and descriptor publication words unchanged')
    if token not in owned:owned.append(token)
    public[token]=public.get(token,0)+1
    matrix.population(after['bytes'],owned,public)
    return token

def main():
    output=HERE.parent/'native160-v1';output.mkdir(parents=True,exist_ok=False)
    cold=full_build();binding.save(output/'cold-products-before.json',cold)
    old,transport,sources=binding.configure_transport()
    expected,actual=reference(output/'actual-complete-readback.json')
    for p in sorted(HERE.iterdir()):
        if p.is_file():sources[str(p)]=binding.identity(p)
    rows=[];sessions=[];failures=[]
    for index,reference_row in enumerate(expected):
        recipe=reference_row['recipe'];directory=output/('case-%04d'%index);directory.mkdir()
        run=old.Runner(profile.BINARY,directory,owner_cas=True)
        observed=[];differences=[];row=None
        try:
            leaf=run.call([old.s.create(recipe['leaf'])],'typed-leaf-factory')[0]['value']
            seeds=[run.call([old.s.create(literal)],'typed-seed-%d-factory'%i)[0]['value'] for i,literal in enumerate(recipe['seeds'])]
            run.call([(202,1,1,leaf)],'enable-leaf-autograd')
            owned=[leaf]+seeds;public={token:1 for token in owned};clones=[];held=[]
            view=None;private_view=None;view_release=None
            def capture(label,wanted):
                owner=run.owner(label)
                value=matrix.state(owner['bytes'],leaf,view,clones,seeds,held,owned,public)
                diff=matrix.compare(value,wanted,label)
                observed.append(dict(label=label,state=value,owner=dict(bytes=owner['length'],sha256=hashlib.sha256(owner['bytes']).hexdigest()),differences=diff))
                differences.extend(diff)
                binding.need(not diff,'all actual typed retained numerical, full Owner, graph and lifetime identities: '+label)
                return value
            binding.need(len(reference_row['view_constructions'])==1,'one declared direct normal view')
            view_event=reference_row['view_constructions'][0]
            capture('direct-view-before',view_event['before'])
            geometry=recipe['view']
            words=[geometry['dtype'],len(geometry['shape']),geometry['offset'],geometry['storage_elements'],
                *geometry['shape'],*geometry['strides']]
            payload=struct.pack('<'+'Q'*len(words),*words)
            answer=run.call([(211,1,1,leaf,old.s.wire.Payload(payload),len(payload),0,0)],'direct-view-create')[0]
            view=answer['value'];private_view=view
            binding.need(view>0 and view not in owned and not answer['payload'],'fresh direct differentiable view')
            owned.append(view);public[view]=1
            capture('direct-view-after',view_event['after'])
            binding.need(recipe['view_retained'] is True and recipe['view_retain_before_cloning'] is True
                and len(reference_row['view_retentions'])==recipe['view_retain_repeats']==2,
                'exact two normal view retain calls before clone construction')
            for event in reference_row['view_retentions']:
                repeat=event['repeat'];label='view-retain-%d'%repeat
                capture(label+'-before',event['before'])
                answer=run.call([(60025,1,8,view,0,0,0,0)],label)[0]
                binding.need(answer['value']==1 and not answer['payload'],'actual normal view retain_grad')
                queried=run.call([(60025,1,9,view,0,0,0,0)],label+'-query')[0]
                binding.need(queried['value']==1 and not queried['payload'],'actual retained-view flag remains true')
                capture(label+'-after',event['after'])
            for event in reference_row['constructions']:
                i=event['index'];capture('clone-%d-before'%i,event['before'])
                source=view if i==0 else clones[-1]
                result=run.call([(60020,1,1,source,0,0,0,0)],'clone-%d-create'%i)[0]
                token=result['value'];binding.need(token not in owned and not result['payload'],'fresh actual typed clone')
                clones.append(token);owned.append(token);public[token]=1
                capture('clone-%d-after'%i,event['after'])
            def release_public_view(release):
                nonlocal view,view_release
                binding.need(view is not None and clones and release['phase'] in ('before-first','after-first'),
                    'declared ordinary public view release keeps its actual surviving clone root')
                capture('direct-view-public-release-before',release['before'])
                before_owner=run.owner('direct-view-public-release-whole-before')
                before_view=observer.Memory(before_owner['bytes']).tensor(private_view)
                binding.need(before_view['public_count']==1 and before_view['internal_references']==1
                    and before_view['graph_references']==before_view['view_children']==0
                    and before_view['retains_grad'] is True
                    and bool(before_view['bound_gradient_node'])==(release['phase']=='after-first'),
                    'one public reference and exact incoming clone edge with the declared retained-view binding')
                run.call([(211,1,4,view,0,0,0,0)],'direct-view-release-public')
                del public[view];view=None
                after_owner=run.owner('direct-view-public-release-whole-after')
                after_view=observer.Memory(after_owner['bytes']).tensor(private_view,require_public=False)
                expected_view=dict(before_view)
                expected_view['public_count']=0
                expected_view['descriptor_words']=list(before_view['descriptor_words'])
                expected_view['descriptor_words'][25]=0
                binding.need(after_view==expected_view,
                    'private clone parent keeps exact values, geometry, generation, pointers, owners and incoming edge after public release')
                matrix.population(after_owner['bytes'],owned,public)
                capture('direct-view-public-release-after',release['after'])
                view_release=dict(token=private_view,node=after_view['node'],incarnation=after_view['incarnation'],
                    phase=release['phase'],public_count=0,internal_references=1,
                    retained_gradient_node=after_view['bound_gradient_node'],
                    entire_private_view_descriptor_and_rows_preserved=True,
                    reference_python_wrapper_alive=release['python_wrapper_alive'],
                    reference_tensor_impl_expired=release['tensor_impl_expired_after'],
                    Python_wrapper_lifetime_not_equated_to_native_private_descriptor=True)
            if recipe['release_view_phase']=='before-first':
                release_public_view(reference_row['view_public_release'])
            elif recipe['release_view_phase']=='keep':
                binding.need(reference_row['view_public_release'] is None,'retained view remains public until final release')
            else:
                binding.need(recipe['release_view_phase']=='after-first'
                    and reference_row['view_public_release']['phase']=='after-first',
                    'late public view release follows the first actual backward and gradient hold')
            for event in reference_row['retentions']:
                i,repeat=event['index'],event['repeat'];label='retain-%d-%d'%(i,repeat)
                capture(label+'-before',event['before'])
                answer=run.call([(60025,1,8,clones[i],0,0,0,0)],label)[0]
                binding.need(answer['value']==1 and not answer['payload'],'normal actual retain_grad')
                queried=run.call([(60025,1,9,clones[i],0,0,0,0)],label+'-query')[0]
                binding.need(queried['value']==1 and not queried['payload'],'same actual retained flag')
                capture(label+'-after',event['after'])
            for event in reference_row['backward']:
                i=event['index'];label='backward-%d'%i
                capture(label+'-before',event['before'])
                if clones:
                    binding.need(recipe['backward_root']=='last-clone' and recipe['native_backward_family']==60025,
                        'normal retained clone chain uses its original explicit retain_graph command')
                    command=(60025,1,2,clones[-1],seeds[event['seed_index']],1,0,0)
                else:
                    binding.need(view is not None and recipe['backward_root']=='view'
                        and recipe['native_backward_family']==217 and event['retain_graph'] is True
                        and event['create_graph'] is False,
                        'standalone normal view uses the exact fixed retained-graph family217 contract')
                    # Complete typed_autograd217_command has action1 backward and
                    # reserves words5..7 as zero. It has no retain_graph wire flag.
                    command=(217,1,1,view,seeds[event['seed_index']],0,0,0)
                answer=run.call([command],label)[0]
                binding.need(answer['value']==1 and not answer['payload'],'real normal typed retained root backward')
                capture(label+'-after',event['after'])
                for j,target in enumerate([leaf]+([] if view is None else [view])+clones):
                    family=60020 if j==0 else 60025
                    token=acquire_bound(run,target,family,label+'-hold-%d'%j,owned,public)
                    held.append(token)
                capture(label+'-after-hold',event['after_hold'])
                if 'public_view_release' in event:
                    binding.need(i==0 and recipe['release_view_phase']=='after-first'
                        and event['public_view_release']==reference_row['view_public_release'],
                        'the one late view release is bound to the complete actual first-backward event')
                    release_public_view(event['public_view_release'])
                if 'clear_gradients' in event:
                    clear=event['clear_gradients'];capture(label+'-before-clear',clear['before'])
                    for j,target in enumerate([leaf]+([] if view is None else [view])+clones):
                        family=60020 if j==0 else 60025
                        answer=run.call([(family,1,4,target,0,0,0,0)],label+'-clear-%d'%j)[0]
                        binding.need(answer['value']==1 and not answer['payload'],'normal actual typed bound-gradient clear')
                    capture(label+'-after-clear',clear['after'])
            capture('final-normal-state',reference_row['final'])
            dropped=0
            while held:
                token=held.pop()
                run.call([(147,1,5,token,0,0,0,0)],'release-held-gradient-%d'%dropped)
                public[token]-=1
                if not public[token]:del public[token];owned.remove(token)
                matrix.population(run.owner('after-held-gradient-release-%d'%dropped)['bytes'],owned,public)
                dropped+=1
            capture('after-all-held-gradients-released',reference_row['released_held_gradients'])
            for i in range(len(clones)-1,-1,-1):
                token=clones.pop();run.call([(60025,1,7,token,0,0,0,0)],'release-clone-%d'%i)
                owned.remove(token);del public[token]
                if not clones and view is None:
                    owned.remove(private_view);private_view=None
                matrix.population(run.owner('after-clone-release-%d'%i)['bytes'],owned,public)
            if view is not None:
                run.call([(211,1,4,view,0,0,0,0)],'release-final-public-view')
                owned.remove(view);del public[view];view=None;private_view=None
                matrix.population(run.owner('after-final-public-view-release')['bytes'],owned,public)
            binding.need(view is None and private_view is None,'every public or graph-owned direct view reclaimed')
            run.call([(211,1,4,leaf,0,0,0,0)],'release-leaf')
            owned.remove(leaf);del public[leaf]
            matrix.population(run.owner('after-leaf-release')['bytes'],owned,public)
            for i,seed in enumerate(seeds):
                run.call([(147,1,5,seed,0,0,0,0)],'release-seed-%d'%i)
                owned.remove(seed);del public[seed]
                matrix.population(run.owner('after-seed-release-%d'%i)['bytes'],owned,public)
            binding.need(not owned and not public,'all actual owned graph, gradients, values and seeds reclaimed')
            row=dict(id=recipe['id'],recipe=recipe,observed=observed,differences=differences,
                view_calls=1,view_retention_calls=len(reference_row['view_retentions']),view_public_release=view_release,
                reference_view_tensor_impl_lifetime=reference_row['view_tensor_impl_lifetime'],
                standalone_view_backward=not reference_row['constructions'],
                clone_calls=len(reference_row['constructions']),backward_calls=4,
                retention_calls=len(reference_row['retentions']),all_original_tensor_owner_predicates=True,outer_owner_success_mapping_predicate=True,
                exact_public_reference_census=True,complete_owner_reclamation=True)
            rows.append(row);binding.save(directory/'result.json',row)
        except BaseException as error:
            failure=dict(index=index,id=recipe['id'],error_type=type(error).__name__,error=str(error),
                traceback=traceback.format_exc(),observed=observed,differences=differences)
            failures.append(failure);binding.save(directory/'failure.json',failure)
        finally:
            run.finish()
        session=dict(index=index,directory=directory.name,exit_code=run.session.exit_code,
            stdout_EOF=True,stderr_EOF=True,frames=run.calls,owner_observations=run.owners,
            rollback_frames=run.rollbacks,owner_storage=run.cas.report())
        sessions.append(session)
        print(json.dumps(dict(index=index,id=recipe['id'],passed=row is not None,session=session,
            failure=None if row is not None else dict(error_type=failures[-1]['error_type'],error=failures[-1]['error'])),sort_keys=True),flush=True)
    after=full_build();binding.save(output/'cold-products-after.json',after)
    binding.need(after==cold and binding.inventory(ACTUAL)==actual['files']
        and {p:binding.identity(p) for p in sources}==sources,'all full source/cold/reference original bytes unchanged')
    report=dict(schema='heptatorch.typed-retainedview2774-v12.normal160-native.v1',
        status='PASS_TYPED_RETAINED_VIEW2774_V12_NORMAL160_NATIVE' if len(rows)==160 and not failures else 'FAIL_TYPED_RETAINED_VIEW2774_V12_NORMAL160_NATIVE',
        rows=rows,sessions=sessions,failures=failures,source=profile.SOURCE,native=profile.NATIVE,
        sources=sources,actual_reference=actual,original_transport_proof=transport,
        native_executed=True,actual_torch_executed=False,new_memory_tampering_tests=False,
        complete_parent_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    binding.save(output/'report.json',report)
    binding.need(len(rows)==160 and not failures,'all160 normal retained-view and clone actual comparisons')


if __name__=='__main__':
    main()
