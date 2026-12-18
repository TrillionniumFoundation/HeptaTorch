#!/usr/bin/env python3
"""Build both independent cold images after regenerating both whole training/rank-n parents."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = {'compiler': 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f',
         'linker': '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    p = Path(path)
    a = p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(), 'whole ordinary file')
    raw = p.read_bytes()
    b = p.lstat()
    need(all(getattr(a, k) == getattr(b, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'complete file stable during read')
    return raw


def save(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def inventory(directory):
    result = {}
    for p in sorted(directory.rglob('*')):
        need(not p.is_symlink(), 'no indirect native product')
        if p.is_file() and p.name != 'build.json':
            result[p.relative_to(directory).as_posix()] = dict(mode=stat.S_IMODE(p.stat().st_mode), **pin(read(p)))
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated unoptimized build')
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--parent', type=Path, required=True)
    for n in ('training-source','rankn-source','base3112','training-repository','rankn-repository','training-arguments'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--math-profile', choices=('avx2_ha',), default='avx2_ha')
    for n in ('compiler', 'linker', 'output'):
        p.add_argument('--' + n, type=Path, required=True)
    a = p.parse_args()
    a.output = a.output.absolute()
    a.output.mkdir(parents=True, exist_ok=False)
    derived_raw=read(HERE/'build.py')
    derivation_raw=read(HERE/'builder-inverse.json')
    derivation=json.loads(derivation_raw)
    basis=read(HERE/'basis-r126-build.py')
    need(pin(derived_raw)==derivation['derived'] and pin(basis)==derivation['basis'],'entire original and derived build sources')
    recovered=derived_raw
    for edit in reversed(derivation['edits']):
        before,after=edit['before'].encode(),edit['after'].encode()
        need(recovered.count(after)==edit['count'],'complete original builder inverse edit count')
        recovered=recovered.replace(after,before)
    need(recovered==basis,'complete original r126 builder inverse before compilation')
    build_lock_raw=read(HERE/'build-inputs-lock.json')
    build_lock=json.loads(build_lock_raw)
    for relative,expected in build_lock['files'].items():
        need(not Path(relative).is_absolute() and '..' not in Path(relative).parts,'contained fixed whole build source')
        need(pin(read(ROOT/relative))==expected,'every whole build source before execution')
    original_process = read(HERE / 'process.py')
    need(pin(original_process) == dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
         'complete original process supervisor')
    spec = importlib.util.spec_from_file_location('unified_profiles_r126_original_build_process', HERE / 'process.py')
    process = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(process)
    for n, expected in TOOLS.items():
        need(pin(read(getattr(a, n)))['sha256'] == expected, 'whole fixed native tool: ' + n)
    policy_raw = read(HERE / 'component-lock.json')
    policy = json.loads(policy_raw)
    profile = policy['profiles'][a.math_profile]
    need('unified_source' in profile, 'freeze the actual whole source SHA256 before either cold build')
    count = profile['functions']
    stages = []

    def run(label, script, arguments):
        logs = a.output / 'processes' / label
        logs.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, '-I', '-S', '-B', str(script), *map(str, arguments)]
        save(logs / 'request.json', dict(argv=argv, cwd=str(ROOT), timeout_seconds=2400))
        receipt = process.execute(argv, logs, 2400, cwd=ROOT, mirror_stderr=True)
        save(logs / 'terminal.json', receipt)
        stages.append(dict(stage=label, terminal=receipt))
        for channel in ('stdout', 'stderr'):
            need(pin(read(logs / ('runner.' + channel))) ==
                 dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']), 'whole actual stream bound')
        need(receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
             and not any(receipt.get(k) for k in ('timed_out', 'execution_error', 'forced_cleanup',
                 'cleanup_errors', 'terminated_process_groups', 'running_descendants_after_cleanup')),
             'complete build stage failed; all original output retained: ' + label)
        print(json.dumps(dict(phase=label, exit_code=receipt['exit_code'])), flush=True)

    args = ['--output', a.output / 'composed', '--math-profile', a.math_profile]
    if a.parent:
        args += ['--parent', a.parent.absolute()]
    for name in ('training_source','rankn_source','base3112','training_repository','rankn_repository','training_arguments'):
        args += ['--'+name.replace('_','-'),getattr(a,name).absolute()]
    run('compose', HERE / 'full_compose.py', args)
    admission = json.loads(read(a.output / 'composed/source-admission.json'))
    source = pin(read(a.output / 'composed/aggregate.hepta'))
    need(admission['status'] == 'PASS_COMPLETE_JOINT_SOURCE' and admission['source'] == source
         and admission['functions'] == count and admission['whole_parent_inverse']
         and admission['math_profile'] == a.math_profile and source == profile['unified_source'], 'whole current source admission')
    partition = ROOT / 'tools/current_runtime/integrated_is_set_to1317_v1'
    run('partition', partition / 'partition_portable.py', ['--runtime', a.output / 'composed/aggregate.hepta',
        '--rng', partition / 'rng03.hepta', '--owners', partition / 'owners.hepta', '--name', 'unified_profiles_r126-v1',
        '--prefix', 'hiar126base' if a.math_profile == 'baseline' else 'hiar126avx2', '--output', a.output / 'source'])
    part = json.loads(read(a.output / 'source/partition.json'))
    need(part['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN', 'complete original source partition')
    builds = {}
    for label in ('native-first', 'native-second'):
        directory = a.output / label
        run(label, ROOT / 'tools/current_runtime/linker_image16_v1/portable.py',
            ['--manifest', a.output / 'source/manifest.json', '--source-root', a.output / 'source',
             '--compiler', a.compiler.absolute(), '--linker', a.linker.absolute(), '--output', directory])
        native = json.loads(read(directory / 'build.json'))
        need(native['status'] == 'PASS_NATIVE_BUILD_ONLY' and native['functions'] == count
             and native['source_sha256'] == source['sha256'] and not native['objects_reused']
             and native['all_inputs_unchanged'] and native['compiler_sha256'] == TOOLS['compiler']
             and native['linker_sha256'] == TOOLS['linker']
             and native['native_sha256'] == pin(read(directory / 'heptatorch'))['sha256']
             and len(native['processes']) == native['units_planned'] + 1,
             'all original cold compile/link predicates')
        need(native['limits']['image_bytes'] == 16777216
             and native['linker_image16_derivation']['complete_original_source_inverse'], 'original linker limits and inverse')
        products = inventory(directory)
        required = {'heptatorch', 'runtime.hepta', 'manifest.json', 'link.request.bin', 'link.stderr',
                    'toolchain/stack-module-compiler', 'toolchain/stack-linker-session'}
        for unit in native['units']:
            required.update(unit['name'] + suffix for suffix in ('.hepta', '.o', '.stderr'))
        need(set(products) == required, 'entire exact cold product inventory')
        builds[label] = dict(native=pin(read(directory / 'heptatorch')), build=pin(read(directory / 'build.json')),
                             units=native['units_planned'], products=products)
    need(builds['native-first']['products'] == builds['native-second']['products'], 'every source/object/tool/link request/image/mode reproduces')
    need(read(HERE / 'process.py') == original_process, 'complete original supervisor unchanged')
    need(read(HERE / 'component-lock.json') == policy_raw, 'entire unified component policy unchanged')
    need(read(HERE/'build-inputs-lock.json')==build_lock_raw and read(HERE/'builder-inverse.json')==derivation_raw,
         'whole build lock and complete derivation unchanged')
    lock = json.loads(read(HERE / 'build-inputs-lock.json'))
    for rel, expected in lock['files'].items():
        need(pin(read(ROOT / rel)) == expected, 'complete source input unchanged after both cold builds')
    result = dict(schema='heptatorch.training-rankn3271.complete-paired-cold.v1', status='PASS_COMPLETE_PAIRED_COLD_BUILD',
                  source=source, functions=count, math_profile=a.math_profile, native=builds['native-first']['native'], builds=builds, processes=stages,
                  complete_products_identical=True, all_inputs_unchanged=True, source_admission=pin(read(a.output / 'composed/source-admission.json')),
                  complete_original_builder_inverse=True, original_builder=pin(basis), derived_builder=pin(derived_raw),
                  original_2400_second_stage_limits_and_every_cold_predicate_preserved=True,
                  native_application_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    save(a.output / 'report.json', result)
    print(json.dumps({k: result[k] for k in ('status', 'source', 'functions', 'native')}), flush=True)


if __name__ == '__main__':
    main()
