#!/usr/bin/env python3
"""Read the original failed Hard prefix and bind the separate full979 Replay."""
import ast
from collections import Counter
import importlib
import json
import math
from pathlib import Path
import struct
import sys

B=Path('/home/qq/heptatorch-cbbf7222-20261208')
R=B/'development'
OLD=B/'hard-sigmoid-swish-f32-full1044-v1'
NEW=B/'hard-activation-layout-f32-full1044-v1'
REPLAY=B/'hard-activation-layout-original67-replay-v1'
OUT=B/'hard-original-failure-prefix-readback-v1'
sys.path.insert(0,str(B/'hard-activation-original67-replay-source-v1'))
from capture_common import Blobs,Inputs,load,need,parse,regular,save_new,sha
CUSTODY='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
HALF='9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f'


def forbid(event,args):
    need(event not in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'),
         'pure failed-prefix inspector cannot start native or compiler')
    if event=='import' and args:need(str(args[0]).split('.')[0]!='torch','pure reader cannot import Torch')


def inspect_tensor(row,blobs):
    width=row['element_bytes'];physical=blobs.get(row['physical']);logical=blobs.get(row['logical'])
    need(width in (2,4) and len(physical)==row['storage_bytes'] and len(logical)==row['numel']*width
         and row['numel']==math.prod(row['shape']),'complete actual prefix tensor extent')
    raw=[]
    for index in range(row['numel']):
        at,remaining=row['offset'],index
        for size,stride in reversed(list(zip(row['shape'],row['strides']))):
            at+=(remaining%size)*stride;remaining//=size
        at*=width
        need(0<=at<=len(physical)-width,'actual prefix logical address in full storage')
        raw.append(physical[at:at+width])
    need(b''.join(raw)==logical,'complete actual prefix logical bytes match integer addressing')


def main():
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,'pure isolated prefix reader')
    sys.addaudithook(forbid)
    OUT.mkdir(exist_ok=False)
    inputs=Inputs();inputs.bind(__file__)
    target=OLD/'qualification';capture=target/'capture'
    process=parse(inputs.bind(OLD/'execution/process.json','955bf608f9888e0ae366db7db7450dbfabc0c59cd96cceda8ada0a6f931e0298'))
    intent=parse(inputs.bind(OLD/'execution/intent.json'))
    need(process['started'] is True and process['exit_code']==1 and process['timed_out'] is process['forced_cleanup'] is False
         and process['stdout_EOF'] is process['stderr_EOF'] is True
         and process['capture_manifest'] is process['qualification_report'] is None,'original actual normal numeric failure and absent complete-success artifacts')
    need(all(process[key]==value for key,value in intent.items() if key not in ('started','stdout_EOF','stderr_EOF')),
         'original actual process preserves full pre-spawn intent')
    for channel in ('stdout','stderr'):
        raw=inputs.bind(OLD/'execution'/('runner.'+channel),process[channel+'_sha256'])
        need(len(raw)==process[channel+'_bytes'],'whole original failed child stream')
    failure=parse(inputs.bind(target/'failure.json'))
    current=parse(inputs.bind(target/'current-case.json'))
    need(failure['status']=='FAIL' and failure['runtime_qualified'] is False
         and current['case']=='kind-00000000-layout-22-grad-0' and 'strides' in failure['traceback'],
         'preserved original exact layout22 stride failure')
    context=parse(inputs.bind(capture/'context.json'))
    actual=context['actual_process']
    need(actual['pid']==process['pid'] and actual['ppid']==process['supervisor']['pid']
         and actual['argv']==process['argv'] and actual['environment']==process['environment']
         and actual['script']==process['script'] and actual['python']==process['python'],
         'inside original failed Torch process equals outside actual intent')
    files=[]
    for path in sorted(target.rglob('*')):
        need(not path.is_symlink() and (path.is_file() or path.is_dir()),'only complete ordinary original failed-prefix artifacts')
        if path.is_file():
            raw=inputs.bind(path)
            row=inputs.files[str(path)]
            files.append(dict(path=str(path.relative_to(target)),bytes=len(raw),sha256=row['sha256'],mode=row['mode']))
    missing=[name for name in ('report.json','cases.json','expected/index.json','capture/manifest.json',
        'capture/torch-calls.json','capture/sessions.json','capture/source-inputs.json','capture/pytorch76/installed-after.json',
        'capture/pytorch76/installed-after.maps') if not (target/name).exists()]
    need('capture/manifest.json' in missing and 'capture/pytorch76/installed-after.json' in missing,
         'original abort was never completed or repaired by this reader')
    cases=parse(inputs.bind(target/'partial-cases.json'));controls=parse(inputs.bind(target/'partial-controls.json'))
    blobs=Blobs(capture,inputs);counts=Counter();tensor_count=0
    def walk(value):
        nonlocal tensor_count
        if isinstance(value,dict):
            if {'dtype','element_bytes','physical','logical','storage_bytes','python_id'}<=set(value):
                inspect_tensor(value,blobs);tensor_count+=1
            else:
                for item in value.values():walk(item)
        elif isinstance(value,list):
            for item in value:walk(item)
    calls=[]
    for index,path in enumerate(sorted((capture/'torch-events').glob('call-*.json'))):
        need(path.name=='call-%04d.json'%index,'complete contiguous actually persisted call prefix')
        row=parse(inputs.bind(path));need(row['index']==index,'exact actual call index')
        counts[row['kind']]+=1;walk(row);calls.append(row)
        if row['kind']=='forward':need(row['input']==row['input_after'],'actual prefix forward input unchanged')
    need(blobs.used=={str(path.relative_to(capture)) for path in (capture/'blobs').iterdir()},
         'every originally persisted prefix tensor blob remains accounted for')
    need(calls[-1]['kind']=='forward' and calls[-1]['current_case']==current
         and calls[-1]['output']['shape']==[2,1,3] and calls[-1]['output']['strides']==[3,3,1],
         'actual failed-case Torch output retained with exact canonical singleton strides')
    custody=load(R/'tests/pinned_reference_custody.py','old_hard_failed_reference_custody',CUSTODY,inputs)
    def reference_read(relative,expected=None):
        if relative.startswith('inputs/repository/'):path=R/relative.removeprefix('inputs/repository/')
        elif relative=='inputs/runtime/python.bin':path=capture/'pytorch76/reference-inputs/python.bin'
        elif relative.startswith('pytorch76/'):path=capture/relative
        else:raise ValueError('unexpected original reference entity '+relative)
        return inputs.bind(path,expected)
    reference=custody.read_reference(reference_read,dict(oracle_provenance=context['oracle_provenance'],allow_unverified_local=False),
                                     context,actual)
    before=parse(inputs.bind(capture/'pytorch76/installed-before.json'))
    need(before['actual_process']==actual,'actual failed worker had the original complete installed-before record')
    inputs.bind(R/'tests/half_logical/native.py',HALF);sys.path.insert(0,str(R/'tests'))
    half=importlib.import_module('half_logical.native');wire=half.load_wire(R,inputs.bind)
    image=Path(process['argv'][process['argv'].index('--build')+1])/'heptatorch'
    inputs.bind(image,'de31d30035417d8800f3f327d1fac8db23c421d485b884e6f710a07fbe1f539a')
    replay=half.Replay(image,wire,target/'native',inputs.bind)
    while True:
        while replay.owner_at<len(replay.owners) and replay.owners[replay.owner_at]['frame']==replay.at:
            owner=replay.owner()
            need(owner['live']==1,'actual prefix Owner snapshot is complete and live')
        if replay.at==len(replay.requests):break
        packet=replay.requests[replay.at]
        magic,count,size,reserved=struct.unpack_from('<8s3Q',packet)
        need(magic==b'HTORCH03' and size==len(packet) and reserved==0 and 32+count*64<=size,'complete actual prefix request framing')
        wire.parse(replay.exchange(packet))
    native_finish=replay.finish()
    need({p.name for p in (target/'native').glob('*.owner.xz')}=={row['sha256']+'.owner.xz' for row in replay.owners},
         'all complete original prefix Owner bodies present with exact census')
    io_events=[]
    for index,path in enumerate(sorted((capture/'io-events').glob('event-*.json'))):
        event=parse(inputs.bind(path))
        need(path.name=='event-%04d.json'%index and event['index']==index and event['session']=='native'
             and event['pid']==replay.pid and 0<=event['frame']<=len(replay.requests)
             and event['kind']=='poll' and event['result'] is None,'exact originally recorded failure-cleanup poll prefix')
        io_events.append(event)
    census=save_new(OUT/'complete-prefix-census.json',dict(recorded_output=str(target),files=files,
        files_count=len(files),bytes=sum(row['bytes'] for row in files),records_left_unchanged=True))
    fixed={
        str(NEW/'ci.json'):'30ffb064c525623ff7879ab47b862d6b316aefc1cf3f7cd05fcedfb2c7ba72a7',
        str(NEW/'execution/process.json'):'ce4fcfcb33ed6beee7d9d8067d2a03167668f40ca27eb782e53784567795223f',
        str(NEW/'qualification/report.json'):'6150f7dc287349857fe5e4a3ec0d9439847eed73402acd835191776643c0128e',
        str(NEW/'qualification/capture/manifest.json'):'5e0621011292c493f241c5a0c1f2ab8dbf91356feb23c77739bb6ed9521d0c61',
        str(REPLAY/'readback.json'):'75e0299d9056a8284b85af6c0dde8a049d976535c34b5a369817282044fe56a4',
    }
    for name,digest in fixed.items():inputs.bind(name,digest)
    proof=parse(inputs.bind(REPLAY/'source-derivation.json'))
    derived=inputs.bind(REPLAY/'derived-qualify.py',proof['derived_sha256']).decode()
    restored=derived
    for edit in reversed(proof['edits']):
        need(restored.count(edit['after'])==1,'exact declared pure Replay I/O inverse')
        restored=restored.replace(edit['after'],edit['before'],1)
    original=inputs.bind(R/'tools/current_runtime/hard_sigmoid_swish_layout_f32/qualify.py',proof['parent_sha256'])
    need(restored.encode()==original,'complete actual979 qualifier restored from independently executed Replay')
    assertions=lambda raw:[ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.Assert)]
    need(assertions(derived)==assertions(original) and len(assertions(original))==67,'all67 actual original assert ASTs preserved')
    inputs.finish()
    summary=dict(schema='heptatorch.hard-original-failed-prefix-physical-readback.v1',status='PASS_FAILED_PREFIX_INTEGRITY_ONLY',
        original_numeric_status='FAIL',original_failure_case=current,original_failure_traceback=failure['traceback'],
        complete_original_after_capture_present=False,missing_success_roles=missing,
        actually_completed_case_rows=len(cases),actually_completed_controls=len(controls),actual_Torch_call_prefix_counts=dict(counts),
        prefix_tensor_observations=tensor_count,prefix_tensor_blobs=len(blobs.used),actual_native_prefix_finish=native_finish,
        complete_actual_resource_and_poll_prefix=io_events,
        original_eleven_reference_predicates=reference,installed_before_member_count=len(before['members']),
        installed_after_missing=True,complete_wheel_before_and_after_reverification_performed=False,
        whole_prefix_file_census=census,prefix_file_count=len(files),prefix_bytes=sum(row['bytes'] for row in files),
        separate_actual979_and_full67_replay_identities={name:inputs.files[name] for name in fixed},
        separate_actual979_qualifier_inverse_and67assert_ASTs_verified=True,
        original_failure_repaired=False,original_failed_directory_modified=False,
        native_or_Torch_or_compiler_executed=False,original_numerical_predicates_replayed=False,
        scope='Complete already-written original failed prefix only, all recorded frames/Owners and actual Torch entities, original15/11 provenance. Missing after/complete records remain missing. Separate successful979 and its full67 Replay are only bound by fixed complete identities here.')
    save_new(OUT/'report.json',summary)
    print(json.dumps(dict(status=summary['status'],prefix_files=len(files),prefix_bytes=summary['prefix_bytes'],
        partial_cases=len(cases),calls=dict(counts),native_prefix=native_finish,
        report_sha256=sha((OUT/'report.json').read_bytes())),sort_keys=True))


if __name__=='__main__':main()
