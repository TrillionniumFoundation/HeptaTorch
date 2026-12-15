#!/usr/bin/env python3
"""Authorized finite local diagnosis; never claims full reference custody or admission."""
import gzip, hashlib, importlib.util, json, os, resource, shutil, stat, sys, traceback
from pathlib import Path

HERE = Path('/workspace/scratch/96be4b2d4f31/scope_audit_218_v300')
SOURCE = HERE / 'chain2073-original26'
ORIGINAL_ELF = Path('/tmp/heptatorch_scope_addlayout2077_v4/own-cold/native/heptatorch')
ELF = {'bytes': 7999488, 'sha256': '93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56'}
COLD_REPORT = Path('/tmp/heptatorch_scope_addlayout2077_v4/post-verification/report.json')
COLD_REPORT_PIN = {'bytes': 87007, 'sha256': 'f5d88c1f99f97e8aabe43bed522ef3aa9f6840f3fd5e030fef11692fcd96ec9e', 'git_blob_sha1': '9dd42541cc63edce4b4b89a4d02f549090c3a357'}
REFERENCE_SUMMARY = Path('/workspace/scratch/96be4b2d4f31/root_reference30_replay_v305/original30-lines.json')
OUT = Path('/tmp/heptatorch_scope_addlayout2077_v4/diagnostic-original44-v2/native')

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
    reference_raw = REFERENCE_SUMMARY.read_bytes(); reference = json.loads(reference_raw)
    need(len(reference['rows'])==30, 'all original30 log summary rows')
    OUT.mkdir(); binary = OUT/'heptatorch'
    with binary.open('xb') as stream: stream.write(raw)
    binary.chmod(0o500); need(binary.read_bytes()==raw and binary.stat().st_ino!=ORIGINAL_ELF.stat().st_ino, 'independent exact executable copy')
    save(OUT/'inputs.json', dict(elf=pin(raw), original_elf=str(ORIGINAL_ELF), source_pins=source_pins,
        manifest=pin((SOURCE/'source-manifest.json').read_bytes()), reference_summary=pin(reference_raw),
        reference_summary_is_full17=False, full_reference_custody=False, root_originals_unmodified=True, own_cold_report=pin(cold_raw), own_candidate_source=cold['full_native_binding']['source']))
    sys.path.insert(0, str(SOURCE/'native'))
    import native_core as core
    import native_controls as controls
    import qualify
    import replay
    plan = json.loads((SOURCE/'reference/fixed-inputs.json').read_bytes())
    selected = qualify.expected_cases(plan, controls); need(len(selected)==44, '26+4+14 original requests')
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
            replays.append(dict(case_id=recipe['case_id'], frames=len(requests), owners=len(observation['owners']), original_predicates_replayed=True))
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
    actual_by_id={r['case_id']:r['result'] for r in results if r['kind']=='supported'}; differences=[]; compared=0
    for original in reference['rows']:
        value=json.loads(original['json_body']); case_id=value['case_id']
        if case_id not in actual_by_id: continue
        actual={r['label']:r for r in actual_by_id[case_id]['snapshots']}
        for checkpoint in value['gradient_checkpoints']:
            label=checkpoint['label']; need(label in actual, ('original visible checkpoint', case_id, label))
            for role, expected in checkpoint['actual_gradient_roles'].items():
                observed=actual[label]['snapshots'][role]
                need(len(expected)==12, 'only actual twelve visible reference fields')
                for field, want in expected.items():
                    compared+=1
                    if observed[field]!=want:
                        differences.append(dict(case_id=case_id, label=label, role=role, field=field, native=observed[field], reference=want))
    save(OUT/'comparison-visible12.json', dict(status='DIAGNOSTIC_VISIBLE_FIELDS_ONLY', compared_fields=compared, differences=differences, original_reference_json=pin(reference_raw), full17_comparison=False, full_reference_custody=False))
    for name, expected in source_pins.items(): need(pin((SOURCE/name).read_bytes())==expected, 'all original source bodies unchanged')
    need(pin(binary.read_bytes())==pin(ORIGINAL_ELF.read_bytes()), 'independent and original ELF unchanged')
    need(COLD_REPORT.read_bytes()==cold_raw, 'entire own cold report unchanged')
    result=dict(status='LOCAL_NATIVE_DIAGNOSTIC_COMPLETE', requested_children=44, completed_children=len(results),
        failed_children=len(failures), cases=results, failures=failures, local_replays=replays,
        visible12_comparisons=compared, visible12_differences=len(differences), elf=pin(raw),
        strict17_qualified=False, full_reference_custody=False, formal_admission_executed=False,
        full_qualification_replay_executed=False, Torch_executed=False, H_executed=False,
        all_original_case_helpers_unchanged=True, own_HIA_is_original2073=False, own_cold_report=pin(cold_raw))
    save(OUT/'result.json', result)
    print(json.dumps({k:result[k] for k in ('status','requested_children','completed_children','failed_children','visible12_comparisons','visible12_differences','elf')},sort_keys=True),flush=True)

if __name__=='__main__': main()
