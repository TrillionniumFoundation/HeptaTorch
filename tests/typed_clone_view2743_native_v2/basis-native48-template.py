"""Execute all four actual-Torch-matched normal typed clone lifecycles on exact2732."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
CHAIN = Path('/data/heptatorch-26f138-clone2696-chain168-native-v1/source/tests/clone_chain_native_v1')
sys.path.insert(0,str(CHAIN))
import chain_binding as binding
sys.path.insert(0,str(HERE))
import typed_observer as observer
import matrix_observer as matrix
profile = binding.load(HERE/'profile.py','typed_retain2732_exact_profile', '__PROFILE_SHA__')

ACTUAL = Path('/data/heptatorch-26f138-typed-retain48-reference-v1/actual-private-v1')
ACTUAL_SOURCE = ACTUAL.parent / 'source/tests/typed_retain48_v1'


def full_build():
    """Read every current cold product and direct coordinator terminal in full."""
    top = json.loads((profile.CANDIDATE/'paired-v1/report.json').read_bytes())
    binding.need(top['status']=='PASS_TYPED_CLONE_PAIRED_COLD_BUILD_ONLY'
        and top['functions']==2732 and top['source']['sha256']==profile.SOURCE
        and top['native_sha256']==profile.NATIVE and top['complete_products_identical']
        and top['all_inputs_unchanged'] and top['complete_parent_inverse'], 'exact successful2732 double cold build')
    files = {}
    def take(path,expected=None):
        path=Path(path);actual=binding.identity(path)
        binding.need(expected is None or actual=={k:expected[k] for k in ('bytes','sha256')},
                     'whole actual cold product or source: '+str(path))
        binding.need(files.setdefault(str(path),actual)==actual,'stable whole current cold input')
        return actual
    take(profile.CANDIDATE/'paired-v1/report.json')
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
        for process in build['processes']:
            binding.need(process['exit_code']==0,'every native compiler/linker terminal succeeded')
    for process in top['processes']:
        binding.need(process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
            and not process['timed_out'],'all coordinator terminal streams completed')
    return dict(files=files,source=top['source'],native_sha256=top['native_sha256'],
        functions=top['functions'],paired_artifacts=top['paired_artifacts'],
        source_inverse_independently_regenerated=False,parent_qualification_transferred=False)


def reference(output):
    document=json.loads((ACTUAL/'report.json').read_bytes())
    binding.need(document['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_RETAINED_CLONE48'
        and document['private_before']==document['private_after']
        and document['private_before']['installation_files']==17482
        and document['private_before']['wheel_members']==12567,
        'whole independently executed fixed official Torch reference')
    for path,expected in document['inputs'].items():
        binding.need(binding.identity(path)==expected,'all complete actual reference source inputs')
    reader=binding.load(ACTUAL_SOURCE/'read_actual.py','typed_clone_actual_full_reader',
        '__ACTUAL_READER_SHA__')
    original_argv=sys.argv
    try:
        sys.argv=[str(ACTUAL_SOURCE/'read_actual.py'),'--actual',str(ACTUAL/'actual'),'--output',str(output)]
        reader.main()
    finally:
        sys.argv=original_argv
    with gzip.open(ACTUAL/'actual/cases.jsonl.gz','rb') as stream:
        rows=[json.loads(line) for line in stream]
        binding.need(stream.read()==b'','entire actual row stream to CRC and EOF')
    binding.need(len(rows)==48,'all four actual independent typed clone rows')
    return rows,dict(root=str(ACTUAL),files=binding.inventory(ACTUAL),report=binding.identity(ACTUAL/'report.json'))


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
    binding.need(before['length']==after['length'] and before['pointer']==after['pointer'],'public acquire keeps complete Owner extent and pointer')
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
    output=HERE.parent/'native48-v1';output.mkdir(parents=True,exist_ok=False)
    cold=full_build();binding.save(output/'cold-products-before.json',cold)
    old,_,_,_,_,_,transport,sources=binding.configure(
        Path('/data/heptatorch-26f138-clone-chain168-reference-v1/actual-private-v1'),'chain168')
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
            def capture(label,wanted):
                owner=run.owner(label)
                value=matrix.state(owner['bytes'],leaf,clones,seeds,held,owned,public)
                diff=matrix.compare(value,wanted,label)
                observed.append(dict(label=label,state=value,owner=dict(bytes=owner['length'],sha256=hashlib.sha256(owner['bytes']).hexdigest()),differences=diff))
                differences.extend(diff)
                binding.need(not diff,'all actual typed retained numerical, full Owner, graph and lifetime identities: '+label)
                return value
            for event in reference_row['constructions']:
                i=event['index'];capture('clone-%d-before'%i,event['before'])
                source=leaf if i==0 else clones[-1]
                result=run.call([(60020,1,1,source,0,0,0,0)],'clone-%d-create'%i)[0]
                token=result['value'];binding.need(token not in owned and not result['payload'],'fresh actual typed clone')
                clones.append(token);owned.append(token);public[token]=1
                capture('clone-%d-after'%i,event['after'])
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
                answer=run.call([(60025,1,2,clones[-1],seeds[event['seed_index']],1,0,0)],label)[0]
                binding.need(answer['value']==1 and not answer['payload'],'real typed retained-chain backward')
                capture(label+'-after',event['after'])
                for j,target in enumerate([leaf]+clones):
                    family=60020 if j==0 else 60025
                    token=acquire_bound(run,target,family,label+'-hold-%d'%j,owned,public)
                    held.append(token)
                capture(label+'-after-hold',event['after_hold'])
                if 'clear_gradients' in event:
                    clear=event['clear_gradients'];capture(label+'-before-clear',clear['before'])
                    for j,target in enumerate([leaf]+clones):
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
                matrix.population(run.owner('after-clone-release-%d'%i)['bytes'],owned,public)
            run.call([(211,1,4,leaf,0,0,0,0)],'release-leaf')
            owned.remove(leaf);del public[leaf]
            matrix.population(run.owner('after-leaf-release')['bytes'],owned,public)
            for i,seed in enumerate(seeds):
                run.call([(147,1,5,seed,0,0,0,0)],'release-seed-%d'%i)
                owned.remove(seed);del public[seed]
                matrix.population(run.owner('after-seed-release-%d'%i)['bytes'],owned,public)
            binding.need(not owned and not public,'all actual owned graph, gradients, values and seeds reclaimed')
            row=dict(id=recipe['id'],recipe=recipe,observed=observed,differences=differences,
                clone_calls=len(reference_row['constructions']),backward_calls=4,
                retention_calls=len(reference_row['retentions']),all_original_owner_predicates=True,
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
    report=dict(schema='heptatorch.typed-retain2732.normal48-native.v1',
        status='PASS_TYPED_RETAIN2732_NORMAL48_NATIVE' if len(rows)==48 and not failures else 'FAIL_TYPED_RETAIN2732_NORMAL48_NATIVE',
        rows=rows,sessions=sessions,failures=failures,source=profile.SOURCE,native=profile.NATIVE,
        sources=sources,actual_reference=actual,original_transport_proof=transport,
        native_executed=True,actual_torch_executed=False,new_memory_tampering_tests=False,
        complete_parent_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    binding.save(output/'report.json',report)
    binding.need(len(rows)==48 and not failures,'all48 normal typed retained clone actual comparisons')


if __name__=='__main__':
    main()
