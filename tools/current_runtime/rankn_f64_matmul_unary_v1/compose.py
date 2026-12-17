#!/usr/bin/env python3
"""Compose one explicit, fully reversible rank-N graph suffix component."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=10611564, sha256='8cbdcc8d759421c2fbcda323c527674aa37f6b98c68bf7b329975b1d65394fb2')
PROTECTED = (
    'partial_command', 'ranknmmad3128_input', 'ranknmmad3128_make',
    'ranknmmad3128_backward', 'ranknmmad3128_accumulate', 'ranknmmad3128_accumulate_pair',
    'ranknmmad3128_contribution', 'ranknmmad3128_leaf', 'ranknmmad3128_plain',
    'ranknmmad3128_basic', 'ranknmmad3128_geometry', 'ranknmmad3128_record',
    'ranknmmad3128_record_body', 'u1524_rankn_leaf_command',
    'public_node', 'private_tensor', 'gradient_parent_count', 'graph_parent_at',
    'graph_release_edge', 'graph_collect_since', 'stridedchain2414_incoming_valid',
    'node_retain', 'node_release', 'bump_version', 'version_can_bump',
    'so_audit', 'f64_dtype_audit', 'halfclone2806_global_dtype_audit',
    'ua2019_dtype_original_gradient_audit', 'rankn_geometry_hold_valid',
    'f64ad_precise_tanh_word', 'f64ad_vjp_word', 'f64sgd2971_step')

def need(value, message):
    if not value:
        raise ValueError(message)
def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def load(name):
    path = HERE / name
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and
         sys.flags.dont_write_bytecode, 'isolated complete source producer')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    index_raw = (HERE / 'source-index.json').read_bytes()
    index = json.loads(index_raw)
    actual_names = {p.name for p in HERE.iterdir() if p.is_file()}
    need(actual_names == set(index['files']) | {'source-index.json'},
         'complete component source inventory')
    for name, expected in index['files'].items():
        raw = (HERE / name).read_bytes()
        need(pin(raw) == expected, 'complete fixed component source ' + name)
        if name.endswith('.py'):
            ast.parse(raw, filename=str(HERE / name))
    C, S, B, E = (load(name) for name in
        ['basis-call-checker.py', 'basis-source-checker.py', 'basis-hia-dsl.py', 'emit.py'])
    parent = C.read(args.parent)
    need(pin(parent) == PARENT, 'whole exact combined3216 AVX2 parent')
    old = C.functions(parent.decode())
    need(len(old) == 3216 and E.PREFIX not in parent.decode(), 'complete 3216 function census')
    new, replaced, inverses = E.emit(B, old)
    need(len(new) == 22 and set(replaced) == {'ranknmmad3128_node',
        'ranknmmad3128_any', 'tensor_row_release', 'rankn_f64_unary_command',
        'backward_command'}, 'complete bounded extension surface')
    current = {**old, **new, **replaced}
    for name, body in {**new, **replaced}.items():
        S.check_function(name, body.encode())
    dependencies = C.check_calls(old, current)
    source = parent.decode()
    for name, body in replaced.items():
        need(source.count(old[name]) == 1, 'unique original function envelope ' + name)
        source = source.replace(old[name], body, 1)
    appended = ''.join(new.values())
    source += appended
    need(C.functions(source) == current, 'entire emitted source equals complete checked map')
    inverse = source[:-len(appended)]
    for name, body in replaced.items():
        need(inverse.count(body) == 1, 'unique complete replacement ' + name)
        inverse = inverse.replace(body, old[name], 1)
    need(inverse.encode() == parent, 'every byte of the original parent recovered')
    untouched = set(old) - set(replaced)
    need(all(current[name] == old[name] for name in untouched), 'all unchanged old functions')
    for name in PROTECTED:
        need(current[name] == old[name], 'protected complete function ' + name)
    for name, expected in index['files'].items():
        need(pin(C.read(HERE / name)) == expected, 'whole input reread ' + name)
    need(C.read(args.parent) == parent and (HERE / 'source-index.json').read_bytes() == index_raw,
         'whole parent and source index unchanged')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_text(source)
    (args.output / 'complete-delta.hepta').write_text(''.join(replaced.values()) + appended)
    report = dict(schema='heptatorch.rankn-f64-matmul-unary-suffix.source.v1',
        status='PASS_COMPLETE_SOURCE_INVERSE', parent=PARENT, source=pin(source),
        functions=len(current), added=sorted(new), changed=sorted(replaced),
        complete_parent_inverse=True, untouched_functions=len(untouched),
        complete_specialization_and_wrapper_inverses=inverses,
        all_new_and_changed_SSA_checked=True, all_call_arities_and_DAG_checked=True,
        external_calls=dependencies, source_inputs=index, source_index=pin(index_raw),
        protected_function_pins={name: pin(old[name]) for name in PROTECTED},
        scope='F64 rank5..64 direct-leaf matmul followed by one or more tanh/sigmoid operations via170 and ordinary backward57',
        direct_leaf_matmul_input_rule_unchanged=True, partial_backward_unchanged=True,
        all_math_kernels_unchanged=True, mathematical_profile='explicit-avx2_ha-parent3216',
        native_built=False, native_executed=False, numerical_qualified=False,
        full_pytorch_rewrite_complete=False)
    (args.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({name: report[name] for name in ['status', 'source', 'functions',
        'added', 'changed', 'untouched_functions', 'native_executed']}))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
