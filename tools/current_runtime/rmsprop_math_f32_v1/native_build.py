#!/usr/bin/env python3
"""Use unchanged full source/build gates for a separately identified math fixture."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIXTURE={'bytes':185249,'sha256':'38eaaa7d7f6ecc3fc0c6a7842e31868fbb339ab95fc0314f66e8fbb133943610'}
PARENT={'bytes':11316532,'sha256':'5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f'}
SUPERVISOR={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')


def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,'ordinary input '+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in
        ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(path))
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def inventory(root):
    products={}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'ordinary native product')
        if path.is_dir():continue
        raw=read(path)
        if path.name!='build.json':products[path.relative_to(root).as_posix()]={**pin(raw),'mode':stat.S_IMODE(path.stat().st_mode)}
    return products


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent','builder','compiler','linker','supervisor','reference','reference-custody','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    for name in vars(a):setattr(a,name,getattr(a,name).resolve())
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked builder')
    os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.rmsprop-math.paired-fixture-native.v1',status='FAIL_RETAINED',
        fixture_only=True,whole_3487_runtime_qualified=False,public_RMSprop_API_qualified=False,full_PyTorch_rewrite_complete=False)
    inputs={};phases=[]
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,'complete frozen input '+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        manifest=json.loads(admit(HERE/'native-source-manifest.json'))
        for name,want in manifest['files'].items():admit(HERE/name,want)
        admit(a.parent,PARENT);admit(a.supervisor,SUPERVISOR)
        lock=json.loads(admit(HERE/'native-builder-lock.json'))
        for name in ('compiler','linker'):admit(getattr(a,name),lock['tool_pins'][name])
        admit(a.reference,manifest['reference']);admit(a.reference_custody,manifest['reference_custody'])
        builder=a.output/'builder'
        for relative,want in lock['builder_pins'].items():
            raw=admit(a.builder/relative,want);target=builder/relative;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream:stream.write(raw)
            target.chmod(0o644);admit(target,want)
        spec=importlib.util.spec_from_file_location('rmsprop_original_process',a.supervisor)
        P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        def phase(name,script,args):
            logs=a.output/'processes'/name;logs.mkdir(parents=True,exist_ok=False)
            argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
            save(logs/'request.json',dict(argv=argv,cwd=str(a.output),timeout_seconds=1200))
            terminal=P.execute(argv,logs,1200,cwd=a.output,mirror_stderr=True)
            save(logs/'terminal.json',terminal);phases.append(dict(phase=name,terminal=terminal))
            for stream in ('stdout','stderr'):
                need(pin(read(logs/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),
                     'complete original phase stream')
            need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
                 terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in BAD),'whole original phase terminal '+name)
            print(json.dumps(dict(phase=name,status='PASS',seconds=terminal['elapsed_seconds'])),flush=True)
        source=a.output/'source'
        phase('source',HERE/'native_compose.py',['--parent',a.parent,'--builder',builder,'--output',source])
        admit(source/'aggregate.hepta',FIXTURE)
        proof=json.loads(admit(source/'source-admission.json'))
        need(proof['fixture_source']==FIXTURE and proof['functions']==89 and proof['unchanged_math_function_count']==32 and
             proof['unchanged_new_math_helper_count']==16 and proof['unchanged_owner_dependency_count']==52,
             'complete finite fixture source derivation')
        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'
        phase('partition',part/'partition_portable.py',['--runtime',source/'aggregate.hepta','--rng',part/'rng03.hepta',
            '--owners',part/'owners.hepta','--name','rmsprop-finite-mathematics-only','--prefix','rmspropmath','--output',units])
        partition=json.loads(read(units/'partition.json'));count=partition['units_planned']
        need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==FIXTURE['sha256'] and
             0<count<=64,'whole fixture partition')
        partition_products=inventory(units);products=[];builds={}
        for name in ('native-first','native-second'):
            output=a.output/name
            phase(name,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',units/'manifest.json',
                '--source-root',units,'--compiler',a.compiler,'--linker',a.linker,'--output',output])
            raw=read(output/'build.json');build=json.loads(raw);native=pin(read(output/'heptatorch'))
            need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==FIXTURE['sha256'] and
                 build['functions']==89 and build['native_sha256']==native['sha256'] and not build['objects_reused'] and
                 build['all_inputs_unchanged'] and build['units_planned']==count and len(build['processes'])==count+1,
                 'fresh full fixture build')
            need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and
                 build['limits']['instructions']==8192 and build['limits']['functions']==256 and
                 build['limits']['stack_bytes']==8388608,'unchanged original native limits')
            need(build['compiler_sha256']==lock['tool_pins']['compiler']['sha256'] and
                 build['linker_sha256']==lock['tool_pins']['linker']['sha256'] and
                 build['linker_image16_derivation']['complete_original_source_inverse'],
                 'original tools and complete original builder source inverse')
            actual=inventory(output);required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr',
                'toolchain/stack-module-compiler','toolchain/stack-linker-session'}
            for unit in build['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
            need(set(actual)==required,'complete native product population')
            products.append(actual);save(a.output/(name+'-products.json'),actual)
            builds[name]=dict(native=native,report=pin(raw),products=len(actual))
        need(products[0]==products[1],'all paired fixture native products and modes identical')
        numeric=a.output/'native-math'
        phase('native-math',HERE/'native_client.py',['--native',a.output/'native-first/heptatorch',
            '--build-report',a.output/'native-first/build.json','--fixture-proof',source/'source-admission.json',
            '--reference',a.reference,'--reference-custody',a.reference_custody,'--output',numeric])
        observed_raw=read(numeric/'math-report.json');observed=json.loads(observed_raw)
        need(observed['status']=='PASS_NATIVE_FINITE_RMSPROP_MATH_ONLY' and observed['source']==FIXTURE and
             observed['native']==builds['native-first']['native'] and observed['cases']==26 and observed['snapshots']==124 and
             observed['exact_word_comparisons']==1931 and not observed['differences'] and
             observed['next_step_uses_previous_actual_native_state'],'complete exact native finite recurrence')
        for name,expected in zip(('native-first','native-second'),products):
            need(inventory(a.output/name)==expected and pin(read(a.output/name/'build.json'))==builds[name]['report'],
                 'complete paired native reread')
        need(inventory(units)==partition_products,'complete partition product reread')
        for path,want in inputs.items():need(pin(read(path))==want,'all complete fixture inputs unchanged')
        result.update(status='PASS_PAIRED_NATIVE_AND_FINITE_RMSPROP_MATH_ONLY',source=FIXTURE,functions=89,units=count,
            native=builds['native-first']['native'],builds=builds,complete_products_identical=True,
            native_limits_unchanged=True,inputs_unchanged=True,inputs=inputs,math_report=pin(observed_raw),
            cases=26,snapshots=124,exact_word_comparisons=1931,differences=0,
            one_byte_identical_paired_image_executed=True,HIA_native_executed=True)
    except BaseException:result['error']=traceback.format_exc()
    result['processes']=phases;save(a.output/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','source','native','cases','snapshots','exact_word_comparisons','error')}),flush=True)
    return int(result['status']!='PASS_PAIRED_NATIVE_AND_FINITE_RMSPROP_MATH_ONLY')


if __name__=='__main__':raise SystemExit(main())
