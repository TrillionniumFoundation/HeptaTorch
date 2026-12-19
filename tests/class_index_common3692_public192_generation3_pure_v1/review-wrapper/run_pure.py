#!/usr/bin/env python3
"""Apply the unchanged original resource and process gate to public observations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
RESOURCE={'bytes':7709,'sha256':'20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'}
SUPERVISOR={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
LIMITS={'schema':'heptatorch.f32-triple3410.paired-resource.v1','startup_disk_bytes':8589934592,
 'disk_reserve_bytes':2147483648,'startup_memory_bytes':3221225472,'memory_reserve_bytes':2147483648,
 'group_output_cap_bytes':4294967296,'stop_before_group_bytes':3758096384,'sample_interval_seconds':2,'timeout_seconds':3600}
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors',
     'terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary whole input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input')
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('build-output','supervisor','repository','output','source','config'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--manifest-sha256',required=True);p.add_argument('--config-sha256',required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original supervision')
    a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.class-index-spatial.public192-pure-resource-explicit-reference-environment.v1',status='FAIL_RETAINED',
        independent_reference_join=False,whole_PyTorch_rewrite_complete=False)
    inputs={}
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,'whole admitted input '+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        manifest_raw=admit(a.source/'source-manifest.json')
        need(pin(manifest_raw)['sha256']==a.manifest_sha256,'whole public observer manifest')
        manifest=json.loads(manifest_raw)
        for name,want in manifest['files'].items():admit(a.source/name,want)
        config_raw=admit(a.config);config=json.loads(config_raw)
        need(pin(config_raw)['sha256']==a.config_sha256 and config['build_output']==str(a.build_output),'entire exact pure worker configuration')
        resource=admit(HERE/'basis-resource.py',RESOURCE);supervisor=admit(a.supervisor,SUPERVISOR)
        sampler=a.output/'sampler-repository';rpath=sampler/'tools/ci/common2699_original_groups_v1/resource.py';spath=sampler/'tests/current_runtime_process.py'
        for path,raw in ((rpath,resource),(spath,supervisor)):
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(raw)
            path.chmod(0o644);admit(path,pin(raw))
        spec=importlib.util.spec_from_file_location('rmsprop_public_original_resources',rpath)
        P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        need(P.ROOT==sampler and P.ORIGINAL==spath,'entire original resource source relocation')
        startup=P.observation(a.repository,a.output)
        need(P.violation(startup,LIMITS,startup=True) is None,'all original startup budgets')
        save(a.output/'resource-start.json',dict(profile=LIMITS,actual=startup))
        observed=a.output/'pure'
        argv=[sys.executable,'-I','-S','-B',str(a.source/'pure.py'),'--config',str(a.config),'--output',str(observed)]
        save(a.output/'request.json',dict(argv=argv,timeout_seconds=3600,cwd=str(sampler)))
        terminal=P.execute(argv,a.output/'control',3600,root=a.repository,group_output=a.output,limits=LIMITS)
        save(a.output/'control/terminal.json',terminal);report['process']=terminal
        for stream in ('stdout','stderr'):
            need(pin(read(a.output/'control'/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),
                 'complete original observer process streams')
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==3600 and not any(terminal.get(k) for k in BAD),
             'complete unchanged original native observation terminal predicates')
        raw=admit(observed/'report.json');actual=json.loads(raw)
        need(actual['status']=='PASS_ALL_PUBLIC_SPATIAL192_EXACT_FIELDS_AND_COMPLETE_TRAFFIC' and actual['cases']==192 and
             actual['backward_cycles']==384 and actual['snapshots']==2850 and actual['compared_fields']==34200 and
             actual['public_numerical_qualification_granted'] is True and actual['original_fourteen_field_qualification'] is False and
             actual['native_executed'] is False and actual['Torch_executed'] is False and actual['process_memory_accessed'] is False and
             actual['audit']==dict(process_attempts=0,Torch_import_attempts=0) and
             actual['reference_environment_rebound'] is True and actual['old_current_custody_restored'] is False and
             actual['historical_fixed_reference_unchanged'] is True and
             actual['reference_environment']==dict(bytes=1771,sha256='37c4554eecf7706e43019e9ae06bca299dc9147fe4fc0ec05d1551e78cc3b3cc') and
             all(actual[k]==config[k] for k in ('source','native','pair')),
             'all exact public fields and complete traffic replay under original process/Torch prohibition')
        resource_raw=admit(a.output/'control/resource-report.json');resources=json.loads(resource_raw)
        final=P.observation(a.repository,a.output)
        need(resources['profile']==LIMITS and resources['sample_count']>0 and resources['final_resource_violation'] is None and
             resources['actual_process_resource_violation'] is None and P.violation(final,LIMITS) is None,
             'all unchanged original sampled resource limits')
        inverse=resources['complete_original_process_inverse']
        need(inverse['complete_original_file_inverse'] and inverse['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'],
             'entire original process implementation inverse')
        for path,want in inputs.items():need(pin(read(path))==want,'all full public observer inputs unchanged')
        report.update(status='PASS_RESOURCE_OBSERVED_SPATIAL192_EXACT_PURE_ONLY',source=actual['source'],native=actual['native'],pair=actual['pair'],
            cases=actual['cases'],cycles=actual['backward_cycles'],snapshots=actual['snapshots'],frames=actual['frames'],compared_fields=actual['compared_fields'],
            pure_report=pin(raw),resource_report=pin(resource_raw),pure_manifest=pin(manifest_raw),config=pin(config_raw),inputs=inputs,
            original_resource_limits_unchanged=True,whole_original_supervisor_preserved=True,only_public_protocol_used=True,
            process_memory_accessed=False,HIA_native_executed=False,Torch_executed=False,sample_count=resources['sample_count'],
            public_numerical_qualification_granted=True,original_fourteen_field_qualification=False,independent_reference_join=True,
            reference_environment_rebound=True,old_current_custody_restored=False,historical_fixed_reference_unchanged=True,
            reference_environment=actual['reference_environment'])
    except BaseException:report['error']=traceback.format_exc()
    save(a.output/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','cases','cycles','snapshots','frames','error')}),flush=True)
    return int(report['status']!='PASS_RESOURCE_OBSERVED_SPATIAL192_EXACT_PURE_ONLY')

if __name__=='__main__':raise SystemExit(main())
