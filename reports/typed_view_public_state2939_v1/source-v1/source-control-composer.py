#!/usr/bin/env python3
"""Extend typed public-state validation without replacing its old domain."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = '99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'
PARENT_BYTES = 9716085
KERNEL_SHA256 = '04008420035ab832c6f46a37a2c3bb6c1ccfffcd752d09299d4d03d9fb074362'
SOURCE_SHA256 = '5793b80c992bdceee8b6d0f5d990ad2d94de081a2e15d3bea9a6204f74e86c99'
SOURCE_BYTES = 9720583
CHECKER_SHA256 = '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
OLD_SHA256 = 'e8eca39281b7b8823ff203dab599607cbcaf24f76a02587bea6413d983f8b60f'
TARGET = 'u1542_rankn_adview_public_state_valid'
ALIAS = 'typedviewrefs2937_previous_public_state_valid'
HELPER = 'typedviewrefs2937_public_state'
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink()
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    assert identity(before) == identity(after) and len(raw) == before.st_size
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode('ascii'): m[0] for m in matches}
    assert len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M))
    return result


def compose(parent_path, kernel_path, checker_path):
    paths = [Path(parent_path), Path(kernel_path), Path(checker_path), Path(__file__)]
    snapshots = [read(p) for p in paths]
    parent, kernel, checker_raw, _ = snapshots
    assert len(parent) == PARENT_BYTES and sha(parent) == PARENT_SHA256
    assert sha(kernel) == KERNEL_SHA256
    assert sha(checker_raw) == CHECKER_SHA256
    before = functions(parent)
    assert len(before) == 2937 and ALIAS not in before and HELPER not in before
    old = before[TARGET]
    assert len(old) == 816 and sha(old) == OLD_SHA256
    alias = old.replace(('fn ' + TARGET + '(').encode(), ('fn ' + ALIAS + '(').encode(), 1)
    assert alias.replace(('fn ' + ALIAS + '(').encode(), ('fn ' + TARGET + '(').encode(), 1) == old
    assert list(functions(kernel)) == [TARGET, HELPER]
    replacement = alias + b'\n' + kernel
    assert parent.count(old) == 1
    source = parent.replace(old, replacement, 1)
    assert len(source) == SOURCE_BYTES and sha(source) == SOURCE_SHA256
    assert source.count(replacement) == 1 and source.replace(replacement, old, 1) == parent
    after = functions(source)
    assert len(after) == 2939
    assert set(after) - set(before) == {ALIAS, HELPER}
    assert [n for n in before if before[n] != after[n]] == [TARGET]
    spec = importlib.util.spec_from_file_location('typed_public_fixed_checker', checker_path)
    checker = importlib.util.module_from_spec(spec)
    exec(compile(checker_raw, str(checker_path), 'exec'), checker.__dict__)
    for name, body in after.items():
        checker.check_function(name, body)
    dependencies = {name: sorted({x.decode() for x in re.findall(rb'"function"\s*:\s*"(\w+)"', body)}) for name, body in after.items()}
    old_external = {x.decode() for body in before.values() for x in re.findall(rb'"function"\s*:\s*"(\w+)"', body)} - set(before)
    new_external = {name for row in dependencies.values() for name in row} - set(after)
    assert new_external == old_external
    assert old_external == {'cg_putw', 'rng_next', 'rng_next64', 'rng_restore', 'rng_seed', 'rng_unit32', 'rng_unit64', 'round_bf16', 'round_f16'}
    assert all(set(dependencies[n]) <= set(after) for n in (TARGET, ALIAS, HELPER))
    arity = {name: len(re.match(rb'^fn \w+\((.*?)\)', body)[1].split(b',')) if re.match(rb'^fn \w+\((.*?)\)', body)[1] else 0 for name, body in after.items()}
    for body in after.values():
        for args, target in re.findall(rb' = call\((.*?)\) \{"function":"(\w+)"\}', body):
            if target.decode() in arity:
                assert (len(args.split(b',')) if args else 0) == arity[target.decode()]
            else:
                assert target.decode() in old_external
    visited = set()
    active = set()
    def visit(name):
        assert name not in active, ('recursive source call graph', name)
        if name in visited:
            return
        active.add(name)
        for child in dependencies[name]:
            if child in after:
                visit(child)
        active.remove(name)
        visited.add(name)
    for name in after:
        visit(name)
    assert all(read(p) == raw for p, raw in zip(paths, snapshots))
    report = {
        'schema': 'heptatorch.typed-view-public-state2939.source.v1',
        'status': 'PASS_COMPLETE_SOURCE_INVERSE',
        'parent': {'bytes': len(parent), 'sha256': sha(parent), 'functions': len(before)},
        'source': {'bytes': len(source), 'sha256': sha(source), 'functions': len(after)},
        'changed_parent_functions': [TARGET], 'unchanged_parent_functions': 2936,
        'added_functions': [ALIAS, HELPER],
        'complete_parent_inverse': True, 'complete_original_validator_alias_inverse': True,
        'all_functions_ssa_and_call_arity_checked': True, 'complete_call_graph_acyclic': True,
        'unchanged_external_native_dependencies': sorted(old_external),
        'new_domain': {'complete_family_word': 0, 'dtypes': [5, 6], 'operations': [0, 44],
                       'full_typed_leaf_census_and_gradient_binding': True,
                       'full_typed_view_structure_root_and_incoming_census': True,
                       'both_root_and_node_active_fields': {'424': 0, '432': 0}},
        'old_successful_paths_unchanged': True, 'direct_metadata_writes_added': False,
        'allocation_added': False, 'numeric_or_version_functions_changed': False,
        'source_inputs': {str(p.resolve()): {'bytes': len(raw), 'sha256': sha(raw), 'mode': p.stat().st_mode & 0o777} for p, raw in zip(paths, snapshots)},
        'function_population': {name: {'bytes': len(body), 'sha256': sha(body), 'calls': dependencies[name]} for name, body in after.items()},
        'native_executed': False, 'torch_executed': False, 'runtime_qualified': False,
    }
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--kernel', type=Path, default=HERE / 'typed_public_candidate.hepta')
    parser.add_argument('--checker', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.kernel, args.checker)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'parent', 'source', 'complete_parent_inverse')}))


if __name__ == '__main__':
    main()
