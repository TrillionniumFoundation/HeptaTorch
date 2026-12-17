#!/usr/bin/env python3
"""Collect24 fresh fixed-Torch original leaf layouts; preserve complete original observations."""
import argparse,gzip,hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
FIXTURE='8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a'
BASIS='cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c'
PYTHON='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f'
HELPERS={
 'protocol.py':'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9',
 'owner_client.py':'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b',
 'owner_memory.py':'59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547',
 'reference_identity.py':'cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4'}
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path);before=path.stat()
    with path.open('rb')as f:result=dict(bytes=before.st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
    after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_mode)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_mode),'entire file unchanged while read '+str(path))
    return result
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def load(path,name,sha):
    need(pin(path)['sha256']==sha,'whole fixed helper')
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)['sha256']==sha,'whole imported helper unchanged');return module
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ['python','wheel','fixture','basis','source-admission','output']:
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'supervisor requires -I -S -B')
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    terminal=None
    try:
        python=args.python.resolve(strict=True);wheel_path=args.wheel.resolve(strict=True)
        fixture=args.fixture.resolve(strict=True);basis=args.basis.resolve(strict=True)
        admission=args.source_admission.resolve(strict=True)
        need(pin(python)==dict(bytes=8020928,sha256=PYTHON),'entire fixed64-digit Python executable identity')
        need(pin(fixture)==dict(bytes=25674,sha256=FIXTURE) and pin(basis)==dict(bytes=26446,sha256=BASIS),'complete exact original24 and derived32 observer source')
        for name,sha in HELPERS.items():need(pin(fixture.parent/'source'/name)['sha256']==sha,'whole original helper '+name)
        need(pin(fixture.parent/'source/derived-cases.json')==dict(bytes=22210,sha256='3d7cb0fbc788f626347606886bbfa42c68e95611768099023aaa49a3c3805022'),'entire original six-layout generator input')
        proof=json.loads(admission.read_bytes());inverse=basis.read_text()
        for edit in reversed(proof['substitutions']):
            need(inverse.count(edit['after'])==edit['count'],'exact inverse selector')
            inverse=inverse.replace(edit['after'],edit['before'])
        need(inverse.encode()==fixture.read_bytes(),'entire original24 numerical/Version/physical Storage/Owner assertions')
        need(proof['complete_original_source_byte_inverse'] is True and proof['cases']==32
             and proof['original_numeric_version_physical_storage_owner_retained_release_assertions_changed'] is False,'complete population source admission')
        fixed=load(fixture.parent/'source/reference_identity.py','original24_fixed_reference_identity',HELPERS['reference_identity.py'])
        wheel=fixed.wheel_members(wheel_path)
        save(out/'complete-wheel-admission.json',wheel)
        paths=[Path(__file__).resolve(),fixture,basis,admission,fixture.parent/'source/derived-cases.json',python,wheel_path,
               *[fixture.parent/'source'/name for name in HELPERS]]
        inputs={str(p):pin(p)for p in paths};save(out/'inputs-before.json',inputs)
        allowed=sorted(os.sched_getaffinity(0));need(allowed,'at least one allowed CPU')
        os.sched_setaffinity(0,{allowed[-1]});save(out/'cpu-affinity.json',dict(allowed=allowed,selected=sorted(os.sched_getaffinity(0))))
        overrides=dict(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
                       OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
        argv=[str(python),'-I','-B',str(fixture),'--mode','reference','--output',str(out/'actual')]
        save(out/'request.json',dict(argv=argv,environment_overrides=overrides,timeout_seconds=900))
        start=time.monotonic();process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                                       env=dict(os.environ,**overrides),start_new_session=True)
        timed_out=False
        try:stdout,stderr=process.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=20)
        (out/'stdout').write_bytes(stdout);(out/'stderr').write_bytes(stderr)
        terminal=dict(argv=argv,pid=process.pid,exit_code=process.returncode,timed_out=timed_out,
                      stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,
                      stdout=pin(out/'stdout'),stderr=pin(out/'stderr'))
        save(out/'terminal.json',terminal)
        need(process.returncode==0 and not timed_out and not stderr,'actual fresh reference clean exit and both complete streams')
        data=json.loads((out/'actual/report.json').read_bytes())
        need(data['status']=='PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_LAYOUT24_REFERENCE'
             and data['cases']==24 and data['layout_dtype_pairs']==12 and data['backward_calls']==72
             and data['source']==pin(fixture) and data['actual_Torch_executed'] is True,'all24 original fresh reference cases from exact source')
        need(data['torch_version']==fixed.TORCH_VERSION and data['torch_git']==fixed.TORCH_GIT
             and data['cpu_capability']=='AVX2' and data['threads']==data['interop_threads']==1,'fixed original Torch version/git/capability/thread identity')
        need(data['loaded_members_before']==data['loaded_members_after']
             and set(data['loaded_members_before'])==set(wheel['members']),'all three loaded files before and after')
        for name,identity in wheel['members'].items():
            need({k:data['loaded_members_before'][name][k]for k in ['bytes','sha256']}==identity,'whole actual loaded member from complete pinned wheel '+name)
        after={str(p):pin(p)for p in paths};need(after==inputs,'complete original sources and reference binaries unchanged')
        save(out/'inputs-after.json',after)
        report=dict(status='PASS_FRESH_ORIGINAL_LAYOUT24_COMPLETE_THREE_LOADED_TORCH_REFERENCE',
                    cases=24,layout_dtype_pairs=12,backward_calls=72,reference=pin(out/'actual/report.json'),
                    complete_child_terminal=terminal,complete_input_census=inputs,complete_official_wheel=wheel,
                    exact_observer_inverse=True,all_four_helper_pins=True,actual_Torch_executed=True,
                    complete_fixed_private_environment_verified=False,native_executed=False,
                    earlier_unknown_four_case_job_replaced=False,full_pytorch_rewrite_complete=False)
        save(out/'qualification.json',report)
        print(json.dumps({k:report[k]for k in ['status','cases','layout_dtype_pairs','backward_calls','reference']}),flush=True)
    except BaseException:
        save(out/'failure.json',dict(status='FAIL_ORIGINAL_LAYOUT24_FRESH_REFERENCE_SUPERVISOR',terminal=terminal,traceback=traceback.format_exc()))
        raise
if __name__=='__main__':main()
