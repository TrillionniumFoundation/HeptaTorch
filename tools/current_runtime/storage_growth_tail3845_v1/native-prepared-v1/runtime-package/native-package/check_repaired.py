#!/usr/bin/env python3
"""Apply the complete original grammar, ABI and SSA checks after partition repair."""
import argparse
import hashlib
import importlib.util
import json
import re
import sys
import stat
from pathlib import Path

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source', 'parent-source', 'projection-package', 'projection', 'repair', 'canonical', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'checked isolated source gate')
    P = module('cumprod_repaired_projection', args.projection_package / 'project.py')
    lock = P.check_package('b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974')
    D = module('cumprod_repaired_original_builder', args.projection_package / 'basis-build-portable.py')
    C = module('cumprod_repaired_original_grammar', args.projection_package / 'basis-source-checker.py')
    S = module('cumprod_repaired_original_ssa', args.projection_package / 'basis-ssa-slot-checker.py')
    J = module('cumprod_repaired_original_joint', args.projection_package / 'basis-joint-compose.py')
    policy = json.loads((args.projection_package / 'policy.json').read_bytes())
    inputs = {}
    def read(path):
        path = Path(path)
        raw = P.read(path)
        need(str(path) not in inputs or inputs[str(path)] == raw, 'complete stable source reread')
        inputs[str(path)] = raw
        return raw
    full = read(args.source)
    original = read(args.projection / 'original-project/aggregate.hepta')
    projected = read(args.projection / 'aggregate.hepta')
    need(pin(full) == {k: policy['source'][k] for k in ('bytes', 'sha256')}
         and pin(original) == {k: policy['original_projection'][k] for k in ('bytes', 'sha256')},
         'entire fixed source and original projection')
    projection_report = json.loads(read(args.projection / 'report.json'))
    need(projection_report['status'] == 'PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY',
         'complete original reachability and retained800 projection')
    proof = json.loads(read(args.repair / 'report.json'))
    need(proof['status'] == 'PASS_SOURCE_ONLY_31_UNITS_AND_ALL_ORIGINAL_SOURCE_GATES'
         and proof['source'] == pin(projected) and proof['whole_original_unit_inverse_two_stages']
         and proof['all_function_bytes_and_aggregate_unchanged'], 'whole two-stage original partition inverses')
    partition = args.repair / 'partition'
    need(read(partition / 'runtime.hepta') == projected, 'entire actual compiler source unchanged')
    manifest = json.loads(read(partition / 'manifest.json'))
    need(len(manifest['units']) == policy['budgets']['units'] == 31, 'original exact31 unit boundary')
    math = {name: J.checked_math(raw, D, C, S) for name, raw in
            [('full3845', full), ('original3639', original), ('retained3641', projected)]}
    need([math[n]['functions'] for n in ('full3845', 'original3639', 'retained3641')] == [3845, 3639, 3641],
         'all complete function populations')
    for row in math.values():
        need(row['highest_ssa_slot'] <= policy['budgets']['highest_ssa_slot'] == 2047, 'unchanged full SSA bound')
    _, _, checked = D.check_sources(manifest, partition, lambda p, expected=None: read(p))
    units, external = [], 0
    for row in manifest['units']:
        raw = read(partition / row['path'])
        need(pin(raw)['sha256'] == row['sha256'], 'each complete compiler unit')
        parsed = D.parse_source(raw, unit=True)
        for name, body in parsed['definitions'].items():
            C.check_function(name, body)
        slots = S.inspect_source(raw, D, unit=True)
        highest = max(item['highest_ssa_slot'] for item in slots)
        need(highest <= 2047 and parsed['instructions'] <= 7000, 'original SSA and conservative instructions')
        calls = re.findall(rb' = call\([^)]*\) \{"function":"(\w+)"\}', raw)
        need(len(calls) == raw.count(b' = call('), 'every actual call site')
        outside = sum(name.decode() in parsed['imports'] for name in calls)
        external += outside
        units.append(dict(name=row['name'], source=pin(raw), highest_ssa_slot=highest,
                          functions=parsed['functions'], instructions=parsed['instructions'],
                          external_calls=outside, signatures=len(parsed['signatures'])))
    need(external == proof['external_calls'] == 30961 and external <= policy['budgets']['global_external_calls'] == 32768,
         'all actual external calls below unchanged capacity')
    canonical = D.parse_source(read(args.canonical))['definitions']
    actual = D.parse_source(projected)['definitions']
    parent_raw = read(args.parent_source)
    need(pin(parent_raw) == dict(bytes=12608599, sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb'),
         'complete fixed current3844 parent')
    parent = D.parse_source(parent_raw)['definitions']
    need(len(canonical) == 800 and set(canonical) <= set(actual), 'all original800 selected definitions present')
    delta_root = Path(__file__).resolve().parent.parent / 'source-package'
    delta_index_raw = read(delta_root / 'source-index.json')
    need(pin(delta_index_raw) == dict(bytes=1463, sha256='db2ed8f46450873ea0c983a8cfc7f469bb570451ee9a430e6e654db1363beae9'),
         'complete frozen3845 source delta package')
    delta_index = json.loads(delta_index_raw)['files']
    need(len(delta_index) == 10 and {p.relative_to(delta_root).as_posix() for p in delta_root.rglob('*') if p.is_file()}
         == set(delta_index) | {'source-index.json'}, 'all eleven frozen delta source files')
    for name, want in delta_index.items():
        path = delta_root / name
        need(not path.is_symlink() and path.lstat().st_nlink == 1 and stat.S_IMODE(path.lstat().st_mode) == 0o644
             and pin(read(path)) == want, 'whole exact-mode source delta member')
    A = module('storagegrowth3845_complete_delta', delta_root / 'derive.py')
    recomposed, original_functions, successor_functions = A.derive(parent_raw)
    need(recomposed == full and A.TARGET == 'storage_capacity' and A.HELPER == 'storagegrowth3845_increment',
         'whole current source equals complete one-function parent successor')
    need(all(actual[name] == parent[name] for name in canonical if name != A.TARGET),
         'all799 other selected800 current parent bodies unchanged')
    need(A.TARGET in canonical and actual[A.TARGET] == successor_functions[A.TARGET]
         and parent[A.TARGET] == original_functions[A.TARGET], 'one selected800 body explicitly bound to full inverse')
    historical_differences = [name for name in canonical if canonical[name] != parent[name]]
    need(J.AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'original pure-source audit')
    need(all(P.read(Path(path)) == raw for path, raw in inputs.items())
         and P.check_package('b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974') == lock,
         'all complete source inputs unchanged')
    report = dict(status='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_AFTER_31_UNIT_REPAIR', source=pin(full),
                  projected=pin(projected), units=units, unit_count=31, external_calls=external,
                  whole_source_checks=math, original_source_check=checked, original_limits=D.LIMITS,
                  source_lock=lock, whole_current_parent_selected800_unchanged=False,
                  selected800_changed_functions=[A.TARGET], selected800_changed_body_whole_inverse=True,
                  complete3844_parent_inverse=True, unchanged_other_parent_functions=3843,
                  original800_selection_preserved=True, historical_parent_body_differences=historical_differences,
                  inputs={p: pin(b) for p, b in inputs.items()}, original32_failure_preserved=True,
                  compiler_executed=False, native_executed=False, numeric_qualification_granted=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status=report['status'], unit_count=31, external_calls=external), sort_keys=True))

if __name__ == '__main__':
    main()
