#!/usr/bin/env python3
"""Compose the complete3211 predecessor, formal3219 fill bridge and exact3207 partial delta."""
import argparse
import hashlib
import importlib.util
import json
import os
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
         'actual isolated unoptimized ordered source producer')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent', type=Path)
    parser.add_argument('--math-profile', choices=('baseline', 'avx2_ha'), default='baseline')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o022)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    lock_raw = read(HERE / 'inputs-lock.json')
    lock = json.loads(lock_raw)
    for rel, expected in lock['files'].items():
        need(not Path(rel).is_absolute() and '..' not in Path(rel).parts, 'contained whole source dependency')
        need(pin(read(ROOT / rel)) == expected, 'complete locked source ' + rel)
    policy_raw = read(HERE / 'component-lock.json')
    policy = json.loads(policy_raw)
    profile = policy['profiles'][args.math_profile]
    controller_inverse = json.loads(read(HERE / 'controller-inverse.json'))
    original_build = read(HERE / 'basis-r124-build.py')
    derived_build = read(HERE / 'build.py')
    need(pin(original_build) == controller_inverse['original'] and
         pin(derived_build) == controller_inverse['derived'], 'entire paired build controller pins')
    restored_build = derived_build.decode()
    for edit in reversed(controller_inverse['edits']):
        need(restored_build.count(edit['after']) == edit['count'], 'whole build controller inverse multiplicity')
        restored_build = restored_build.replace(edit['after'], edit['before'])
    need(restored_build.encode() == original_build, 'entire original paired cold controller inverse')
    base_dir = ROOT / 'tools/current_runtime/unified_profiles_r124_v1'
    base_lock_raw = read(base_dir / 'inputs-lock.json')
    base_lock = json.loads(base_lock_raw)
    need(pin(base_lock_raw) == policy['original614_inputs_lock'] and len(base_lock['files']) == 614,
         'whole original614 input inventory')
    need(all(lock['files'].get(n) == v for n, v in base_lock['files'].items()),
         'all original614 byte pins preserved without substitutions')
    need(profile['components'] == ['baseline3211', 'fill3219', 'partial3207'] +
         (['tanh3136'] if args.math_profile == 'avx2_ha' else []), 'explicit ordered math profile')
    process = module(HERE / 'process.py', 'unified_r126_original_process')
    need(pin(read(HERE / 'process.py')) == dict(bytes=9586,
         sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
         'entire original exact-PID supervisor')
    stages = []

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
                 'complete actual source process streams')
        need(receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
             and not any(receipt.get(k) for k in ('timed_out', 'execution_error', 'forced_cleanup',
                 'cleanup_errors', 'terminated_process_groups', 'running_descendants_after_cleanup')),
             'source phase failed; entire original logs retained: ' + label)
        stages.append(dict(stage=label, terminal=receipt))
        print(json.dumps(dict(phase=label, exit_code=0)), flush=True)

    base_out = output / 'baseline3211'
    base_args = ['--math-profile', 'baseline', '--output', base_out]
    if args.parent:
        base_args += ['--parent', args.parent.absolute()]
    run('original-baseline3211', base_dir / 'compose.py', base_args)
    parent_path = args.parent.absolute() if args.parent else base_out / 'canonical3128/aggregate.hepta'
    parent = read(parent_path)
    need(pin(parent) == PARENT, 'whole exact canonical3128 source')
    before = functions(parent)
    need(len(before) == 3128, 'all complete canonical3128 functions')
    base_raw = read(base_out / 'aggregate.hepta')
    base_report_raw = read(base_out / 'source-admission.json')
    base_report = json.loads(base_report_raw)
    need(pin(base_raw) == policy['baseline3211'] and
         base_report['status'] == 'PASS_COMPLETE_JOINT_SOURCE' and
         base_report['source'] == policy['baseline3211'] and
         base_report['functions'] == 3211 and base_report['math_profile'] == 'baseline' and
         base_report['whole_parent_inverse'] and base_report['all_complete_component_bodies_retained'],
         'actual complete original baseline source admission')
    base = functions(base_raw)
    components = output / 'components'
    run('formal-fill3219', ROOT / 'tools/current_runtime/f64_rankn_fill3219_v2/compose.py',
        ['--parent', base_out / 'aggregate.hepta', '--output', components / 'fill3219'])
    run('exact-partial3207', ROOT / 'tools/current_runtime/rankn_partial3207_v1/compose.py',
        ['--parent', base_out / 'components/rankn/aggregate.hepta', '--output', components / 'partial3207'])
    if args.math_profile == 'avx2_ha':
        run('explicit-tanh3136', ROOT / 'tools/current_runtime/f64_tanh_avx2_ha3136_v2/compose.py',
            ['--parent', base_out / 'components/clone/aggregate.hepta', '--output', components / 'tanh3136'])

    source = base_raw
    subjects, inverses, replaced_names, added_names = [], [], set(), set()
    for kind in profile['components'][1:]:
        want = policy['components'][kind]
        basis_path = base_out / want['basis_relative']
        basis_raw = read(basis_path)
        raw = read(components / kind / 'aggregate.hepta')
        need(pin(basis_raw) == want['basis_source'] and pin(raw) == want['source'],
             'entire fixed component and formal predecessor: ' + kind)
        basis, current = functions(basis_raw), functions(raw)
        need(len(current) == want['functions'] and set(basis) <= set(current),
             'exact whole component census')
        changed = {n: b for n, b in current.items() if n in basis and b != basis[n]}
        added = {n: b for n, b in current.items() if n not in basis}
        need(sorted(changed) == sorted(want['modified']) and sorted(added) == sorted(want['added']),
             'exact complete changed and added function sets: ' + kind)
        restored = raw
        for n, b in added.items():
            need(restored.count(b) == 1, 'unique full component addition')
            restored = restored.replace(b, b'', 1)
        for n, b in changed.items():
            need(restored.count(b) == 1, 'unique full component replacement')
            restored = restored.replace(b, basis[n], 1)
        need(restored == basis_raw, 'entire component to formal predecessor inverse')

        prior, prior_functions = source, functions(source)
        need(all(prior_functions.get(n) == basis[n] for n in changed),
             'all grafted replacements start from their exact complete formal bodies')
        need(not set(added) & set(prior_functions) and not set(changed) & replaced_names,
             'new component namespace and no undeclared overlap between later layers')
        for n, b in changed.items():
            need(source.count(basis[n]) == 1, 'unique complete graft predecessor')
            source = source.replace(basis[n], b, 1)
        suffix = b''.join(added.values())
        need(bool(suffix), 'explicit nonempty complete additive suffix')
        source += suffix
        undone = source[:-len(suffix)]
        for n, b in reversed(list(changed.items())):
            need(undone.count(b) == 1, 'unique complete sequential inverse body')
            undone = undone.replace(b, basis[n], 1)
        need(undone == prior, 'complete sequential graft inverse')
        after_stage = functions(source)
        need(all(after_stage[n] == b for n, b in prior_functions.items() if n not in changed) and
             all(after_stage[n] == b for n, b in changed.items()) and
             all(after_stage[n] == b for n, b in added.items()), 'every complete unrelated or applied body retained')
        if kind == 'fill3219':
            need(source == raw, 'formal3219 bridge is the first exact sequential output')
            alias = 'f64ranknfill3219_previous_u1524_rankn_fill_admit'
            need(after_stage[alias].replace(('fn ' + alias + '(').encode(),
                 b'fn u1524_rankn_fill_admit(', 1) == base['u1524_rankn_fill_admit'],
                 'entire earlier3132 fill admission retained by the formal3219 fallback')
        replaced_names.update(changed)
        added_names.update(added)
        inverses.append((prior, changed, added, suffix))
        subjects.append(dict(component=kind, formal_parent=pin(basis_raw), component_source=pin(raw),
            incoming_source=pin(prior), outgoing_source=pin(source), whole_component_inverse=True,
            whole_sequential_inverse=True,
            modified={n: dict(before=pin(basis[n]), after=pin(b)) for n, b in changed.items()},
            added={n: pin(b) for n, b in added.items()}, appended_order=list(added)))

    after = functions(source)
    undo = source
    for prior, changed, added, suffix in reversed(inverses):
        need(undo.endswith(suffix), 'entire ordered suffix retained')
        undo = undo[:-len(suffix)]
        for n, b in reversed(list(changed.items())):
            need(undo.count(b) == 1, 'one complete final reverse replacement')
            undo = undo.replace(b, functions(prior)[n], 1)
        need(undo == prior, 'entire combined source returns through every predecessor')
    need(undo == base_raw, 'entire ordered source returns to original3211')
    canonical_changed = {n: b for n, b in after.items() if n in before and b != before[n]}
    canonical_added = {n: b for n, b in after.items() if n not in before}
    canonical_inverse = source
    for n, b in canonical_added.items():
        need(canonical_inverse.count(b) == 1, 'one whole new canonical addition')
        canonical_inverse = canonical_inverse.replace(b, b'', 1)
    for n, b in canonical_changed.items():
        need(canonical_inverse.count(b) == 1, 'one whole final canonical replacement')
        canonical_inverse = canonical_inverse.replace(b, before[n], 1)
    need(canonical_inverse == parent, 'entire final source to canonical3128 inverse')
    need((len(after), len(canonical_changed), len(canonical_added)) ==
         (profile['functions'], profile['modified_count'], profile['added_count']),
         'calculated complete canonical function populations')
    need(len(source) == profile['source_bytes'], 'complete source length from the pinned ordered deltas')
    need(all(after[n] == b for n, b in before.items() if n not in canonical_changed),
         'every other complete canonical function unchanged')
    need(all(after[n] == b for n, b in base.items() if n not in replaced_names),
         'every earlier complete3211 body retained except the explicit ordered replacements')
    for n in ('public_node', 'private_tensor', 'graph_parent_at', 'gradient_parent_count', 'sgd',
              'f64ad_step', 'f64ad_seed', 'f64ad_accumulate', 'bump_version', 'version_can_bump'):
        need(after[n] == before[n], 'whole canonical general primitive unchanged: ' + n)
    for n in ('ranknmmad3128_input', 'ranknmmad3128_selected', 'ranknmmad3128_node',
              'ranknmmad3128_backward', 'ranknmmad3128_contribution', 'backward_command',
              'u1524_rankn_fill_tensor', 'u1524_rankn_fill_address', 'u1524_rankn_fill_command',
              'release_backward_saved', 'graph_collect_since', 'tensor_row_release', 'so_audit'):
        need(after[n] == base[n], 'whole prior graph, fill mutation or audit body unchanged: ' + n)

    structural = module(ROOT / 'tools/current_runtime/common2764_bool_bitwise_v1/compose.py', 'unified_r126_structure')
    structure = structural.structural(parent, source)
    checker = module(ROOT / structural.CHECKER, 'unified_r126_ssa')
    for n, b in after.items():
        checker.check_function(n, b)
    parse = module(ROOT / 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py', 'unified_r126_parser')
    parsed = parse.parse_source(source)
    need(parsed['definitions'] == after and not parsed['imports'] and not parsed['exports'],
         'whole strict production envelopes')
    calls = module(ROOT / 'tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py', 'unified_r126_calls')
    external = calls.check_calls({n: b.decode() for n, b in before.items()}, {n: b.decode() for n, b in after.items()})
    readonly = {}
    forbidden = (b'"function":"putw"', b'"function":"terror"', b'"function":"typed_store"',
                 b'"function":"so_put"', b'buffer.store(', b'buffer.store_bytes(', b'buffer.try_new(', b'owner.drop(')
    for root in ('f64mmad2806_leaf_base', 'ranknmmad3128_basic', 'f64mixed3118_chain_valid',
                 'f64elementary3112_input_valid', 'f64ranknfill3219_candidate'):
        names, ex = structural.closure(after, [root], set())
        need(not ex and all(not any(token in after[n] for token in forbidden) for n in names),
             'entire readonly admission closure: ' + root)
        readonly[root] = names
    error_names, error_external = structural.closure(after, ['ranknmmad3128_admit'], set())
    need(not error_external and after['terror'] == before['terror'] and after['putw'] == before['putw'],
         'complete original admission status writer')
    for n in error_names:
        if n == 'putw':
            continue
        need(not any(token in after[n] for token in forbidden[2:]), 'no admission allocation or tensor-data writes')
        need(b'"function":"putw"' not in after[n] or n == 'terror', 'only unchanged terror publishes admission status')
    frozen = profile.get('unified_source')
    if frozen is not None:
        need(pin(source) == frozen, 'actual frozen complete unified source SHA256')
    need(read(parent_path) == parent and read(HERE / 'inputs-lock.json') == lock_raw and
         read(HERE / 'component-lock.json') == policy_raw and read(base_dir / 'inputs-lock.json') == base_lock_raw,
         'all complete parents and manifests unchanged')
    for rel, expected in lock['files'].items():
        need(pin(read(ROOT / rel)) == expected, 'every complete source input unchanged after composition')
    report = dict(schema='heptatorch.unified_profiles_r126.complete-source.v1',
        status='PASS_COMPLETE_JOINT_SOURCE' if frozen is not None else 'PASS_COMPLETE_SOURCE_DERIVATION_NOT_FROZEN',
        parent=PARENT, source=pin(source), functions=len(after), math_profile=args.math_profile,
        changed_original_functions=sorted(canonical_changed), added_functions=sorted(canonical_added),
        unchanged_parent_functions=len(before)-len(canonical_changed), original614_inputs_preserved=True,
        original614_inputs_lock=pin(base_lock_raw), original3211_admission=pin(base_report_raw),
        sequential_components=subjects, processes=stages,
        explicit_fill_admit_layering=['canonical3128', 'elementary-fill3132', 'rankn-fill3219'],
        complete3132_fill_fallback_retained=True, whole_parent_inverse=True,
        whole_sequential_inverse=True, all_complete_component_deltas_retained=True,
        all_function_SSA_checked=True, structure=structure, exact_external_calls=external,
        strict_production_parser={k: parsed[k] for k in ('functions', 'blocks', 'instructions')},
        readonly_admission_closures=readonly, status_reporting_admission_closure=error_names,
        inputs=lock, inputs_lock=pin(lock_raw), all_complete_inputs_unchanged=True,
        physical_metadata_checks_preserved=True, new_output_umask=0o022,
        original_paired_build_controller_inverse=True, frozen_source_pin_asserted=frozen is not None,
        native_executed=False, Torch_executed=False, previous_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    (output / 'aggregate.hepta').write_bytes(source)
    save(output / 'source-admission.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'source', 'functions', 'unchanged_parent_functions')}), flush=True)


if __name__ == '__main__':
    main()
