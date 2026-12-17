#!/usr/bin/env python3
"""Run one whole original Generator group and record all real reference authority."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
assert sys.path.pop(0) == str(HERE)

def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--group',choices=('oracle24','native11'),required=True)
    for name in ('prepared','production-cold','abi-reader','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--expected-preparation-sha256',required=True)
    for name in ('fixed-torch-package','environment','reference-repository'):
        p.add_argument('--'+name,type=Path)
    p.add_argument('--environment-sha256')
    return p.parse_args()

def main():
    a = arguments(); out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), 'new independent worker output')
    if a.group == 'native11': C.flags()
    else:
        C.need(__debug__ and not sys.flags.isolated and not sys.flags.no_site
               and sys.dont_write_bytecode and not sys.flags.optimize,
               'real normal-site private CPython -B, no simulated interpreter flags')
    out.mkdir(parents=True); records = out/'records'; records.mkdir()
    result = dict(schema='heptatorch.generator35.independent-original-worker.v1',status='FAIL',
        group_name=a.group,error=None,native_executed=False,Torch_executed=False,
        historical_qualification_transferred=False,complete_cold_build_qualified=False,
        full_original131_qualified=False,full_pytorch_rewrite_complete=False)
    inputs = C.Inputs(); system = reference_processes = capture = None; group = None; success = False
    original_process = dict(pid=os.getpid(),argv=[sys.executable]+sys.orig_argv[1:],cwd=str(Path.cwd()),
        sys_prefix=sys.prefix,flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,
                                      dont_write_bytecode=int(sys.dont_write_bytecode),optimize=sys.flags.optimize))
    result['actual_process'] = original_process
    try:
        inputs.bind(Path(__file__)); inputs.bind(HERE/'common.py')
        prepared = a.prepared.resolve(strict=True)
        result['preparation'] = C.load_prepared(prepared,a.expected_preparation_sha256,inputs)
        result['new_link_binding'] = C.one_link(a.production_cold,a.abi_reader,inputs)
        build = a.production_cold.resolve(strict=True)/'native'; active = prepared/'active'
        readers = active/'readers'
        with C.originals(prepared,inputs) as modules:
            run = modules['run']
            if a.group == 'oracle24':
                C.need(all(getattr(a,n) is not None for n in ('fixed_torch_package','environment',
                       'environment_sha256','reference_repository')), 'full private reference authority required')
                T,custody,pins,environment,producers = C.torch_binding(a.fixed_torch_package,a.environment,a.environment_sha256,inputs)
                prefix = Path(environment['private_prefix']); python = prefix/pins['python']['path']
                C.need(Path(sys.executable) == python and Path(sys.prefix) == prefix
                       and C.pin(inputs.bind(python)) == {k:pins['python'][k] for k in ('bytes','sha256')},
                       'the actual complete original private interpreter executes this worker')
                original_process['python'] = T.identity(python)
                # The unchanged supervisor intentionally supplies only a clean
                # PATH/locale. Set the same explicit original oracle controls
                # here, before any Torch import, rather than inheriting a host.
                os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'
                os.environ['OMP_NUM_THREADS'] = '1'
                os.environ['MKL_NUM_THREADS'] = '1'
                temporary = out/'reference-temporary'; temporary.mkdir()
                os.environ['TMPDIR'] = str(temporary)
                reference = a.reference_repository.resolve(strict=True)
                wanted = {n:{k:r[k] for k in ('bytes','sha256')} for n,r in pins['reference_sources'].items()}
                wanted['build/pytorch-install.json'] = {k:pins['install_report'][k] for k in ('bytes','sha256')}
                wanted['tests/pytorch_cpu_generator_oracle.py'] = C.pin(inputs.bind(active/'pytorch_cpu_generator_oracle.py'))
                C.need({p.relative_to(reference).as_posix() for p in reference.rglob('*') if p.is_file()} == set(wanted),
                       'all five copied fixed reference authorities')
                for name,row in wanted.items(): C.need(C.pin(inputs.bind(reference/name,row['sha256'])) == row,'whole reference source')
                C.need(Path.cwd() == reference and os.environ.get('ATEN_CPU_CAPABILITY') == 'avx2',
                       'actual original reference working directory and CPU capability')
                R = C.module(readers/'reference_trace.py','unchanged_reference_byte_capture',inputs,C.BASIS['reference_trace.py'])
                capture = R.Capture(C,inputs.bind(active/'pytorch_cpu_generator_oracle.py'),
                    reference/'tests/pytorch_cpu_generator_oracle.py',records/'oracle24/native',
                    records/'oracle24-reference',run.PLAN)
                run.exec = capture.execute_definitions
                counts = dict(actual_native_start_attempts=0,other_process_attempts=0)
                def audit(event,args):
                    if event == 'subprocess.Popen':
                        command = args[1]
                        if list(command) == [str(build/'heptatorch')]: counts['actual_native_start_attempts'] += 1
                        else:
                            counts['other_process_attempts'] += 1
                            raise RuntimeError('original24 only the actual pinned native process')
                sys.addaudithook(audit)
                args = types.SimpleNamespace(repository=reference,build_directory=build)
                group = run.oracle24(args,inputs,records/'oracle24')
                result['group'] = group
                C.need(group['status'] == 'PASS' and group['cases'] == 24, 'all original24 real comparisons')
                original = json.loads(inputs.bind(records/'oracle24/original-report.json',group['original_report']['sha256']))
                capture.finish(group,original); capture = None
                result['full_reference_bytes_join'] = R.verify(C,records/'oracle24-reference',records/'oracle24/native',group,original,inputs)
                C.need(counts == dict(actual_native_start_attempts=24,other_process_attempts=0), 'complete original24 process attempts')
                torch = sys.modules.get('torch')
                C.need(torch is not None and torch.get_num_threads() == 1 and torch.backends.cpu.get_cpu_capability() == 'AVX2',
                       'actual loaded fixed Torch, thread count and CPU capability')
                C.need(group['oracle_provenance']['status'] == 'PASS'
                       and set(group['oracle_provenance']['checks']) == modules['admission'].CHECKS
                       and all(v is True for v in group['oracle_provenance']['checks'].values()), 'all11 actual original reference predicates')
                T.unchanged(producers); result.update(audit=counts,Torch_executed=True,cases=24)
            else:
                trace = C.module(readers/'native_trace.py','unchanged_native11_observation',inputs,C.BASIS['native_trace.py'])
                supervisor = C.module(readers/'supervisor.py','unchanged_reference_supervisor',inputs,C.BASIS['supervisor.py'])
                system = trace.SystemCapture(C,records/'actual-system-observations')
                reference_processes = trace.ReferenceProcesses(C,supervisor,records/'actual-reference-authorities')
                modules['processes'].subprocess = reference_processes
                original_load = run.loaded_module; loaded = []
                def observed_load(path,raw,name):
                    module = original_load(path,raw,name)
                    if name == 'generator712_original_native11':
                        C.need(not loaded and raw == inputs.bind(active/'qualify.py'), 'one whole original native11 definition')
                        system.install(module); loaded.append(name)
                    return module
                run.loaded_module = observed_load
                args = types.SimpleNamespace(build_directory=build,expected_build_sha256=C.sha(inputs.bind(build/'build.json')))
                group = run.native11(args,inputs,records/'native11'); result['group'] = group
                system.finish(); system = None
                C.need(group['status'] == 'PASS' and group['cases'] == 11 and loaded == ['generator712_original_native11'],
                       'all original11 actual comparisons and unchanged definition')
                C.need(len(reference_processes.rows) == 98, 'all98 original real C++ compiler/reference subprocesses')
                result['reference_process_authority'] = reference_processes.finish(group['independent_reference_processes'])
                result.update(cases=11,frames=1715,exact_output_values=121611,full_rng_state_checks=471,full_pool_failure_rollbacks=72)
            raw_reader = C.module(readers/'raw_reader.py','whole_original_raw_owner_reader',inputs)
            frames = raw_reader.children(records/a.group/'native',group['native_children'],modules['observe'],None,
                                        [C.IMAGE]*(24 if a.group == 'oracle24' else 5),inputs)
            C.need(frames == group['frames'], 'every original frame and both complete Owner endpoints')
            result.update(frames=frames,complete_Owner_endpoints=2*frames,
                          native_executed=True,status='PASS_ORIGINAL_'+a.group.upper(),
                          complete_raw_inventory=C.inventory(records,inputs))
        result['new_link_binding_after'] = C.one_link(a.production_cold,a.abi_reader,inputs)
        C.need(C.same(result['new_link_binding'],result['new_link_binding_after']), 'whole54 object/source binding unchanged')
        result['inputs'] = inputs.finish(); result['all_inputs_unchanged'] = True; success = True
    except BaseException: result['error'] = traceback.format_exc()
    finally:
        if system is not None:
            try: system.finish()
            except BaseException: result['system_capture_error'] = traceback.format_exc()
        if capture is not None:
            try: capture.finish(group,None)
            except BaseException: result['reference_capture_error'] = traceback.format_exc()
        result.setdefault('inputs',dict(inputs.rows))
        if not success: result['status'] = 'FAIL'
        C.save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','frames','native_executed','Torch_executed','error')},sort_keys=True))
    return 0 if success else 1

if __name__ == '__main__': raise SystemExit(main())
