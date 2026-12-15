#!/usr/bin/env python3
"""Own2077 native six direct-empty lifetimes, complete Owner replay and full17 comparison.
Original case/Owner/rollback helpers and all six official recipes are unchanged.
"""
import gzip, hashlib, importlib.util, json, os, resource, shutil, stat, sys, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'original26'
ORIGINAL_ELF = HERE / 'restored-cold/own-cold/native/heptatorch'
ELF = {'bytes': 7999488, 'sha256': '93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56'}
COLD_REPORT = HERE / 'inputs/cold-post-report.json'
COLD_REPORT_PIN = {'bytes': 87007, 'sha256': 'f5d88c1f99f97e8aabe43bed522ef3aa9f6840f3fd5e030fef11692fcd96ec9e', 'git_blob_sha1': '9dd42541cc63edce4b4b89a4d02f549090c3a357'}
REFERENCE_PACKAGE = HERE / 'inputs/complete-reference23.json'
REFERENCE_PIN = {'bytes':252263,'sha256':'71025fe7e8a885028e2c2ce510a1961a974027c4c99736c22517f9ce50cd3798','git_blob_sha1':'f17092f9de5a358bc81ad985222788399d1de89c'}
REFERENCE_PROOF = HERE / 'inputs/reference-verification.json'
REFERENCE_PROOF_PIN = {'bytes':118345,'sha256':'f295fa3273acf0e6c8027b0f4af2cbb08846072fb43dd602917bb4c38b390d8c','git_blob_sha1':'dd469d6f9437fdaea10a70d123389bc5f9b5f0b1'}
PLAN = HERE / 'inputs/fixed6.json'
OUT = HERE / 'native'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated original predicates')
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    resource.setrlimit(resource.RLIMIT_CPU, (900, 900))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 << 20, 64 << 20))
    need(not OUT.exists(), 'fresh exclusive diagnostic output; no retry')
    manifest = json.loads((SOURCE/'source-manifest.json').read_bytes())
    source_pins = {}
    for name, expected in manifest['files'].items():
        raw = (SOURCE/name).read_bytes(); need(pin(raw)==expected, ('whole original source', name))
        source_pins[name] = pin(raw)
    need(len(source_pins)==25 and len([p for p in SOURCE.rglob('*') if p.is_file()])==26, 'original26 whole census')
    raw = ORIGINAL_ELF.read_bytes(); need(all(pin(raw)[key]==value for key,value in ELF.items()), 'complete ROOT transported ELF')
    need(raw[:4]==b'\x7fELF' and stat.S_IMODE(ORIGINAL_ELF.stat().st_mode)==0o500, 'original executable mode')
    cold_raw = COLD_REPORT.read_bytes()
    cold = json.loads(cold_raw)
    need(pin(cold_raw)==COLD_REPORT_PIN and cold['status']=='PASS_ORIGINAL_38_NEW_OBJECTS_AND_LINK_WITH_CORRECTED_READER_ONLY' and cold['original_outer_exit_code']==1 and cold['original_failure_preserved'] is True and cold['full_native_binding']['native']['sha256']==ELF['sha256'] and cold['full_native_binding']['objects']==38 and len(cold['full_native_binding']['all120_artifacts']['artifacts'])==120, 'own actual2077 full cold post-binding; original failed count reader preserved')
    reference_raw = REFERENCE_PACKAGE.read_bytes(); reference = json.loads(reference_raw)
    need(pin(reference_raw)==REFERENCE_PIN and reference['run_id']==49465581026
         and reference['job_id']==152273064730 and len(reference['files'])==23,
         'complete original actual6 reference package')
    for name, item in reference['files'].items():
        need(pin(item['text'].encode())==item['pin'], ('all original23 bodies', name))
        need((HERE/'reference23'/name).read_bytes()==item['text'].encode(), 'whole independent reference copy')
    proof_raw = REFERENCE_PROOF.read_bytes(); proof = json.loads(proof_raw)
    need(pin(proof_raw)==REFERENCE_PROOF_PIN
         and proof['status']=='PASS_COMPLETE_ARCHIVE_AND_ORIGINAL_REFERENCE_READER'
         and proof['actual_counts']==dict(cases=6,lifetimes=6,supported_inputs=6,domain_observations=0,
             success=6,errors=0,checkpoints=84,snapshots=258,fields=4386,successful_backward_calls=18),
         'actual complete six-reference original reader verification')
    source_raw=(HERE/'restored-cold/own-cold/native/runtime.hepta').read_bytes()
    need(pin(source_raw)==cold['full_native_binding']['source'],'whole restored own2077 source')
    refs = [json.loads(line) for line in reference['files']['reference/observations.jsonl']['text'].splitlines()]
    need(len(refs)==6 and all(row['status']=='ok' for row in refs), 'all actual6 successful full records')
    OUT.mkdir(); binary = OUT/'heptatorch'
    with binary.open('xb') as stream: stream.write(raw)
    binary.chmod(0o500); need(binary.read_bytes()==raw and binary.stat().st_ino!=ORIGINAL_ELF.stat().st_ino, 'independent exact executable copy')
    save(OUT/'inputs.json', dict(elf=pin(raw), original_elf=str(ORIGINAL_ELF), source_pins=source_pins,
        manifest=pin((SOURCE/'source-manifest.json').read_bytes()), reference_package=pin(reference_raw),
        reference_proof=pin(proof_raw), reference_full17=True, full_installed_body_custody_replayed=False,
        root_originals_unmodified=True, own_cold_report=pin(cold_raw), own_candidate_source=pin(source_raw)))
    sys.path.insert(0, str(SOURCE/'native'))
    import native_core as core
    import native_controls as controls
    import qualify
    import replay
    import reference_records
    plan_raw=PLAN.read_bytes(); plan=json.loads(plan_raw)
    need(plan_raw==reference['files']['producer/fixed-inputs.json']['text'].encode()
         and pin(plan_raw)==dict(bytes=9296,sha256='1356c2bb54a8513a12d508c9f759d191c0b335dfa5f1122046b5af183c52cd84',git_blob_sha1=pin(plan_raw)['git_blob_sha1'])
         and len(plan['cases'])==plan['planned_supported_cases']==6 and plan['planned_domain_observations']==0,
         'entire unchanged original six-plan')
    selected=[(row,'supported') for row in plan['cases']]
    need([row for row,kind in selected]==[row['recipe'] for row in refs]
         and all(row['domain']=='candidate-supported-finite' for row,kind in selected), 'actual recipes and order')
    parts = core.framework(); results=[]; failures=[]; replays=[]
    for recipe, kind in selected:
        folder = OUT/recipe['case_id']; case = core.ChainRun(parts, binary, folder, recipe, reference=None)
        try:
            value = case.execute() if kind=='supported' else controls.execute_domain(case) if kind=='domain' else controls.execute(case)
            need(value['child_exit']==0, 'actual child terminal0')
            save(folder/'case-report.json', value)
            results.append(dict(case_id=recipe['case_id'], kind=kind, result=value))
            events=json.loads((folder/'events.json').read_bytes()); objects=json.loads((folder/'owner-objects.json').read_bytes())
            observation=json.loads((folder/'observations.json').read_bytes()); transport=json.loads((folder/'transport/transport.json').read_bytes())
            owners={}
            for digest, row in objects.items():
                compressed=(folder/row['file']).read_bytes(); owner=gzip.decompress(compressed)
                need(len(compressed)==row['compressed_bytes'] and hashlib.sha256(compressed).hexdigest()==row['compressed_sha256'] and len(owner)==row['bytes'] and hashlib.sha256(owner).hexdigest()==digest, 'full original Owner bytes')
                owners[digest]=owner
            requests=replay.frames((folder/'transport/requests.frames.bin').read_bytes(), b'HTOWNR01')
            responses=replay.frames((folder/'transport/responses.frames.bin').read_bytes(), b'HTOWNS01')
            session=replay.ReplaySession(events, owners, requests, responses, transport)
            reproduced, actual=qualify.execute_case(core, controls, parts, binary, folder, recipe, kind, None, session=session, persist=False)
            need(session.finished and actual==value and reproduced.run.frames==observation['frames'] and reproduced.run.owners==observation['owners'] and reproduced.run.events==events, 'same original case predicates and complete recorded streams')
            need(reproduced.run.session.session is session
                 and reproduced.run.structural==observation['structural']
                 and reproduced.run.rollback_bytes==observation['rollback_bytes']
                 and reproduced.run.readonly_bytes==observation['readonly_bytes']
                 and set(reproduced.run.owner_objects)==set(objects), 'whole original capture and counters')
            need(transport['executable_sha256']==ELF['sha256'] and transport['exit_code']==0
                 and transport['responses_before_stdin_eof'] is True
                 and len(requests)==len(responses)==len(observation['frames'])==len(transport['rows'])==value['frames'],
                 'complete actual child transport')
            for index,(request,response,frame_row,tr) in enumerate(zip(requests,responses,observation['frames'],transport['rows']),1):
                status,records=parts[3].parse(response)
                need(frame_row['frame']==tr['frame']==index
                     and frame_row['request_sha256']==hashlib.sha256(request).hexdigest()
                     and frame_row['response_sha256']==hashlib.sha256(response).hexdigest()
                     and status==frame_row['observed_status']==frame_row['expected_status']
                     and tr['pid']==transport['pid'] and tr['stdin_open'] and tr['response_bytes']==len(response),
                     'all frame status and original process fields')
            need([dict(row,kind='owner') for row in observation['owners']]
                 ==[row for row in events if row['kind']=='owner'], 'all original Owner events')
            for digest,record in reproduced.run.owner_objects.items():
                need({k:record[k] for k in ('file','bytes','sha256')}
                     =={k:objects[digest][k] for k in ('file','bytes','sha256')}, 'raw Owner object identities')
            for snapshot in value['physical_snapshots']:
                memory=parts[4].Memory(owners[snapshot['owner_sha256']])
                physical={n:core.layout(memory,p['node']) for n,p in snapshot['roles'].items()}
                need(physical==snapshot['roles']
                     and parts[2](memory,{n:p['token'] for n,p in physical.items()},physical)==snapshot['audit'],
                     'complete raw Owner decode and eight-table predicates')
            wanted={'case-report.json','observations.json','events.json','owner-objects.json',
                    'transport/transport.json','transport/requests.frames.bin','transport/responses.frames.bin'}
            wanted.update(row['file'] for row in objects.values())
            present=set()
            for path in folder.rglob('*'):
                st=path.lstat()
                if stat.S_ISREG(st.st_mode):
                    need(st.st_nlink==1,'single-link complete raw record');present.add(path.relative_to(folder).as_posix())
                else:need(stat.S_ISDIR(st.st_mode),'no special or symlink raw record')
            need(present==wanted,'entire current case file census')
            replays.append(dict(case_id=recipe['case_id'], frames=len(requests), owners=len(observation['owners']), original_predicates_replayed=True, full_raw_owner_bytes=sum(len(x) for x in owners.values()), rollback_bytes=reproduced.run.rollback_bytes, readonly_bytes=reproduced.run.readonly_bytes))
            print(json.dumps(dict(case_id=recipe['case_id'], kind=kind, status='LOCAL_NATIVE_AND_RECORD_REPLAY_COMPLETE', frames=value['frames'], owners=value['owners']),sort_keys=True),flush=True)
        except BaseException as error:
            failure=dict(case_id=recipe['case_id'], kind=kind, type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
            try:
                case.failure()
                case.run.session.session.finish()
                failure['child_exit']=case.run.session.exit_code
            except BaseException:
                failure['cleanup_error']=traceback.format_exc(); failure['child_exit']=case.run.session.poll()
            failures.append(failure); save(folder/'diagnostic-failure.json', failure)
            print(json.dumps({k:failure[k]for k in ('case_id','kind','type','error','child_exit')},sort_keys=True),flush=True)
            if failure.get('child_exit') is None:
                raise RuntimeError('uncertain child remains; stop instead of starting another')
    actual_by_id={r['case_id']:r['result'] for r in results};differences=[];compared=0;pairs=0;checkpoints=0;snapshots=0
    case_proofs=[]
    canonical=lambda value:json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
    for original in refs:
        case_id=original['case_id']
        if case_id not in actual_by_id:continue
        value=actual_by_id[case_id]
        extra=[row for row in value['snapshots'] if row['label']=='late-successful-backward-then-invalid-header']
        need(len(extra)==1 and value['native_controls']==[dict(label=extra[0]['label'],expected_status=7,whole_owner_unchanged=True)],
             'one original late rollback, entire Owner unchanged')
        common=[row for row in value['snapshots'] if row['label']!=extra[0]['label']]
        need([row['label'] for row in common]==[row['label'] for row in original['timeline']]
             ==reference_records.checkpoint_labels(original['recipe']), 'all original6 common checkpoints')
        physical={row['label']:row for row in value['physical_snapshots']}
        for got,want in zip(common,original['timeline'],strict=True):
            label=got['label'];roles=physical[label]['roles'];selected_roles={name:p for name,p in roles.items() if p['descriptor'][25]==1}
            if 'base' in selected_roles and roles['base']['descriptor'][45]:
                index=roles['base']['descriptor'][48];g=next(p for p in roles.values() if p['node']==index)
                if g['descriptor'][25]==0:selected_roles['bound_gradient']=g
            need({name:core.snapshot17(p) for name,p in selected_roles.items()}==got['snapshots'],
                 'all seventeen fields rederived from actual physical records')
            need(set(got['snapshots'])==set(want['snapshots']), 'same public roles')
            for role,native in got['snapshots'].items():
                expected=want['snapshots'][role]
                reference_records.validate_snapshot(native);reference_records.validate_snapshot(expected)
                for field in reference_records.FIELDS:
                    compared+=1
                    if canonical(native[field])!=canonical(expected[field]):
                        differences.append(dict(case_id=case_id,label=label,role=role,field=field,native=native[field],reference=expected[field]))
                snapshots+=1
            def directed(values,physical_check=False):
                normalized={}
                for key,value in values.items():
                    left,right=key.split('--');newkey='--'.join(sorted((left,right)))
                    need(left!=right and newkey not in normalized,'unique oriented pair')
                    if physical_check:
                        a,b=selected_roles[left],selected_roles[right]
                        need(value==dict(same_tensor=a['node']==b['node'],same_storage=a['storage']==b['storage'],
                             left_version=got['snapshots'][left]['version'],right_version=got['snapshots'][right]['version']),
                             'all four native relationship values match physical roles')
                    normalized[newkey]=value if left<right else dict(value,left_version=value['right_version'],right_version=value['left_version'])
                return normalized
            observed=directed(got['relations'],True);expected=directed(want['relations'])
            need(set(observed)==set(expected),'complete pair population')
            for key,value in expected.items():
                pairs+=1
                if canonical(observed[key])!=canonical(value):
                    differences.append(dict(case_id=case_id,label=label,pair=key,native=observed[key],reference=value))
            checkpoints+=1
        case_proofs.append(dict(case_id=case_id,common_checkpoints=len(common),native_late_rollback=extra[0]['label'],
             reference_row=pin((json.dumps(original,sort_keys=True,separators=(',',':'))).encode()),reference_row_pin_is_decoded_value_not_original_line=True))
    save(OUT/'comparison-full17.json',dict(status='PASS_COMPLETE_FULL17_AND_DIRECTED_RELATIONS' if not differences and len(case_proofs)==6 else 'COMPLETE_WITH_FAILURES_OR_DIFFERENCES',
        supported_cases=len(case_proofs),common_checkpoints=checkpoints,snapshots=snapshots,fields=compared,alias_pairs=pairs,
        differences=differences,complete_reference_package=pin(reference_raw),case_proofs=case_proofs,
        reference_verified_by_original_complete_reader=True,full_installed_body_custody_replayed=False))
    for name, expected in source_pins.items(): need(pin((SOURCE/name).read_bytes())==expected, 'all original source bodies unchanged')
    need(pin(binary.read_bytes())==pin(ORIGINAL_ELF.read_bytes()), 'independent and original ELF unchanged')
    need(COLD_REPORT.read_bytes()==cold_raw, 'entire own cold report unchanged')
    result=dict(status='PASS_LOCAL_NATIVE6_FULL17_OWNER_AND_REPLAY' if not failures and not differences and len(results)==6 else 'LOCAL_NATIVE6_COMPLETE_WITH_FAILURES_OR_DIFFERENCES', requested_children=6, completed_children=len(results),
        failed_children=len(failures), cases=results, failures=failures, local_replays=replays,
        full17_comparisons=compared, full17_differences=len(differences), alias_pairs=pairs, common_checkpoints=checkpoints, common_snapshots=snapshots, elf=pin(raw),
        strict17_records_compared=True, full_installed_body_custody_replayed=False, formal_admission_executed=False,
        full_qualification_replay_executed=False, Torch_executed=False, H_executed=False,
        all_original_case_helpers_unchanged=True, own_HIA_is_original2073=False, own_cold_report=pin(cold_raw))
    save(OUT/'result.json', result)
    print(json.dumps({k:result[k] for k in ('status','requested_children','completed_children','failed_children','full17_comparisons','full17_differences','alias_pairs','elf')},sort_keys=True),flush=True)
    if failures or differences or len(results)!=6:raise SystemExit(1)

if __name__=='__main__': main()
