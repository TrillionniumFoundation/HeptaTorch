#!/usr/bin/env python3
"""Run fixed rank-N populations with complete cold-artifact and source checks."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
SCRIPT=HERE/'multizero96.py'
SCRIPT_SHA='ab65b385b3d1e78ebbabac49744ff551f6a94f885e3017310c9c727e8189f1fc'
PYTHON=Path('/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix/bin/python3.12')
READER_BASIS=Path('/workspace/scratch/c10d27f434b9/recovery2822/restored-strided72/tree/native2813-v1/reader-repository')
PROFILES={'candidate2822': {'build': '/workspace/scratch/c10d27f434b9/strided-seed2822-v2/cold-v2', 'functions': 2822, 'units': 54, 'prefix': 'hiastridedseed2822', 'source': '606aae8a045e2e081916cbdbbed7e78c42bf9beb4578a66d4bdffbd648a723d3', 'native': '36db8fdc8f08e2f9377061a62cc24863ff89cc076653f3884365bbf22817aed4'}, 'candidate2824': {'build': '/workspace/scratch/c10d27f434b9/sum-nan2824-v2/cold-v2', 'functions': 2824, 'units': 54, 'prefix': 'hiasumnan2824', 'source': '8471744ca445dc0f031986c80623ec244b1c4b0d7279362ba2d198d4cf9512ae', 'native': '2db8a75827608c6479a53f308d095654700a83211df0c289a6444e0e236e6847'}, 'candidate2825': {'build': '/tmp/heptatorch-rankseed2824-c10d-v1/cold-v1', 'functions': 2825, 'units': 54, 'prefix': 'hiarankseed2825', 'source': 'c8be72a4914a6d5a95db6fffcaac82d4caf5cce03c1a58e24623f8c742c7c3fb', 'native': '4a158d24c6a742873528fea6ef5f4328878e2f1fd7a98b59e49dbe3d644ded79'}, 'candidate2831': {'build': '/workspace/scratch/c10d27f434b9/rank-strided-sum2831-v1/cold-a-v1', 'functions': 2831, 'units': 54, 'prefix': 'hiatypedseed2831', 'source': 'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963', 'native': 'adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'}, 'candidate2841': {'build': '/tmp/heptatorch-multizero2831-c10d-v1/cold-v1', 'functions': 2841, 'units': 54, 'prefix': 'hiamultizero2841', 'source': 'eefc98e9d91675263e9a93cf74a26a0fca84145736d99ef71dc9a2230914470d', 'native': '9ae89790f55ef90a53268d90bcaa400c4a7a950f818f977a1c611562298737ca'}}

def pin(path):
    path=Path(path)
    with path.open('rb') as stream:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,'sha256').hexdigest())
def save(path,value):
    with Path(path).open('x') as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write('\n')
def need(value,message):
    if not value:raise ValueError(message)
def census(directory):
    return {str(p.relative_to(directory)):dict(**pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(directory.rglob('*')) if p.is_file()}
def load(path,name):
    before=pin(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,'entire imported producer unchanged');return module
def run(argv,out,overrides=None):
    out.mkdir(parents=True,exist_ok=False)
    request=dict(argv=list(map(str,argv)),cwd=str(HERE),environment_overrides=overrides or {},
                 affinity=sorted(os.sched_getaffinity(0)),timeout_seconds=1200)
    save(out/'request.json',request)
    start=time.monotonic();p=subprocess.Popen(request['argv'],cwd=HERE,
        env=dict(os.environ,**request['environment_overrides']),stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timeout=False
    try:stdout,stderr=p.communicate(timeout=1200)
    except subprocess.TimeoutExpired:
        timeout=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=20)
    (out/'stdout').write_bytes(stdout);(out/'stderr').write_bytes(stderr)
    result=dict(request=request,pid=p.pid,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,
        timed_out=timeout,elapsed_seconds=time.monotonic()-start,stdout=pin(out/'stdout'),
        stderr=pin(out/'stderr'),max_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    save(out/'terminal.json',result);print(json.dumps(result),flush=True);return result

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--mode',choices=['reference','native'],required=True)
    parser.add_argument('--profile',choices=PROFILES)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--reference',type=Path)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'run supervisor under -I -S -B')
    need(pin(SCRIPT)['sha256']==SCRIPT_SHA,'whole fixed strided_seed72 producer')
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    original_affinity=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{original_affinity[-1]})
    save(out/'cpu-limit.json',dict(original_allowed=original_affinity,selected=sorted(os.sched_getaffinity(0))))
    sources=[SCRIPT,Path(__file__).resolve(),HERE/'source-inverse.json',HERE/'rankn-source-inverse.json',HERE/'multizero-source-inverse.json',HERE/'basis-strided_seed72.py',HERE/'basis-zero-rank72.py',*sorted((HERE/'source').glob('*.py'))]
    before={str(p):pin(p) for p in sources};save(out/'sources-before.json',before)
    if args.mode=='reference':
        terminal=run([PYTHON,'-I','-B',SCRIPT,'--mode','reference','--output',out/'actual'],out/'process',
            dict(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1'))
        after={str(p):pin(p) for p in sources};save(out/'sources-after.json',after)
        need(before==after,'whole fixed reference producer and helper inputs unchanged')
        need(terminal['exit_code']==0 and not terminal['timed_out'] and terminal['stderr']['bytes']==0,
             'complete actual pinned Torch reference child')
        ref=json.loads((out/'actual/report.json').read_bytes())
        need(ref['cases']==96 and ref['backward_calls']==288 and ref['actual_Torch_executed'],
             'entire strided_seed72 reference population and all backwards')
        save(out/'report.json',dict(status='PASS_ACTUAL_PINNED_TORCH_MULTI_ZERO96_REFERENCE',
            reference=pin(out/'actual/report.json'),cases=96,terminal=terminal,
            all_source_inputs_unchanged=True,complete_fixed_private_environment_verified=False,
            native_executed=False,full_pytorch_rewrite_complete=False));return
    need(args.profile is not None and args.reference is not None,'exact native profile and entire reference required')
    profile=PROFILES[args.profile];build=Path(profile['build']);native=build/'native/heptatorch'
    ref=args.reference.resolve(strict=True);sources.append(ref)
    reader_repo=out/'reader-repository';shutil.copytree(READER_BASIS,reader_repo)
    reader_path=reader_repo/'tools/current_runtime/linker_image16_v1/application_reader.py'
    reader=load(reader_path,'strided_seed72_complete_original_artifact_reader')
    reader.PROFILES['actual_strided_seed72']={k:v for k,v in profile.items() if k!='build'}
    reader.PROFILES['actual_strided_seed72']['linker']='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
    start=time.monotonic();cold_before=census(build);save(out/'cold-census-before.json',cold_before)
    bound_before=reader.bind(build/'native','actual_strided_seed72');save(out/'artifact-reader-before.json',bound_before)
    top=json.loads((build/'build.json').read_bytes());composer_path=Path(top['composer']['path'])
    composer=load(composer_path,'strided_seed72_actual_source_composer')
    combined,admission=composer.compose(Path(top['parent']['path']))
    need(combined==(build/'aggregate.hepta').read_bytes()
         and admission==json.loads((build/'source-admission.json').read_bytes()),'entire actual parent source inverse')
    save(out/'source-admission.json',admission)
    sources.extend(Path(p) for p in json.loads((build/'inputs-before.json').read_bytes()))
    sources.extend(sorted(reader_repo.rglob('*.py')))
    all_before={str(p):pin(p) for p in sources};save(out/'complete-inputs-before.json',all_before)
    terminal=run([sys.executable,'-I','-S','-B',SCRIPT,'--mode','native','--binary',native,
        '--reference',ref,'--output',out/'actual'],out/'process')
    bound_after=reader.bind(build/'native','actual_strided_seed72');save(out/'artifact-reader-after.json',bound_after)
    cold_after=census(build);save(out/'cold-census-after.json',cold_after)
    all_after={str(p):pin(p) for p in sources};save(out/'complete-inputs-after.json',all_after)
    need(bound_before==bound_after and cold_before==cold_after and all_before==all_after,
         'every complete cold artifact and every original native input unchanged')
    actual=json.loads((out/'actual/report.json').read_bytes())
    passed=terminal['exit_code']==0 and not terminal['timed_out'] and terminal['stderr']['bytes']==0 and not actual['failures'] and actual['cases']==actual['planned_cases']==96
    report=dict(status='PASS_MULTI_ZERO96_NATIVE' if passed else 'FAIL_MULTI_ZERO96_NATIVE',
        profile=profile,native_report=pin(out/'actual/report.json'),terminal=terminal,
        cases=actual['cases'],planned_cases=96,failures=actual['failures'],frames=actual['frames'],
        owner_snapshots=actual['owner_snapshots'],owner_logical_bytes=actual['owner_logical_bytes'],
        entire_actual_source_inverse=True,complete_original_artifact_reader_before_after=True,
        all_cold_artifacts_and_inputs_unchanged=True,actual_native_executed=True,
        elapsed_seconds=time.monotonic()-start,complete_original96_gate_replaced=False,
        complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    save(out/'report.json',report);print(json.dumps(report),flush=True)
    if not passed:raise SystemExit(1)

if __name__=='__main__':
    main()
