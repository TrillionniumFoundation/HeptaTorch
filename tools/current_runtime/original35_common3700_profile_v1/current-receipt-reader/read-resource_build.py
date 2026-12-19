#!/usr/bin/env python3
"""Wrap the complete joint MSE and Adam3700 HIA production build in the unchanged resource gate."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE=Path('/tmp/HeptaTorch-combined-core3700-native-H-v1/package')
RESOURCE={'bytes':7709,'sha256':'20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'}
SUPERVISOR={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
LIMITS={'schema':'heptatorch.f32-triple3410.paired-resource.v1','startup_disk_bytes':8589934592,
 'disk_reserve_bytes':2147483648,'startup_memory_bytes':3221225472,'memory_reserve_bytes':2147483648,
 'group_output_cap_bytes':4294967296,'stop_before_group_bytes':3758096384,'sample_interval_seconds':2,'timeout_seconds':3600}
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors',
     'terminated_process_groups','running_descendants_after_cleanup')


def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,'ordinary complete input')
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in
        ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input')
    return raw
def save(path,value):
    expected=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    need(read(path)==expected,'whole original serialized receipt remains byte exact: '+str(path))


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent','builder','compiler','linker','supervisor','basis-native','actual-parent','adam-package','mse-package','repository','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args()
    for name in vars(a):setattr(a,name,getattr(a,name).resolve())
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked controller')
    need(a.output.is_dir() and not a.output.is_symlink(),'existing original producer output')
    report=dict(schema='heptatorch.combined-core3700.sampled-production-build.v1',status='FAIL_RETAINED',
        fixture_only=False,whole_3700_runtime_built=False,combined_public_APIs_qualified=False,full_PyTorch_rewrite_complete=False)
    inputs={}
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,'whole pinned input '+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        manifest=json.loads(admit(HERE/'native-source-manifest.json'))
        for name,want in manifest['files'].items():admit(HERE/name,want)
        basis_spec=importlib.util.spec_from_file_location('common3700_resource_basis_admission',HERE/'source_admission.py')
        basis_admission=importlib.util.module_from_spec(basis_spec);basis_spec.loader.exec_module(basis_admission)
        basis_admission.admit_basis(a.basis_native,admit)
        admit(a.actual_parent,basis_admission.PARENT)
        admit(a.parent,manifest['production_parent'])
        lock=json.loads(admit(HERE/'native-builder-lock.json'))
        for name in ('compiler','linker'):admit(getattr(a,name),lock['tool_pins'][name])
        for name,want in lock['builder_pins'].items():admit(a.builder/name,want)
        supervisor=admit(a.supervisor,SUPERVISOR);resource=admit(HERE/'native-basis-resource.py',RESOURCE)
        need(manifest['functions']==3700,'complete new production source inventory')
        sampler=a.output/'sampler-repository'
        resource_path=sampler/'tools/ci/common2699_original_groups_v1/resource.py'
        supervisor_path=sampler/'tests/current_runtime_process.py'
        for target,raw in ((resource_path,resource),(supervisor_path,supervisor)):
            need(target.parent.is_dir() and read(target)==raw and stat.S_IMODE(target.lstat().st_mode)==0o644,'whole original sampler and supervisor copies')
            admit(target,pin(raw))
        spec=importlib.util.spec_from_file_location('rmsprop_original_resource',resource_path)
        P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        need(P.ROOT==sampler and P.ORIGINAL==supervisor_path,'whole original resource root relocation')
        argv=[_ORIGINAL_INTERPRETER,'-I','-S','-B',str(HERE/'build.py')]
        for name in ('parent','builder','compiler','linker','supervisor','basis_native','actual_parent','adam_package','mse_package'):
            argv+=['--'+name.replace('_','-'),str(getattr(a,name))]
        argv+=['--output',str(a.output/'build')]
        save(a.output/'native-request.json',dict(argv=argv,cwd=str(sampler),timeout_seconds=3600))
        initial=json.loads(read(a.output/'resource-start.json'))['actual']
        save(a.output/'resource-start.json',dict(profile=LIMITS,actual=initial))
        need(P.violation(initial,LIMITS,startup=True) is None,'all original startup resource limits')
        save(a.output/'complete-inputs.json',inputs)
        logs=a.output/'control'
        terminal=json.loads(read(logs/'terminal.json'))
        need(terminal['argv']==argv and terminal['timeout_seconds']==3600,'entire original sampled process argv and budget')
        derived,complete_inverse=P.derived_process()
        need(read(logs/'complete-process-derived.py')==derived,'complete actual derived supervisor bytes')
        need(read(logs/'complete-process-inverse.json')==(json.dumps(complete_inverse,sort_keys=True,indent=2)+'\n').encode(),'whole actual supervisor source inverse')
        save(logs/'terminal.json',terminal);report['process']=terminal
        for stream in ('stdout','stderr'):
            need(pin(read(logs/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),
                 'whole sampled child stream')
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in BAD),'complete original process terminal')
        paired_raw=read(a.output/'build/report.json');paired=json.loads(paired_raw)
        need(paired['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and paired['complete_products_identical'] and
             paired['inputs_unchanged'] and paired['native_limits_unchanged'] and paired['functions']==3700 and
             paired['whole_3700_runtime_built'] and not paired['combined_public_APIs_qualified'],
             'complete unchanged production paired build, with numerical qualification kept separate')
        for phase in paired['processes']:need(phase['terminal']['timeout_seconds']==1200,'all original phase timeouts')
        resource_raw=read(logs/'resource-report.json');resources=json.loads(resource_raw)
        final=json.loads(read(a.output/'report.json'))['final_resource']
        need(resources['profile']==LIMITS and resources['sample_count']>0 and resources['final_resource_violation'] is None and
             resources['actual_process_resource_violation'] is None and P.violation(final,LIMITS) is None,
             'complete unchanged sampled resource profile')
        need(resources['minima']['disk_free_bytes']>=LIMITS['disk_reserve_bytes'] and
             resources['minima']['memory_available_bytes']>=LIMITS['memory_reserve_bytes'] and
             max(resources['peaks']['group_logical_bytes'],resources['peaks']['group_allocated_bytes'])<LIMITS['stop_before_group_bytes'],
             'all original sampled minima and maxima')
        inverse=resources['complete_original_process_inverse']
        need(inverse==complete_inverse,'entire sampled original supervisor inverse joins its source')
        need(P.violation(resources['initial'],LIMITS) is None and P.violation(resources['final'],LIMITS) is None,'both original sampler boundary observations')
        need(inverse['complete_original_file_inverse'] and
             inverse['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'],
             'whole original process cleanup and stream logic preserved')
        for path,want in inputs.items():need(pin(read(path))==want,'complete input reread')
        report.update(status='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY',source=paired['source'],native=paired['native'],
            functions=paired['functions'],units=paired['units'],whole_3700_runtime_built=True,
            paired_report=pin(paired_raw),resource_report=pin(resource_raw),
            all_inputs_unchanged=True,complete_input_count=len(inputs),all_original_resource_limits_preserved=True,
            whole_original_resource_implementation_unchanged=True,whole_original_supervisor_unchanged=True,
            sample_count=resources['sample_count'],final_resource=final,HIA_native_executed=False)
    except BaseException:report['error']=traceback.format_exc()
    save(a.output/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','source','native','cases','snapshots','exact_word_comparisons','sample_count','error')}),flush=True)
    return int(report['status']!='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY')


if __name__=='__main__':raise SystemExit(main())
