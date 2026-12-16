#!/usr/bin/env python3
"""Repair four floating isfinite output layouts while retaining the entire parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT2544 = '7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e'
TARGETS = {
    'rankn_f32_classify_layout': ('rankn_isfinite_layout_previous_f32',
        'tools/current_runtime/rankn_float_classify_v1/added/rankn_f32_classify_layout.hepta',
        'c2cb470a9c832434d4d31b0d2a677d8ae4a55e8ebc176f026aca06d6ed653946'),
    'rankn_f64_classify_layout': ('rankn_isfinite_layout_previous_f64',
        'tools/current_runtime/rankn_float_classify_v1/added/rankn_f64_classify_layout.hepta',
        '0bb83e12e50800d1b74d8a148331ea3f8f7b8c79f5567db0663876cd73c0cc6d'),
    'rankn_half_classify_layout': ('rankn_isfinite_layout_previous_half',
        'tools/current_runtime/rankn_half_classify_v1/added/rankn_half_classify_layout.hepta',
        '64c8b6a4e6bb37e647cde321b7f867d1bd172d4fc8efda78b19fdaad0d35a217'),
}
FUNCTION = re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'ordinary source file: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         'complete stable source file: ' + str(path))
    need(expected is None or sha(raw) == expected, 'fixed complete source: ' + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode('ascii'): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)),
         'complete unique HIA function population')
    return result


def renamed(body, old, new):
    before, after = ('fn ' + old + '(').encode(), ('fn ' + new + '(').encode()
    need(body.count(before) == 1 and after not in body, 'one complete inherited function symbol')
    return body.replace(before, after, 1)


def wrapper(name, alias):
    return f'''fn {name}(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,strides:u64,action:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,left:u64,right:u64,rank:u64,shape:u64,strides:u64,action:u64)
  finite_action:u64 = const() {{"value":3}}
  absolute_comparison_action:u64 = const() {{"value":2}}
  finite:bool = compare.eq(action,finite_action)
  layout_action:u64 = select(finite,absolute_comparison_action,action)
  result:u64 = call(s,left,right,rank,shape,strides,layout_action) {{"function":"{alias}"}}
  ret(result)
end
'''.encode()


def components():
    lock_raw = read(HERE / 'source-lock.json')
    lock = json.loads(lock_raw)
    need(lock['schema'] == 'heptatorch.rankn-isfinite-layout.source-lock.v1'
         and lock['original_parent_sha256'] == PARENT2544, 'fixed source-lock identity')
    originals, aliases, wrappers, inputs = {}, {}, {}, {str(HERE / 'source-lock.json'): lock_raw}
    for name, (alias, relative, digest) in TARGETS.items():
        raw = read(ROOT / relative, digest)
        need(functions(raw) == {name: raw}, 'complete single historical layout function')
        originals[name] = raw
        aliases[name] = renamed(raw, name, alias)
        wrappers[name] = wrapper(name, alias)
        inputs[str(ROOT / relative)] = raw
    kernels = read(HERE / 'kernels.hepta', lock['kernels_sha256'])
    need(kernels == b''.join(wrappers.values()) + b''.join(aliases.values()),
         'only the three explicit wrappers and three exact old aliases')
    inputs[str(HERE / 'kernels.hepta')] = kernels
    return originals, aliases, wrappers, lock, inputs


def closure(bodies):
    pending, seen = list(TARGETS), set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        need(name in bodies, 'complete transitive layout dependency ' + name)
        seen.add(name)
        pending.extend(x.decode('ascii') for x in re.findall(rb'"function":"([^"]+)"', bodies[name]))
    return sorted(seen)


def inverse(source, expected_parent_sha256=PARENT2544):
    originals, aliases, wrappers, lock, unused_inputs = components()
    suffix = b''.join(aliases.values())
    need(source.endswith(suffix), 'three retained historical aliases are the exact complete suffix')
    parent = source[:-len(suffix)]
    after = functions(source)
    for name, (alias, unused_path, unused_sha) in TARGETS.items():
        need(after.get(name) == wrappers[name] and after.get(alias) == aliases[name],
             'complete unchanged wrapper and historical alias')
        need(parent.count(wrappers[name]) == 1, 'one complete wrapper inverse site')
        parent = parent.replace(wrappers[name], originals[name], 1)
    need(sha(parent) == expected_parent_sha256, 'entire original parent restores byte for byte')
    return parent


def compose(parent_path, expected_parent_sha256=PARENT2544):
    need(isinstance(expected_parent_sha256, str) and re.fullmatch(r'[0-9a-f]{64}', expected_parent_sha256),
         'explicit complete parent source SHA256')
    parent_path = Path(parent_path).resolve(strict=True)
    parent = read(parent_path, expected_parent_sha256)
    originals, aliases, wrappers, lock, inputs = components()
    before = functions(parent)
    dependencies = closure(before)
    need(set(dependencies) == set(lock['transitive_layout_dependencies']), 'complete exact layout dependency census')
    for name in dependencies:
        need(sha(before[name]) == lock['transitive_layout_dependencies'][name], 'whole pinned layout dependency ' + name)
    source = parent
    for name, (alias, unused_path, unused_sha) in TARGETS.items():
        need(before.get(name) == originals[name] and alias not in before, 'exact historical layout and unused alias')
        need(source.count(originals[name]) == 1, 'one complete original layout replacement')
        source = source.replace(originals[name], wrappers[name], 1)
    source += b''.join(aliases.values())
    after = functions(source)
    added = [target[0] for target in TARGETS.values()]
    need(set(after) == set(before) | set(added) and len(after) == len(before) + 3, 'exact three added retained aliases')
    changes = [name for name in before if after[name] != before[name]]
    need(set(changes) == set(TARGETS), 'only three classification layout entries change')
    need(inverse(source, expected_parent_sha256) == parent, 'complete original source inverse')
    inputs[str(parent_path)] = parent
    inputs[str(Path(__file__).resolve())] = read(Path(__file__).resolve())
    for path, raw in inputs.items():
        need(read(path) == raw, 'all physical composition inputs unchanged')
    report = dict(schema='heptatorch.rankn-isfinite-layout.source-admission.v1', status='PASS_COMPLETE_SOURCE_INVERSE',
        parent_source_sha256=sha(parent), source_sha256=sha(source), source_bytes=len(source),
        parent_functions=len(before), functions=len(after), added_functions=added, changed_parent_functions=changes,
        unchanged_parent_functions=len(before)-3, complete_parent_inverse=True, complete_historical_alias_inverses=True,
        exact_transitive_layout_dependencies=len(dependencies), affected_dtypes=[0,4,5,6],
        existing_opcodes=[173,174,179,180], affected_action=3, operation='isfinite',
        layout_action_mapping={'3':2}, numerical_value_and_fill_bodies_unchanged=True,
        original_admission_and_gradient_refusals_unchanged=True, all_dispatcher_bodies_unchanged=True,
        other_classification_actions_unchanged=True, new_opcodes=[],
        inputs={path:dict(bytes=len(raw),sha256=sha(raw)) for path,raw in sorted(inputs.items())},
        native_executed=False, runtime_qualified=False, torch_executed=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--expected-parent-sha256', default=PARENT2544)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, 'assertions enabled')
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key:value for key,value in report.items() if key!='inputs'}, sort_keys=True))


if __name__ == '__main__':
    main()
