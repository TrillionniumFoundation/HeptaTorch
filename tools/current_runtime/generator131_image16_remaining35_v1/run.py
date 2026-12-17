#!/usr/bin/env python3
"""Original24+11 on one explicitly bound new link, then independent complete pure readers."""
import argparse
import contextlib
import fcntl
import io
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
assert sys.path.pop(0) == str(HERE)

def equal_files(left,right):
    with left.open('rb') as a,right.open('rb') as b:
        while True:
            x,y = a.read(1<<20),b.read(1<<20)
            C.need(x == y,'complete original custody before/after bytes')
            if not x: return True

def execute(supervisor,T,command,directory,cwd,inputs,timeout=7200):
    directory.mkdir()
    intent = dict(argv=command,cwd=str(cwd),timeout_seconds=timeout)
    C.save(directory/'request.json',intent)
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        receipt = supervisor.execute(command,directory,timeout,cwd=cwd,mirror_stderr=False)
    C.need(T.complete_receipt(receipt,command),'complete real worker terminal with both EOF and no survivors')
    C.need(C.same(json.loads(inputs.bind(directory/'runner.json')),receipt)
           and C.same(json.loads(inputs.bind(directory/'request.json')),intent),'whole actual command and terminal')
    for name in ('stdout','stderr'):
        raw = inputs.bind(directory/('runner.'+name),receipt[name+'_sha256'])
        C.need(len(raw) == receipt[name+'_bytes'] and receipt[name+'_EOF'] is True,'all actual terminal bytes through EOF')
    C.need(receipt['stderr_bytes'] == 0,'actual clean worker stderr')
    return receipt

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('prepared','production-cold','abi-reader','fixed-torch-package','environment','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--expected-preparation-sha256',required=True)
    p.add_argument('--environment-sha256',required=True)
    p.add_argument('--prepare-only',action='store_true')
    a = p.parse_args(); C.flags()
    for name in ('prepared','production_cold','abi_reader','fixed_torch_package','environment'):
        path = getattr(a,name).absolute(); C.need(path.resolve(strict=True) == path,'canonical complete run input'); setattr(a,name,path)
    out = a.output.absolute(); C.need(out.resolve() == out and not out.exists(),'new independent remaining35 output')
    C.need(not any(out.is_relative_to(p) for p in (a.prepared,a.production_cold,a.fixed_torch_package,a.environment.parent)),
           'outputs are outside every bound source/build/private environment')
    out.mkdir(parents=True)
    C.need(shutil.disk_usage(out).free >= 20*(1<<30),'original20GiB free-space floor')
    inputs = C.Inputs(); success = False
    result = dict(schema='heptatorch.generator131-image16.remaining35.v1',status='FAIL',error=None,
        original_cases=dict(oracle24=24,native11=11),groups={},processes=[],native_executed=False,Torch_executed=False,
        current_production_one_link=True,complete_cold_build_qualified=False,
        historical_qualification_transferred=False,full_original131_qualified=False,full_pytorch_rewrite_complete=False)
    try:
        source_names = {'common.py','prepare.py','worker.py','replay.py','run.py'}
        for name in sorted(source_names): inputs.bind(HERE/name)
        basis_manifest = json.loads(inputs.bind(HERE/'basis/manifest.json'))
        C.need(set(basis_manifest['files']) == set(C.BASIS),'entire fixed observer source census')
        for name,pin in C.BASIS.items():
            raw = inputs.bind(HERE/'basis'/name,pin)
            C.need(C.pin(raw) == {k:basis_manifest['files'][name][k] for k in ('bytes','sha256')},'entire original observer')
        prep = C.load_prepared(a.prepared,a.expected_preparation_sha256,inputs)
        before = C.one_link(a.production_cold,a.abi_reader,inputs)
        result['source_preparation'] = C.pin(inputs.bind(a.prepared/'source-admission.json'))
        result['new_link_binding'] = before
        T,custody,pins,env,torch_sources = C.torch_binding(a.fixed_torch_package,a.environment,a.environment_sha256,inputs)
        prefix = Path(env['private_prefix']); private_python = prefix/pins['python']['path']
        C.need(C.pin(inputs.bind(private_python)) == {k:pins['python'][k] for k in ('bytes','sha256')},'fixed private actual interpreter')
        reference = out/'collector-repository'; reference.mkdir()
        original_reference = Path(env['reference_repository'])
        requested = dict(pins['reference_sources']); requested['build/pytorch-install.json'] = pins['install_report']
        for name,row in requested.items():
            source = original_reference/name; raw = inputs.bind(source,row['sha256'])
            C.need(len(raw) == row['bytes'],'complete exact original reference source')
            path = reference/name; path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as stream: stream.write(raw)
            path.chmod(source.stat().st_mode&0o7777); inputs.bind(path,row['sha256'])
        oracle = a.prepared/'active/pytorch_cpu_generator_oracle.py'
        path = reference/'tests/pytorch_cpu_generator_oracle.py'
        with path.open('xb') as stream: stream.write(inputs.bind(oracle))
        path.chmod(oracle.stat().st_mode&0o7777); inputs.bind(path)
        supervisor = C.module(a.prepared/'active/readers/supervisor.py','whole_original_process_supervisor',inputs,C.BASIS['supervisor.py'])
        common_args = ['--prepared',str(a.prepared),'--expected-preparation-sha256',a.expected_preparation_sha256,
            '--production-cold',str(a.production_cold),'--abi-reader',str(a.abi_reader)]
        commands = {}
        for group in ('oracle24','native11'):
            output = out/(group+'-worker')
            command = ([str(private_python),'-B'] if group == 'oracle24' else [sys.executable,'-I','-S','-B'])
            command += [str(HERE/'worker.py'),'--group',group]+common_args+['--output',str(output)]
            if group == 'oracle24': command += ['--fixed-torch-package',str(a.fixed_torch_package),
                '--environment',str(a.environment),'--environment-sha256',a.environment_sha256,
                '--reference-repository',str(reference)]
            commands[group] = command
        result['planned_original_workers'] = commands
        result['private_environment'] = dict(config=C.pin(inputs.bind(a.environment)),private_prefix=str(prefix),
            complete_private_files=17467,complete_official_members=12567,old_qualification_transferred=False)
        if a.prepare_only:
            result.update(status='PASS_SOURCE_AND_ONE_LINK_PREPARATION_NUMERICAL_NOT_RUN',
                          private_custody_full_execution_pending=True,inputs=inputs.finish())
            success = True
        else:
            for group in ('oracle24','native11'):
                C.need(shutil.disk_usage(out).free >= 20*(1<<30),'original20GiB floor before each group')
                command = commands[group]
                if group == 'oracle24':
                    lock_path = prefix/'strict-oracle.lock'; lock_identity = T.identity(lock_path)
                    C.need(lock_identity['nlink'] == 1,'existing one-link private reference lock')
                    with lock_path.open('r+b') as lock:
                        fcntl.flock(lock,fcntl.LOCK_EX)
                        snapshot = custody.verify(a.environment,a.environment_sha256)
                        C.save(out/'complete-private-before.json',snapshot); del snapshot
                        try:
                            receipt = execute(supervisor,T,command,out/(group+'-authority'),reference,inputs)
                        finally:
                            snapshot = custody.verify(a.environment,a.environment_sha256)
                            C.save(out/'complete-private-after.json',snapshot); del snapshot
                        equal_files(out/'complete-private-before.json',out/'complete-private-after.json')
                        C.need(T.identity(lock_path) == lock_identity,'actual private lock unchanged')
                else:
                    receipt = execute(supervisor,T,command,out/(group+'-authority'),out,inputs)
                result['processes'].append(receipt)
                worker_root = out/(group+'-worker'); raw = inputs.bind(worker_root/'report.json'); worker = json.loads(raw)
                C.need(worker['status'] == 'PASS_ORIGINAL_'+group.upper() and worker['cases'] == (24 if group == 'oracle24' else 11)
                       and worker['all_inputs_unchanged'] is True and worker['native_executed'] is True,
                       'actual whole original group completion')
                process = worker['actual_process']
                C.need(process['pid'] == receipt['pid'] and process['argv'] == command
                       and process['cwd'] == str(reference if group == 'oracle24' else out), 'actual independent worker process identity')
                if group == 'oracle24':
                    C.need(process['sys_prefix'] == str(prefix) and process['python'] == T.identity(private_python)
                           and process['flags'] == dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),
                           'actual ordinary-site private interpreter, never impersonated flags')
                else:
                    C.need(process['flags'] == dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0),
                           'actual isolated independent C++/CPython native11 worker')
                C.rebind(worker['inputs'],inputs)
                replay_command = [sys.executable,'-I','-S','-B',str(HERE/'replay.py'),'--group',group]+common_args+[
                    '--worker',str(worker_root),'--expected-worker-sha256',C.sha(raw),'--output',str(out/(group+'-pure'))]
                replay_receipt = execute(supervisor,T,replay_command,out/(group+'-pure-authority'),out,inputs)
                result['processes'].append(replay_receipt)
                replay_raw = inputs.bind(out/(group+'-pure')/'report.json'); replay = json.loads(replay_raw)
                C.need(replay['status'] == 'PASS_COMPLETE_ORIGINAL_'+group.upper()+'_PURE_REPLAY'
                       and replay['cases'] == worker['cases'] and replay['frames'] == worker['frames']
                       and replay['complete_Owner_endpoints'] == worker['complete_Owner_endpoints']
                       and replay['native_executed'] is False and replay['Torch_executed'] is False
                       and replay['processes_started'] == 0 and replay['all_inputs_unchanged'] is True,
                       'independent full original replay completion and no execution')
                C.rebind(replay['inputs'],inputs)
                result['groups'][group] = dict(cases=worker['cases'],frames=worker['frames'],
                    complete_Owner_endpoints=worker['complete_Owner_endpoints'],worker=C.pin(raw),pure=C.pin(replay_raw))
                result['native_executed'] = True
                result['Torch_executed'] = result['Torch_executed'] or worker['Torch_executed']
            C.need(set(result['groups']) == {'oracle24','native11'} and len(result['processes']) == 4,
                   'both independent original worker and pure populations')
            C.need(C.same(before,C.one_link(a.production_cold,a.abi_reader,inputs)), 'entire new link unchanged through all35')
            T.unchanged(torch_sources)
            result.update(status='PASS_ALL_ORIGINAL35_AND_BOTH_COMPLETE_PURE_READERS',cases=35,
                original_persistent_native_sessions=29,
                frames=sum(r['frames'] for r in result['groups'].values()),
                complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in result['groups'].values()),
                complete_private_before_after_equal=True,inputs=inputs.finish(),all_inputs_unchanged=True)
            success = True
    except BaseException: result['error'] = traceback.format_exc()
    finally:
        result.setdefault('inputs',dict(inputs.rows)); C.save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','frames','native_executed','Torch_executed','error')},sort_keys=True))
    return 0 if success else 1

if __name__ == '__main__': raise SystemExit(main())
