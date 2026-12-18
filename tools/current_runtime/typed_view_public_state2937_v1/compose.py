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
PARSER = HERE.parents[2] / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
PARSER_SHA256 = "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
PARENT_SHA256 = '99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'
PARENT_BYTES = 9716085
KERNEL_SHA256 = '59ecc81a705d818d2ba203c1b413e8e5f375d3746523006859c5804e7ef7e8fc'
SOURCE_SHA256 = '74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44'
SOURCE_BYTES = 9720581
CHECKER_SHA256 = '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
OLD_SHA256 = 'e8eca39281b7b8823ff203dab599607cbcaf24f76a02587bea6413d983f8b60f'
TARGET = 'u1542_rankn_adview_public_state_valid'
ALIAS = 'typedviewrefs2937_previous_public_state_valid'
HELPER = 'typedviewrefs2937_public_state'
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
SUPPORT = {
    'generate.py': '62b20e3ef1a51f869632ccfb6bba0b3dadf7c5fb9c20fdcf10f677769783f324',
    'basis-parent-composer.py': '3b95eb02ec282030179563d3bf3ec6d9e11aebb029c6be54f0dd1c63b0b4542e',
    'basis-ancestor-composer.py': 'faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749',
    'basis-parent-kernels.hepta': 'd1fdb788e1d82a5a54fd417d98b89a19f2318023dc626ea11be4ae32e99c8ab3',
    'basis-parent-generator.py': '50e34512c7955b9ed5a648bfa81b5386caf45ebae270a515dc708ed0cdb4530f',
    'basis-build.py': '691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5',
}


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


def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module


def original_ancestors(parent, support):
    previous = load(HERE / 'basis-parent-composer.py', support['basis-parent-composer.py'], 'typed_public_original2937_composer')
    basis = load(HERE / 'basis-ancestor-composer.py', support['basis-ancestor-composer.py'], 'typed_public_original_ancestor_composer')
    generator = load(HERE / 'basis-parent-generator.py', support['basis-parent-generator.py'], 'typed_public_original2937_emitter')
    assert generator.emit() == support['basis-parent-kernels.hepta']
    text = parent.decode('ascii')
    f = previous.bodies(text, 2937)
    ordered = ['leafdiv2934_span', 'leafdiv2934_normalize', 'leafdiv2934_previous_scatter']
    suffix = ''.join(f[name] for name in ordered)
    assert text.endswith(suffix)
    recovered = text[:-len(suffix)]
    original_scatter = previous.rename(f['leafdiv2934_previous_scatter'], 'leafdiv2934_previous_scatter', 'leaflayout2849_scatter')
    recovered = previous.substitute(recovered, f['leaflayout2849_scatter'], original_scatter)
    assert len(recovered) == 9706126 and sha(recovered.encode('ascii')) == '3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b'
    generated = previous.bodies(support['basis-parent-kernels.hepta'].decode('ascii'), 3)
    assert all(f[name] == generated[name] for name in previous.CHANGED + previous.HELPERS)
    full = [recovered, *previous.ancestors(recovered, basis)]
    labels = ['2934', '2929', '2925', '2912', '2904', '2895']
    assert len(full) == len(labels)
    return {label: {'bytes': len(raw), 'sha256': sha(raw.encode('ascii'))} for label, raw in zip(labels, full)}


def compose(parent_path, kernel_path=None, checker_path=None):
    kernel_path = Path(kernel_path) if kernel_path is not None else HERE / 'kernels.hepta'
    checker_path = Path(checker_path) if checker_path is not None else HERE / 'basis-source-checker.py'
    paths = [Path(parent_path), kernel_path, checker_path, Path(__file__)] + [HERE / name for name in SUPPORT] + [PARSER]
    snapshots = [read(p) for p in paths]
    parent, kernel, checker_raw, _ = snapshots[:4]
    support = dict(zip(SUPPORT, snapshots[4:-1]))
    parser_raw = snapshots[-1]
    assert sha(parser_raw) == PARSER_SHA256
    assert all(sha(support[name]) == digest for name, digest in SUPPORT.items())
    assert len(parent) == PARENT_BYTES and sha(parent) == PARENT_SHA256
    assert sha(kernel) == KERNEL_SHA256
    assert sha(checker_raw) == CHECKER_SHA256
    emitter = load(HERE / 'generate.py', support['generate.py'], 'typed_public_fixed_emitter')
    assert emitter.emit() == kernel
    ancestors = original_ancestors(parent, support)
    before = functions(parent)
    assert len(before) == 2937 and ALIAS not in before and HELPER not in before
    old = before[TARGET]
    assert len(old) == 816 and sha(old) == OLD_SHA256
    alias = old.replace(('fn ' + TARGET + '(').encode(), ('fn ' + ALIAS + '(').encode(), 1)
    assert alias.replace(('fn ' + ALIAS + '(').encode(), ('fn ' + TARGET + '(').encode(), 1) == old
    assert list(functions(kernel)) == [TARGET, HELPER]
    replacement = alias + kernel
    assert parent.count(old) == 1
    source = parent.replace(old, replacement, 1)
    assert len(source) == SOURCE_BYTES and sha(source) == SOURCE_SHA256
    assert source.count(replacement) == 1 and source.replace(replacement, old, 1) == parent
    original_parser = load(PARSER, parser_raw, "typed_public_original_complete_top_level_parser")
    original_parsed = original_parser.parse_source(source)
    assert original_parsed["functions"] == 2939
    after = functions(source)
    assert set(original_parsed["definitions"]) == set(after)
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
        'status': 'PASS_COMPLETE_2937_2934_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY',
        'parent': {'bytes': len(parent), 'sha256': sha(parent), 'functions': len(before)},
        'source': {'bytes': len(source), 'sha256': sha(source), 'functions': len(after)},
        'changed_parent_functions': [TARGET], 'unchanged_parent_functions': 2936,
        'added_functions': [ALIAS, HELPER],
        'functions': 2939, 'parent_functions': 2937, 'ancestors': ancestors,
        'complete_parent_byte_inverse': True, 'output_identity_frozen': True,
        'complete2934_byte_inverse': True, 'complete2929_byte_inverse': True,
        'complete2925_byte_inverse': True, 'complete2912_byte_inverse': True,
        'complete2904_byte_inverse': True, 'complete2895_byte_inverse': True,
        'complete_parent_inverse': True, 'complete_original_validator_alias_inverse': True,
        'original_complete_top_level_parser_functions': original_parsed['functions'],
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
    parser.add_argument('--kernel', type=Path, default=HERE / 'kernels.hepta')
    parser.add_argument('--checker', type=Path, default=HERE / 'basis-source-checker.py')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.kernel, args.checker)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    (args.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'parent', 'source', 'complete_parent_inverse')}))


if __name__ == '__main__':
    main()
