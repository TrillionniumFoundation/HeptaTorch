#!/usr/bin/env python3
"""Complete pure replay of the separate fixed12 frames, Owners and strict17 comparison."""
from pathlib import Path
import argparse,gzip,json,stat,sys,traceback,types
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reader_support import Inputs,dump,module,need,sha
PINS={
 'qualify.py':(21666,'858789cfbbf087ca97c3ff26e7ddec9adc758d264dda5b6d9595954e1e24c8fe'),
 'reader_support.py':(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191'),
 'replay_transport.py':(2984,'20584453d0804f411bf9267832d35abd0201f11196eeb64d3ed1088f6f36d779')}
COUNTS=dict(cases=12,frames=168,owners=588,checkpoints=168,snapshots=564,fields=9588)

def read_all(native_root,build_root,inputs):
    native_root=Path(native_root).resolve(strict=True);build_root=Path(build_root).resolve(strict=True)
    package=HERE.parent.resolve(strict=True);binary=build_root/'heptatorch'
    for name,(size,digest)in PINS.items():inputs.read(HERE/name,dict(bytes=size,sha256=digest))
    inputs.read(Path(__file__).resolve())
    entry=module(HERE/'qualify.py','boundary12_complete_gate_readonly',PINS['qualify.py'][1],inputs)
    transport_reader=module(HERE/'replay_transport.py','boundary12_original_event_replay',PINS['replay_transport.py'][1],inputs)
    build=inputs.json(build_root/'build.json')
    inputs.read(build_root/'runtime.hepta',dict(bytes=entry.SOURCE_BYTES,sha256=entry.SOURCE))
    inputs.read(binary,dict(bytes=entry.ELF_BYTES,sha256=entry.ELF))
    need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==entry.SOURCE
         and build['native_sha256']==entry.ELF and build['native_bytes']==entry.ELF_BYTES
         and build['functions']==2044 and not build['objects_reused'] and build['all_inputs_unchanged'],
         'same exact new own-cold source and ELF')
    complete=inputs.json(native_root/'report.json')
    need(complete['schema']=='heptatorch.typed-autograd217.layout-boundary-native.v1'
         and complete['status']=='PASS_BOUNDARY12_NATIVE_AND_REFERENCE'
         and complete['counts']==COUNTS and complete['differences']==0
         and complete['source_sha256']==entry.SOURCE and complete['native_sha256']==entry.ELF
         and complete['native_bytes']==entry.ELF_BYTES and not complete['Torch_executed']
         and not complete['H_executed'] and not complete['general_DAG_qualified']
         and not complete['original_four_qualification_replaced'],'complete original fixed12 result')
    names={str(p.relative_to(package))for p in package.rglob('*')
           if p.is_file()and p.suffix in('.py','.json','.jsonl')and'__pycache__'not in p.parts}
    need(names==set(complete['source_inputs']),'entire executed source population')
    for name,expected in complete['source_inputs'].items():
        inputs.read(transport_reader.relative_file(package,name),expected)
    original_ledger=inputs.json(native_root/'input-ledger.json')
    for path,expected in original_ledger.items():
        inputs.read(path,expected)
        need(inputs.rows[str(Path(path).resolve(strict=True))]==expected,
             'whole original qualification input identity and metadata retained')
    gate=entry.exact_module(package/'fixed4/qualify.py','boundary12_exact_finite_gate_pure',entry.FIXED4_GATE,inputs)
    need(gate.SOURCE==entry.SOURCE and gate.ELF==entry.ELF and gate.ELF_BYTES==entry.ELF_BYTES,'same complete fixed4 executable binding')
    projection=entry.exact_module(HERE/'projection.py','boundary12_original_projection_pure',entry.PROJECTION,inputs)
    plan=inputs.json(HERE/'fixed-layout-boundary-plan.json',dict(bytes=entry.PLAN[0],sha256=entry.PLAN[1]))
    raw=inputs.read(HERE/'actual-reference12.jsonl',dict(bytes=entry.REFERENCE[0],sha256=entry.REFERENCE[1]))
    reference=[json.loads(line)for line in raw.splitlines()]
    need(len(plan['cases'])==len(reference)==12 and complete['original17_fields']==plan['snapshot_fields'],'all fixed12 original reference inputs')
    need([r['case_id']for r in complete['cases']]==list(range(12)),'entire actual twelve child order')
    native,arena,audit,wire,observer=gate.framework();Case=entry.case_type(gate,projection)
    wanted={native_root/'report.json',native_root/'input-ledger.json'}
    counts=dict(COUNTS);counts.update(cases=0,frames=0,owners=0,checkpoints=0,snapshots=0,fields=0)
    unique_owners=0;replayed=[]
    for recipe,observed in zip(plan['cases'],reference):
        index=recipe['case_id'];folder=native_root/('case-'+format(index,'02d'))
        def read(name):
            path=transport_reader.relative_file(folder,name);wanted.add(path);return inputs.read(path)
        case=json.loads(read('case-report.json'));observation=json.loads(read('observations.json'))
        objects=json.loads(read('owner-objects.json'));events=json.loads(read('events.json'))
        transport=json.loads(read('transport/transport.json'))
        need(case==complete['cases'][index] and case['recipe']==recipe
             and case['status']=='PASS_BOUNDARY_NATIVE_AND_REFERENCE'
             and case['child_exit']==transport['exit_code']==0
             and transport['executable_sha256']==entry.ELF and transport['responses_before_stdin_eof'],
             'whole native case and actual complete child terminal')
        requests=transport_reader.frames(read('transport/requests.frames.bin'),b'HTOWNR01')
        responses=transport_reader.frames(read('transport/responses.frames.bin'),b'HTOWNS01')
        need(len(requests)==len(responses)==len(observation['frames'])==transport['frames']
             ==case['frames']==len(transport['rows'])==14,'all complete original child frames')
        for position,(request,response,row,tr)in enumerate(zip(requests,responses,observation['frames'],transport['rows']),1):
            status,records=wire.parse(response)
            need(row['frame']==tr['frame']==position and row['request_sha256']==sha(request)
                 and row['response_sha256']==sha(response)
                 and status==row['observed_status']==row['expected_status']==0
                 and tr['pid']==transport['pid'] and tr['stdin_open']
                 and tr['response_bytes']==len(response),'all original frame and transport fields')
        owners={}
        for digest,row in objects.items():
            need(row['file']=='owners/'+digest+'.bin.gz','exact content-addressed Owner path')
            compressed=read(row['file']);raw_owner=gzip.decompress(compressed)
            need(len(compressed)==row['compressed_bytes']and sha(compressed)==row['compressed_sha256']
                 and len(raw_owner)==row['bytes']and sha(raw_owner)==digest==row['sha256'],
                 'entire compressed object and complete raw Owner')
            owners[digest]=raw_owner
        need(len(observation['owners'])==case['owners']==49
             and[dict(row,kind='owner')for row in observation['owners']]==[row for row in events if row['kind']=='owner'],
             'every complete original Owner capture and event')
        replay=transport_reader.ReplaySession(events,owners,requests,responses,transport);constructed=[]
        def captured(w,o,executable,directory):
            need(w is wire and o is observer and Path(executable)==binary and Path(directory)==folder,
                 'exact original native capture constructor')
            result=native.CapturedRun(w,o,executable,directory,session=replay,persist=False)
            need(result.session.session is replay,'original EventSession encloses only the exact ReplaySession')
            constructed.append(result);return result
        proxy=types.SimpleNamespace(CapturedRun=captured,geometry=native.geometry)
        check=Case(proxy,arena,audit,wire,observer,binary,folder,recipe,observed,plan['snapshot_fields'])
        reproduced=check.execute()
        need(len(constructed)==1 and replay.finished and reproduced==case,
             'every numerical/layout/Version/identity/lifetime predicate and whole case result reproduced')
        run=constructed[0]
        need(run.frames==observation['frames']and run.owners==observation['owners']
             and run.events==events and run.structural==observation['structural']
             and run.rollback_bytes==observation['rollback_bytes']
             and run.readonly_bytes==observation['readonly_bytes'],'whole original logical capture reproduced')
        need(set(run.owner_objects)==set(objects),'full exact raw Owner digest population')
        for digest,row in run.owner_objects.items():
            need({k:row[k]for k in('file','bytes','sha256')}==
                 {k:objects[digest][k]for k in('file','bytes','sha256')},
                 'same full raw Owner independent of recompression representation')
        for snapshot in case['snapshots']:
            memory=observer.Memory(owners[snapshot['owner_sha256']])
            physical={name:gate.layout(memory,value['node'])for name,value in snapshot['roles'].items()}
            need(physical==snapshot['roles']and audit(memory,{name:v['token']for name,v in physical.items()},physical)==snapshot['audit'],
                 'all complete physical snapshots and all eight tables independently decoded')
        comparison=entry.compare_case(projection,case['timeline'],observed,recipe,plan['snapshot_fields'])
        need(comparison==case['comparison'] and not comparison['differences'],'full independent reference17 and identity comparison')
        counts['cases']+=1;counts['frames']+=len(requests);counts['owners']+=len(observation['owners'])
        counts['checkpoints']+=len(case['timeline']);counts['snapshots']+=comparison['snapshots'];counts['fields']+=comparison['fields']
        unique_owners+=len(objects)
        replayed.append(dict(case_id=index,frames=len(requests),owners=len(observation['owners']),
            owner_unique=len(objects),snapshots=comparison['snapshots'],fields=comparison['fields'],
            complete_case_reproduced=True,Version_and_stride_normalized=False))
    need(counts==COUNTS,'all twelve separate original denominators')
    actual_files=set()
    for path in native_root.rglob('*'):
        metadata=path.lstat()
        relative=path.relative_to(native_root).as_posix()
        if stat.S_ISDIR(metadata.st_mode):continue
        need(stat.S_ISREG(metadata.st_mode)and metadata.st_nlink==1,
             ('ordinary single-link output member, no symlink or special file',relative))
        actual_files.add(relative)
    need(actual_files=={p.relative_to(native_root).as_posix()for p in wanted},
         'whole original native output file population with no omitted or extra evidence')
    need(names=={str(p.relative_to(package))for p in package.rglob('*')
         if p.is_file()and p.suffix in('.py','.json','.jsonl')and'__pycache__'not in p.parts},
         'complete executed source population remains unchanged')
    return dict(schema='heptatorch.typed-autograd217.boundary12.pure-replay.v1',
        status='PASS_COMPLETE_BOUNDARY12_REPLAY_AND_REFERENCE',counts=counts,
        owner_unique=unique_owners,native_files=len(wanted),cases=replayed,
        source_sha256=entry.SOURCE,native_sha256=entry.ELF,native_executed=False,Torch_executed=False,
        original_four_qualification_replaced=False,full_OriginalReplaySession_used=True,
        all_frames_Owners_eight_tables_and_results_replayed=True,
        all17_fields_compared_without_Version_or_stride_normalization=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native',type=Path,required=True)
    parser.add_argument('--build',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated pure complete record replay')
    output=args.output.resolve()
    need(not output.exists()and not output.is_symlink()
         and all(not output.is_relative_to(p.resolve(strict=True))for p in(args.native,args.build,HERE.parent)),
         'fresh independent replay output outside original records/build/source')
    output.mkdir(parents=True,exist_ok=False);inputs=Inputs()
    try:
        result=read_all(args.native,args.build,inputs)
        need('torch'not in sys.modules,'no Torch runtime imported')
        ledger=inputs.recheck()
        result.update(all_input_bodies_and_physical_metadata_rechecked=True,complete_input_files=len(ledger))
        dump(output/'input-ledger.json',ledger);dump(output/'report.json',result)
        print(json.dumps(dict(status=result['status'],counts=result['counts'],native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
        return 0
    except BaseException as error:
        result=dict(status='FAIL_BOUNDARY12_BINDING_OR_REPLAY',error_type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),native_executed=False,Torch_executed=False,
            automatic_retry=False,all_original_evidence_preserved=True,inputs_recorded=inputs.rows)
        try:inputs.recheck();result['inputs_rechecked_after_failure']=True
        except BaseException as recheck:result['input_recheck_failure']=dict(type=type(recheck).__name__,error=str(recheck))
        dump(output/'failure.json',result);raise

if __name__=='__main__':
    raise SystemExit(main())
