#!/usr/bin/env python3
"""Fully replay the actual Shrink1216 and six AD-control physical captures.

Every original request is reconstructed by the frozen executed qualifier. All
responses, complete owners, source snapshots, reference entities, child streams,
and both actual cold builds are checked. This reader never executes native or
Torch code and does not implement an independent Shrink floating-point oracle.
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
QUALIFIER='dfbcb48e1f37b85a4422102ff94af31311bff5bf5e7d381baf442573df38b676'
LIBRARY='fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea'
SOURCE='3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54'
NATIVE='23257b8d53a6e8d94a282636d859539ab815746ca0e9814c8a3d05adb5a2f5db'
OLD_NATIVE='cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c'

def need(value,message):
    if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name,wanted):
    raw=path.read_bytes();need(sha(raw)==wanted,'complete frozen module identity '+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def deny_execution(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn'):
        raise RuntimeError('physical reader cannot start an executable')
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        raise RuntimeError('physical reader cannot import Torch')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('directory','metadata','authority','build-first','build-second','parent-source',
                 'reference','reference-readback','output'):
        parser.add_argument('--'+name,type=lambda x:Path(x).absolute(),required=True)
    parser.add_argument('--expected-job-id',required=True)
    parser.add_argument('--expected-report-sha256',required=True)
    a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,'isolated unoptimized stdlib physical reader')
    sys.addaudithook(deny_execution)
    lib=load(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/validation/replay.py',
             'shrink_original_physical_replay_library',LIBRARY)
    read,jsonfile,inside=lib.read,lib.jsonfile,lib.inside
    reader_raw=read(Path(__file__).resolve())
    read(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/validation/replay.py',LIBRARY)
    q=load(HERE/'qualify_captured1216_v3.py','shrink_frozen1216_and6_predicates',QUALIFIER)
    read(HERE/'qualify_captured1216_v3.py',QUALIFIER)
    # Both observer fixes have explicit whole-file inverses to the retained failed versions.
    current=read(HERE/'qualify_captured1216_v3.py',QUALIFIER)
    for proof_name in ('captured1216-offset-units-derivation-v3.json','captured1216-census-derivation-v2.json'):
        proof=jsonfile(HERE/proof_name);need(sha(current)==proof['after_sha256'],'successor inverse identity')
        previous=current.decode()
        for edit in reversed(proof['edits']):
            need(previous.count(edit['after'])==edit['count'],'exact inverse edit occurrence')
            previous=previous.replace(edit['after'],edit['before'])
        current=previous.encode();need(sha(current)==proof['before_sha256'],'complete original observer reconstructed')
    need(current==read(HERE/'qualify_captured1216.py'),'complete original v1 observer restored')
    launched=jsonfile(a.authority/'launch-state.json')
    need(launched==dict(job_id=a.expected_job_id,launch_state='launched',launch_ok=True),
         'original authoritative launch was confirmed, not merely assigned an identity')
    terminal=jsonfile(a.authority/'terminal-status.json')
    need(terminal['job_id']==a.expected_job_id and terminal['state']=='succeeded' and terminal['exit_code']==0
         and terminal['output_complete'] is True and terminal['output_durable'] is True
         and terminal['terminal_publication_confirmed'] is True
         and terminal['cancelled'] is False and terminal['timed_out'] is False,
         'authoritative successful durable original supervisor')
    for channel in ('stdout','stderr'):
        raw=read(a.authority/channel)
        need(terminal['log_bytes'][channel]['seen']==terminal['log_bytes'][channel]['stored']==len(raw)
             and terminal['log_synced'][channel] is True and terminal['log_truncated'][channel] is False
             and terminal['log_errors'][channel] is None,'entire authoritative supervisor streams')
        if channel=='stderr':need(raw==b'','empty supervisor stderr')
    child=jsonfile(a.metadata/'process.json');intent=jsonfile(a.metadata/'intent.json')
    need(child['exit_code']==0 and child['stdout_EOF'] is True and child['stderr_EOF'] is True
         and child['qualifier_sha256']==QUALIFIER and child['argv']==intent['argv']
         and intent['source_sha256']==QUALIFIER and intent['Torch_executed_by_runner'] is False,
         'complete actual unmodified qualifier child identity and terminal')
    for channel in ('stdout','stderr'):
        raw=read(a.metadata/channel,child[channel+'_sha256'])
        need(len(raw)==child[channel+'_bytes'],'entire actual qualifier child streams')
        if channel=='stderr':need(raw==b'','empty successful qualifier stderr')
    outer_rows=[json.loads(line) for line in read(a.authority/'stdout').splitlines()]
    need(len(outer_rows)==2 and outer_rows[0]['source_sha256']==QUALIFIER
         and outer_rows[1]['process']==child
         and outer_rows[1]['stdout'].encode()==read(a.metadata/'stdout')
         and outer_rows[1]['stderr'].encode()==read(a.metadata/'stderr'),
         'authoritative supervisor contains exact complete actual child receipt and streams')
    report=jsonfile(a.directory/'report.json',a.expected_report_sha256)
    need(report['status']=='PASS1216_AND6_NATIVE_PUBLIC_FORWARD_AUTOGRAD_WITH_COMPLETE_CAPTURES'
         and report['cases']==1216 and report['controls']==6 and report['forwards']==1158
         and report['backwards']==1156 and report['parameter_refusals']==66 and report['version_refusals']==2
         and report['functions']==978 and report['objects']==21 and report['native_processes']==39
         and report['native_frames']==16763 and report['owner_files']==8274
         and report['owner_raw_bytes']==5783025552 and report['owner_compressed_bytes']==11856884
         and report['source_inputs']==2031
         and report['actual_cold_builds']==2 and report['all21_objects_read_and_equal'] is True
         and report['source_sha256']==SOURCE and report['native_sha256']==NATIVE
         and report['all_native_exit_zero_and_both_EOF'] is True
         and report['physical_owner_snapshots_saved'] is True
         and report['separate_direct_ATen_backward_API_qualified'] is False,
         'complete frozen original1216+6 scope and actual native identity')
    need(json.loads(read(a.metadata/'stdout').splitlines()[-1])==report,
         'exact complete report equals the actual child final stdout record')
    helper,ctx=q.helpers()
    common=q.load(REPOSITORY/'tools/current_runtime/unified_cpu/qualify.py','shrink_replay_complete_admission',q.COMMON)
    project=q.load(HERE.parent/'project.py','shrink_replay_source_projection',
                   '36d38c101eac8598ac2573849a77dd5248c3e0721d02c04d0478df2566ee28c6')
    b1,s1,i1=q.verify_build(common,a.build_first);b2,s2,i2=q.verify_build(common,a.build_second)
    need(a.build_first!=a.build_second and s1==s2 and i1==i2 and b1['units']==b2['units'],
         'two distinct actual complete cold builds, source, image, and all21 objects')
    for directory,label in ((a.build_first,'first'),(a.build_second,'second')):
        built=jsonfile(directory/'build.json',report['build_'+label+'_sha256'])
        read(directory/'runtime.hepta',SOURCE);read(directory/'heptatorch',NATIVE)
        for unit in built['units']:
            read(directory/(unit['name']+'.hepta'),unit['source_sha256'])
            need(len(read(directory/(unit['name']+'.o'),unit['object_sha256']))==unit['object_bytes'],
                 'complete actual object file extent')
    ancestry=project.verify(read(a.parent_source,project.PREDECESSOR),s1)
    need(ancestry==jsonfile(a.directory/'source-admission.json') and ancestry['whole_source_inverse_verified']
         and ancestry['unchanged_predecessor_functions']==967,'complete original978-to972 inverse and967 unchanged functions')
    cases,controls,reference_report,reference_inputs=q.references(a.reference,a.reference_readback)
    need(report['reference_report_sha256']==q.REFERENCE_REPORT
         and report['reference_manifest_sha256']==q.REFERENCE_MANIFEST
         and report['reference_physical_readback_sha256']==q.REFERENCE_READBACK,
         'exact complete independent actual reference and its completed custody reader')
    watched=project.verify_inputs(REPOSITORY);watched.update(reference_inputs)
    for module in (helper,common,*ctx['modules']):
        path=Path(module.__file__).resolve();watched[path]=read(path)
    watched[HERE/'qualify_captured1216_v3.py']=read(HERE/'qualify_captured1216_v3.py',QUALIFIER)
    inputs=jsonfile(a.directory/'source-input-manifest.json',report['source_input_manifest_sha256'])
    need(len(inputs)==report['source_inputs']==len(watched)
         and len({x['path'] for x in inputs})==len(inputs)
         and {x['path'] for x in inputs}=={str(p) for p in watched},
         'exact entire executed source and reference path inventory reconstructed')
    expected={'report.json','source-admission.json','source-input-manifest.json','native-processes.json',
              'partial-cases.json','partial-controls.json','progress.json','current-case.json',
              'cases.json','controls.json','owner-manifest.json'}
    for row in inputs:
        raw=read(inside(a.directory,row['snapshot']),row['sha256'])
        need(row['snapshot']=='source-inputs/'+row['sha256']+'.bin' and len(raw)==row['bytes']
             and raw==watched[Path(row['path'])]==read(Path(row['path']),row['sha256']),
             'every complete executed input snapshot, current source, and reference bytes')
        expected.add(row['snapshot'])
    saved_cases=jsonfile(a.directory/'cases.json',report['cases_sha256'])
    saved_controls=jsonfile(a.directory/'controls.json',report['controls_sha256'])
    need(len(saved_cases)==1216 and len(saved_controls)==6
         and jsonfile(a.directory/'partial-cases.json')==saved_cases
         and jsonfile(a.directory/'partial-controls.json')==saved_controls,
         'complete original case/control results and final prefixes')
    progress=jsonfile(a.directory/'progress.json')
    need(progress['completed']==progress['declared']==1216 and progress['controls']==6,
         'actual completed1216+6 cursor')
    processes=jsonfile(a.directory/'native-processes.json',report['native_processes_sha256'])
    need(len(processes)==39 and len({x['pid'] for x in processes})==39,'39 distinct actual native children')
    manifest=jsonfile(a.directory/'owner-manifest.json',report['owner_manifest_sha256']);rows=manifest['files']
    need(len(rows)==manifest['count']==report['owner_files']
         and sum(x['bytes'] for x in rows.values())==manifest['raw_bytes']==report['owner_raw_bytes']
         and sum(x['compressed_bytes'] for x in rows.values())==manifest['compressed_bytes']==report['owner_compressed_bytes'],
         'complete original physical owner compressed and raw census')
    for digest,row in rows.items():
        need(row['sha256']==digest and row['path']=='owners/'+digest+'.owner.xz','exact content-addressed owner role')
        expected.add(row['path'])
    class Owners(lib.OwnerReader):
        def __init__(self):
            self.directory=a.directory;self.rows=rows;self.cache=OrderedDict();self.observed=set()
            actual={str(p.relative_to(a.directory)) for p in (a.directory/'owners').iterdir()}
            need(actual=={x['path'] for x in rows.values()},'no missing or extra physical owner archive')
    owners=Owners();need(lib.NATIVE==OLD_NATIVE,'explicit original physical reader identity')
    lib.NATIVE=NATIVE;Replay=lib.replay_class(ctx['wire'])
    totals=dict(forwards=0,backwards=0,parameter_refusals=0,version_refusals=0)
    actual_frames=0;referenced_owners=set();replayed_cases=[];replayed_controls=[]
    batches=[('matrix',first,min(first+32,1216)) for first in range(0,1216,32)]+[('controls',0,6)]
    for group,(process,(role,first,last)) in enumerate(zip(processes,batches)):
        need(process['path']=='native-%03d'%group and process['role']==role and process['first']==first
             and process['count']==last-first and process['source_sha256']==SOURCE and process['native_sha256']==NATIVE,
             'complete original per-child batch denominator, role, order, and native identity')
        directory=inside(a.directory,process['path'])
        for name,key in [('requests.frames.bin','requests'),('responses.frames.bin','responses'),
                         ('owner-events.jsonl','owner_events'),('transport.json','transport'),('native-terminal.json','terminal')]:
            need(len(read(directory/name,process[key+'_sha256']))==process[key+'_bytes'],'whole original native record bytes')
            expected.add(process['path']+'/'+name)
        native=Replay(directory,process,owners)
        for event in native.events:referenced_owners.update((event['before']['sha256'],event['after']['sha256']))
        ctx['count'].initialize(ctx['prod'],ctx['wire'],native,ctx['Memory'],ctx['life'])
        actual_rows=cases if role=='matrix' else controls;saved=saved_cases if role=='matrix' else saved_controls
        completed=replayed_cases if role=='matrix' else replayed_controls
        for index in range(first,last):
            row=actual_rows[index];native.phase=row['id']
            result,counts=(q.run_case if role=='matrix' else q.run_control)(row,native,ctx,a.reference,a.output)
            need(result==saved[index],'every original numerical, metadata, gradient, refusal, lifetime predicate and saved result')
            completed.append(result)
            for key in totals:totals[key]+=counts[key]
        native.phase='terminal-public-audit';need(native.run([(53,)])[0]['value']==1,'actual final public owner audit')
        native.finish();actual_frames+=native.frames
        print(json.dumps(dict(replayed_cases=len(replayed_cases),replayed_controls=len(replayed_controls),processes=group+1)),flush=True)
    need(replayed_cases==saved_cases and replayed_controls==saved_controls
         and totals==dict(forwards=1158,backwards=1156,parameter_refusals=66,version_refusals=2)
         and actual_frames==report['native_frames'],'every1216+6 original result and exact actual public counts')
    need(owners.observed==referenced_owners==set(rows),'every saved owner completely decoded and used by an actual frame')
    actual=set()
    for path in a.directory.rglob('*'):
        need(not path.is_symlink(),'execution-directory symlink refused')
        if path.is_file():
            need(path.stat().st_nlink==1,'execution-directory hardlink refused');actual.add(str(path.relative_to(a.directory)))
        else:need(path.is_dir(),'execution-directory special file refused')
    need(actual==expected,'complete original execution-directory census')
    for relative in sorted(expected):read(inside(a.directory,relative))
    need(jsonfile(a.directory/'current-case.json')==jsonfile(a.output/'current-case.json'),
         'complete original final current-case reproduced')
    need(read(Path(__file__).resolve())==reader_raw and not any(k=='torch' or k.startswith('torch.') for k in sys.modules),
         'reader unchanged and no Torch import')
    dump(a.output/'read-files.json',dict(schema='heptatorch.complete-stable-read-files.v1',files=lib.FILES))
    result=dict(schema='heptatorch.shrink1216-and6-complete-physical-replay.v1',
        status='PASS_ALL1216_AND6_FROZEN_PREDICATES_AND_COMPLETE_PHYSICAL_CAPTURE_REPLAY',
        original_job_id=a.expected_job_id,original_report_sha256=a.expected_report_sha256,
        source_sha256=SOURCE,native_sha256=NATIVE,qualifier_sha256=QUALIFIER,reader_sha256=sha(reader_raw),
        cases=1216,controls=6,**totals,actual_native_processes=39,actual_native_frames=actual_frames,
        owner_files=len(rows),owner_raw_bytes=manifest['raw_bytes'],source_inputs=len(inputs),
        reference_files=1613,reference_bytes=74112834,reference_report_sha256=q.REFERENCE_REPORT,
        reference_physical_readback_sha256=q.REFERENCE_READBACK,
        two_cold_builds_all21_objects_verified=True,complete_source_projection_and_input_inventory_recomputed=True,
        execution_directory_files=len(expected),every_original_request_response_owner_replayed_through_EOF=True,
        all_owner_XZ_single_stream_and_raw_SHA_verified=True,original_numeric_predicates_reexecuted=True,
        physical_owner_reader_methods_unchanged=True,transport_reader_body_unchanged=True,
        explicit_transport_native_identity_adaptation=dict(original=OLD_NATIVE,actual=NATIVE),
        numerical_reference_math_independently_implemented=False,separate_direct_ATen_backward_API_qualified=False,
        original_Hard67_assertions_or38_controls_claimed=False,wider_Shrink_geometry_dtype_or_resource_scope_claimed=False,
        native_executed_by_reader=False,Torch_executed_by_reader=False,complete_archive_verified=False,
        full_pytorch_rewrite_complete=False,read_files=len(lib.FILES),
        read_files_sha256=sha((a.output/'read-files.json').read_bytes()))
    dump(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':
    try:main()
    except BaseException:traceback.print_exc();raise
