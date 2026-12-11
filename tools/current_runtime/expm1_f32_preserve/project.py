#!/usr/bin/env python3
"""Add graph82 to the existing preserve allocation domain; invert all1104 bodies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT_DIRECTORY = 'expm1_f32'
PARENT = 'c3885f106d3e7e422d48cd87587b8cc3ce7a32bbeede629135727d06ec78a3bf'
BASE_PROJECT = 'a1053cb82672cc09ca66400d7f703757bb3a58222a914d36733bdd7c79ef4a14'
BASE_CONTRACT = '42ca3e7adbaa5119cd96f9f2a6a1293a5cf36d8e50f28cadfa6128ae71163fbe'
FIXED858 = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PARENT_FUNCTIONS = FUNCTIONS = 1104
WIRE, GRAPH = 65561, 82
TARGET = 'scalar_previous_incoming_mark_preserve_targets'
CHANGED = {TARGET}
ADDED = set()
LOCAL = ('project.py', 'source_controls.py', 'semantic_model.py', 'seal.py', 'preflight.py')
BODY_INPUTS = ('parent-marker.hepta', 'marker.hepta', 'changes.json')
BEFORE = b'  v63:bool = bool.or(celu_preserve_previous,celu_preserve_selected)\n'
AFTER = (
    b'  expm1_preserve_previous:bool = bool.or(celu_preserve_previous,celu_preserve_selected)\n'
    b'  expm1_preserve_graph:u64 = const() {"value":82}\n'
    b'  expm1_preserve_selected:bool = compare.eq(v61,expm1_preserve_graph)\n'
    b'  v63:bool = bool.or(expm1_preserve_previous,expm1_preserve_selected)\n'
)
_MODULES = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    a = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(a.st_mode) and a.st_nlink == 1,
         'canonical regular single-link complete source: ' + str(path))
    raw = path.read_bytes()
    z = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(a) == key(z) and len(raw) == a.st_size
         and (expected is None or sha(raw) == expected), 'stable full source identity: ' + str(path))
    return raw


def module(path, expected, name):
    raw = read(path, expected)
    key = (str(path), expected, name)
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location(name, path)
        m = importlib.util.module_from_spec(spec)
        sys.modules[name] = m
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), m.__dict__)
        _MODULES[key] = m
    return _MODULES[key]


def base():
    path = RUNTIME / PARENT_DIRECTORY / 'project.py'
    read(path.with_name('source-contract.json'), BASE_CONTRACT)
    return module(path, BASE_PROJECT, 'expm1_preserve_original1104')


def parent_module():
    return base()


def function_count():
    return FUNCTIONS


def source_sha256():
    return contract()['source_sha256']


def bodies(raw, aggregate=True):
    return base().bodies(raw, aggregate=aggregate)


def functions(raw):
    return bodies(raw)


def calls(raw):
    return base().calls(raw)


def replace(raw, before, after):
    need(before and before != after and raw.count(before) == 1, 'one exact source site')
    return raw.replace(before, after, 1)


def patch_body(body, flexible=False):
    before, after = BEFORE, AFTER
    if flexible and body.count(before) != 1:
        matches = list(re.finditer(rb'(?m)^  v63:bool = ([^\n]+)\n', body))
        need(len(matches) == 1, 'one executing predecessor preserve predicate')
        before = matches[0][0]
        after = (b'  expm1_preserve_previous:bool = ' + matches[0][1] + b'\n'
                 + AFTER.split(b'\n', 1)[1])
    need(not any(name in body for name in
                 (b'expm1_preserve_previous', b'expm1_preserve_graph', b'expm1_preserve_selected')),
         'unused complete-function SSA names')
    actual = replace(body, before, after)
    need(replace(actual, after, before) == body, 'whole original body inverse')
    return actual


def declaration(parent):
    old = read(HERE / 'parent-marker.hepta')
    changed = read(HERE / 'marker.hepta')
    candidate = construct(parent, old, changed)
    return {
        'schema': 'heptatorch.expm1-preserve-f32.source-contract.v1',
        'parent_directory': PARENT_DIRECTORY,
        'parent_source_sha256': PARENT, 'parent_functions': PARENT_FUNCTIONS,
        'parent_project_sha256': BASE_PROJECT, 'parent_contract_sha256': BASE_CONTRACT,
        'source_sha256': sha(candidate), 'candidate_source_sha256': sha(candidate),
        'functions': FUNCTIONS, 'candidate_functions': FUNCTIONS,
        'operation': {'command': 3, 'wire': WIRE, 'graph': GRAPH},
        'changed_functions': sorted(CHANGED), 'added_functions': [],
        'body_inputs': {name: sha(read(HERE / name)) for name in BODY_INPUTS},
        'local_inputs': {name: sha(read(HERE / name)) for name in LOCAL},
        'whole_parent_byte_inverse': True,
        'only_new_graph82_preserve_membership': True,
        'native_execution_performed': False, 'numerical_qualification_transferred': False,
        'full_pytorch_rewrite_complete': False,
    }


def contract():
    need(__debug__ and not sys.flags.optimize, 'original source assertions enabled')
    raw = read(HERE / 'source-contract.json')
    value = json.loads(raw)
    keys = {
        'schema', 'parent_directory', 'parent_source_sha256', 'parent_functions',
        'parent_project_sha256', 'parent_contract_sha256', 'source_sha256',
        'candidate_source_sha256', 'functions', 'candidate_functions', 'operation',
        'changed_functions', 'added_functions', 'body_inputs', 'local_inputs',
        'whole_parent_byte_inverse', 'only_new_graph82_preserve_membership',
        'native_execution_performed', 'numerical_qualification_transferred',
        'full_pytorch_rewrite_complete',
    }
    need(set(value) == keys
         and value['schema'] == 'heptatorch.expm1-preserve-f32.source-contract.v1'
         and value['parent_directory'] == PARENT_DIRECTORY
         and value['parent_source_sha256'] == PARENT
         and value['parent_project_sha256'] == BASE_PROJECT
         and value['parent_contract_sha256'] == BASE_CONTRACT
         and value['parent_functions'] == PARENT_FUNCTIONS
         and value['functions'] == value['candidate_functions'] == FUNCTIONS
         and value['source_sha256'] == value['candidate_source_sha256']
         and re.fullmatch('[0-9a-f]{64}', value['source_sha256']) is not None
         and value['operation'] == {'command': 3, 'wire': WIRE, 'graph': GRAPH}
         and value['changed_functions'] == sorted(CHANGED)
         and value['added_functions'] == []
         and set(value['local_inputs']) == set(LOCAL)
         and set(value['body_inputs']) == set(BODY_INPUTS)
         and value['whole_parent_byte_inverse'] is True
         and value['only_new_graph82_preserve_membership'] is True
         and value['native_execution_performed'] is False
         and value['numerical_qualification_transferred'] is False
         and value['full_pytorch_rewrite_complete'] is False,
         'complete exact preserve source contract without unknown fields')
    return value


def verify_inputs(repository=ROOT):
    need(repository == ROOT, 'one actual repository')
    c = contract()
    watched = dict(base().verify_inputs())
    for name, expected in (('project.py', BASE_PROJECT), ('source-contract.json', BASE_CONTRACT)):
        path = RUNTIME / PARENT_DIRECTORY / name
        watched[path] = read(path, expected)
    for group in ('local_inputs', 'body_inputs'):
        for name, expected in c[group].items():
            relative = PurePosixPath(name)
            need(str(relative) == name and not relative.is_absolute()
                 and not {'', '.', '..'} & set(relative.parts) and '\\' not in name,
                 'one canonical source role')
            path = HERE / name
            raw = read(path, expected)
            need(path not in watched or watched[path] == raw, 'one byte identity per source role')
            watched[path] = raw
    watched[HERE / 'source-contract.json'] = read(HERE / 'source-contract.json')
    return watched


def construct(parent, old, changed):
    need(sha(parent) == PARENT, 'entire frozen Expm1104 source')
    rows = bodies(parent)
    need(len(rows) == FUNCTIONS and rows[TARGET] == old
         and changed == patch_body(old), 'whole original marker and deterministic added predicate')
    candidate = replace(parent, old, changed)
    actual = bodies(candidate)
    need(len(actual) == FUNCTIONS and actual.keys() == rows.keys()
         and {n for n in rows if rows[n] != actual[n]} == CHANGED,
         'only one changed whole body, no added functions')
    need(replace(candidate, changed, old) == parent, 'complete1104 source byte inverse')
    need(calls(candidate) == calls(parent), 'complete call target domain unchanged')
    return candidate


def apply_extension(parent):
    c = contract()
    old = read(HERE / 'parent-marker.hepta', c['body_inputs']['parent-marker.hepta'])
    changed = read(HERE / 'marker.hepta', c['body_inputs']['marker.hepta'])
    candidate = construct(parent, old, changed)
    need(sha(candidate) == c['source_sha256'], 'whole sealed preserve candidate identity')
    return candidate


def recover_parent(candidate):
    c = contract()
    old = read(HERE / 'parent-marker.hepta', c['body_inputs']['parent-marker.hepta'])
    changed = read(HERE / 'marker.hepta', c['body_inputs']['marker.hepta'])
    rows = bodies(candidate)
    need(len(rows) == FUNCTIONS and rows[TARGET] == changed, 'complete fixed executing marker body')
    parent = replace(candidate, changed, old)
    need(sha(parent) == PARENT and construct(parent, old, changed) == candidate,
         'exact entire1104 parent inverse and reconstruction')
    return parent


def verify_parent(parent, candidate):
    need(candidate == apply_extension(parent) and recover_parent(candidate) == parent,
         'complete forward and inverse source equality')
    rows, actual = bodies(parent), bodies(candidate)
    return dict(
        schema='heptatorch.expm1-preserve-f32.source-proof.v1',
        status='PASS_SOURCE_ONLY', source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_source_sha256=PARENT, parent_functions=PARENT_FUNCTIONS,
        changed_functions=sorted(CHANGED), added_functions=[],
        original_functions_unchanged=sum(rows[n] == actual[n] for n in rows),
        changed_original_function_sha256={TARGET: sha(rows[TARGET])},
        changed_function_sha256={TARGET: sha(actual[TARGET])},
        complete_parent_byte_inverse=True,
        source_contract_sha256=sha(read(HERE / 'source-contract.json')),
        only_new_graph82_preserve_membership=True,
        actual_allocator_and_dview_trim_guards_unchanged=True,
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False,
    )


def project(fixed858):
    need(sha(fixed858) == FIXED858, 'complete fixed858 source')
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited['complete_source_inverse_chain_verified'], 'complete inherited source proof')
    proof = verify_parent(parent, candidate)
    proof.update(inherited_expm1104_source_proof=inherited,
                 complete_source_inverse_chain_verified=True)
    return proof


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, 'complete physically bound preserve source')
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original, inherited = base().verify_source(parent, bind)
    need(inherited['whole_actual_to_original800_source_chain_verified']
         and inherited['source_sha256'] == PARENT, 'entire original1104-to800 ancestry')
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, 'every whole source reread unchanged')
    proof.update(inherited_expm1104_source_proof=inherited,
                 whole_actual_to_original800_source_chain_verified=True,
                 canonical800_source_sha256=sha(original),
                 historical_native_PASS_transferred=False)
    return original, proof


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--parent-source', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    watched = verify_inputs()
    parent = read(a.parent_source.resolve(strict=True), PARENT)
    candidate = apply_extension(parent)
    proof = verify_parent(parent, candidate)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / 'aggregate.hepta').write_bytes(candidate)
    (a.output / 'projection.json').write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
    need(all(read(p) == raw for p, raw in watched.items()), 'all projection inputs unchanged')
    print(json.dumps({'status': proof['status'], 'source_sha256': sha(candidate),
                      'functions': FUNCTIONS}), flush=True)


if __name__ == '__main__':
    main()
