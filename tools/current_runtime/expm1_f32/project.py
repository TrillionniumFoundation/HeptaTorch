#!/usr/bin/env python3
"""Construct bounded native F32 expm1 and reverse every byte to frozen CELU1095."""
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
PARENT_DIRECTORY = 'celu_f32'
PARENT = 'd15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe'
BASE_PROJECT = '53700d2b961d8ecfcd3e9a1f6fa1c5381963c8d1ca7f2e21516d277a4580bfb0'
BASE_CONTRACT = 'afa3814dfda353e1c3fd2036c19f08cca13ed29dbac8bc57f7a2d4ea430b8a9d'
FIXED858 = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PARENT_FUNCTIONS = 1095
FUNCTIONS = 1104
WIRE = 65561
GRAPH = 82
KERNELS = ('unary.hepta', 'words.hepta', 'forward.hepta', 'backward.hepta',
           'layout.hepta', 'priority.hepta')
LOCAL = ('project.py', 'source_controls.py', 'seal.py', 'check_source_abi.py',
         'derive_tensor_paths.py', 'tensor-path-derivation.json',
         'parent-bodies/native_f32_selu.hepta',
         'parent-bodies/opt_in_reciprocal_f32_backward.hepta',
         'parent-bodies/native_parameterized_elu_incoming_layout.hepta',
         'parent-bodies/native_gradient_unary_mul_priority.hepta',
         'upstream/pytorch-UnaryOpsKernel.cpp', 'upstream/pytorch-vml.h',
         'upstream/pytorch-vec256_float.h', 'upstream/pytorch-functional_base.h',
         'upstream/pytorch-derivatives.yaml', 'upstream/pytorch-UnaryOps.cpp',
         'upstream/pytorch-native_functions.yaml')
RENAMED = {'unary': 'expm1_previous_unary',
           'partial_apply_node': 'expm1_previous_apply_node',
           'to_original_incoming_describe': 'expm1_previous_incoming_describe'}
ADDED = set(RENAMED.values()) | {
    'native_expm1_word', 'native_expm1_gradient_word', 'native_f32_expm1',
    'native_f32_expm1_backward', 'native_expm1_incoming_layout',
    'native_expm1_gradient_priority'}
CHANGED = set(RENAMED) | {'record_body', 'gradient_direct'}
ENVELOPE = b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'
HOOKS = (
    ('record_body', b'  v402:u64 = select(save_output,v377,v365)\n',
     b'  expm1_output_graph:u64 = const() {"value":82}\n'
     b'  expm1_output_selected:bool = compare.eq(v357,expm1_output_graph)\n'
     b'  expm1_save_output:bool = bool.or(save_output,expm1_output_selected)\n'
     b'  v402:u64 = select(expm1_save_output,v377,v365)\n'),
    ('gradient_direct', b'  direct_edge:bool = bool.or(v11,celu_or_previous)\n',
     b'  expm1_direct_graph:u64 = const() {"value":82}\n'
     b'  expm1_direct_selected:bool = compare.eq(v6,expm1_direct_graph)\n'
     b'  expm1_direct_previous:bool = bool.or(celu_or_previous,expm1_direct_selected)\n'
     b'  direct_edge:bool = bool.or(v11,expm1_direct_previous)\n'),
)
_MODULES = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and
         stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         'canonical complete single-link source: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (expected is None or sha(raw) == expected),
         'complete stable source identity: ' + str(path))
    return raw


def module(path, expected, name):
    raw = read(path, expected)
    key = (str(path), expected, name)
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
        _MODULES[key] = value
    return _MODULES[key]


def base():
    path = RUNTIME / PARENT_DIRECTORY / 'project.py'
    read(path.with_name('source-contract.json'), BASE_CONTRACT)
    return module(path, BASE_PROJECT, 'expm1_frozen_celu1095_parent')


def parent_module():
    return base()


def function_count():
    return FUNCTIONS


def source_sha256():
    return contract()['candidate_source_sha256']


def bodies(raw, aggregate=True):
    matches = list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]', raw))
    need(matches and raw[:matches[0].start()] == (ENVELOPE if aggregate else b''),
         'complete expected source envelope')
    result = {}
    for i, item in enumerate(matches):
        name = item[1].decode()
        body = raw[item.start():matches[i + 1].start() if i + 1 < len(matches) else len(raw)]
        need(name not in result and body.endswith(b'end\n'), 'unique complete native body')
        result[name] = body
    return result


def functions(raw):
    return bodies(raw)


def calls(raw):
    return set(n.decode() for n in re.findall(rb'"function":"([^"]+)"', raw))


def replace(raw, before, after):
    need(before and before != after and raw.count(before) == 1, 'one exact complete source site')
    return raw.replace(before, after, 1)


def integrate_body(name, body, flexible=False):
    changes = []
    result = body
    for target, before, after in HOOKS:
        if target != name:
            continue
        if flexible and result.count(before) != 1:
            if name == 'record_body':
                pattern = rb'  v402:u64 = select\((\w+),v377,v365\)\n'
                matches = list(re.finditer(pattern, result))
                need(len(matches) == 1, 'one altered predecessor output-Saved predicate')
                before, previous = matches[0][0], matches[0][1]
                after = after.replace(b'bool.or(save_output,expm1_output_selected)',
                                      b'bool.or(' + previous + b',expm1_output_selected)')
            else:
                pattern = rb'  direct_edge:bool = bool.or\(v11,(\w+)\)\n'
                matches = list(re.finditer(pattern, result))
                need(len(matches) == 1, 'one altered predecessor direct predicate')
                before, previous = matches[0][0], matches[0][1]
                after = after.replace(b'bool.or(celu_or_previous,expm1_direct_selected)',
                                      b'bool.or(' + previous + b',expm1_direct_selected)')
        result = replace(result, before, after)
        changes.append((before, after))
    alias = RENAMED.get(name, name)
    if alias != name:
        before, after = ('fn ' + name + '(').encode(), ('fn ' + alias + '(').encode()
        result = replace(result, before, after)
        changes.append((before, after))
    inverse = result
    for before, after in reversed(changes):
        inverse = replace(inverse, after, before)
    need(inverse == body, 'whole original function inverse after integration')
    return alias, result


def contract():
    need(__debug__ and not sys.flags.optimize, 'enabled original source assertions')
    value = json.loads(read(HERE / 'source-contract.json'))
    need(value['schema'] == 'heptatorch.expm1-f32.source-contract.v1'
         and value['parent_source_sha256'] == PARENT
         and value['parent_functions'] == PARENT_FUNCTIONS
         and value['candidate_functions'] == value['functions'] == FUNCTIONS
         and value['source_sha256'] == value['candidate_source_sha256']
         and value['operation'] == {'command': 3, 'wire': WIRE, 'graph': GRAPH}
         and set(value['kernel_files']) == set(KERNELS)
         and set(value['local_inputs']) == set(LOCAL)
         and value['parent_project_sha256'] == BASE_PROJECT
         and value['parent_contract_sha256'] == BASE_CONTRACT
         and value['changed_functions'] == sorted(CHANGED)
         and value['added_functions'] == sorted(ADDED), 'complete fixed expm1 source contract')
    return value


def verify_inputs(repository=ROOT):
    need(repository == ROOT, 'one actual repository')
    value = contract()
    watched = dict(base().verify_inputs())
    for name, expected in (('project.py', BASE_PROJECT), ('source-contract.json', BASE_CONTRACT)):
        path = RUNTIME / PARENT_DIRECTORY / name
        watched[path] = read(path, expected)
    for group in ('kernel_files', 'local_inputs'):
        for name, expected in value[group].items():
            relative = PurePosixPath(name)
            need(str(relative) == name and not relative.is_absolute()
                 and not {'', '.', '..'} & set(relative.parts) and '\\' not in name,
                 'canonical local source role')
            path = HERE / name
            raw = read(path, expected)
            need(path not in watched or watched[path] == raw, 'one byte identity per source role')
            watched[path] = raw
    watched[HERE / 'source-contract.json'] = read(HERE / 'source-contract.json')
    return watched


def kernel_bytes():
    locked = contract()
    return b''.join(read(HERE / name, locked['kernel_files'][name]) for name in KERNELS)


def construct(parent, kernels):
    need(sha(parent) == PARENT, 'whole frozen CELU1095 source')
    old = bodies(parent)
    need(len(old) == PARENT_FUNCTIONS and not set(old) & ADDED, 'all1095 original functions and unused names')
    need(b'{"value":65561}' not in parent and b'expm1_output_graph' not in parent,
         'unused public selector and graph namespace')
    expected_kernels = set(RENAMED) | (ADDED - set(RENAMED.values()))
    parsed_kernels = bodies(kernels, aggregate=False)
    need(set(parsed_kernels) == expected_kernels, 'all nine complete native definitions')
    for name, body in parsed_kernels.items():
        header = re.fullmatch(rb'fn \w+\(([^)]*)\).* entry\((\w+)\)', body.splitlines()[0])
        need(header is not None, 'complete native function header: ' + name)
        entry = re.findall(rb'(?m)^block ' + re.escape(header[2]) + rb'\(([^)]*)\)\n', body)
        need(entry == [header[1]], 'exact native entry signature: ' + name)
        for item in re.finditer(rb'(?m)^(fn|block) \w+\(([^)]*)\)', body):
            need(not item[2] or len(item[2].split(b',')) <= 16, 'unchanged frozen16 parameter limit')
    changes = {name: integrate_body(name, old[name])[1] for name in CHANGED}
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    actual = bodies(source)
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED,
         'all1104 complete native functions')
    need({name for name in old if actual[name] != old[name]} == CHANGED,
         'only five declared original integration bodies change')
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, 'complete CELU1095 byte inverse')
    need(calls(source) - actual.keys() == calls(parent) - old.keys(), 'unchanged external call domain')
    need(all(calls(actual[name]) <= actual.keys() for name in ADDED), 'all new calls resolve in native HIA')
    return source


def recover_parent(candidate):
    kernels = kernel_bytes()
    need(candidate.endswith(kernels), 'entire fixed native suffix')
    source = candidate[:-len(kernels)]
    rows = bodies(source)
    for name, renamed in RENAMED.items():
        body = rows[renamed]
        source = replace(source, body, replace(body, ('fn ' + renamed + '(').encode(),
                                              ('fn ' + name + '(').encode()))
    for name, before, after in reversed(HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], after, before))
    need(sha(source) == PARENT and construct(source, kernels) == candidate,
         'complete inverse and independent reconstruction of every source byte')
    return source


def apply_extension(parent):
    source = construct(parent, kernel_bytes())
    need(sha(source) == contract()['candidate_source_sha256'], 'sealed complete candidate source')
    return source


def verify_parent(parent, candidate):
    need(candidate == apply_extension(parent) and recover_parent(candidate) == parent,
         'complete forward and inverse source equality')
    old, actual = bodies(parent), bodies(candidate)
    return dict(schema='heptatorch.expm1-f32.source-proof.v1', status='PASS_SOURCE_ONLY',
                parent_source_sha256=PARENT, source_sha256=sha(candidate), functions=FUNCTIONS,
                parent_functions=PARENT_FUNCTIONS, changed_functions=sorted(CHANGED),
                added_functions=sorted(ADDED),
                original_functions_unchanged=sum(old[n] == actual[n] for n in old),
                changed_original_function_sha256={n: sha(old[n]) for n in sorted(CHANGED)},
                complete_parent_byte_inverse=True,
                operation={'command': 3, 'wire': WIRE, 'graph': GRAPH},
                source_contract_sha256=sha(read(HERE / 'source-contract.json')),
                saved_result_only=True, input_saved_for_expm1=False,
                all_forward_lengths_use_vector_expm1=True,
                native_execution_performed=False, numerical_qualification_transferred=False,
                full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, 'complete fixed858 source')
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited['complete_source_inverse_chain_verified'], 'complete inherited source proof')
    result = verify_parent(parent, candidate)
    result.update(inherited_celu_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, 'complete physically bound expm1 source')
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original, inherited = base().verify_source(parent, bind)
    need(inherited['whole_actual_to_original800_source_chain_verified']
         and inherited['source_sha256'] == PARENT, 'complete exact1095-to-original800 ancestry')
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, 'all source inputs reread unchanged')
    proof.update(inherited_celu_source_proof=inherited,
                 whole_actual_to_original800_source_chain_verified=True,
                 canonical800_source_sha256=sha(original), historical_native_PASS_transferred=False)
    return original, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    watched = verify_inputs()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    source = apply_extension(parent)
    proof = verify_parent(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'projection.json').write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
    need(all(read(p) == b for p, b in watched.items()), 'all projection inputs unchanged')
    print(json.dumps({'status': proof['status'], 'source_sha256': sha(source), 'functions': FUNCTIONS}), flush=True)


if __name__ == '__main__':
    main()
