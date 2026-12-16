"""Fresh 12-call baseline failure and identical 12-call repaired-image diagnosis."""
from pathlib import Path
import gzip, hashlib, importlib.util, json, shutil, sys, traceback

BASE=Path('/workspace/scratch/d5c0a953b5f8')
REPO=BASE/'HeptaTorch'
HERE=Path(__file__).resolve().parent
OUT=HERE/'existing2544-and-repaired2547-native-v4'
REFERENCE=HERE/'actual-torch-v1'
BASELINE=BASE/'extensions2544-cli-build-v1'
REPAIRED=Path('/tmp/HeptaTorch-isfinite2547-build-v1')
PARENT='7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e'
SOURCE='021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb'
OLD_ELF='7ac28346edef60e064a6ededc3ecc3c9b4088d5590473dedb879b06eddce62b5'
NEW_ELF='6cc7329d9da51866db95ff77b3b65b5490a71e71ac50907a8ea6230f5b767ee5'
DTYPES={0:173,4:174,5:179,6:180}
ACTIONS={1:'isnan',2:'isinf',3:'isfinite'}
SNAPSHOT=('shape','strides','offset','numel','width','storage_bytes','physical_hex','logical_hex')

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def identity(path):
    raw=path.read_bytes();return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

s=module(REPO/'tests/rankn_index_views/support.py','finite_native_original_support');s.pin_helpers()
wire=s.load('tests/differentiable_view_native_review/protocol.py','finite_native_original_wire')
observer=s.load('tests/rankn_views/observer.py','finite_native_original_observer')
cas_module=s.load('tests/rankn_views/owner_cas.py','finite_native_original_cas')
old_binding=module(REPO/'tests/rankn_logical_binary_v1/binding.py','finite_native_old_binding')
native_binding=module(REPO/'tests/rankn_join_promotion_v1/binding.py','finite_native_complete_build_binding')
composer=module(REPO/'tools/current_runtime/rankn_isfinite_layout_v1/compose.py','finite_native_repair_composer')
sources={Path(__file__),REPO/'tests/rankn_index_views/support.py',*[REPO/p for p in s.PINS],
         REPO/'tests/rankn_logical_binary_v1/binding.py',*old_binding.source_paths(),
         *[p for p in (REPO/'tools/current_runtime/rankn_isfinite_layout_v1').iterdir() if p.is_file()]}
pins={str(p):identity(p) for p in sorted(sources)}
reference_report=json.loads((REFERENCE/'report.json').read_bytes())
s.need(reference_report['status']=='PASS_ACTUAL_UNARY_EXPLORATORY_REFERENCE' and reference_report['fixtures']==648,'complete fixed fresh actual reference')
obs=identity(REFERENCE/'observations.jsonl.gz')
s.need(obs['bytes']==reference_report['observations']['bytes'] and obs['sha256']==reference_report['observations']['sha256'],'complete actual reference hash')
all_rows=0;all_ids={};selected={}
with gzip.open(REFERENCE/'observations.jsonl.gz','rt') as stream:
    for line in stream:
        row=json.loads(line);all_rows+=1;key=(row['id'],row['operation'])
        s.need(key not in all_ids,'unique complete fixed actual row');all_ids[key]=True
        if row['id'] in {f'd{dtype}-dense-permuted-singletons' for dtype in DTYPES}:selected[key]=row
s.need(all_rows==2592 and len(all_ids)==2592 and len(selected)==16,'entire reference EOF and fixed selected population')
s.need(shutil.disk_usage('/tmp').free>=700*(1<<20),'actual native diagnostic reserve')
s.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated native-only harness')
OUT.mkdir(exist_ok=False)
for p in sources:
    relative=p.relative_to(REPO) if p.is_relative_to(REPO) else Path(p.name)
    q=OUT/'producer'/relative;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())

def bind(build,repair):
    binary=build/'native/heptatorch'
    s.need(identity(binary)['sha256']==(NEW_ELF if repair else OLD_ELF),'exact actually executed image')
    if not repair:
        return old_binding.bind(build/'native/build.json',binary,PARENT,build/'mixed_compare/aggregate.hepta')
    proof=native_binding.bind(build/'native/build.json',binary,SOURCE)
    parent=BASE/'logical-binary2544-build-v1/aggregate.hepta'
    source,admission=composer.compose(parent,PARENT)
    actual=(build/'native/runtime.hepta').read_bytes()
    s.need(actual==source and composer.sha(source)==SOURCE and composer.inverse(source,PARENT)==parent.read_bytes(),'complete repaired source and entire original parent inverse')
    s.need(admission['functions']==2547 and admission['unchanged_parent_functions']==2541 and admission['exact_transitive_layout_dependencies']==72,'exact complete repair population and dependencies')
    s.need(admission==json.loads((build/'source-admission.json').read_bytes()),'exact physical source admission')
    return dict(native=proof,source_admission=admission,complete_parent_inverse=True)

def diagnose(name,build,repair):
    output=OUT/name;output.mkdir()
    binding=bind(build,repair);cas=cas_module.Writer(output/'cas')
    run=s.Run(build/'native/heptatorch',output/'session',cas,wire,observer)
    live=[];results=[];mismatches=[]
    try:
        run.call([],label='initialize-runtime-owner')
        bootstrap=dict(dtype=0,shape=[],strides=[],offset=0,storage_elements=1,physical_hex='00000000')
        warm=run.call([s.create(wire,bootstrap)],label='initialize-descriptor-page')[0]['value']
        run.call([(147,1,5,warm)],label='release-initialization-scalar')
        observer.Memory(run.owner('initial-empty')['bytes']).population([],[])
        for dtype,opcode in DTYPES.items():
            name_id=f'd{dtype}-dense-permuted-singletons'
            expected_input=selected[name_id,'isfinite']['input']['snapshot']
            recipe=dict(dtype=dtype,shape=expected_input['shape'],strides=expected_input['strides'],offset=expected_input['offset'],
                        storage_elements=expected_input['storage_bytes']//expected_input['width'],physical_hex=expected_input['physical_hex'])
            records=run.call([s.create(wire,recipe),(147,1,2,wire.reference(1)),(147,1,3,wire.reference(1))],label=f'dtype-{dtype}-create')
            source=records[0]['value'];live.append(source)
            before=observer.Memory(run.owner(f'dtype-{dtype}-created')['bytes']);before.population(live,live)
            tensor=s.observed_tensor(before,source,expected_input,records[1],records[2],is_view=False,base_handle=0)
            witness=observer.source_witness(before,source)
            for action,operation in ACTIONS.items():
                records=run.call([(opcode,1,action,source,0,0,0,0),(147,1,2,wire.reference(1)),(147,1,3,wire.reference(1))],label=f'dtype-{dtype}-{operation}')
                handle=records[0]['value'];live.append(handle)
                memory=observer.Memory(run.owner(f'dtype-{dtype}-{operation}-owner')['bytes']);memory.population(live,live)
                value=memory.tensor(handle)
                s.need(observer.source_witness(memory,source)==witness,'entire original source Owner bytes unchanged')
                s.need(value['storage']!=tensor['storage'] and value['version_handle']!=tensor['version_handle'],'fresh independent result Storage and Version')
                expected=selected[name_id,operation]['output']['snapshot']
                observed={k:value[k] for k in SNAPSHOT};observed.update(dtype='torch.bool',is_view=False,version=0)
                # First retain complete public/physical consistency. The independent
                # literal actual Torch comparison below is never weakened or repaired.
                s.observed_tensor(memory,handle,observed,records[1],records[2],is_view=False,base_handle=0)
                wrong={k:dict(expected=expected[k],observed=observed[k]) for k in expected if observed[k]!=expected[k]}
                item=dict(id=name_id,action=action,operation=operation,source_handle=source,result_handle=handle,
                          expected_actual_Torch=expected,observed_native=observed,differences=wrong,status='FAIL' if wrong else 'PASS')
                results.append(item)
                if wrong:mismatches.append(item)
        run.call([(147,1,5,x) for x in reversed(live)],label='release-complete-live-population')
        observer.Memory(run.owner('final-complete-reclamation')['bytes']).population([],[])
        termination=run.finish()
    except BaseException:
        run.failure();s.save(output/'failure.json',dict(status='FAIL_RETAINED_ATTEMPT',traceback=traceback.format_exc()));raise
    s.need(bind(build,repair)==binding,'whole source/build inputs unchanged after actual execution')
    status='FAIL_EXISTING_CLASSIFICATION_LAYOUT_PARITY' if mismatches else 'PASS_SELECTED_CLASSIFICATION_DIAGNOSTIC'
    report=dict(schema='heptatorch.isfinite-layout.native-recollection.v2',status=status,repair_executed=repair,
        expected_calls=12,actual_native_calls=len(results),results=results,mismatches=mismatches,binding=binding,
        session=termination,cas=cas.report(),complete_live_owner_populations=True,complete_input_witnesses_unchanged=True,
        complete_public_query_and_logical_read_checks=True,all_outputs_fresh_storage_and_version=True,
        literal_Torch_expectations_unchanged=True,all_raw_streams_retained=True,prior_ephemeral_raw_recovered=False,
        full_population_qualified=False,full_pytorch_rewrite_complete=False)
    s.save(output/'report.json',report)
    return report

baseline=diagnose('baseline2544',BASELINE,False)
repaired=diagnose('repaired2547',REPAIRED,True)
s.need(pins=={str(p):identity(p) for p in sorted(sources)},'complete native producer/input bytes unchanged')
s.need(len(baseline['mismatches'])==4 and all(x['operation']=='isfinite' and set(x['differences'])=={'strides'} for x in baseline['mismatches']),
       'all four original isfinite stride failures reproduced without other failures')
s.need(repaired['status']=='PASS_SELECTED_CLASSIFICATION_DIAGNOSTIC' and repaired['actual_native_calls']==12,'all identical repaired diagnostic cases pass')
report=dict(schema='heptatorch.isfinite-layout.paired-native-recollection.v2',status='PASS_REPAIR_DIAGNOSTIC_WITH_RETAINED_BASELINE_FAILURE',
    baseline=identity(OUT/'baseline2544/report.json'),repaired=identity(OUT/'repaired2547/report.json'),actual_native_calls=24,
    unchanged_reference=obs,sources=pins,baseline_failure_not_reclassified=True,native_qualification_scope='12 exact singleton-stride cases on each image',
    full_population_qualified=False,full_pytorch_rewrite_complete=False)
s.save(OUT/'report.json',report)
print(json.dumps(report,sort_keys=True),flush=True)
