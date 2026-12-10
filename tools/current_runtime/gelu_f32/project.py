#!/usr/bin/env python3
"""Construct and independently reverse bounded native F32 GELU on exact1083."""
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
PARENT_DIRECTORY = 'integrated_activation1083'
PARENT = 'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214'
BASE_PROJECT = '427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d'
BASE_CONTRACT = '611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b'
FIXED858 = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PARENT_FUNCTIONS = 1083
FUNCTIONS = 1106
WIRE = 65559
GRAPH = 80
KERNELS = ('unary.hepta', 'scalar_math.hepta', 'vector_math.hepta', 'element.hepta', 'forward.hepta', 'backward.hepta')
LOCAL = ('project.py', 'source_controls.py', 'seal.py', 'check_source_abi.py', 'derive_math.py', 'derive_tensor_paths.py', 'math-derivation.json', 'tensor-path-derivation.json', 'parent-bodies/native_parameterized_elu.hepta', 'parent-bodies/native_parameterized_elu_backward.hepta', 'upstream/glibc-2.41-e_exp2f_data.c', 'upstream/glibc-2.41-e_expf.c', 'upstream/glibc-2.41-s_erff.c', 'upstream/glibc-COPYING.LIB', 'upstream/glibc-tanhf.c', 'upstream/pytorch-31a77fc-Activation-dispatch.cpp', 'upstream/pytorch-31a77fc-Gelu.h', 'upstream/pytorch-d0f2af8-Activation-dispatch.cpp', 'upstream/pytorch-d0f2af8-Activation.cpp', 'upstream/pytorch-d0f2af8-Gelu.h', 'upstream/pytorch-d0f2af8-vec256_float.h', 'upstream/sleef-5a1d179-sleefsimdsp.c', 'upstream/sleef-avx2.c', 'upstream/sleef-df.c', 'upstream/sleef-estrin.c', 'disassembly/0x7d50c90.asm', 'disassembly/0x7d9e350.asm', 'disassembly/0x7daa440.asm', 'disassembly/0x7daa6c0.asm')
CHANGED = {'native_parameterized_elu_unary', 'partial_apply_node', 'record_body',
           'gradient_direct', 'to_original_incoming_describe',
           'scalar_previous_incoming_mark_preserve_targets'}
RENAMED = {'native_parameterized_elu_unary': 'gelu_previous_parameterized_unary',
           'partial_apply_node': 'gelu_previous_apply_node'}
ADDED = set(RENAMED.values()) | {'native_gelu_erf_table_f64', 'native_gelu_df_divide', 'native_f32_gelu_backward', 'native_gelu_scalar_exp_negative', 'native_gelu_forward_word', 'native_gelu_exp_positive_pair', 'native_gelu_df_reciprocal', 'native_gelu_scalar_tanh', 'native_gelu_df_add_ordered', 'native_gelu_exp_table_f64', 'native_gelu_phase_tanh', 'native_gelu_poly8_f64', 'native_gelu_backward_word', 'native_gelu_phase_exp_negative', 'native_gelu_vector_tanh', 'native_gelu_gradient_product', 'native_gelu_phase_erf', 'native_gelu_scale_positive', 'native_gelu_vector_erf', 'native_gelu_scalar_erf', 'native_f32_gelu'}
ENVELOPE = b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'
HOOKS = (
    ('record_body', b'  v378:u64 = select(selu_or_previous,v377,v363)\n', 'v357',
     b'  v378:u64 = select(gelu_or_previous,v377,v363)\n'),
    ('gradient_direct', b'  direct_edge:bool = bool.or(v11,selu_or_previous)\n', 'v6',
     b'  direct_edge:bool = bool.or(v11,gelu_or_previous)\n'),
    ('to_original_incoming_describe',
     b'  owned_contribution:bool = bool.or(v352,selu_or_previous)\n', 'v311',
     b'  owned_contribution:bool = bool.or(v352,gelu_or_previous)\n'),
)
EXTRA_HOOKS = (
    ('to_original_incoming_describe',
     b'  silu_or_elu_layout:bool = bool.or(elu_graph_match,selu_or_mish_layout)\n',
     b'  gelu_layout_graph:u64 = const() {"value":80}\n'
     b'  gelu_layout_selected:bool = compare.eq(lgo,gelu_layout_graph)\n'
     b'  gelu_or_selu_layout:bool = bool.or(selu_or_mish_layout,gelu_layout_selected)\n'
     b'  silu_or_elu_layout:bool = bool.or(elu_graph_match,gelu_or_selu_layout)\n'),
    ('scalar_previous_incoming_mark_preserve_targets',
     b'  v63:bool = bool.or(selu_preserve_previous,selu_preserve_selected)\n',
     b'  gelu_preserve_previous:bool = bool.or(selu_preserve_previous,selu_preserve_selected)\n'
     b'  gelu_preserve_graph:u64 = const() {"value":80}\n'
     b'  gelu_preserve_selected:bool = compare.eq(v61,gelu_preserve_graph)\n'
     b'  v63:bool = bool.or(gelu_preserve_previous,gelu_preserve_selected)\n'),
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
    return module(path, BASE_PROJECT, 'gelu_fixed_actual1083_parent')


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


def addition(operation, ending):
    return ('  gelu_graph:u64 = const() {"value":80}\n'
            f'  gelu_selected:bool = compare.eq({operation},gelu_graph)\n'
            '  gelu_or_previous:bool = bool.or(selu_or_previous,gelu_selected)\n').encode() + ending


def contract():
    need(__debug__ and not sys.flags.optimize, 'enabled original source assertions')
    value = json.loads(read(HERE / 'source-contract.json'))
    need(value['schema'] == 'heptatorch.gelu-f32.source-contract.v1'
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
         and value['added_functions'] == sorted(ADDED), 'complete fixed GELU contract')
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
    need(sha(parent) == PARENT, 'whole fixed actual1083 source')
    old = bodies(parent)
    need(len(old) == PARENT_FUNCTIONS and not set(old) & ADDED, 'all1083 original functions and unused names')
    need(b'{"value":65559}' not in parent and b'gelu_graph' not in parent, 'unused GELU selectors')
    expected_kernels = set(RENAMED) | (ADDED - set(RENAMED.values()))
    parsed_kernels = bodies(kernels, aggregate=False)
    need(set(parsed_kernels) == expected_kernels, 'all complete native GELU definitions')
    for name, body in parsed_kernels.items():
        header = re.fullmatch(rb'fn \w+\(([^)]*)\).* entry\((\w+)\)', body.splitlines()[0])
        need(header is not None, 'complete native function header: ' + name)
        entry = re.findall(rb'(?m)^block ' + re.escape(header[2]) + rb'\(([^)]*)\)\n', body)
        need(entry == [header[1]], 'exact native entry signature: ' + name)
        for item in re.finditer(rb'(?m)^(fn|block) \w+\(([^)]*)\)', body):
            need(not item[2] or len(item[2].split(b',')) <= 16, 'unchanged frozen16 parameter limit')
    changes = {name: replace(old[name], ('fn ' + name + '(').encode(),
                             ('fn ' + renamed + '(').encode()) for name, renamed in RENAMED.items()}
    for name, before, operation, ending in HOOKS:
        changes[name] = replace(old[name], before, addition(operation, ending))
    for name, before, after in EXTRA_HOOKS:
        changes[name] = replace(changes.get(name, old[name]), before, after)
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    actual = bodies(source)
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED,
         'all1106 complete native functions')
    need({name for name in old if actual[name] != old[name]} == CHANGED,
         'only the six declared original integration bodies change')
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, 'complete actual1083 byte inverse')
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
    for name, before, after in reversed(EXTRA_HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], after, before))
    for name, before, operation, ending in reversed(HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], addition(operation, ending), before))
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
    return dict(schema='heptatorch.gelu-f32.source-proof.v1', status='PASS_SOURCE_ONLY',
                parent_source_sha256=PARENT, source_sha256=sha(candidate), functions=FUNCTIONS,
                parent_functions=PARENT_FUNCTIONS, changed_functions=sorted(CHANGED),
                added_functions=sorted(ADDED),
                original_functions_unchanged=sum(old[n] == actual[n] for n in old),
                changed_original_function_sha256={n: sha(old[n]) for n in sorted(CHANGED)},
                complete_parent_byte_inverse=True,
                operation={'command': 3, 'wire': WIRE, 'graph': GRAPH},
                source_contract_sha256=sha(read(HERE / 'source-contract.json')),
                native_execution_performed=False, numerical_qualification_transferred=False,
                full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, 'complete fixed858 source')
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited['complete_source_inverse_chain_verified'], 'complete inherited1083 source proof')
    result = verify_parent(parent, candidate)
    result.update(inherited1083_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, 'complete physically bound GELU source')
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original, inherited = base().verify_source(parent, bind)
    need(inherited['whole_actual_to_original800_source_chain_verified']
         and inherited['source_sha256'] == PARENT, 'complete exact1083-to-original800 ancestry')
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, 'all source inputs reread unchanged')
    proof.update(inherited1083_source_proof=inherited,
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
