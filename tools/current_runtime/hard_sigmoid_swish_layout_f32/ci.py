#!/usr/bin/env python3
"""Run all1044 live Hard predicates, capture their entities, and read every record."""
import argparse
import ast
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from capture_common import Inputs,encoded,load,need,parse,regular,save_new,sha,write_new
from capture import CUSTODY,implementation_paths
from gate import SOURCE,IMAGE,PARENT_SOURCE,PARENT_IMAGE,MATRIX,original_result_gate

QUALIFIER='11e51f75b546b6c9a39090fe7eb260f360db8ab869bdd01012caacea959bc007'
TWO_COLD='fb45d95090decd7dc959279303fc82800c9a90affa2e3fabe40664174c7986ac'
COMMON='4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b'
PARENT_BUILD='15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768'
CLEAN=dict(PATH='/bin:/usr/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8')
IMPLEMENTATION_ROLES={'qualify.py','capture.py','capture_common.py','read_record.py','gate.py','ci.py','capture-derivation.json'}


def identity(path):
    return regular(Path(path).resolve(strict=True))[1]


def process(directory,argv,environment,timeout,custody,schema):
    directory.mkdir()
    supervisor=custody.actual_process(Path(__file__).resolve(),include_environment=False)
    supervisor['name']='supervisor'
    for name,row in (('supervisor-python.bin',supervisor['python']),('supervisor-script.py',supervisor['script'])):
        raw=regular(row['path'],row['sha256'])[0]
        need(len(raw)==row['bytes'],'complete original supervisor snapshot')
        write_new(directory/name,raw)
    intent=dict(schema=schema,argv=argv,cwd=str(ROOT),environment=environment,timeout_seconds=timeout,
        python=identity(argv[0]),script=identity(argv[3] if argv[2]=='-B' else argv[4]),
        supervisor=supervisor,started=False,stdout_EOF=False,stderr_EOF=False)
    save_new(directory/'intent.json',intent)
    started=time.monotonic()
    child=subprocess.Popen(argv,cwd=ROOT,env=environment,stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:
        stdout,stderr=child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out=True
        os.killpg(child.pid,signal.SIGTERM)
        try:
            stdout,stderr=child.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGKILL)
            stdout,stderr=child.communicate()
    write_new(directory/'runner.stdout',stdout)
    write_new(directory/'runner.stderr',stderr)
    row=dict(intent,started=True,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
        forced_cleanup=timed_out,seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,
        stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr))
    if schema=='heptatorch.hard-activation.reference-intent.v1':
        output=Path(argv[argv.index('--output')+1])
        for key,path in (('capture_manifest',output/'capture/manifest.json'),('qualification_report',output/'report.json')):
            row[key]=({k:v for k,v in identity(path).items() if k!='mode'} if path.is_file() else None)
    save_new(directory/'process.json',row)
    need(identity(argv[0])==intent['python'] and identity(intent['script']['path'])==intent['script'],
         'actual child interpreter and script remained unchanged')
    return row


def implementation(args,inputs):
    path=HERE/'capture-implementation.json'
    manifest=parse(inputs.bind(path,args.expected_implementation_sha256))
    need(manifest['schema']=='heptatorch.hard-activation.capture-implementation.v1'
         and set(manifest['files'])==IMPLEMENTATION_ROLES,'complete exact approved observation implementation')
    for relative,row in manifest['files'].items():
        need(set(row)=={'bytes','sha256'},'complete implementation identity fields')
        need(len(inputs.bind(HERE/relative,row['sha256']))==row['bytes'],'entire approved implementation source')
    source=inputs.bind(HERE/'qualify.py',QUALIFIER).decode()
    inputs.bind(HERE/'validation/matrix-plan.json',MATRIX)
    hook=parse(inputs.bind(HERE/'capture-derivation.json'))
    restored=source
    for row in reversed(hook['edits']):
        need(restored.count(row['after'])==row['count'],'every exact declared capture hook inverse')
        restored=restored.replace(row['after'],row['before'])
    need(sha(restored.encode())==hook['parent_sha256']=='28acb9e18eba2a9f180020e35f0ce8c5e14344551fee141ab0f910a01e91149d',
         'complete original1044 live qualifier recovered')
    original_asserts=[ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(restored)) if isinstance(n,ast.Assert)]
    captured_asserts=[ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,ast.Assert)]
    need(original_asserts==captured_asserts and len(original_asserts)==67,'all67 original live assertion ASTs retained')
    base=parse(inputs.bind(HERE/'qualifier-derivation.json','9798fa0c326e10050ec354b95142fcecde323cb7d6d558de923f684ba649f8a6'))
    for row in reversed(base['edits']):
        need(restored.count(row['after'])==1,'every exact declared expanded-matrix inverse')
        restored=restored.replace(row['after'],row['before'],1)
    original=inputs.bind(ROOT/'tools/current_runtime/clamp_activations_f32/qualify.py',
                        '77e1d5b463d7de52d23942c32bdb48c194fc51ead6e880514e3e7a52b223c6b0')
    need(restored.encode()==original,'entire original852 clamp qualifier recovered byte for byte')
    return manifest


def two_cold(args,inputs):
    reader=load(HERE/'validation/verify_two_cold.py','hard_original_actual_two_cold_reader',TWO_COLD,inputs)
    observed=reader.run(SimpleNamespace(first=args.first_build,second=args.second_build,
        parent_source=args.parent_source,terminal=args.cold_terminal,
        output=args.output/'preflight-two-cold.json'))
    expected=parse(inputs.bind(args.two_cold_report,args.expected_two_cold_report_sha256))
    need(observed==expected,'complete original independently admitted two-cold report reproduced field for field')
    need(observed['status']=='PASS_TWO_INDEPENDENT_979_COLD_BUILDS' and observed['functions']==979
         and observed['units']==21 and observed['native_tool_processes']==44
         and observed['source_sha256']==SOURCE and observed['native_sha256']==IMAGE,
         'both actual candidate979 builds and all44 real compiler/link processes')
    need(observed['first_directory']==str(args.first_build) and observed['second_directory']==str(args.second_build),
         'exact two actual physical build directories')
    for path,row in observed['inputs'].items():
        raw=inputs.bind(path,row['sha256'])
        need(len(raw)==row['bytes'] and inputs.files[path]['mode']==row['mode'],'all original actual cold-build inputs')
    common=load(ROOT/'tools/current_runtime/unified_cpu/qualify.py','hard_original_parent_admission',COMMON,inputs)
    parent,original_inputs=common.admit_build(ROOT,args.predecessor_build)
    need(sha(inputs.bind(args.predecessor_build/'build.json'))==PARENT_BUILD
         and parent['source_sha256']==PARENT_SOURCE and parent['native_sha256']==PARENT_IMAGE
         and parent['functions']==972 and len(parent['units'])==21,'exact actual972 predecessor for four refusals')
    for path,raw in original_inputs.items(): need(inputs.bind(path,sha(raw))==raw,'complete original parent build input')
    return observed,parent


def freeze(args,inputs):
    paths={Path(path) for path in inputs.files}
    paths.update(implementation_paths(ROOT))
    paths.update(p for p in HERE.iterdir() if p.is_file())
    paths.update(p for p in (HERE/'validation').iterdir() if p.is_file())
    paths.update((args.oracle_python.resolve(strict=True),Path(sys.executable).resolve(strict=True),
        args.install_report,args.cold_terminal,args.two_cold_report,
        ROOT/'tools/current_runtime/clamp_activations_f32/ci.py'))
    for directory in (args.first_build,args.second_build,args.predecessor_build):
        paths.update(p for p in directory.iterdir() if p.is_file())
    destination=args.output/'inputs'
    destination.mkdir()
    records={}
    for path in sorted(paths):
        path=path.resolve(strict=True)
        raw=inputs.bind(path)
        row=inputs.files[str(path)]
        snapshot=destination/(row['sha256']+'.bin')
        if not snapshot.exists(): write_new(snapshot,raw,0o400)
        need(regular(snapshot,row['sha256'])[0]==raw,'complete immutable original input snapshot')
        records[str(path)]=dict(row,snapshot=str(snapshot.relative_to(args.output)))
    save_new(args.output/'input-manifest.json',dict(schema='heptatorch.hard-activation.frozen-inputs.v1',files=records))
    return records


def recheck(output,records):
    for path,row in records.items():
        raw,record=regular(path,row['sha256'])
        need(record=={k:row[k] for k in ('path','bytes','sha256','mode')},'complete original input mode and bytes unchanged')
        snapshot,stored=regular(output/row['snapshot'],row['sha256'])
        need(snapshot==raw and stored['mode']==0o400,'complete original frozen snapshot remains unchanged')


def run(args):
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,'isolated unoptimized stdlib supervisor')
    need(not args.output.is_relative_to(ROOT),'new evidence output outside the repository')
    need(args.install_report==ROOT/'build/pytorch-install.json','actual fixed strict installation report')
    args.output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs()
    implementation_record=implementation(args,inputs)
    custody=load(ROOT/'tests/pinned_reference_custody.py','hard_actual_process_custody',CUSTODY,inputs)
    cold,parent=two_cold(args,inputs)
    frozen=freeze(args,inputs)
    save_new(args.output/'preflight.json',dict(status='PASS_SOURCE_AND_TWO_COLD_ONLY',source_sha256=SOURCE,native_sha256=IMAGE,
        functions=979,units=21,frozen_inputs=len(frozen),implementation=implementation_record,
        exact_two_cold_report_sha256=args.expected_two_cold_report_sha256,
        native_or_Torch_or_compiler_executed=False,planned_cases=1044,planned_backward_cases=814,
        source_review_only=False,actual_physical_builds_reread=True))
    requested=time.monotonic()
    save_new(args.output/'oracle-lock.waiting.json',dict(path=str(args.oracle_lock),status='WAITING',
        worker_timeout_started=False,worker_timeout_seconds=1800,supervisor_pid=os.getpid()))
    with args.oracle_lock.open('a+b') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        save_new(args.output/'oracle-lock.acquired.json',dict(path=str(args.oracle_lock),status='ACQUIRED',
            seconds_waited=time.monotonic()-requested,wait_excluded_from_worker_timeout=True,
            worker_timeout_seconds=1800,supervisor_pid=os.getpid()))
        recheck(args.output,frozen)
        target=args.output/'qualification'
        argv=[str(args.oracle_python),'-I','-B',str(HERE/'qualify.py'),
            '--repository',str(ROOT),'--build',str(args.first_build),
            '--parent-source',str(args.parent_source),'--install-report',str(args.install_report),
            '--output',str(target),'--predecessor-build',str(args.predecessor_build),'--second-build',str(args.second_build)]
        environment=dict(CLEAN,ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
            TORCHINDUCTOR_CACHE_DIR=str(target/'reference-custody/torchinductor-cache'))
        worker=process(args.output/'execution',argv,environment,1800,custody,'heptatorch.hard-activation.reference-intent.v1')
    need(worker['exit_code']==0 and not worker['timed_out'] and not worker['forced_cleanup']
         and worker['stderr_bytes']==0,'actual complete original live Hard qualification must finish normally')
    report_path=target/'report.json'
    result=parse(inputs.bind(report_path))
    first=parse(inputs.bind(args.first_build/'build.json'))
    gate=original_result_gate(ROOT,result,first,inputs)
    need(worker['qualification_report']=={k:v for k,v in identity(report_path).items() if k!='mode'},
         'actual completed worker binds complete numerical report')
    recheck(args.output,frozen)
    output=args.output/'record-readback'
    argv=[str(Path(sys.executable).resolve()),'-I','-S','-B',str(HERE/'read_record.py'),
        '--recorded-output',str(target),'--execution-directory',str(args.output/'execution'),'--output',str(output)]
    reader=process(args.output/'reader-execution',argv,dict(CLEAN,ATEN_CPU_CAPABILITY='avx2'),1800,custody,
                   'heptatorch.hard-activation.reader-intent.v1')
    need(reader['exit_code']==0 and not reader['timed_out'] and not reader['forced_cleanup']
         and reader['stderr_bytes']==0,'complete pure record reader normal exit and EOF')
    readback=parse(inputs.bind(output/'readback.json'))
    need(readback['status']=='PASS_SERIALIZED_RECORDS' and readback['cases']==1044
         and readback['backward_cases']==814 and readback['actual_report_sha256']==sha(inputs.bind(report_path))
         and readback['native_or_Torch_or_compiler_executed'] is False
         and readback['complete_numerical_predicates_replayed'] is False and readback['all_inputs_unchanged'] is True,
         'exact complete record-reader gate with no numerical replay claim')
    recheck(args.output,frozen)
    result_ci=dict(schema='heptatorch.hard-activation-live-and-complete-record-ci.v1',status='SCOPED_PASS',
        source_sha256=SOURCE,native_sha256=IMAGE,functions=979,units=21,cases=1044,backward_cases=814,
        elements=18184,expected_entities=2935,actual_reference_process=worker,actual_reader_process=reader,
        qualification_report_sha256=sha(inputs.bind(report_path)),record_readback_sha256=sha(inputs.bind(output/'readback.json')),
        original_result_gate=gate,original_live_numerical_and_owner_assertions_passed=True,
        all_original852_cases_retained=True,all38_original_controls_retained=True,
        actual_new_boundary_cases=192,record_reader_status='PASS_SERIALIZED_RECORDS',
        complete_numerical_predicates_replayed=False,all_inputs_unchanged=True,frozen_inputs=len(frozen),
        previous972_numerical_qualification_transferred=False,canonical_credit=False,full_pytorch_rewrite_complete=False)
    save_new(args.output/'ci.json',result_ci)
    return result_ci


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('first-build','second-build','predecessor-build','parent-source','two-cold-report','cold-terminal',
                 'oracle-python','oracle-lock','install-report','output'):
        parser.add_argument('--'+name,type=lambda value:Path(value).absolute(),required=True)
    parser.add_argument('--expected-two-cold-report-sha256',required=True)
    parser.add_argument('--expected-implementation-sha256',required=True)
    args=parser.parse_args()
    try:
        result=run(args)
        print(json.dumps({key:result[key] for key in ('status','cases','backward_cases','native_sha256',
            'record_reader_status','complete_numerical_predicates_replayed')},sort_keys=True))
    except BaseException:
        if args.output.is_dir() and not (args.output/'failure.json').exists():
            save_new(args.output/'failure.json',dict(status='FAIL',traceback=traceback.format_exc(),runtime_qualified=False,
                complete_numerical_predicates_replayed=False))
        raise


if __name__=='__main__': main()
