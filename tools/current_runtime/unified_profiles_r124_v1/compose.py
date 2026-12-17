#!/usr/bin/env python3
"""Reproduce and join ordered complete HIA function changes for an explicit math profile on unified3128."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FUNCTION = re.compile(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n', re.M | re.S)
PARENT = dict(bytes=10215323, sha256='957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'whole regular input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in
             ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'stable whole input: ' + str(path))
    return raw


def save(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == raw, 'complete imported checker unchanged')
    return result


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb'^fn ', raw, re.M)), 'all unique whole functions')
    need(FUNCTION.sub(b'', raw) == b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n',
         'whole source envelope, without omitted bytes')
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual unoptimized isolated source producer')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent', type=Path)
    parser.add_argument('--math-profile', choices=('baseline', 'avx2_ha'), default='baseline')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    lock_raw = read(HERE / 'inputs-lock.json')
    lock = json.loads(lock_raw)
    for rel, expected in lock['files'].items():
        need(not Path(rel).is_absolute() and '..' not in Path(rel).parts, 'contained complete input')
        need(pin(read(ROOT / rel)) == expected, 'complete locked source ' + rel)
    policy_raw = read(HERE / 'component-lock.json')
    policy = json.loads(policy_raw)
    profile = policy['profiles'][args.math_profile]
    need(profile['components'] == ['rankn', 'matmul', 'clone', 'fill'] + (['tanh'] if args.math_profile == 'avx2_ha' else []),
         'explicit complete component order for the selected math profile')
    process = module(HERE / 'process.py', 'unified_profiles_r124_original_process')

    def run(label, script, arguments):
        logs = output / 'processes' / label
        logs.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, '-I', '-S', '-B', str(script), *map(str, arguments)]
        save(logs / 'request.json', dict(argv=argv, cwd=str(ROOT), timeout_seconds=1800))
        receipt = process.execute(argv, logs, 1800, cwd=ROOT, mirror_stderr=True)
        save(logs / 'terminal.json', receipt)
        for channel in ('stdout', 'stderr'):
            need(pin(read(logs / ('runner.' + channel))) ==
                 dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                 'complete actual source process stream')
        need(receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
             and not any(receipt.get(k) for k in ('timed_out', 'execution_error', 'forced_cleanup',
                 'cleanup_errors', 'terminated_process_groups', 'running_descendants_after_cleanup')),
             'source phase failed; original complete logs retained: ' + label)
        print(json.dumps(dict(phase=label, exit_code=receipt['exit_code'])), flush=True)

    if args.parent:
        parent_path = args.parent.absolute()
    else:
        run('canonical3128', ROOT / 'tools/current_runtime/registered3128_v1/compose.py',
            ['--output', output / 'canonical3128'])
        parent_path = output / 'canonical3128/aggregate.hepta'
    parent = read(parent_path)
    need(pin(parent) == PARENT, 'exact complete canonical3128 parent')
    before = functions(parent)
    need(len(before) == 3128, 'whole3128 parent population')
    components = output / 'components'
    run('rankn-current', HERE / 'rankn/compose.py',
        ['--parent', parent_path, '--output', components / 'rankn'])
    run('elementary-matmul3131', ROOT / 'tools/current_runtime/f64_elementary_matmul3131_v1/compose.py',
        ['--parent', parent_path, '--output', components / 'matmul'])
    run('computed-clone3130', ROOT / 'tools/current_runtime/f64_computed_clone3130_v1/compose.py',
        ['--parent', parent_path, '--output', components / 'clone3130'])
    run('computed-clone3131-public', ROOT / 'tools/current_runtime/f64_computed_clone3131_v2/compose.py',
        ['--parent', components / 'clone3130/aggregate.hepta', '--output', components / 'clone'])
    run('elementary-fill3132', ROOT / 'tools/current_runtime/f64_elementary_fill3132_v1/compose.py',
        ['--parent', components / 'matmul/aggregate.hepta', '--output', components / 'fill'])
    if args.math_profile == 'avx2_ha':
        run('tanh-avx2-ha3136', ROOT / 'tools/current_runtime/f64_tanh_avx2_ha3136_v2/compose.py',
            ['--parent', components / 'clone/aggregate.hepta', '--output', components / 'tanh'])
    changed, added, subjects = {}, {}, []
    for kind in profile['components']:
        raw = read(components / kind / 'aggregate.hepta')
        want = policy['components'][kind]
        need(pin(raw) == want['source'], 'reproduced complete component: ' + kind)
        current = functions(raw)
        basis_raw = read(components / want['basis_component'] / 'aggregate.hepta') if want['basis_component'] else parent
        basis = functions(basis_raw)
        need(pin(basis_raw) == want['basis_source'], 'exact full component predecessor')
        need(len(current) == want['functions'] and set(basis) <= set(current), 'complete component population')
        delta = {n: b for n, b in current.items() if n in basis and b != basis[n]}
        extra = {n: b for n, b in current.items() if n not in basis}
        need(set(delta) <= set(before) and all(basis[n] == before[n] for n in delta),
             'ordered component changes only unchanged common predecessor bodies')
        need(sorted(delta) == sorted(want['modified']) and sorted(extra) == sorted(want['added']),
             'exact complete component changed and added function sets')
        need(not set(delta) & set(changed) and not set(extra) & set(added), 'no overlapping whole function edits')
        restored = raw
        for n, b in extra.items():
            need(restored.count(b) == 1, 'one full component addition')
            restored = restored.replace(b, b'', 1)
        for n, b in delta.items():
            need(restored.count(b) == 1, 'one full component replacement')
            restored = restored.replace(b, basis[n], 1)
        need(restored == basis_raw, 'complete individual component to parent inverse')
        changed.update(delta)
        added.update(extra)
        subjects.append(dict(component=kind, source=pin(raw), functions=len(current), basis_component=want['basis_component'], basis_source=pin(basis_raw),
                             modified={n: dict(original=pin(before[n]), replacement=pin(b)) for n, b in delta.items()},
                             added={n: pin(b) for n, b in extra.items()}, complete_parent_inverse=True))
    source = parent
    for n, b in changed.items():
        need(source.count(before[n]) == 1, 'one complete shared original body')
        source = source.replace(before[n], b, 1)
    suffix = b''.join(added.values())
    source += suffix
    restored = source[:-len(suffix)]
    for n, b in changed.items():
        need(restored.count(b) == 1, 'one complete unified replacement')
        restored = restored.replace(b, before[n], 1)
    need(restored == parent, 'whole unified source inverse')
    after = functions(source)
    need((len(after), len(changed), len(added)) == (profile['functions'], profile['modified_count'], profile['added_count']), 'whole joint population')
    need(all(after[n] == b for n, b in before.items() if n not in changed), 'all other original functions unchanged')
    need(all(after[n] == b for n, b in changed.items()) and all(after[n] == b for n, b in added.items()),
         'every complete reproduced component body retained')
    structural = module(ROOT / 'tools/current_runtime/common2764_bool_bitwise_v1/compose.py', 'unified_profiles_r124_structure')
    structure = structural.structural(parent, source)
    checker = module(ROOT / structural.CHECKER, 'unified_profiles_r124_ssa')
    for n, b in after.items():
        checker.check_function(n, b)
    parser_module = module(ROOT / 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py', 'unified_profiles_r124_parser')
    parsed = parser_module.parse_source(source)
    need(parsed['definitions'] == after and not parsed['imports'] and not parsed['exports'], 'whole strict production envelopes')
    calls = module(ROOT / 'tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py', 'unified_profiles_r124_calls')
    external = calls.check_calls({n: b.decode() for n, b in before.items()}, {n: b.decode() for n, b in after.items()})
    readonly = {}
    forbidden = (b'"function":"putw"', b'"function":"terror"', b'"function":"typed_store"',
                 b'"function":"so_put"', b'buffer.store(', b'buffer.store_bytes(', b'buffer.try_new(', b'owner.drop(')
    for root in ('f64mmad2806_leaf_base', 'ranknmmad3128_basic', 'f64mixed3118_chain_valid', 'f64elementary3112_input_valid'):
        names, ex = structural.closure(after, [root], set())
        need(not ex and all(not any(token in after[n] for token in forbidden) for n in names), 'full readonly admission closure ' + root)
        readonly[root] = names
    error_names, error_external = structural.closure(after, ['ranknmmad3128_admit'], set())
    need(not error_external and after['terror'] == before['terror'] and after['putw'] == before['putw'],
         'admission uses the complete original error-status writer')
    for n in error_names:
        if n == 'putw':
            continue
        need(not any(token in after[n] for token in forbidden[2:]), 'admission does not allocate or write tensor data')
        need(b'"function":"putw"' not in after[n] or n == 'terror', 'only unchanged terror writes the admission status word')
    for n in ('public_node', 'private_tensor', 'graph_parent_at', 'gradient_parent_count', 'sgd',
              'f64ad_step', 'f64ad_seed', 'f64ad_accumulate', 'bump_version', 'version_can_bump'):
        need(after[n] == before[n], 'whole general primitive unchanged: ' + n)
    need(pin(source) == profile['unified_source'], 'deterministic whole unified source pin')
    need(read(parent_path) == parent and read(HERE / 'inputs-lock.json') == lock_raw
         and read(HERE / 'component-lock.json') == policy_raw, 'all manifests and parent unchanged')
    for rel, expected in lock['files'].items():
        need(pin(read(ROOT / rel)) == expected, 'complete source input unchanged after joint validation')
    report = dict(schema='heptatorch.unified_profiles_r124.complete-source.r124.v1', status='PASS_COMPLETE_JOINT_SOURCE',
                  parent=PARENT, source=pin(source), functions=len(after), math_profile=args.math_profile, changed_original_functions=sorted(changed),
                  added_functions=sorted(added), unchanged_parent_functions=len(before)-len(changed), components=subjects,
                  whole_parent_inverse=True, all_complete_component_bodies_retained=True,
                  all_function_SSA_checked=True, strict_production_parser={k: parsed[k] for k in ('functions', 'blocks', 'instructions')},
                  structure=structure, exact_external_calls=external, readonly_admission_closures=readonly,
                  status_reporting_admission_closure=error_names, admission_writes_only_original_error_status=True,
                  inputs=lock, inputs_lock=pin(lock_raw), all_complete_inputs_unchanged=True,
                  native_executed=False, Torch_executed=False, previous_numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    (output / 'aggregate.hepta').write_bytes(source)
    save(output / 'source-admission.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'source', 'functions', 'unchanged_parent_functions')}), flush=True)


if __name__ == '__main__':
    main()
