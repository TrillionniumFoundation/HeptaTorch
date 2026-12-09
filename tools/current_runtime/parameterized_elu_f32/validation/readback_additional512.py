#!/usr/bin/env python3
"""Replay complete ELU512 captures without starting native or Torch processes.

The numerical assertions are reused byte-for-byte from the qualified observer.
Frame decoding, physical-owner decoding/census, actual process identities, all
source snapshots, and the complete execution-directory file census are rechecked.
This is not a separately implemented ELU floating-point reference algorithm.
"""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[3]
QUALIFIER='103c5909b8e82dcd1b1f2a2584a010c2e52cf5995b71d0de49d9774f7748fe77'
LIBRARY='fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea'
SOURCE='05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d'
NATIVE='1f67b44c5e1626c0496efa27ae1bfde7d43d8d3f069082ad2bce5b7be07b2611'

def need(value,message):
    if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name,wanted):
    raw=path.read_bytes();need(sha(raw)==wanted,'frozen reader/helper source '+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('directory','metadata','build-first','build-second','reference','output'):
        p.add_argument('--'+name,type=lambda s:Path(s).absolute(),required=True)
    p.add_argument('--expected-job-id',required=True);p.add_argument('--expected-report-sha256',required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    need(__debug__ and not sys.flags.optimize,'all replay assertion predicates enabled')
    lib=load(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/validation/replay.py',
             'elu_frozen_physical_replay_library',LIBRARY)
    read,jsonfile,inside=lib.read,lib.jsonfile,lib.inside
    read(Path(__file__).resolve());read(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/validation/replay.py',LIBRARY)
    q=load(HERE/'qualify_additional512.py','elu_frozen_captured1536_predicates',QUALIFIER)
    read(HERE/'qualify_additional512.py',QUALIFIER)
    terminal=jsonfile(a.metadata/'terminal-status.json')
    need(terminal['job_id']==a.expected_job_id and terminal['state']=='succeeded'
         and terminal['exit_code']==0 and terminal['output_complete'] is True
         and terminal['output_durable'] is True and terminal['terminal_publication_confirmed'] is True
         and terminal['cancelled'] is False and terminal['timed_out'] is False,
         'authoritative successful durable original native process')
    for channel in ('stdout','stderr'):
        raw=read(a.metadata/channel)
        need(terminal['log_bytes'][channel]['seen']==terminal['log_bytes'][channel]['stored']==len(raw)
             and terminal['log_synced'][channel] is True and terminal['log_truncated'][channel] is False
             and terminal['log_errors'][channel] is None,'entire authoritative outer process streams')
        if channel=='stderr':need(raw==b'','empty actual outer stderr')
    report=jsonfile(a.directory/'report.json',a.expected_report_sha256)
    need(report['status']=='PASS_ADDITIONAL512_NATIVE_WITH_COMPLETE_PUBLIC_FRAMES_AND_PHYSICAL_CAPTURES'
         and report['cases']==512 and report['forwards']==report['backwards']==512
         and report['alpha_refusals']==0 and report['native_frames']==9520
         and report['native_processes']==16 and report['source_inputs']==413
         and report['source_sha256']==SOURCE and report['native_sha256']==NATIVE
         and report['owner_files']==4825 and report['owner_raw_bytes']==3372091776
         and report['owner_compressed_bytes']==14790172 and report['actual_cold_builds']==2
         and report['all21_objects_read_and_equal'] is True
         and report['physical_owner_snapshots_saved'] is True,'complete frozen ELU512 report denominator and identity')
    for directory,label in ((a.build_first,'first'),(a.build_second,'second')):
        built=jsonfile(directory/'build.json',report['build_'+label+'_sha256'])
        need(built['status']=='PASS_NATIVE_BUILD_ONLY' and built['objects_reused'] is False
             and built['functions']==994 and built['units_planned']==21 and len(built['units'])==21
             and built['source_sha256']==SOURCE and built['native_sha256']==NATIVE,
             'two real994 fresh build reports')
        read(directory/'runtime.hepta',SOURCE);native=read(directory/'heptatorch',NATIVE)
        need(len(native)==built['native_bytes'],'complete native ELF bytes')
        for unit in built['units']:
            read(directory/(unit['name']+'.hepta'),unit['source_sha256'])
            obj=read(directory/(unit['name']+'.o'),unit['object_sha256'])
            need(len(obj)==unit['object_bytes'],'complete real object size')
        for row in built['processes']:
            need(row['started'] is True and row['exit_code']==0 and row['stdout_EOF'] is True
                 and row['stderr_EOF'] is True and row['stderr_bytes']==0,'every actual compiler/linker completed')
        if label=='first':first_built=built
        else:need(first_built['units']==built['units'],'all21 real source/object records equal')
    inputs=jsonfile(a.directory/'source-input-manifest.json',report['source_input_manifest_sha256'])
    need(len(inputs)==413 and len({x['path']for x in inputs})==413,'complete unique413 executed input paths')
    expected={'report.json','source-admission.json','case-body-preservation.json','source-input-manifest.json',
              'native-processes.json','partial-cases.json','progress.json','current-case.json','cases.json','owner-manifest.json'}
    for row in inputs:
        raw=read(inside(a.directory,row['snapshot']),row['sha256'])
        need(len(raw)==row['bytes'] and raw==read(Path(row['path']),row['sha256']),'complete source snapshot/current path identity')
        expected.add(row['snapshot'])
    ancestry=jsonfile(a.directory/'source-admission.json')
    need(ancestry['source_sha256']==SOURCE and ancestry['functions']==994
         and ancestry['complete_source_inverse_chain_verified'] is True,
         'actual frozen fixed858-to972-to994 source admission')
    preservation=jsonfile(a.directory/'case-body-preservation.json',report['case_body_preservation_sha256'])
    need(preservation==q.verify_case_body(),'complete original5289-byte per-case inverse after one declared broadcast-seed word adapter')
    cases,refs=q.references(a.reference)
    read(a.reference/'cases.json',q.CASES);read(a.reference/'observations.jsonl',q.OBSERVATIONS);read(a.reference/'report.json',q.REFERENCE_REPORT)
    read(q.OLD_REFERENCE/'cases.json',q.OLD_CASES);read(q.OLD_REFERENCE/'observations.jsonl',q.OLD_OBSERVATIONS)
    saved=jsonfile(a.directory/'cases.json',report['cases_sha256'])
    need(len(saved)==512 and jsonfile(a.directory/'partial-cases.json')==saved,'complete final case records and preserved final prefix')
    progress=jsonfile(a.directory/'progress.json');need(progress['completed']==progress['declared']==512,'actual complete final progress')
    processes=jsonfile(a.directory/'native-processes.json',report['native_processes_sha256'])
    need(len(processes)==16 and len({x['pid']for x in processes})==16,'16 actual distinct children')
    manifest=jsonfile(a.directory/'owner-manifest.json',report['owner_manifest_sha256'])
    rows=manifest['files']
    need(len(rows)==manifest['count']==4825
         and sum(x['bytes']for x in rows.values())==manifest['raw_bytes']==3372091776
         and sum(x['compressed_bytes']for x in rows.values())==manifest['compressed_bytes']==14790172,
         'all original physical owner census/totals')
    for digest,row in rows.items():
        need(row['sha256']==digest and row['path']=='owners/'+digest+'.owner.xz','exact content-addressed owner path')
        expected.add(row['path'])
    class Owners(lib.OwnerReader):
        def __init__(self):
            self.directory=a.directory;self.rows=rows;self.cache=OrderedDict();self.observed=set()
            actual={str(p.relative_to(a.directory)) for p in (a.directory/'owners').iterdir()}
            need(actual=={x['path']for x in rows.values()},'no missing or extra physical owner archive')
    owners=Owners()
    need(lib.NATIVE=='cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c',
         'explicit old reader native identity before adapter')
    lib.NATIVE=NATIVE
    helper,ctx=q.helpers()
    Replay=lib.replay_class(ctx['wire'])
    totals=dict(forwards=0,backwards=0,alpha_refusals=0)
    actual_frames=0;referenced_owners=set();replayed=[]
    for group,process in enumerate(processes):
        need(process['path']=='native-%03d'%group and process['first_case']==group*32 and process['cases']==32
             and process['source_sha256']==SOURCE and process['native_sha256']==NATIVE,'fixed complete batch identity')
        directory=inside(a.directory,process['path'])
        for name in ('requests.frames.bin','responses.frames.bin','owner-events.jsonl','transport.json','native-terminal.json'):
            expected.add(process['path']+'/'+name)
        native=Replay(directory,process,owners)
        for event in native.events:referenced_owners.update((event['before']['sha256'],event['after']['sha256']))
        ctx['count'].initialize(ctx['prod'],ctx['wire'],native,ctx['Memory'],ctx['life'])
        for index in range(group*32,(group+1)*32):
            need(cases[index]['index']==refs[index]['index']==index+1536,'immutable declared case order')
            native.phase='case-%04d'%index
            result,counts=q.run_case(cases[index],refs[index],native,ctx,a.output)
            need(result==saved[index],'every original numerical/geometry/cleanup predicate and complete saved case result')
            replayed.append(result)
            for key in totals:totals[key]+=counts[key]
        native.phase='terminal-public-audit'
        need(native.run([(53,)])[0]['value']==1,'actual final public owner audit response')
        native.finish();actual_frames+=native.frames
        print(json.dumps(dict(replayed=len(replayed),declared=512,processes=group+1)),flush=True)
    need(len(replayed)==512 and totals==dict(forwards=512,backwards=512,alpha_refusals=0)
         and actual_frames==9520,'all original native predicates and exact frame denominator')
    need(owners.observed==referenced_owners==set(rows),'every saved owner fully decoded and used by an actual frame')
    actual=set()
    for path in a.directory.rglob('*'):
        need(not path.is_symlink(),'execution-directory symlink refused')
        if path.is_file():
            need(path.stat().st_nlink==1,'execution-directory hardlink refused')
            actual.add(str(path.relative_to(a.directory)))
        else:need(path.is_dir(),'execution-directory special file refused')
    need(actual==expected,'complete original execution-directory file census')
    for relative in sorted(expected):read(inside(a.directory,relative))
    need(jsonfile(a.directory/'current-case.json')==jsonfile(a.output/'current-case.json'),
         'original final current-case content exactly reproduced')
    ledger=dict(schema='heptatorch.complete-stable-read-files.v1',files=lib.FILES)
    dump(a.output/'read-files.json',ledger)
    result=dict(schema='heptatorch.parameterized-elu-additional512-physical-readback.v1',
        status='PASS_ADDITIONAL512_FROZEN_PREDICATES_AND_COMPLETE_PHYSICAL_CAPTURE_REPLAY',
        original_report_sha256=a.expected_report_sha256,source_sha256=SOURCE,native_sha256=NATIVE,
        cases=512,original_reference_first_index=1536,original_reference_last_index=2047,
        additional_input_lanes=131584,**totals,actual_native_processes=16,actual_native_frames=9520,
        owner_files=4825,owner_raw_bytes=3372091776,source_inputs=413,
        two_cold_builds_all21_objects_verified=True,execution_directory_files=len(expected),
        every_native_request_and_response_replayed_through_EOF=True,all_owner_XZ_single_stream_and_raw_SHA_verified=True,
        original_case_inverse_after_explicit_seed_adapter=True,numerical_assertions_reused_from_frozen_qualifier=True,
        independently_implemented_ELU_numerical_algorithm=False,
        physical_owner_reader_methods_unchanged=True,transport_reader_body_unchanged=True,
        explicit_transport_native_identity_adaptation=dict(original='cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c',actual=NATIVE),
        native_executed_by_reader=False,Torch_executed_by_reader=False,complete_archive_verified=False,
        wider_ELU_geometry_and_lifecycle_qualification_claimed=False,
        read_files=len(lib.FILES),read_files_sha256=sha((a.output/'read-files.json').read_bytes()))
    dump(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':
    try:main()
    except BaseException:
        traceback.print_exc();raise
