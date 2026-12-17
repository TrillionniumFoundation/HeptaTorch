#!/usr/bin/env python3
"""Run exact bridge3219 source, two complete cold builds, and the literal native40 observer."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PARENT = dict(bytes=10468464, sha256='52007bfd0ee887a35a318e7d7fc94d39e0ce7d6249466c78e9ef27415344ab0f')
SOURCE = dict(bytes=10481855, sha256='0ebdc0d312a11defea9518d44ee8c125554580c735ed0909b4647dd289e5e3c6')
NATIVE = dict(bytes=11964416, sha256='fe380434d5e81922e4df278a5b32e4f05b27203258be1c51f3946df55d4be200')
COMPILER = dict(bytes=729088, sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f')
LINKER = dict(bytes=450560, sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
OBSERVER_INDEX = dict(bytes=3773, sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21')
SUPERVISOR = dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BUILDERS = {
 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': (18770, '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'),
 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': (6372, 'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de'),
 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': (23515, '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'),
 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': (19708, 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'),
 'tools/current_runtime/linker_input32_v1/portable.py': (18771, 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a'),
 'tools/current_runtime/linker_image16_v1/portable.py': (3844, '2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d'),
 'tools/current_runtime/linker_image16_v1/native-lock.json': (1029, '90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'),
 'tools/stack_budget/inspect_stack.py': (4962, '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         'complete ordinary input ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns')),
         'stable whole input ' + str(path))
    return raw


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def complete_receipt(receipt, command, directory):
    need(receipt['started'] and receipt['pid'] > 0 and receipt['argv'] == command
         and receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
         and not receipt.get('timed_out') and not receipt.get('execution_error')
         and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
         and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],
         'actual complete successful process receipt')
    need(json.loads(read(directory / 'runner.json')) == receipt, 'whole actual process receipt readback')
    for channel in ('stdout', 'stderr'):
        need(pin(read(directory / ('runner.' + channel))) == dict(
            bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
            'complete actual ' + channel)
    need(receipt['stderr_bytes'] == 0, 'empty successful child stderr')


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual Python -I -S -B with assertions')
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent', 'repository', 'builder', 'compiler', 'linker', 'native-source', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    inputs = {}
    result = dict(schema='heptatorch.f64-rankn-fill3219.desktop-actual.v1', status='FAIL', error=None,
                  native_runtime_qualified=False, strict_reference_join=False,
                  Torch_executed=False, full_pytorch_rewrite_complete=False, processes={})

    def bind(path, expected=None):
        raw = read(path)
        actual = pin(raw)
        if expected is not None:
            need(actual == expected, 'whole pinned input ' + str(path))
        name = str(path)
        need(name not in inputs or inputs[name] == actual, 'unchanged previously bound input')
        inputs[name] = actual
        return raw

    def run(label, command, seconds):
        directory = out / (label + '-authority')
        directory.mkdir()
        command = [str(x) for x in command]
        save(directory / 'request-intent.json', dict(argv=command, cwd=str(out), timeout_seconds=seconds))
        receipt = supervisor.execute(command, directory, seconds, cwd=out, mirror_stderr=False)
        result['processes'][label] = receipt
        complete_receipt(receipt, command, directory)
        return receipt

    try:
        bind(Path(__file__).resolve())
        bind(args.parent, PARENT)
        bind(args.compiler, COMPILER)
        bind(args.linker, LINKER)
        for name, (size, digest) in BUILDERS.items():
            bind(args.builder / name, dict(bytes=size, sha256=digest))
        component = args.repository / 'tools/current_runtime/f64_rankn_fill3219_v2'
        compose = component / 'compose.py'
        bind(compose, dict(bytes=8860, sha256='8ba42e6cd40cf3bcf4389ba59366e45b5acd93ef7ec6c108f2a1f9767afeb2be'))
        lock = json.loads(bind(component / 'inputs-lock.json',
            dict(bytes=2232, sha256='8373bba6eeb949abefc475813325ed517a3e3cfd4804224f70d5dfa365588d3d')))
        need(len(lock['files']) == 11 and lock['parent'] == PARENT, 'all eleven complete bridge dependencies')
        for name, expected in lock['files'].items():
            bind(args.repository / name, expected)
        observer_index_raw = bind(args.native_source / 'source-index.json', OBSERVER_INDEX)
        observer_index = json.loads(observer_index_raw)
        need({x.relative_to(args.native_source).as_posix() for x in args.native_source.rglob('*') if x.is_file()}
             == set(observer_index['files']) | {'source-index.json'}, 'entire twenty-five file native observer package')
        for name, expected in observer_index['files'].items():
            bind(args.native_source / name, expected)
        supervisor_path = args.native_source / 'observer-basis/process.py'
        bind(supervisor_path, SUPERVISOR)
        supervisor = load(supervisor_path, 'unchanged_full_actual_process_supervisor')
        save(out / 'run-intent.json', dict(actual_argv=sys.orig_argv, actual_pid=os.getpid(),
             args={k: str(v) for k, v in vars(args).items()}, inputs=inputs,
             historical_native_raw_qualification_transferred=False))
        python = '/usr/bin/python3'
        composed = out / 'composed'
        run('compose', [python, '-I', '-S', '-B', compose, '--parent', args.parent, '--output', composed], 180)
        source = composed / 'aggregate.hepta'
        bind(source, SOURCE)
        source_report = json.loads(bind(composed / 'source-admission.json'))
        need(source_report['status'] == 'PASS_COMPLETE_SOURCE_INVERSE' and source_report['functions'] == 3219
             and source_report['source'] == SOURCE and source_report['complete_parent_inverse']
             and source_report['all3219_function_SSA_checked'], 'whole original bridge source gate')
        partition = args.builder / 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'
        support = partition.parent
        partitions = out / 'partition'
        run('partition', [python, '-I', '-S', '-B', partition, '--runtime', source,
            '--rng', support / 'rng03.hepta', '--owners', support / 'owners.hepta',
            '--name', 'f64-rankn-fill3219-r126-v1', '--prefix', 'f64ranknfill3219',
            '--output', partitions], 180)
        part_report = json.loads(bind(partitions / 'partition.json'))
        need(part_report['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN' and part_report['functions'] == 3219
             and part_report['units_planned'] == 61 and part_report['source_sha256'] == SOURCE['sha256'],
             'all sixty-one whole native source units')
        portable = args.builder / 'tools/current_runtime/linker_image16_v1/portable.py'
        builds = []
        for name in ('native-first', 'native-second'):
            directory = out / name
            run(name, [python, '-I', '-S', '-B', portable, '--manifest', partitions / 'manifest.json',
                '--source-root', partitions, '--compiler', args.compiler, '--linker', args.linker,
                '--output', directory], 600)
            build = json.loads(bind(directory / 'build.json'))
            need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and build['functions'] == 3219
                 and build['units_planned'] == len(build['units']) == 61 and len(build['processes']) == 62
                 and build['source_sha256'] == SOURCE['sha256'] and build['native_sha256'] == NATIVE['sha256']
                 and build['native_bytes'] == NATIVE['bytes'] and build['link_exit'] == 0
                 and not build['objects_reused'] and build['all_inputs_unchanged'],
                 'complete actual cold build with the exact source and image')
            for receipt in build['processes']:
                need(receipt['started'] and receipt['exit_code'] == 0 and receipt['stdout_EOF']
                     and receipt['stderr_EOF'] and receipt['stderr_bytes'] == 0,
                     'every real compiler and linker process completed')
            bind(directory / 'heptatorch', NATIVE)
            bind(directory / 'runtime.hepta', SOURCE)
            artifacts = {x.relative_to(directory).as_posix(): dict(**pin(read(x)), mode=stat.S_IMODE(x.lstat().st_mode))
                         for x in sorted(directory.rglob('*')) if x.is_file() and x.name != 'build.json'}
            need(len(artifacts) == 190, 'all 190 complete cold products except the path/time-specific report')
            builds.append(dict(path=str(directory), report=pin(read(directory / 'build.json')), artifacts=artifacts))
        need(builds[0]['artifacts'] == builds[1]['artifacts'], 'all 190 cold products and modes are byte-identical')
        comparison = dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL190_PRODUCTS_IDENTICAL', source=SOURCE,
                          native=NATIVE, units=61, products=190, builds=builds)
        save(out / 'double-cold-comparison.json', comparison)
        first = out / 'native-first'
        identity = dict(schema='heptatorch.native-source-image-identity.v1', functions=3219,
                        source=dict(path=str(source), **SOURCE), native=dict(path=str(first / 'heptatorch'), **NATIVE),
                        build_report=dict(path=str(first / 'build.json'), **pin(read(first / 'build.json'))))
        identity_path = out / 'native-identity.json'
        save(identity_path, identity)
        identity_pin = pin(bind(identity_path))
        actual = out / 'native40-v1'
        run('native40', [python, '-I', '-S', '-B', args.native_source / 'native.py',
            '--identity', identity_path, '--identity-sha256', identity_pin['sha256'],
            '--source-index-sha256', OBSERVER_INDEX['sha256'], '--output', actual], 600)
        observed_raw = bind(actual / 'report.json')
        observed = json.loads(observed_raw)
        need(observed['status'] == 'PASS_ALL40_RANKN_FILL_AND_COMPLETE_OWNER'
             and observed['cases'] == len(observed['rows']) == 40 and not observed['failed_cases']
             and observed['identity'] == identity and observed['source_index'] == OBSERVER_INDEX,
             'all forty actual native cases and complete Owner observations')
        need([observed[k] for k in ('successful_fills', 'guard_refusals', 'backward_attempts',
             'successful_backward_operations', 'saved_version_refusals', 'freed_graph_refusals')]
             == [56, 238, 30, 14, 14, 2], 'all literal fills and separate saved-state boundaries')
        need(len({r['actual_pid'] for r in observed['rows']}) == 40
             and all(r['native_exit_code'] == 0 for r in observed['rows']), 'forty real successful native children')
        for name, expected in inputs.items():
            need(pin(read(name)) == expected, 'all complete controller/source/native inputs unchanged ' + name)
        result.update(status='PASS_DOUBLE_COLD_AND_NATIVE40_OBSERVATION_STRICT_JOIN_PENDING',
                      source=SOURCE, native=NATIVE, functions=3219, cold_units=61, cold_products=190,
                      two_actual_cold_builds=True, all190_products_identical=True, identity=identity_pin,
                      native_report=pin(observed_raw), native_cases=40,
                      frames=observed['frames'], complete_Owner_endpoints=observed['complete_Owner_endpoints'],
                      successful_fills=56, guard_refusals=238, backward_attempts=30,
                      successful_backward_operations=14, saved_version_refusals=14, freed_graph_refusals=2,
                      native_executed=True, all_complete_inputs_unchanged=True, inputs=inputs)
    except BaseException:
        result['error'] = traceback.format_exc()
    save(out / 'controller-report.json', result)
    print(json.dumps({k: result.get(k) for k in ('status', 'error', 'source', 'native', 'native_cases',
          'frames', 'complete_Owner_endpoints')}, sort_keys=True), flush=True)
    return int(result['status'] != 'PASS_DOUBLE_COLD_AND_NATIVE40_OBSERVATION_STRICT_JOIN_PENDING')


if __name__ == '__main__':
    raise SystemExit(main())
