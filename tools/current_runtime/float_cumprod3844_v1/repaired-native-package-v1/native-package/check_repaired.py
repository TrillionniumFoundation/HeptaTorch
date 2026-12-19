#!/usr/bin/env python3
"""Apply the complete original grammar, ABI and SSA checks after partition repair."""
import argparse
import hashlib
import importlib.util
import json
import re
import sys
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
    lock = P.check_package('f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d')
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
            [('full3844', full), ('original3638', original), ('retained3640', projected)]}
    need([math[n]['functions'] for n in ('full3844', 'original3638', 'retained3640')] == [3844, 3638, 3640],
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
    need(external == proof['external_calls'] == 30931 and external <= policy['budgets']['global_external_calls'] == 32768,
         'all actual external calls below unchanged capacity')
    canonical = D.parse_source(read(args.canonical))['definitions']
    actual = D.parse_source(projected)['definitions']
    parent_raw = read(args.parent_source)
    need(pin(parent_raw) == dict(bytes=12592828, sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1'),
         'complete fixed current3840 parent')
    parent = D.parse_source(parent_raw)['definitions']
    need(len(canonical) == 800 and set(canonical) <= set(actual), 'all original800 selected definitions present')
    need(all(actual[name] == parent[name] for name in canonical),
         'every selected800 complete current parent body unchanged by cumprod')
    historical_differences = [name for name in canonical if canonical[name] != parent[name]]
    need(J.AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'original pure-source audit')
    need(all(P.read(Path(path)) == raw for path, raw in inputs.items())
         and P.check_package('f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d') == lock,
         'all complete source inputs unchanged')
    report = dict(status='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_AFTER_31_UNIT_REPAIR', source=pin(full),
                  projected=pin(projected), units=units, unit_count=31, external_calls=external,
                  whole_source_checks=math, original_source_check=checked, original_limits=D.LIMITS,
                  source_lock=lock, whole_current_parent_selected800_unchanged=True,
                  original800_selection_preserved=True, historical_parent_body_differences=historical_differences,
                  inputs={p: pin(b) for p, b in inputs.items()}, original32_failure_preserved=True,
                  compiler_executed=False, native_executed=False, numeric_qualification_granted=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status=report['status'], unit_count=31, external_calls=external), sort_keys=True))

if __name__ == '__main__':
    main()
