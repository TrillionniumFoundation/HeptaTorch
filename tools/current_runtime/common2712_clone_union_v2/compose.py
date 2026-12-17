#!/usr/bin/env python3
"""Compose the guarded F64 clone entry into the entire fixed common2763 union."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = '5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026'
SOURCE = 'd5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d'
ALIAS = 'f64clone_dispatch_previous_command_argument'
PREVIOUS = 'tools/current_runtime/common2712_clone_union_v1/compose.py'
F64 = 'tools/current_runtime/f64_clone_autograd_v1/compose.py'
DISPATCH = 'tools/current_runtime/f64_clone_dispatch_v2/compose.py'
FUNCTION = re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), ('ordinary complete source', str(path)))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         ('stable complete source', str(path)))
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb'^fn ', raw, re.M)),
         'all complete unique HIA declarations')
    return result


def module(path, name):
    original = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == original, 'whole imported source unchanged')
    return value


def source_paths():
    lock = json.loads(read(HERE / 'source-lock.json'))
    return tuple(sorted({ROOT / name for name in lock['producer_files']} |
                        {HERE / name for name in ('compose.py', 'build.py', 'source-lock.json')}))


def combine(parent, previous, f64, standalone, lock):
    need(identity(parent) == lock['parent'] and lock['parent']['sha256'] == PARENT,
         'complete common2712 actual parent')
    need(identity(previous) == lock['previous_source'] and identity(f64) == lock['f64_parent']
         and identity(standalone) == lock['standalone_dispatch_source'],
         'all three entire independently generated intermediate sources')
    base, before = functions(parent), functions(previous)
    f64before, f64after = functions(f64), functions(standalone)
    need((len(base), len(before), len(f64before), len(f64after)) == (2712, 2763, 2724, 2725),
         'entire original and intermediate declaration populations')
    need(before['command_argument'] == f64before['command_argument'] == base['command_argument']
         and ALIAS not in before, 'identical whole old refusal body and unused retained alias')
    need(set(f64after) == set(f64before) | {ALIAS}
         and [n for n in f64before if f64before[n] != f64after[n]] == ['command_argument'],
         'standalone dispatch changes exactly one whole function and adds only its full old alias')
    changed, alias = f64after['command_argument'], f64after[ALIAS]
    need(previous.count(before['command_argument']) == 1 and previous.endswith(b'\n'),
         'single complete substitution and original ordered separators')
    source = previous.replace(before['command_argument'], changed, 1) + alias
    proof = validate(parent, previous, source, standalone, lock)
    return source, proof


def validate(parent, previous, source, standalone, lock):
    base, before, after, dispatch = map(functions, (parent, previous, source, standalone))
    need(identity(source) == lock['source'] and len(after) == 2764
         and set(after) == set(before) | {ALIAS}, 'entire final source identity and declaration set')
    need([n for n in before if before[n] != after[n]] == ['command_argument']
         and all(after[n] == dispatch[n] for n in ('command_argument', ALIAS)),
         'both complete guarded dispatch functions and every other whole union function preserved')
    alias = after[ALIAS]
    restored_body = alias.replace(('fn ' + ALIAS + '(').encode(), b'fn command_argument(', 1)
    need(restored_body == before['command_argument'] and source.endswith(alias),
         'complete old argument function retained under declaration-only alias')
    intermediate_inverse = source[:-len(alias)].replace(after['command_argument'], restored_body, 1)
    need(intermediate_inverse == previous, 'every complete intermediate2763 source byte recovered')
    replacements = {n: after[n] for n in base if after[n] != base[n]}
    additions = {n: b for n, b in after.items() if n not in base}
    need(len(replacements) == 24 and len(additions) == 52,
         'exact cumulative whole-function change set relative to the real2712 parent')
    suffix = b''.join(additions.values())
    need(source.endswith(suffix), 'all additions preserve their complete ordered suffix')
    inverse = source[:-len(suffix)]
    for name, body in reversed(list(replacements.items())):
        need(inverse.count(body) == 1, 'single whole cumulative inverse replacement')
        inverse = inverse.replace(body, base[name], 1)
    need(inverse == parent, 'every final source byte inverses directly to the actual2712 parent')
    return dict(complete_previous2763_inverse=True, complete_actual2712_parent_inverse=True,
                unchanged_previous_functions=2762, unchanged_actual_parent_functions=2688,
                whole_replacements={n: identity(b) for n, b in replacements.items()},
                ordered_additions={n: identity(b) for n, b in additions.items()},
                intermediate2763_is_source_only=True, intermediate2763_native_baseline_required=False)


def compose(parent_path, expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, 'the complete real2712 parent cannot be overridden')
    lock_raw = read(HERE / 'source-lock.json')
    lock = json.loads(lock_raw)
    need(lock['schema'] == 'heptatorch.common2712-clone-union.source-lock.v2'
         and lock['source']['sha256'] == SOURCE, 'explicit fixed complete final union lock')
    captured = {str(path): identity(read(path)) for path in source_paths()}
    need(identity(lock_raw) == captured[str(HERE / 'source-lock.json')], 'unchanged whole input lock')
    for name, pin in lock['producer_files'].items():
        need(captured[str(ROOT / name)] == pin, ('whole fixed producer', name))
    parent_path = Path(parent_path).resolve()
    parent = read(parent_path)
    need(identity(parent) == lock['parent'], 'whole common2712 source before composition')
    captured[str(parent_path)] = identity(parent)
    previous_module = module(ROOT / PREVIOUS, 'clone_union_v2_complete_previous_union')
    previous, previous_report = previous_module.compose(parent_path, PARENT)
    f64_module = module(ROOT / F64, 'clone_union_v2_complete_f64_predecessor')
    f64, f64_report = f64_module.compose(parent_path, PARENT)
    need(f64_report == previous_report['original_variant_reports'][2],
         'the actual complete repeated F64 proof equals its independently executed union proof')
    dispatch_module = module(ROOT / DISPATCH, 'clone_union_v2_complete_selected_dispatch')
    standalone, dispatch_report = dispatch_module.compose_bytes(f64, ROOT)
    source, proof = combine(parent, previous, f64, standalone, lock)
    for report in (previous_report, f64_report, dispatch_report):
        for path, pin in report['inputs'].items():
            pin = {key: pin[key] for key in ('bytes', 'sha256')}
            need(captured.setdefault(path, pin) == pin and identity(read(path)) == pin,
                 'every complete ancestor and dispatch producer has one stable identity')
    previous_lock = json.loads(read(ROOT / 'tools/current_runtime/common2712_clone_union_v1/source-lock.json'))
    structure = previous_module.structural(parent, source, previous_lock, captured)
    final_bodies, previous_bodies, standalone_bodies = map(functions, (source, previous, standalone))
    closure = f64_module.closure(final_bodies, ['command_argument', ALIAS])
    standalone_closure = dispatch_report['proof']['complete_dependency_closure']
    need(closure == lock['combined_dispatch_dependency_closure'],
         'every actual complete final dispatch transitive callee is pinned')
    need(set(standalone_closure) <= set(closure), 'every standalone dispatch dependency survives in the union')
    overlaps, introduced = {}, {}
    for name, pin in closure.items():
        need(pin == identity(final_bodies[name]), 'actual whole final dependency body')
        if name in standalone_closure:
            if pin != standalone_closure[name]:
                need(final_bodies[name] == previous_bodies[name],
                     'only an independently proved whole union body can differ from standalone dispatch')
                overlaps[name] = dict(standalone=standalone_closure[name], final=pin)
        else:
            need(name in previous_bodies and final_bodies[name] == previous_bodies[name],
                 'new closure members are exact already reviewed complete union bodies')
            introduced[name] = pin
    need(overlaps == lock['reviewed_dispatch_overlaps'] and introduced == lock['additional_union_dependencies'],
         'complete explicit dispatch overlap and added-dependency populations')
    controls = []
    corrupt = [
        ('remove-retained-old-refusal', source[:-len(final_bodies[ALIAS])]),
        ('change-selected-opcode', source.replace(dispatch_module.REPLACEMENT,
          dispatch_module.REPLACEMENT.replace(b'{"value":18}', b'{"value":19}', 1), 1)),
    ]
    for name, bad in corrupt:
        need(bad != source, 'actual corrupt final source')
        rebound = dict(lock, source=identity(bad))
        try:
            validate(parent, previous, bad, standalone, rebound)
        except (ValueError, KeyError) as exc:
            controls.append(dict(name=name, status='PASS_EXPECTED_REJECTION', error=str(exc)))
        else:
            raise ValueError('corrupt final source accepted: ' + name)
    need(all(identity(read(path)) == pin for path, pin in captured.items()),
         'all complete parent, source producers and original checkers unchanged after composition')
    return source, dict(schema='heptatorch.common2712-clone-union.source-admission.v2',
        status='PASS_COMPLETE_COMMON2764_SOURCE_INVERSES_AND_COMBINED_CLOSURES',
        parent=identity(parent), source=identity(source), functions=2764,
        final_union=proof, structure=structure, complete_previous_union_report=previous_report,
        complete_standalone_dispatch_report=dispatch_report,
        final_dispatch_dependency_closure=closure, reviewed_dispatch_overlaps=overlaps,
        additional_union_dependencies=introduced, final_source_corruption_controls=controls,
        inputs=captured, all_inputs_unchanged=True,
        native_executed=False, Torch_executed=False, variant_runtime_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('--parent', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    source, report = compose(a.parent)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / 'aggregate.hepta').write_bytes(source)
    (a.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'source', 'functions')}, sort_keys=True))


if __name__ == '__main__':
    main()
