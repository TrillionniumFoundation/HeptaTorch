#!/usr/bin/env python3
"""Exercise production expm1 source rejection, inherited CELU mutations and HIA ABI."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PARENT_CONTROLS = 197


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def lift_parent(p, parent, damaged, candidate):
    if damaged == parent[:-1]:
        return candidate[:-1]
    if damaged == parent + b'\n':
        return candidate + b'\n'
    for invalid in (b'wrong_runtime', b'invalid_runtime', b'incorrect_runtime'):
        if damaged == parent.replace(b'heptatorch_runtime', invalid, 1):
            return p.replace(candidate, b'heptatorch_runtime\n', invalid + b'\n')
    old, new, rows = p.bodies(parent), p.bodies(damaged), p.bodies(candidate)
    removed = old.keys() - new.keys()
    changed = {name for name in old.keys() & new.keys() if old[name] != new[name]}
    p.need(not (new.keys() - old.keys()) and len(removed | changed) == 1,
           'one complete changed or removed CELU parent function')
    name = next(iter(removed | changed))
    p.need(p.replace(parent, old[name], b'' if name in removed else new[name]) == damaged,
           'all other complete original parent bytes unchanged')
    target, expected = p.integrate_body(name, old[name])
    p.need(rows[target] == expected, 'entire actual executing predecessor before lifting')
    if name in removed:
        return p.replace(candidate, rows[target], b'')
    target_after, replacement = p.integrate_body(name, new[name], flexible=True)
    p.need(target_after == target, 'same executing target after lifting')
    return p.replace(candidate, rows[target], replacement)


def variants(p, candidate):
    rows = p.bodies(candidate)
    def changed(function, before, after):
        return p.replace(candidate, rows[function], p.replace(rows[function], before, after))
    cases = [
        ('truncated-source', candidate[:-1]),
        ('extra-source-byte', candidate + b'\n'),
        ('changed-envelope', candidate.replace(b'heptatorch_runtime', b'incorrect_runtime', 1)),
    ]
    edits = [
        ('wrong-selector', 'unary', b'{"value":65561}', b'{"value":65560}'),
        ('wrong-backward-graph', 'partial_apply_node', b'{"value":82}', b'{"value":81}'),
        ('wrong-forward-graph', 'native_f32_expm1', b'{"value":82}', b'{"value":81}'),
        ('wrong-contribution-graph', 'to_original_incoming_describe', b'{"value":82}', b'{"value":81}'),
        ('skip-f32-admission', 'unary', b'call(sa,xa) {"function":"valid_f32"}', b'const() {"value":1}'),
        ('recursive-dispatch', 'unary', b'{"function":"expm1_previous_unary"}', b'{"function":"unary"}'),
        ('missing-view-refresh', 'native_f32_expm1',
         b'call(s0,x0) {"function":"to_view_refresh"}', b'const() {"value":1}'),
        ('wrong-output-layout', 'native_f32_expm1', b'call(sl,yl,xl,xl)', b'call(sl,yl,yl,yl)'),
        ('wrong-forward-input', 'native_f32_expm1', b'call(se,xe,ie) {"function":"tget"}',
         b'call(se,ye,ie) {"function":"tget"}'),
        ('discard-real-forward', 'native_f32_expm1',
         b'call(word) {"function":"native_expm1_word"}', b'const() {"value":0}'),
        ('missing-parent', 'native_f32_expm1', b'call(sr,yr2,graph_operation,xr,zr)',
         b'call(sr,yr2,graph_operation,zr,zr)'),
        ('spurious-second-parent', 'native_f32_expm1', b'call(sr,yr2,graph_operation,xr,zr)',
         b'call(sr,yr2,graph_operation,xr,xr)'),
        ('scalar-tail-substitution', 'native_expm1_word',
         b'vector_phase:u64 = const() {"value":1}', b'vector_phase:u64 = const() {"value":0}'),
        ('exp-for-expm1-substitution', 'native_expm1_word',
         b'call(input,vector_phase) {"function":"native_celu_phase_expm1"}',
         b'call(input) {"function":"expf"}'),
        ('read-mutated-input-in-backward', 'native_f32_expm1_backward',
         b'call(se,ye,ie) {"function":"tget"}', b'call(se,xe,ie) {"function":"tget"}'),
        ('wrong-gradient-owner', 'native_f32_expm1_backward',
         b'call(se,xe,ie,contribution)', b'call(se,ye,ie,contribution)'),
        ('reversed-gradient-operands', 'native_f32_expm1_backward',
         b'call(g,x,priority)', b'call(x,g,priority)'),
        ('wrong-backward-unit', 'native_expm1_gradient_word',
         b'one:u64 = const() {"value":1065353216}', b'one:u64 = const() {"value":1073741824}'),
        ('omit-rounded-result-addition', 'native_expm1_gradient_word',
         b'call(saved_result,one) {"function":"scalar_add_preserving_bits"}',
         b'call(saved_result) {"function":"expf"}'),
        ('lose-invalid-nan-sign', 'native_expm1_gradient_word',
         b'{"value":4290772992}', b'{"value":2143289344}'),
        ('wrong-nan-quiet-bit', 'native_expm1_gradient_word',
         b'quiet:u64 = const() {"value":4194304}', b'quiet:u64 = const() {"value":0}'),
        ('wrong-nan-operand-priority', 'native_expm1_gradient_word',
         b'compare.eq(pp,right_priority)', b'compare.ne(pp,right_priority)'),
        ('wrong-edge-admission', 'to_original_incoming_describe',
         b'compare.ne(ve,zero_v)', b'compare.eq(ve,zero_v)'),
        ('wrong-target-admission', 'to_original_incoming_describe',
         b'compare.ne(vt,input_id)', b'compare.eq(vt,input_id)'),
        ('borrowed-contribution', 'to_original_incoming_describe',
         b'owned:u64 = const() {"value":2}', b'owned:u64 = const() {"value":1}'),
        ('wrong-scratch-span', 'to_original_incoming_describe',
         b'work_bytes:u64 = const() {"value":88}', b'work_bytes:u64 = const() {"value":80}'),
        ('wrong-backward-layout-result', 'native_expm1_incoming_layout',
         b'input:u64 = int.add.wrap(p,identity_zero)',
         b'input:u64 = call(s,saved) {"function":"getw"}'),
        ('wrong-backward-stride-slot', 'native_expm1_incoming_layout',
         b'incoming_offset:u64 = const() {"value":496}',
         b'incoming_offset:u64 = const() {"value":128}'),
        ('wrong-mul-layout-order', 'native_expm1_incoming_layout',
         b'call(gs,gp,gg,gi)', b'call(gs,gp,gi,gg)'),
        ('use-unary-neg-gradient-priority', 'native_expm1_gradient_priority',
         b'{"function":"native_gradient_mul_axis_order"}',
         b'{"function":"native_gradient_unary_mul_axis_order"}'),
        ('compact-the-unmodified-seed', 'native_expm1_gradient_priority',
         b'call(ss,left_at) {"function":"getw"}',
         b'call(ss,ps,axs) {"function":"native_gradient_compact_stride"}'),
    ]
    for label, function, before, after in edits:
        cases.append((label, changed(function, before, after)))
    for name, before, after in p.HOOKS:
        cases.append(('removed-hook-' + name, p.replace(candidate, after, before)))
    for name in sorted(p.ADDED | p.CHANGED):
        cases.append(('missing-function-' + name, p.replace(candidate, rows[name], b'')))
    p.need(len(cases) == len({x for x, _ in cases}), 'unique actual-source controls')
    return cases


def local_variants(p, parent, candidate):
    previous = p.base()
    controls = load(previous.HERE / 'source_controls.py', 'expm1_original_celu_controls')
    originals = controls.local_variants(previous, previous.recover_parent(parent), parent)
    p.need(len(originals) == PARENT_CONTROLS, 'all197 frozen CELU source mutations')
    results = [('parent1095/' + name, lift_parent(p, parent, bad, candidate),
                {'parent_mutant_sha256': p.sha(bad), 'original': origin,
                 'actual_complete_executing_source_mutated': True})
               for name, bad, origin in originals]
    results += [('expm1/' + name, bad, {'actual_complete_executing_source_mutated': True})
                for name, bad in variants(p, candidate)]
    p.need(len(results) == len({x[0] for x in results}), 'all inherited and new controls unique')
    return results


def interpret(fragment, env):
    env = dict(env)
    for line in fragment.decode().splitlines():
        m = re.fullmatch(r'  (\w+):\w+ = ([\w.]+)\((.*?)\)(?: (\{.*\}))?', line)
        if not m:
            raise ValueError('complete predicate instruction')
        name, op, operands, attrs = m.groups()
        values = [] if not operands else [env[x] for x in operands.split(',')]
        if op == 'const':
            value = json.loads(attrs)['value']
        elif op == 'compare.eq':
            value = values[0] == values[1]
        elif op == 'bool.or':
            value = bool(values[0] or values[1])
        elif op == 'select':
            value = values[1] if values[0] else values[2]
        else:
            raise ValueError('predicate operation: ' + op)
        env[name] = value
    return env


def shared_semantics(p, candidate):
    rows = p.bodies(candidate)
    cases = 0
    for name, _, fragment in p.HOOKS:
        p.need(rows[name].count(fragment) == 1, 'whole actual expm1 membership fragment')
        for graph in range(84):
            for previous in (False, True):
                for other in (False, True):
                    env = {'v357': graph, 'v6': graph, 'save_output': previous,
                           'celu_or_previous': previous, 'v11': other, 'v377': 37, 'v365': 19}
                    actual = interpret(fragment, env)
                    if name == 'record_body':
                        p.need(actual['v402'] == (37 if previous or graph == p.GRAPH else 19),
                               'exact new output-Saved membership')
                    else:
                        p.need(actual['direct_edge'] == bool(other or previous or graph == p.GRAPH),
                               'exact direct-edge membership')
                    cases += 1
    inherited_record = p.bodies(p.recover_parent(candidate))['record_body']
    before_output = inherited_record.split(p.HOOKS[0][1])[0]
    actual_before_output = rows['record_body'].split(p.HOOKS[0][2])[0]
    p.need(before_output == actual_before_output, 'all original Saved-input and second-input predicates unchanged')
    return {'status': 'PASS_ACTUAL_SOURCE_MEMBERSHIP_ONLY', 'cases': cases,
            'saved_output_graph': p.GRAPH, 'saved_input_membership_unchanged': True}


def run_local(p, parent, candidate):
    derive = load(HERE / 'derive_tensor_paths.py', 'expm1_full_tensor_derivation')
    derivation = derive.observe(p, parent)
    interfaces = load(HERE / 'check_source_abi.py', 'expm1_complete_hia_interfaces').observe(p, candidate)
    membership = shared_semantics(p, candidate)
    controls = []
    for label, damaged, origin in local_variants(p, parent, candidate):
        p.need(damaged != candidate, 'actual complete candidate mutation')
        refusals = 0
        for reader in (lambda: p.recover_parent(damaged), lambda: p.verify_parent(parent, damaged)):
            try:
                reader()
            except (ValueError, KeyError):
                refusals += 1
            else:
                raise AssertionError('damaged candidate admitted: ' + label)
        controls.append({'name': label, 'sha256': p.sha(damaged), 'origin': origin,
                         'rejected_by_production_readers': refusals})
    p.need(all(row['rejected_by_production_readers'] == 2 for row in controls),
           'every actual complete-source mutation refused twice')
    return {'status': 'PASS_LOCAL_SOURCE_CONTROLS_ONLY',
            'source_sha256': p.sha(candidate), 'functions': p.FUNCTIONS,
            'inherited_celu_mutations': PARENT_CONTROLS,
            'expm1_mutations': len(controls) - PARENT_CONTROLS,
            'corrupted_candidates': len(controls), 'production_refusals': 2 * len(controls),
            'controls': controls, 'static_interfaces': interfaces,
            'shared_membership': membership, 'derivation': derivation,
            'native_execution_performed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize
            and sys.version_info[:2] == (3, 12)):
        raise ValueError('isolated unoptimized CPython3.12')
    p = load(HERE / 'project.py', 'expm1_production_project')
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    candidate = p.apply_extension(parent)
    result = run_local(p, parent, candidate)
    p.need(all(p.read(path) == raw for path, raw in watched.items()), 'all source bytes unchanged')
    result.update(all_inputs_unchanged=True, full_pytorch_rewrite_complete=False,
                  numerical_qualification_transferred=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'functions', 'source_sha256',
          'corrupted_candidates', 'production_refusals')}), flush=True)


if __name__ == '__main__':
    main()
