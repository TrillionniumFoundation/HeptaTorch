#!/usr/bin/env python3
"""Replay all immutable native6 frames, full Owners and full17 references.
No candidate or Torch process is launched. Extracted copies have new identities.
"""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,io,json,os,resource,stat,sys,tarfile

def need(ok,detail):
    if not ok:raise AssertionError(detail)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def js(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('carrier','manifest','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated pure receiver')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    need(not a.output.exists(),'new receiver output')
    carrier=a.carrier.read_bytes();mraw=a.manifest.read_bytes()
    need(pin(carrier)==dict(bytes=1237421,sha256='445548c7d96ef0b3a10e96681ba317a45cb6f341f641de746222aabb0a5a2fbe',git_blob_sha1='efddd57355707516645df14591cf641bb8659ad6'),'whole original archive carrier')
    need(pin(mraw)==dict(bytes=100724,sha256='7cae4f6f8cf2698cb61f3d435bc79ac8b64248fa9ad42a8ee5de95fc377c40ab',git_blob_sha1='7f51da9506f4e386ae4717e216fda44e35e71b87'),'whole original physical manifest')
    compressed=base64.b64decode(carrier.strip(),validate=True);manifest=json.loads(mraw)
    need(pin(compressed)=={k:manifest['archive'][k]for k in pin(compressed)}
        and len(compressed)==928064 and hashlib.sha256(compressed).hexdigest()=='41cfb466b0737fc3d07bf00ca94217e3af71ca8b1a379e3ca203f563754c7a35','whole raw archive')
    need(manifest['files']==207 and manifest['bytes']==13035564,'original complete artifact census')
    bodies={};headers={}
    with tarfile.open(fileobj=io.BytesIO(compressed),mode='r:xz')as tar:
        for member in tar:
            name=member.name;path=PurePosixPath(name)
            need(member.isreg()and name not in bodies and str(path)==name
                and not path.is_absolute()and '..'not in path.parts,'ordinary bounded original member')
            raw=tar.extractfile(member).read();meta=manifest['members'][name]
            need(pin(raw)=={k:meta[k]for k in pin(raw)}and member.mode==meta['mode']
                and len(raw)==member.size,'whole original member/mode')
            need(len(meta['physical'])==7 and all(type(v)is int for v in meta['physical'])
                and meta['physical'][2]==len(raw)and meta['physical'][6]==1,'exact original integer physical metadata')
            bodies[name]=raw;headers[name]=member.mode
    need(set(bodies)==set(manifest['members'])and len(bodies)==207
        and sum(len(v)for v in bodies.values())==13035564,'all and only complete207 bodies')
    a.output.mkdir(mode=0o700,parents=True);restored=a.output/'original'
    for name,raw in bodies.items():
        path=restored/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb')as f:f.write(raw)
        path.chmod(headers[name]);need(path.read_bytes()==raw,'restored complete body with new local identity')
    source=restored/'original26';native_root=restored/'native'
    sm=json.loads(bodies['original26/source-manifest.json']);inputs=json.loads(bodies['native/inputs.json'])
    need(len(sm['files'])==25 and sm['files']==inputs['source_pins'],'original26 complete support manifest')
    for name,want in sm['files'].items():need(pin(bodies['original26/'+name])==want,'whole unchanged original helper')
    elf=pin(bodies['native/heptatorch'])
    need(elf==inputs['elf']and elf['bytes']==7999488
        and elf['sha256']=='93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56'
        and headers['native/heptatorch']==0o500,'exact own2077 original ELF')
    cold=json.loads(bodies['inputs/cold-post-report.json'])
    need(pin(bodies['inputs/cold-post-report.json'])==inputs['own_cold_report']
        and cold['full_native_binding']['source']==inputs['own_candidate_source']
        and cold['full_native_binding']['objects']==38 and len(cold['full_native_binding']['all120_artifacts']['artifacts'])==120
        and cold['full_native_binding']['native']['sha256']==elf['sha256'],'actual own cold provenance')
    need(cold['original_outer_exit_code']==1 and cold['original_failure_preserved']is True,'preserved original cold count-reader failure')
    outer=json.loads(bodies['execution-result.json']);receipt=json.loads(bodies['process/runner.json'])
    need(outer['actual']==receipt and outer['supervisor_error']is None and outer['no_retry']is True
        and receipt['started']is True and receipt['exit_code']==0 and receipt['timeout_seconds']==1200
        and receipt['stdout_EOF']is True and receipt['stderr_EOF']is True
        and receipt['forced_cleanup']is False and receipt['cleanup_errors']==[]
        and receipt['running_descendants_after_cleanup']==[] and receipt['terminated_process_groups']==[]
        and receipt['termination_method']=='exact-PID-starttime-and-pidfd-signals','complete original outer supervision')
    for channel in ('stdout','stderr'):
        raw=bodies['process/runner.'+channel]
        need(len(raw)==receipt[channel+'_bytes']and pin(raw)['sha256']==receipt[channel+'_sha256'],'full original process stream')
    result=json.loads(bodies['native/result.json']);comparison=json.loads(bodies['native/comparison-full17.json'])
    need(result['status']=='PASS_LOCAL_NATIVE6_FULL17_OWNER_AND_REPLAY'and
        result['requested_children']==result['completed_children']==6 and result['failed_children']==0
        and result['elf']==elf,'all six original native outcomes')
    reference_raw=bodies['inputs/complete-reference23.json'];rp=json.loads(reference_raw)
    need(pin(reference_raw)==inputs['reference_package']and pin(reference_raw)['sha256']=='71025fe7e8a885028e2c2ce510a1961a974027c4c99736c22517f9ce50cd3798'
        and rp['run_id']==49465581026 and rp['job_id']==152273064730 and len(rp['files'])==23,'complete official reference23')
    for name,row in rp['files'].items():
        need(pin(row['text'].encode())==row['pin']and row['text'].encode()==bodies['reference23/'+name],'every original reference record')
    refs=[json.loads(line)for line in rp['files']['reference/observations.jsonl']['text'].splitlines()]
    plan_raw=bodies['inputs/fixed6.json'];plan=json.loads(plan_raw)
    need(plan_raw==bodies['reference23/producer/fixed-inputs.json']
        and pin(plan_raw)['sha256']=='1356c2bb54a8513a12d508c9f759d191c0b335dfa5f1122046b5af183c52cd84'
        and len(plan['cases'])==len(refs)==6,'original full six recipes')
    need([x['recipe']for x in refs]==plan['cases']and all(x['status']=='ok'for x in refs),'actual successful reference rows')
    sys.path.insert(0,str(source/'native'))
    import native_core as core
    import native_controls as controls
    import qualify,replay,reference_records
    parts=core.framework();counts=dict(children=0,frames=0,owners=0,snapshots=0,raw_owner_bytes=0,rollback_bytes=0,readonly_bytes=0)
    replay_reports=[]
    need([x['case_id']for x in result['cases']]==[x['case_id']for x in plan['cases']],'fixed six execution order')
    for recipe,declared in zip(plan['cases'],result['cases'],strict=True):
        case_id=recipe['case_id'];prefix='native/'+case_id+'/';folder=native_root/case_id
        value=json.loads(bodies[prefix+'case-report.json'])
        need(value==declared['result']and declared['kind']=='supported','complete original case result')
        observation=json.loads(bodies[prefix+'observations.json']);events=json.loads(bodies[prefix+'events.json'])
        objects=json.loads(bodies[prefix+'owner-objects.json']);transport=json.loads(bodies[prefix+'transport/transport.json'])
        need(value['child_exit']==transport['exit_code']==0 and transport['executable_sha256']==elf['sha256']
            and transport['responses_before_stdin_eof']is True,'original actual child terminal and ELF')
        requests=replay.frames(bodies[prefix+'transport/requests.frames.bin'],b'HTOWNR01')
        responses=replay.frames(bodies[prefix+'transport/responses.frames.bin'],b'HTOWNS01')
        need(len(requests)==len(responses)==len(observation['frames'])==transport['frames']==len(transport['rows'])==value['frames'],'complete frame population')
        for index,(request,response,frame_row,tr)in enumerate(zip(requests,responses,observation['frames'],transport['rows']),1):
            status,_=parts[3].parse(response)
            need(frame_row['frame']==tr['frame']==index and frame_row['request_sha256']==pin(request)['sha256']
                and frame_row['response_sha256']==pin(response)['sha256']and status==frame_row['observed_status']==frame_row['expected_status']
                and tr['pid']==transport['pid']and tr['stdin_open']and tr['response_bytes']==len(response),'all status/transport fields')
        owners={}
        wanted={'case-report.json','observations.json','events.json','owner-objects.json','transport/transport.json',
                'transport/requests.frames.bin','transport/responses.frames.bin'}
        for digest,meta in objects.items():
            wanted.add(meta['file']);packed=bodies[prefix+meta['file']];raw=gzip.decompress(packed)
            need(len(packed)==meta['compressed_bytes']and pin(packed)['sha256']==meta['compressed_sha256']
                and len(raw)==meta['bytes']and pin(raw)['sha256']==digest==meta['sha256'],'whole compressed and raw Owner')
            owners[digest]=raw;counts['raw_owner_bytes']+=len(raw)
        need(wanted=={n[len(prefix):]for n in bodies if n.startswith(prefix)},'exact entire case population')
        need([dict(row,kind='owner')for row in observation['owners']]==[row for row in events if row['kind']=='owner'],'every original Owner event')
        session=replay.ReplaySession(events,owners,requests,responses,transport)
        case,value2=qualify.execute_case(core,controls,parts,native_root/'heptatorch',folder,recipe,'supported',None,session=session,persist=False)
        run=case.run
        need(run.session.session is session and session.finished and value2==value
            and run.frames==observation['frames']and run.owners==observation['owners']
            and run.events==events and run.structural==observation['structural']
            and run.rollback_bytes==observation['rollback_bytes']and run.readonly_bytes==observation['readonly_bytes']
            and set(run.owner_objects)==set(objects),'all unchanged case predicates and complete logical capture replay')
        for digest,meta in run.owner_objects.items():
            need({k:meta[k]for k in ('file','bytes','sha256')}=={k:objects[digest][k]for k in ('file','bytes','sha256')},'unchanged raw Owner identity')
        for snap in value['physical_snapshots']:
            memory=parts[4].Memory(owners[snap['owner_sha256']])
            actual={n:core.layout(memory,p['node'])for n,p in snap['roles'].items()}
            need(actual==snap['roles']and parts[2](memory,{n:p['token']for n,p in actual.items()},actual)==snap['audit'],'full Owner decode and all eight tables')
        for key,inc in dict(children=1,frames=len(requests),owners=len(observation['owners']),
            snapshots=len(value['snapshots']),rollback_bytes=run.rollback_bytes,readonly_bytes=run.readonly_bytes).items():counts[key]+=inc
        replay_reports.append(dict(case_id=case_id,frames=len(requests),owners=len(observation['owners']),case=pin(bodies[prefix+'case-report.json']),all_original_predicates_replayed=True))
    need(counts['children']==6 and counts['frames']==96 and counts['owners']==336 and counts['snapshots']==90
        and counts['raw_owner_bytes']==62912160 and counts['rollback_bytes']==4194144,'actual complete raw record counts')
    driver=bodies['build.py'].decode()
    need(pin(bodies['build.py'])==dict(bytes=18683,sha256='6a2e2aa25b323988620faa3fa7f1723643d594bd4a6d3fe64cc8acb35ab20e04',git_blob_sha1='af5d5d2d3080844fcff82e3890a2a60dd1eeb733'),'entire frozen actually executed six driver')
    start=driver.index("    actual_by_id={r['case_id']:")
    end=driver.index("    for name, expected in source_pins.items():",start)
    block=driver[start:end]
    collected={}
    def save(path,value):
        need(path.name=='comparison-full17.json'and not collected,'one pure comparison result')
        collected.update(value)
    scope=dict(json=json,pin=pin,need=need,save=save,core=core,reference_records=reference_records,
        OUT=native_root,reference_raw=reference_raw,results=result['cases'],refs=refs)
    exec(compile("if True:\n"+block,'unchanged-original-six-comparison-block','exec'),scope)
    need(js(collected)==bodies['native/comparison-full17.json']and collected==comparison
        and comparison['status']=='PASS_COMPLETE_FULL17_AND_DIRECTED_RELATIONS'
        and comparison['supported_cases']==6 and comparison['common_checkpoints']==84
        and comparison['snapshots']==258 and comparison['fields']==4386
        and comparison['alias_pairs']==354 and comparison['differences']==[],
        'whole original strict17 and four-value directed relation result reproduced')
    report=dict(schema='heptatorch.single-empty6.complete-native-pure-replay.v1',
        status='PASS_COMPLETE_NATIVE6_RECORD_REPLAY_AND_FULL17',ELF=elf,source=inputs['own_candidate_source'],
        original_archive=pin(compressed),original_carrier=pin(carrier),original_manifest=pin(mraw),
        original_files=207,original_bytes=13035564,counts=counts,cases=replay_reports,
        complete_original_reference23=pin(reference_raw),original_comparison=pin(bodies['native/comparison-full17.json']),
        pure_comparison_block=pin(block.encode()),full17_fields=4386,alias_pairs=354,differences=0,
        original_native_executed=True,this_reader_native_executed=False,Torch_rerun=False,
        original26_source_files_unchanged=True,original6_plan_unchanged=True,
        restored_physical_identities_are_new=True,original_metadata_exact_integers=True,
        installed12567_body_custody_replayed=False,full_general_autograd_qualification=False)
    (a.output/'report.json').write_bytes(js(report))
    print(json.dumps(dict(status=report['status'],report=pin(js(report)),counts=counts,full17_fields=4386,alias_pairs=354,differences=0),sort_keys=True))
if __name__=='__main__':main()
