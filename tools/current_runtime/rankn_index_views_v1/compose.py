#!/usr/bin/env python3
"""Compose explicit HIA select/narrow/slice views over the exact views1477 core."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = '6ca6dac2d4faf1a5c9728aff19d7f3158f5368608dad188be9014e1b146491ac'
PARENT_COMPOSER = 'f224e40a84072b1bc36953a8e04f4e9a9f88b757c2d1377b2bd908b01cd1f376'
ADDED = tuple('rankn_index_views_' + name for name in (
    'previous_command', 'emit_response', 'clamp', 'select', 'narrow', 'slice',
    'tensor', 'fill', 'make', 'finish', 'command'))

def need(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def compose(parent_path=None):
    builder = HERE.parent / 'rankn_views_v1/compose.py'
    parent_builder = builder.read_bytes()
    need(sha(parent_builder) == PARENT_COMPOSER, 'exact complete parent composer')
    spec = importlib.util.spec_from_file_location('index_views_parent1477', builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior['functions'] == 1477
         and prior['complete_parent_inverse'] is True, 'complete frozen views1477 parent')
    captured = {builder.resolve(): parent_builder}
    def capture(path):
        path = path.resolve()
        raw = module.read(path)
        captured[path] = raw
        return raw
    if parent_path is not None:
        need(capture(parent_path) == parent, 'entire supplied parent source')
    old = module.functions(parent)
    before, after = [capture(HERE / name / 'command.hepta') for name in ('before', 'after')]
    for folder in ('before', 'after'):
        need({p.name for p in (HERE / folder).iterdir()} == {'command.hepta'}, 'one complete changed dispatcher')
    need(before == old['command'] and parent.count(before) == 1, 'original dispatcher is exact sole parent body')
    expected = before.replace(b'{"value":159}', b'{"value":160}', 1)
    expected = expected.replace(b'"rankn_views_command"', b'"rankn_index_views_command"')
    expected = expected.replace(b'"rankn_views_previous_command"', b'"rankn_index_views_previous_command"')
    need(after == expected, 'only new outer opcode and exact dispatch targets')
    need({p.name for p in (HERE / 'added').iterdir()} == {name + '.hepta' for name in ADDED},
         'complete declared added HIA inventory')
    added = {name: capture(HERE / 'added' / (name + '.hepta')) for name in ADDED}
    need(not set(ADDED).intersection(old), 'new HIA names are disjoint from the full parent')
    for name, raw in added.items():
        need(list(module.functions(raw)) == [name], 'one complete declared HIA function')
        results = re.findall(rb'^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =', raw, re.M)
        need(len(results) == len(set(results)), 'unique SSA definitions in ' + name)
    need(added['rankn_index_views_previous_command'] == before.replace(
        b'fn command(', b'fn rankn_index_views_previous_command(', 1), 'entire prior dispatcher preserved')
    response = old['rankn_views_emit_response'].replace(
        b'fn rankn_views_emit_response(', b'fn rankn_index_views_emit_response(', 1)
    need(added['rankn_index_views_emit_response'] == response.replace(b'{"value":159}', b'{"value":160}'),
         'complete original response semantics with only opcode changed')
    tail = b''.join(added[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = module.functions(candidate)
    need(len(current) == 1488 and set(current) - set(old) == set(ADDED), 'exact complete candidate population')
    changed = [name for name in old if old[name] != current[name]]
    need(changed == ['command'], 'all other 1476 complete parent functions are byte-identical')
    inverse = candidate[:-len(tail)]
    need(inverse.count(after) == 1 and inverse.replace(after, before, 1) == parent,
         'complete byte-for-byte inverse to all 1477 parent functions')
    inherited = dict(prior['parent_inputs'])
    inherited.update(prior['inputs'])
    for path, raw in captured.items():
        need(module.read(path, sha(raw)) == raw, 'direct source stable after composition')
    for path, identity in inherited.items():
        module.read(Path(path), identity['sha256'])
    report = dict(schema='heptatorch.rankn-index-views.source-admission.v1',
                  status='PASS_COMPLETE_SOURCE_INVERSE', source_sha256=sha(candidate),
                  source_bytes=len(candidate), functions=len(current), parent_functions=1477,
                  parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
                  complete_parent_inverse=True, changed_parent_functions=changed,
                  unchanged_parent_functions=1476, added_functions=list(ADDED), opcode=160,
                  protocol_version=1, actions={'1': 'select.int', '2': 'narrow', '3': 'slice.Tensor'},
                  input_dtypes=[0, 1, 2, 4, 5, 6], maximum_rank=64, gradients_supported=False,
                  result_is_view=True, base_semantics='retained original root with incarnation',
                  bounded_geometry_inherited=True, wrapped_stride_checked_nonnegative=True,
                  signed_slice_length_overflow_rejected=True,
                  checked_exact_byte_offset_representation=True, default_runtime_changed=False,
                  native_executed=False, full_pytorch_rewrite_complete=False,
                  inputs={str(p): dict(bytes=len(raw), sha256=sha(raw)) for p, raw in captured.items()},
                  parent_inputs=inherited)
    return candidate, report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path)
    parser.add_argument('--candidate', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, 'run without Python optimization')
    candidate, report = compose(args.parent)
    if args.candidate is not None:
        need(args.candidate.read_bytes() == candidate, 'complete supplied candidate')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(candidate)
    (args.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k not in ('inputs', 'parent_inputs')}, sort_keys=True))

if __name__ == '__main__':
    main()
