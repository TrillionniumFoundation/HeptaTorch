#!/usr/bin/env python3
"""Read all actual Hard qualification records; do not replay numerical predicates."""
import argparse
import importlib
import json
from pathlib import Path, PurePosixPath
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from capture_common import Blobs,Inputs,load,need,parse,regular,save_new,sha
from capture import CUSTODY,HALF,ROLES,FORWARD_COUNTS,address_limit,logical_bytes
from gate import SOURCE,IMAGE,PARENT_IMAGE,MATRIX,original_result_gate

QUALIFIER='11e51f75b546b6c9a39090fe7eb260f360db8ab869bdd01012caacea959bc007'


def forbid(event,args):
    if event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'):
        raise RuntimeError('complete record reader forbids executing another process')
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('complete record reader forbids Torch import')


def entity(inputs,record):
    need(set(record)=={'path','bytes','sha256','mode'},'complete exact physical entity')
    raw=inputs.bind(record['path'],record['sha256'])
    need(inputs.files[record['path']]==record,'physical entity mode and full byte extent')
    return raw


def process_admission(recorded,execution,inputs,context):
    intent=parse(inputs.bind(execution/'intent.json'))
    actual=parse(inputs.bind(execution/'process.json'))
    argv=intent['argv']
    names=['repository','build','parent-source','install-report','output','predecessor-build','second-build']
    need(len(argv)==18 and argv[1:3]==['-I','-B'] and argv[3]==str(HERE/'qualify.py')
         and argv[4::2]==['--'+name for name in names],'complete exact original qualifier argv roles')
    values=dict(zip(names,argv[5::2]))
    need(values['repository']==str(ROOT) and values['output']==str(recorded)
         and values['install-report']==str(ROOT/'build/pytorch-install.json'),'actual reference path roles')
    environment=dict(PATH='/bin:/usr/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8',ATEN_CPU_CAPABILITY='avx2',
        OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
        TORCHINDUCTOR_CACHE_DIR=str(recorded/'reference-custody/torchinductor-cache'))
    need(intent['schema']=='heptatorch.hard-activation.reference-intent.v1'
         and intent['cwd']==str(ROOT) and intent['environment']==environment
         and intent['timeout_seconds']==1800 and intent['started'] is False
         and intent['stdout_EOF'] is intent['stderr_EOF'] is False,'full pre-spawn reference intent')
    need(all(actual[key]==value for key,value in intent.items() if key not in ('started','stdout_EOF','stderr_EOF'))
         and actual['started'] is True and actual['exit_code']==0 and actual['timed_out'] is False
         and actual['forced_cleanup'] is False and actual['stdout_EOF'] is actual['stderr_EOF'] is True,
         'actual original worker normal exit and both physical EOFs')
    need(entity(inputs,intent['python'])[:4]==b'\x7fELF'
         and sha(entity(inputs,intent['script']))==QUALIFIER
         and Path(argv[0]).resolve(strict=True)==Path(intent['python']['path']),'actual complete interpreter and qualifier')
    supervisor=intent['supervisor']
    need(supervisor['name']=='supervisor' and supervisor['environment'] is None
         and supervisor['script']['path']==str(HERE/'ci.py'),'actual CI supervisor role')
    for key,name in (('python','supervisor-python.bin'),('script','supervisor-script.py')):
        need(entity(inputs,supervisor[key])==inputs.bind(execution/name),'full actual supervisor snapshot')
    flags=dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0)
    for observed in (context['initial_process'],context['actual_process']):
        need(observed['pid']==actual['pid'] and observed['ppid']==supervisor['pid']
             and observed['argv']==argv and observed['cwd']==str(ROOT) and observed['environment']==environment
             and observed['flags']==flags and observed['python']==intent['python'] and observed['script']==intent['script'],
             'actual inside-reference identity equals complete outside process intent')
    streams={}
    for channel in ('stdout','stderr'):
        raw=inputs.bind(execution/('runner.'+channel),actual[channel+'_sha256'])
        need(len(raw)==actual[channel+'_bytes'],'actual complete child output stream')
        streams[channel]=raw
    need(streams['stderr']==b'','actual strict reference stderr empty')
    for key,path in (('capture_manifest',recorded/'capture/manifest.json'),('qualification_report',recorded/'report.json')):
        row=actual[key]
        need(set(row)=={'path','bytes','sha256'} and row['path']==str(path),'exact process-bound output role')
        need(len(inputs.bind(path,row['sha256']))==row['bytes'],'complete process-bound output extent')
    freeze=parse(inputs.bind(execution.parent/'input-manifest.json'))
    source_records=parse(inputs.bind(recorded/'capture/source-inputs.json'))
    need(set(source_records)<=set(freeze['files']),'every actually loaded capture/source input was frozen before execution')
    for name,row in source_records.items():
        need(row=={k:freeze['files'][name][k] for k in ('path','bytes','sha256','mode')},
             'actual loaded source entity equals its complete pre-launch identity')
    snapshots=set()
    for name,row in freeze['files'].items():
        need(Path(name).resolve(strict=True)==Path(row['path'])
             and row['snapshot']=='inputs/'+row['sha256']+'.bin','exact frozen source/snapshot role mapping')
        raw=entity(inputs,{k:row[k] for k in ('path','bytes','sha256','mode')})
        snapshot=execution.parent/row['snapshot']
        need(inputs.bind(snapshot,row['sha256'])==raw and inputs.files[str(snapshot)]['mode']==0o400,
             'complete original immutable frozen source entity')
        snapshots.add(row['snapshot'])
    need({str(p.relative_to(execution.parent)) for p in (execution.parent/'inputs').iterdir()}==snapshots,
         'complete exact frozen input snapshot census')
    return values,actual,streams,len(freeze['files'])


def tensor(record,blobs):
    need(record['dtype'] in ('torch.float32','torch.float16','torch.bfloat16')
         and record['element_bytes']==(4 if record['dtype']=='torch.float32' else 2),'actual original tensor encoding')
    physical=blobs.get(record['physical'])
    logical=blobs.get(record['logical'])
    need(len(physical)==record['storage_bytes'] and len(logical)==record['numel']*record['element_bytes'],
         'complete physical and logical actual tensor bytes')
    need(logical==logical_bytes(physical,record['shape'],record['strides'],record['offset'],record['element_bytes']),
         'independent byte-addressed logical view matches full actual storage')
    need(type(record['numel']) is int and record['numel']>=0
         and type(record['version']) is int and record['version']>=0
         and all(type(record[name]) is bool for name in ('requires_grad','is_leaf','is_view')),
         'complete real tensor version and view/leaf metadata')
    return record


def run(args):
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and 'torch' not in sys.modules,
         'isolated stdlib-only complete record reader')
    sys.addaudithook(forbid)
    recorded=args.recorded_output.resolve(strict=True)
    execution=args.execution_directory.resolve(strict=True)
    output=args.output.absolute()
    need(output!=recorded and not output.is_relative_to(recorded),'fresh independent record-readback directory')
    output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs()
    inputs.bind(Path(__file__).resolve())
    capture=recorded/'capture'
    manifest=parse(inputs.bind(capture/'manifest.json'))
    context=parse(inputs.bind(capture/'context.json'))
    need(manifest['schema']=='heptatorch.hard-activation.complete-capture.v1'
         and manifest['status']=='COMPLETE_CAPTURE' and manifest['recorded_output']==str(recorded)
         and manifest['actual_process']==context['actual_process'],'complete actual observation envelope')
    need(manifest['native_sessions']==6 and manifest['actual_forward_calls']==1064
         and manifest['actual_backward_calls']==831 and manifest['actual_backward_successes']==829
         and manifest['actual_backward_exceptions']==2 and manifest['full_predicate_replay_performed'] is False,
         'exact actual capture coverage without numerical replay credit')
    names=set()
    for row in manifest['files']:
        name=row['path'];safe=PurePosixPath(name)
        need(not safe.is_absolute() and str(safe)==name and '..' not in safe.parts and name not in names,
             'unique canonical captured file role')
        names.add(name)
        raw=inputs.bind(recorded/name,row['sha256'])
        need(len(raw)==row['bytes'] and inputs.files[str(recorded/name)]['mode']==row['mode'],'complete captured file bytes and mode')
    actual_names=set()
    for path in recorded.rglob('*'):
        need(not path.is_symlink() and (path.is_file() or path.is_dir()),'only regular capture files and ordinary directories')
        if path.is_file(): actual_names.add(str(path.relative_to(recorded)))
    need(actual_names==names|{'capture/manifest.json','expected/index.json','cases.json','report.json'},
         'exact complete successful raw output file census')
    need(parse(inputs.bind(capture/'source-inputs.json'))==manifest['source_inputs'],'complete capture source records')
    for name,row in manifest['source_inputs'].items():
        need(row['path']==name,'exact source record key')
        entity(inputs,row)
    values,process,streams,frozen_count=process_admission(recorded,execution,inputs,context)
    result=parse(inputs.bind(recorded/'report.json',process['qualification_report']['sha256']))
    first=parse(inputs.bind(Path(values['build'])/'build.json'))
    gate=original_result_gate(ROOT,result,first,inputs)
    need(parse(streams['stdout'])=={key:result[key] for key in ('status','cases','view_backward_cases','native_sha256')},
         'complete actual qualifier stdout matches original report fields')
    custody=load(ROOT/'tests/pinned_reference_custody.py','hard_original_reference_reader',CUSTODY,inputs)
    def reference_read(relative,expected=None):
        if relative.startswith('inputs/repository/'):
            path=ROOT/relative.removeprefix('inputs/repository/')
        elif relative=='inputs/runtime/python.bin': path=capture/'pytorch76/reference-inputs/python.bin'
        elif relative.startswith('pytorch76/'): path=capture/relative
        else: raise ValueError('unrecognized actual reference entity role: '+relative)
        return inputs.bind(path,expected)
    reference=custody.read_reference(reference_read,
        dict(oracle_provenance=context['oracle_provenance'],allow_unverified_local=False),context,context['actual_process'])
    wheel=custody.read_wheel_entities(ROOT,capture/'pytorch76',inputs.bind,context['actual_process'])
    need(reference['original_checks']==context['original_observe_checks']==result['oracle_checks'],
         'all original eleven reference predicates recomputed from raw evidence')
    blobs=Blobs(capture,inputs)
    calls=parse(inputs.bind(capture/'torch-calls.json'))
    need(calls['forward_counts']==FORWARD_COUNTS and calls['backward_calls']==831
         and calls['backward_successes']==829 and calls['backward_exceptions']==2
         and calls['standalone_factory_view_add_and_mutation_calls_intercepted'] is False,
         'precise recorded reference call coverage')
    forwards=[];backwards=[];arithmetic=[];counts={key:0 for key in FORWARD_COUNTS}
    for index,row in enumerate(calls['calls']):
        need(row['index']==index and row==parse(inputs.bind(capture/'torch-events'/('call-%04d.json'%index))),
             'complete per-call actual Torch record')
        if row['kind']=='forward':
            counts[row['operation']]+=1
            need(row['kwargs']==({'negative_slope':-0.25} if row['operation']=='leaky_relu' else {}),
                 'exact original real forward arguments')
            tensor(row['input'],blobs);tensor(row['input_after'],blobs);tensor(row['output'],blobs)
            need(row['input']==row['input_after'],'actual real forward input remained unchanged')
            forwards.append(row)
        elif row['kind']=='add_inplace':
            before=tensor(row['input'],blobs);after=tensor(row['input_after'],blobs)
            need(row['operation']=='Tensor.add_' and row['value_binary64_word']==0x3ff0000000000000
                 and row['grad_enabled'] is False and row['returned_same_tensor'] is True,
                 'exact original actual no-grad add_(1.0) call')
            need(all(before[key]==after[key] for key in before if key not in ('version','physical','logical'))
                 and after['version']==before['version']+1,'actual same-tensor mutation and single version increment')
            arithmetic.append(row)
        elif row['kind']=='add':
            for key in ('left','right','left_after','right_after','output'): tensor(row[key],blobs)
            need(row['operation']=='Tensor.__add__' and row['grad_enabled'] is True
                 and row['left']==row['left_after'] and row['right']==row['right_after'],
                 'actual original fanout addition and unchanged operands')
            arithmetic.append(row)
        else:
            need(row['kind']=='backward' and row['kwargs'] in ({},{'retain_graph':True}),
                 'actual original backward call and retain_graph arguments')
            for key in ('input','gradient','leaf_before','leaf_after','previous_leaf_gradient','observed_leaf_gradient'):
                if row[key] is not None: tensor(row[key],blobs)
            need(row['leaf_before']['is_leaf'] and row['leaf_after']['is_leaf'],'actual observed leaf identity')
            if row['succeeded']:
                need(row['exception'] is None and row['observed_leaf_gradient'] is not None,'complete successful observed gradient')
            else:
                need(row['exception']['type']=='RuntimeError' and 'modified by an inplace operation' in row['exception']['message'],
                     'actual original Torch saved-version exception')
            backwards.append(row)
    need(counts==FORWARD_COUNTS and len(forwards)==1064 and len(backwards)==831
         and sum(row['succeeded'] for row in backwards)==829,'exact full actual forward/backward census')
    need({kind:sum(row['kind']==kind for row in arithmetic) for kind in ('add_inplace','add')}=={'add_inplace':4,'add':1}
         and calls['arithmetic_counts']=={'add_inplace':4,'add':1}
         and calls['all_original_arithmetic_calls_intercepted'] is True
         and calls['standalone_factory_and_view_calls_intercepted'] is False
         and manifest['actual_arithmetic_calls']==5,'complete five actual arithmetic calls and explicit factory/view scope')
    cases=parse(inputs.bind(recorded/'cases.json'))
    plan=parse(inputs.bind(HERE/'validation/matrix-plan.json',MATRIX))
    need(len(cases)==1044 and len(plan['rows'])==1044,'complete original and expanded cases')
    expected=parse(inputs.bind(recorded/'expected/index.json',result['expected_index_sha256']))
    need(len(expected)==2935 and len({row['path'] for row in expected})==2935,'complete exact expected binary inventory')
    expected_map={row['path']:row for row in expected}
    for name,row in expected_map.items():
        need(name.startswith('expected/') and str(PurePosixPath(name))==name and '..' not in PurePosixPath(name).parts,
             'canonical actual expected entity role')
        need(len(inputs.bind(recorded/name,row['sha256']))==row['bytes'],'every complete actual expected entity')
    need({str(p.relative_to(recorded)) for p in (recorded/'expected').iterdir()}==set(expected_map)|{'expected/index.json'},
         'exact original expected-file census')
    references=set()
    def expected_links(value):
        if isinstance(value,dict):
            if set(value)=={'path','bytes','sha256'} and str(value['path']).startswith('expected/'):
                need(expected_map.get(value['path'])==value,'complete case/control expected entity link')
                references.add(value['path'])
            for item in value.values(): expected_links(item)
        elif isinstance(value,list):
            for item in value: expected_links(item)
    expected_links(cases);expected_links(result['controls'])
    # Four resource output pairs and two resource gradients are asserted live
    # and indexed, while the original control row stores only its recovery flags.
    index_only={name for name in expected_map if name.startswith('expected/resource-')}
    need(references|index_only==set(expected_map),'all original indexed expected entities have their case/control or resource role')
    main_forwards=[row for row in forwards if row['operation'] in ('hardsigmoid','hardswish')][:1044]
    need(len(main_forwards)==1044,'one actual forward per matrix case')
    backward_at=0
    for number,(case,wanted,call) in enumerate(zip(cases,plan['rows'],main_forwards,strict=True)):
        shape=case['shape'] if 'shape' in case else case['geometry']['shape']
        for key in ('name','kind','requires_grad','view','elements'):
            need(case[key]==wanted[key],'complete planned matrix identity: '+key)
        need(shape==wanted['shape'] and call['operation']==('hardsigmoid' if case['kind']==0 else 'hardswish')
             and call['current_case']['case']==case['name'],'actual reference call bound to original case')
        need(call['input']['physical']['sha256']==case['input_sha256']
             and call['output']['physical']['sha256']==case['physical']['sha256']
             and call['output']['logical']['sha256']==case['logical']['sha256'],
             'complete real Torch input and output bytes equal original case expected entities')
        if case['requires_grad']:
            backward=backwards[backward_at];backward_at+=1
            need(backward['succeeded'] and backward['current_case']['case']==case['name']
                 and backward['observed_leaf_gradient']['physical']['sha256']==case['gradient']['sha256']
                 and call['index']<backward['index'],'actual original case gradient entity and event order')
            if 'seed_sha256' in case:
                need(backward['gradient']['physical']['sha256']==case['seed_sha256'],'complete original incoming seed storage')
    need(backward_at==814,'all exact matrix backward records consumed before controls')
    sessions=parse(inputs.bind(capture/'sessions.json'))
    need([row['name'] for row in sessions['sessions']]==list(ROLES),'all six exact original native session roles')
    inputs.bind(ROOT/'tests/half_logical/native.py',HALF)
    sys.path.insert(0,str(ROOT/'tests'))
    half=importlib.import_module('half_logical.native')
    wire=half.load_wire(ROOT,inputs.bind)
    session_results=[]
    for row in sessions['sessions']:
        name=row['name'];directory=recorded/name
        need(row['directory']==str(directory),'exact actual native directory role')
        image=Path(values['predecessor-build'] if name=='predecessor-refusal' else values['build'])/'heptatorch'
        need(row['image']['path']==str(image) and row['image']['sha256']==(PARENT_IMAGE if name=='predecessor-refusal' else IMAGE),
             'actual proper candidate or predecessor native image')
        entity(inputs,row['image'])
        replay=half.Replay(image,wire,directory,inputs.bind)
        need(replay.pid==row['pid'],'actual transport PID matches session')
        while True:
            while replay.owner_at<len(replay.owners) and replay.owners[replay.owner_at]['frame']==replay.at:
                owner=replay.owner()
                need(owner['live']==1 and (owner['pointer']==0)==(owner['length']==0),'complete actual live owner control fields')
            if replay.at==len(replay.requests): break
            request=replay.requests[replay.at]
            magic,count,size,reserved=struct.unpack_from('<8s3Q',request)
            need(magic==b'HTORCH03' and size==len(request) and reserved==0 and 32+count*64<=size,
                 'complete original physical request framing')
            wire.parse(replay.exchange(request))
        finish=replay.finish()
        need(finish==row['finish'],'complete original transport and all Owner reads consumed')
        need({p.name for p in directory.glob('*.owner.xz')}=={r['sha256']+'.owner.xz' for r in replay.owners},
             'exact complete original owner-snapshot census')
        session_results.append(dict(name=name,pid=row['pid'],**finish))
    events=sessions['events']
    need(len(events)==20,'all four complete resource-event traces')
    for index,event in enumerate(events):
        need(event['index']==index and event==parse(inputs.bind(capture/'io-events'/('event-%04d.json'%index))),
             'complete actual resource/proc per-event record')
        session=next(row for row in sessions['sessions'] if row['name']==event['session'])
        need(event['session'] in ROLES[1:5] and event['pid']==session['pid']
             and 0<=event['frame']<=session['finish']['frames'],'actual native resource PID and frame boundary')
        if event['kind']=='prlimit':
            before,after=blobs.get(event['before']),blobs.get(event['after'])
            need(tuple(event['result'])==address_limit(before)
                 and address_limit(after)==tuple(event['result'] if event['limits'] is None else event['limits']),
                 'actual complete resource syscall result and applied limit')
        elif event['kind']=='status':
            raw=blobs.get(event['data']);fields=dict(line.split(':',1) for line in raw.decode().splitlines() if ':' in line)
            need(int(fields['Pid'])==event['pid'] and int(fields['Tgid'])==event['pid'],'complete actual native proc status')
        else: need(event['kind']=='poll' and event['result'] is None,'original native remained alive before restore')
    for name in ROLES[1:5]:
        group=[e for e in events if e['session']==name]
        need([e['kind'] for e in group]==['prlimit','status','prlimit','poll','prlimit'],'original full resource sequence')
        query,status,apply,poll,restore=group
        fields=dict(line.split(':',1) for line in blobs.get(status['data']).decode().splitlines() if ':' in line)
        need(query['limits'] is None and apply['limits']==[int(fields['VmSize'].split()[0])*1024+65536,query['result'][1]]
             and restore['limits']==query['result'] and restore['result']==apply['limits'],'original exact resource budget and restoration')
    need({'capture/'+name for name in blobs.used}=={name for name in names if name.startswith('capture/blobs/')},
         'every complete reference/resource byte blob used with no surplus')
    inputs.finish()
    need('torch' not in sys.modules,'Torch never imported by pure reader')
    report=dict(schema='heptatorch.hard-activation.complete-record-readback.v1',status='PASS_SERIALIZED_RECORDS',
        qualification_status=result['status'],cases=1044,backward_cases=814,elements=18184,expected_entities=2935,
        source_sha256=SOURCE,native_sha256=IMAGE,actual_report_sha256=sha(inputs.bind(recorded/'report.json')),
        actual_manifest_sha256=sha(inputs.bind(capture/'manifest.json')),original_result_gate=gate,
        original_eleven_provenance_predicates=reference,complete_reference_wheel=wheel,
        native_sessions=session_results,actual_forward_calls=1064,actual_backward_calls=831,
        actual_backward_successes=829,actual_backward_exceptions=2,actual_arithmetic_calls=5,frozen_inputs=frozen_count,
        complete_file_and_owner_census_verified=True,all_complete_reference_output_entities_verified=True,
        all_inputs_unchanged=True,native_or_Torch_or_compiler_executed=False,
        original_live_numerical_and_owner_gate_preserved=True,complete_numerical_predicates_replayed=False,
        independent_native_requests_reconstructed=False,
        scope='Complete serialized actual records, raw Owner bytes, Torch call and gradient entities, original result/control gate and provenance; no replay of all original numerical/ownership predicates.',
        canonical_credit=False,full_pytorch_rewrite_complete=False)
    save_new(output/'readback.json',report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('recorded-output','execution-directory','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    try:
        result=run(args)
        print(json.dumps({key:result[key] for key in ('status','cases','backward_cases','actual_report_sha256',
            'native_or_Torch_or_compiler_executed','complete_numerical_predicates_replayed')},sort_keys=True))
    except BaseException:
        if args.output.is_dir() and not (args.output/'readback.json').exists():
            save_new(args.output/'readback.json',dict(status='FAIL',traceback=traceback.format_exc()))
        raise


if __name__=='__main__': main()
