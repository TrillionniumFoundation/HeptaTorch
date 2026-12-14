#!/usr/bin/env python3
"""Compose direct HIA typed rank-N fill over the exact shape-views1498 core."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = '7213ed7333b395dbe0eb6ee52214bb535cc5823ae95435423b4d632e27f05699'
PARENT_COMPOSER = '8d854210f13dd6bfbc04fe1d0f1cd1d41266df7e06a04d44c74d28cdf3050c32'
ADDED = tuple('rankn_fill_' + name for name in (
    'previous_command', 'emit_response', 'command', 'word_valid', 'visit', 'tensor'))
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)

def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'regular complete source: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size, 'stable source: ' + str(path))
    need(expected is None or sha(raw) == expected, 'exact source: ' + str(path))
    return raw

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {match[1].decode('ascii'): match[0] for match in matches}
    need(len(found) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)), 'complete unique HIA population')
    return found

def need(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def compose(parent_path=None):
    builder = HERE.parent / 'rankn_shape_views_v1/compose.py'
    parent_builder = read(builder, PARENT_COMPOSER)
    need(sha(parent_builder) == PARENT_COMPOSER, 'exact complete parent composer')
    spec = importlib.util.spec_from_file_location('shape_views_parent1498', builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parent, prior = module.compose()
    need(sha(parent) == PARENT_SOURCE and prior['functions'] == 1498
         and prior['complete_parent_inverse'] is True, 'complete frozen shape-views1498 parent')
    captured = {builder.resolve(): parent_builder}
    def capture(path):
        path = path.resolve()
        raw = read(path)
        captured[path] = raw
        return raw
    if parent_path is not None:
        need(capture(parent_path) == parent, 'entire supplied parent source')
    old = functions(parent)
    need(not any(b'{"value":163}' in body for name, body in old.items() if 'command' in name), 'opcode163 unassigned in complete parent commands')
    before, after = [capture(HERE / name / 'command.hepta') for name in ('before', 'after')]
    for folder in ('before', 'after'):
        need({p.name for p in (HERE / folder).iterdir()} == {'command.hepta'}, 'one complete changed dispatcher')
    need(before == old['command'] and parent.count(before) == 1, 'original dispatcher is exact sole parent body')
    expected = before.replace(b'{"value":161}', b'{"value":163}', 1)
    expected = expected.replace(b'"rankn_shape_views_command"', b'"rankn_fill_command"')
    expected = expected.replace(b'"rankn_shape_views_previous_command"', b'"rankn_fill_previous_command"')
    need(after == expected, 'only new outer opcode and exact dispatch targets')
    need({p.name for p in (HERE / 'added').iterdir()} == {name + '.hepta' for name in ADDED},
         'complete declared added HIA inventory')
    added = {name: capture(HERE / 'added' / (name + '.hepta')) for name in ADDED}
    need(not set(ADDED).intersection(old), 'new HIA names are disjoint from the full parent')
    for name, raw in added.items():
        need(list(functions(raw)) == [name], 'one complete declared HIA function')
        results = re.findall(rb'^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =', raw, re.M)
        need(len(results) == len(set(results)), 'unique SSA definitions in ' + name)
    need(added['rankn_fill_previous_command'] == before.replace(
        b'fn command(', b'fn rankn_fill_previous_command(', 1), 'entire prior dispatcher preserved')
    response = old['rankn_shape_views_emit_response'].replace(
        b'fn rankn_shape_views_emit_response(', b'fn rankn_fill_emit_response(', 1)
    need(added['rankn_fill_emit_response'] == response.replace(b'{"value":161}', b'{"value":163}'),
         'complete original response semantics with only opcode changed')
    tail = b''.join(added[name] for name in ADDED)
    candidate = parent.replace(before, after, 1) + tail
    current = functions(candidate)
    need(len(current) == 1504 and set(current) - set(old) == set(ADDED), 'exact complete candidate population')
    changed = [name for name in old if old[name] != current[name]]
    need(changed == ['command'], 'all other 1497 complete parent functions are byte-identical')
    inverse = candidate[:-len(tail)]
    need(inverse.count(after) == 1 and inverse.replace(after, before, 1) == parent,
         'complete byte-for-byte inverse to all 1498 parent functions')
    inherited = dict(prior['parent_inputs'])
    inherited.update(prior['inputs'])
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, 'direct source stable after composition')
    for path, identity in inherited.items():
        read(Path(path), identity['sha256'])
    report = dict(schema='heptatorch.rankn-fill.source-admission.v1',
                  status='PASS_COMPLETE_SOURCE_INVERSE', source_sha256=sha(candidate),
                  source_bytes=len(candidate), functions=len(current), parent_functions=1498,
                  parent_source_sha256=PARENT_SOURCE, parent_composer_sha256=PARENT_COMPOSER,
                  complete_parent_inverse=True, changed_parent_functions=changed,
                  unchanged_parent_functions=1497, added_functions=list(ADDED), opcode=163,
                  protocol_version=1, input_dtypes=[0, 1, 2, 4, 5, 6], maximum_rank=64,
                  scalar_input='raw destination-dtype word', scalar_conversion_supported=False,
                  gradients_supported=False, direct_rankn_fill_api=True,
                  returns_original_public_handle=True, new_tensor_created=False, allocates=False,
                  preflight_all_addresses_before_first_store=True,
                  shared_version_bumps_once_including_empty=True, default_runtime_changed=False,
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
