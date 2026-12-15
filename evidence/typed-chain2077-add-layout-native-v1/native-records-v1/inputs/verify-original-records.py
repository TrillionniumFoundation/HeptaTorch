#!/usr/bin/env python3
"""Read every original local diagnostic record; no native or Torch process can be started."""
import argparse,gzip,hashlib,json,resource,stat,sys
from pathlib import Path,PurePosixPath

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('root','source','plan','reference-summary','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--population',choices=('original44','independent42'),required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated read-only execution')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    root=a.root.resolve(strict=True);source=a.source.resolve(strict=True)
    original={};wanted=set()
    def read(name):
        part=PurePosixPath(name)
        need(not part.is_absolute() and '..'not in part.parts and str(part)==name,'canonical declared record path')
        path=root.joinpath(*part.parts);st=path.lstat()
        need(path.resolve(strict=True)==path and stat.S_ISREG(st.st_mode) and st.st_nlink==1,'ordinary original single-link record')
        raw=path.read_bytes();now=path.lstat()
        physical=[st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink]
        need(physical==[now.st_dev,now.st_ino,now.st_size,now.st_mode,now.st_mtime_ns,now.st_ctime_ns,now.st_nlink] and len(raw)==st.st_size,'stable complete original file')
        wanted.add(path);original[name]=dict(**pin(raw),physical=physical)
        return raw
    manifest_raw=(source/'source-manifest.json').read_bytes();manifest=json.loads(manifest_raw)
    source_before={name:pin((source/name).read_bytes()) for name in manifest['files']}
    need(len(source_before)==25 and source_before==manifest['files'],'all original25 runtime bodies')
    source_files=set()
    for path in source.rglob('*'):
        st=path.lstat()
        if stat.S_ISREG(st.st_mode):need(st.st_nlink==1,'source single-link');source_files.add(path.relative_to(source).as_posix())
        else:need(stat.S_ISDIR(st.st_mode),'ordinary source directory')
    need(source_files==set(source_before)|{'source-manifest.json'},'whole unchanged26 source census')
    inputs=json.loads(read('inputs.json'));complete=json.loads(read('result.json'))
    comparison=json.loads(read('comparison-visible12.json'));binary_raw=read('heptatorch')
    need(inputs['source_pins']==source_before and inputs['manifest']==pin(manifest_raw),'original input source binding')
    need(pin(binary_raw)==inputs['elf']==complete['elf'] and binary_raw[:4]==b'\x7fELF','actual exact local binary')
    plan_raw=a.plan.read_bytes();plan=json.loads(plan_raw)
    reference_raw=a.reference_summary.read_bytes();reference=json.loads(reference_raw)
    need(pin(reference_raw)==inputs['reference_summary']==comparison['original_reference_json'],'entire original reference summary')
    need(complete['status']=='LOCAL_NATIVE_DIAGNOSTIC_COMPLETE' and complete['failed_children']==0
         and complete['failures']==[] and complete['strict17_qualified']is False
         and complete['full_reference_custody']is False and complete['formal_admission_executed']is False
         and complete['full_qualification_replay_executed']is False and complete['Torch_executed']is False
         and complete['H_executed']is False,'limited actual diagnostic declarations remain exact')
    sys.path.insert(0,str(source/'native'))
    import native_core as core
    import native_controls as controls
    import qualify
    import replay
    if a.population=='original44':
        need(plan_raw==(source/'reference/fixed-inputs.json').read_bytes() and len(reference['rows'])==30,'original30 plan and actual summary')
        selected=qualify.expected_cases(plan,controls)
    else:
        need(pin(plan_raw)==inputs['frozen_probe42_plan']==complete['frozen_probe42_plan']
             and plan['schema']=='heptatorch.typed-chain218.leaf-fanin-probe.fixed-inputs.v1'
             and len(reference['rows'])==len(plan['cases'])==42,'independent whole42 plan and actual summary')
        selected=[(recipe,'supported')for recipe in plan['cases']]
        need(all(recipe['domain']=='candidate-supported-finite' for recipe,kind in selected),'all42 accepted-domain recipe declarations')
    need([(v['case_id'],v['kind'])for v in complete['cases']]==[(recipe['case_id'],kind)for recipe,kind in selected]
         and complete['completed_children']==complete['requested_children']==len(selected),'all exact selected children in order')
    parts=core.framework();native,arena,audit,wire,observer=parts
    counts=dict(children=0,frames=0,owners=0,owner_unique=0,owner_uncompressed_bytes=0,snapshots=0,
                complete_case_replays=0,rollback_bytes=0,readonly_bytes=0)
    versions={};actual_supported={};replays=[]
    for (recipe,kind),declared in zip(selected,complete['cases']):
        prefix=recipe['case_id']+'/'
        def case_read(name):return read(prefix+name)
        case=json.loads(case_read('case-report.json'));observation=json.loads(case_read('observations.json'))
        objects=json.loads(case_read('owner-objects.json'));events=json.loads(case_read('events.json'))
        transport=json.loads(case_read('transport/transport.json'))
        need(case==declared['result'] and case['child_exit']==transport['exit_code']==0
             and transport['executable_sha256']==inputs['elf']['sha256']
             and transport['responses_before_stdin_eof']is True,'whole actual child result and transport')
        requests=replay.frames(case_read('transport/requests.frames.bin'),b'HTOWNR01')
        responses=replay.frames(case_read('transport/responses.frames.bin'),b'HTOWNS01')
        need(len(requests)==len(responses)==len(observation['frames'])==transport['frames']==case['frames']==len(transport['rows']),'whole original frame census')
        for index,(request,response,frame_row,tr)in enumerate(zip(requests,responses,observation['frames'],transport['rows']),1):
            status,records=wire.parse(response)
            need(frame_row['frame']==tr['frame']==index and frame_row['request_sha256']==pin(request)['sha256']
                 and frame_row['response_sha256']==pin(response)['sha256']
                 and status==frame_row['observed_status']==frame_row['expected_status']
                 and tr['pid']==transport['pid'] and tr['stdin_open'] and tr['response_bytes']==len(response),'all original request, status and transport rows')
        owners={}
        for digest,object_row in objects.items():
            need(object_row['file']=='owners/'+digest+'.bin.gz','original content-addressed Owner path')
            compressed=case_read(object_row['file']);owner=gzip.decompress(compressed)
            need(len(compressed)==object_row['compressed_bytes'] and pin(compressed)['sha256']==object_row['compressed_sha256']
                 and len(owner)==object_row['bytes'] and pin(owner)['sha256']==digest==object_row['sha256'],'complete compressed and decoded Owner bytes')
            owners[digest]=owner
        need(len(observation['owners'])==case['owners'] and [dict(owner_row,kind='owner')for owner_row in observation['owners']]
             ==[event for event in events if event['kind']=='owner'],'all original Owner events')
        session=replay.ReplaySession(events,owners,requests,responses,transport)
        reproduced,value=qualify.execute_case(core,controls,parts,root/'heptatorch',root/recipe['case_id'],recipe,kind,None,session=session,persist=False)
        run=reproduced.run
        need(run.session.session is session and session.finished and value==case,'whole original case predicates through recorded events only')
        need(run.frames==observation['frames'] and run.owners==observation['owners'] and run.events==events
             and run.structural==observation['structural'] and run.rollback_bytes==observation['rollback_bytes']
             and run.readonly_bytes==observation['readonly_bytes'],'all original capture state and complete rollback extents')
        need(set(run.owner_objects)==set(objects),'all and only original Owner bodies')
        for digest,object_row in run.owner_objects.items():
            need({k:object_row[k]for k in ('file','bytes','sha256')}=={k:objects[digest][k]for k in ('file','bytes','sha256')},'decoded original Owner identity, without claiming recompression identity')
        for snapshot in case['physical_snapshots']:
            memory=observer.Memory(owners[snapshot['owner_sha256']])
            physical={name:core.layout(memory,physical_row['node'])for name,physical_row in snapshot['roles'].items()}
            need(physical==snapshot['roles'] and audit(memory,{name:physical_row['token']for name,physical_row in physical.items()},physical)==snapshot['audit'],'independent physical decode and all eight Owner tables')
        counts['children']+=1;counts['complete_case_replays']+=1;counts['frames']+=len(requests)
        counts['owners']+=len(observation['owners']);counts['owner_unique']+=len(objects)
        counts['owner_uncompressed_bytes']+=sum(map(len,owners.values()));counts['snapshots']+=len(case['snapshots'])
        counts['rollback_bytes']+=run.rollback_bytes;counts['readonly_bytes']+=run.readonly_bytes
        replays.append(dict(case_id=recipe['case_id'],frames=len(requests),owners=len(observation['owners']),original_predicates_replayed=True))
        if kind=='supported':
            actual_supported[recipe['case_id']]=case
            first=next(item for item in case['snapshots']if item['label']=='first-backward')['snapshots']['bound_gradient']
            key=str(first['version']);versions[key]=versions.get(key,0)+1
    need(replays==complete['local_replays'],'original recorded in-process replay summary')
    compared=0;differences=[]
    for ref_row in reference['rows']:
        value=json.loads(ref_row['json_body']);case_id=value['case_id']
        if case_id not in actual_supported:continue
        actual={v['label']:v for v in actual_supported[case_id]['snapshots']}
        for checkpoint in value['gradient_checkpoints']:
            label=checkpoint['label'];need(label in actual,'all original visible checkpoints')
            for role,expected in checkpoint['actual_gradient_roles'].items():
                need(len(expected)==12,'only original twelve visible fields')
                for field,want in expected.items():
                    compared+=1;observed=actual[label]['snapshots'][role][field]
                    if observed!=want:differences.append(dict(case_id=case_id,label=label,role=role,field=field,native=observed,reference=want))
    need(compared==comparison['compared_fields']==complete['visible12_comparisons']
         and differences==comparison['differences'] and len(differences)==complete['visible12_differences'],'complete exact limited visible-field comparison')
    actual=set()
    for path in root.rglob('*'):
        st=path.lstat()
        if stat.S_ISREG(st.st_mode):need(st.st_nlink==1,'single-link record population');actual.add(path)
        else:need(stat.S_ISDIR(st.st_mode),'no symlink or special record member')
    need(actual==wanted,'entire exact original evidence population')
    for name,before in original.items():need(read(name)==(root/name).read_bytes() and original[name]==before,'all original evidence unchanged after replay')
    for name,identity in source_before.items():need(pin((source/name).read_bytes())==identity,'all original runtime source unchanged')
    need(a.plan.read_bytes()==plan_raw and a.reference_summary.read_bytes()==reference_raw,'original complete recipe and summary inputs unchanged')
    result=dict(schema='heptatorch.typed-chain2075.local-diagnostic-record-closure.v2',
                status='PASS_COMPLETE_LOCAL_RECORD_REPLAY_AND_VISIBLE12_ONLY',population=a.population,
                counts=counts,first_gradient_versions=versions,visible12_comparisons=compared,
                visible12_differences=len(differences),elf=inputs['elf'],whole_original_file_count=len(original),
                whole_original_bytes=sum(v['bytes']for v in original.values()),native_executed=False,Torch_executed=False,
                full17_reference_comparison=False,full_reference_custody=False,formal_admission=False,
                original_records=original,source_manifest=pin(manifest_raw),reference_summary=pin(reference_raw),plan=pin(plan_raw))
    need(not a.output.exists(),'fresh immutable read-only verification output')
    a.output.mkdir(parents=True)
    (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='original_records'},sort_keys=True),flush=True)

if __name__=='__main__':main()
