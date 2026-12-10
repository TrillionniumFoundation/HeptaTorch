#!/usr/bin/env python3
"""Reject complete CELU source mutations and retain all 143 actual1083 controls."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PARENT_LOCAL = 143


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def integrate_parent_body(p, name, body, flexible=False):
    result = body
    changes = []
    for function, before, operation, ending in p.HOOKS:
        if function != name:
            continue
        after = p.addition(operation, ending)
        if flexible and result.count(before) != 1:
            patterns = {
                'record_body': rb'  v378:u64 = select\((\w+),v377,v363\)\n',
                'gradient_direct': rb'  direct_edge:bool = bool.or\(v11,(\w+)\)\n',
                'to_original_incoming_describe': rb'  owned_contribution:bool = bool.or\(v352,(\w+)\)\n',
            }
            matches = list(re.finditer(patterns[name], result))
            p.need(len(matches) == 1, 'one whole damaged predecessor membership result')
            before, previous = matches[0][0], matches[0][1]
            if previous != b'selu_or_previous':
                after = p.replace(after, b'bool.or(selu_or_previous,celu_selected)',
                                  b'bool.or(' + previous + b',celu_selected)')
        result = p.replace(result, before, after)
        changes.append((before, after))
    for function, before, after in p.EXTRA_HOOKS:
        if function != name:
            continue
        if flexible and result.count(before) != 1:
            if name == 'to_original_incoming_describe':
                pattern = rb'  silu_or_elu_layout:bool = bool.or\(elu_graph_match,(\w+)\)\n'
                matches = list(re.finditer(pattern, result))
                p.need(len(matches) == 1, 'one whole damaged predecessor layout result')
                before, previous = matches[0][0], matches[0][1]
                if previous != b'selu_or_mish_layout':
                    after = p.replace(after, b'bool.or(selu_or_mish_layout,celu_layout_selected)',
                                      b'bool.or(' + previous + b',celu_layout_selected)')
            else:
                matches = list(re.finditer(rb'  v63:bool = bool.or\((\w+),(\w+)\)\n', result))
                p.need(len(matches) == 1, 'one whole damaged predecessor preservation result')
                before, first, second = matches[0][0], matches[0][1], matches[0][2]
                old = b'bool.or(selu_preserve_previous,selu_preserve_selected)'
                new = b'bool.or(' + first + b',' + second + b')'
                if old != new:
                    after = p.replace(after, old, new)
        result = p.replace(result, before, after)
        changes.append((before, after))
    alias = p.RENAMED.get(name, name)
    if alias != name:
        before, after = ('fn ' + name + '(').encode(), ('fn ' + alias + '(').encode()
        result = p.replace(result, before, after)
        changes.append((before, after))
    inverse = result
    for before, after in reversed(changes):
        inverse = p.replace(inverse, after, before)
    p.need(inverse == body, 'whole original mutated function restored after control lifting')
    return alias, result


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
           'one entire altered or deleted original1083 function')
    name = next(iter(removed | changed))
    p.need(p.replace(parent, old[name], b'' if name in removed else new[name]) == damaged,
           'every other original1083 source byte unchanged')
    target, expected = integrate_parent_body(p, name, old[name])
    p.need(rows[target] == expected, 'whole actual executing predecessor before mutation')
    if name in removed:
        return p.replace(candidate, rows[target], b'')
    target_after, replacement = integrate_parent_body(p, name, new[name], True)
    p.need(target_after == target, 'same actual executing target after lifting')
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
        ('wrong-wire', 'native_parameterized_elu_unary', b'{"value":65558}', b'{"value":65559}'),
        ('wrong-backward-graph', 'partial_apply_node', b'{"value":79}', b'{"value":80}'),
        ('wrong-forward-graph', 'native_f32_celu', b'{"value":79}', b'{"value":80}'),
        ('accept-zero-alpha', 'native_f32_celu', b'compare.eq(celu_magnitude,celu_zero)', b'compare.ne(celu_magnitude,celu_zero)'),
        ('wrong-zero-error', 'native_f32_celu', b'invalid_parameter:u64 = const() {"value":1}', b'invalid_parameter:u64 = const() {"value":7}'),
        ('missing-view-refresh', 'native_f32_celu', b'call(refresh_s,refresh_x) {"function":"to_view_refresh"}', b'const() {"value":1}'),
        ('wrong-output-layout', 'native_f32_celu', b'call(sl,yl,xl,xl)', b'call(sl,yl,yl,yl)'),
        ('forward-uses-f32-reciprocal', 'native_f32_celu', b'{"function":"native_celu_forward_inverse"}', b'{"function":"native_celu_backward_inverse"}'),
        ('wrong-saved-alpha-slot', 'native_f32_celu', b'slope_slot:u64 = const() {"value":176}', b'slope_slot:u64 = const() {"value":184}'),
        ('missing-input-parent', 'native_f32_celu', b'call(sr,yr2,graph_operation,xr,zr)', b'call(sr,yr2,graph_operation,zr,zr)'),
        ('spurious-second-parent', 'native_f32_celu', b'call(sr,yr2,graph_operation,xr,zr)', b'call(sr,yr2,graph_operation,xr,xr)'),
        ('wrong-input-strides', 'native_f32_celu_backward', b'input_stride_offset:u64 = const() {"value":128}', b'input_stride_offset:u64 = const() {"value":96}'),
        ('wrong-incoming-strides', 'native_f32_celu_backward', b'incoming_stride_offset:u64 = const() {"value":496}', b'incoming_stride_offset:u64 = const() {"value":128}'),
        ('backward-uses-raw-reciprocal', 'native_f32_celu_backward', b'call(s,slope) {"function":"native_celu_backward_inverse"}', b'call(s,slope_raw) {"function":"native_celu_forward_inverse"}'),
        ('wrong-backward-phase', 'native_f32_celu_backward', b'call(se,pe,ie,gstr,istr)', b'call(se,pe,ie,istr,istr)'),
        ('wrong-gradient-owner', 'native_f32_celu_backward', b'call(se,xe,ie,contribution)', b'call(se,pe,ie,contribution)'),
        ('wrong-forward-sign-branch', 'native_celu_forward_word', b'compare.ne(negative_word,zero)', b'compare.eq(negative_word,zero)'),
        ('wrong-forward-vector-nan', 'native_celu_forward_word', b'bool.or(is_negative,vector_nan)', b'bool.and(is_negative,vector_nan)'),
        ('wrong-forward-coefficient-order', 'native_celu_forward_word', b'call(an,one_n,mode_n)', b'call(one_n,an,mode_n)'),
        ('wrong-forward-expm1', 'native_celu_forward_word', b'{"function":"native_celu_phase_expm1"}', b'{"function":"native_softplus_phase_exp"}'),
        ('wrong-backward-scalar-nan', 'native_celu_backward_word', b'bool.or(is_positive,scalar_nan)', b'bool.and(is_positive,scalar_nan)'),
        ('cancel-backward-inverse', 'native_celu_backward_word', b'call(gn,rn,mode_n)', b'call(gn,one_n,mode_n)'),
        ('cancel-backward-alpha', 'native_celu_backward_word', b'call(first,coefficient,mode_n)', b'call(first,one_n,mode_n)'),
        ('ignore-backward-exponent-scale', 'native_celu_backward_word', b'call(xn,rn,mode_n)', b'call(xn,one_n,mode_n)'),
        ('canonicalize-forward-negative-nan', 'native_celu_forward_inverse', b'branch is_nan nan(s,alpha_raw) numeric(s,alpha_raw)', b'jump numeric(s,alpha_raw)'),
        ('canonicalize-backward-negative-nan', 'native_celu_backward_inverse', b'branch is_nan nan(s,alpha_wide) numeric(s,alpha_wide)', b'jump numeric(s,alpha_wide)'),
        ('wrong-forward-reciprocal', 'native_celu_forward_inverse', b'call(one,ad)', b'call(ad,one)'),
        ('wrong-backward-reciprocal', 'native_celu_backward_inverse', b'call(one,ad)', b'call(ad,one)'),
        ('wrong-positive-scale-order', 'native_celu_positive_scale', b'call(first,upper_scale)', b'call(first,lower_scale)'),
        ('lose-expm1-signed-zero', 'native_celu_phase_expm1', b'ret(z)', b'zero_result:u64 = const() {"value":0}\n  ret(zero_result)'),
        ('wrong-positive-phase', 'native_celu_phase_expm1', b'compare.eq(pp,zero_p)', b'compare.ne(pp,zero_p)'),
        ('wrong-negative-phase', 'native_celu_phase_expm1', b'compare.eq(pn,zero_n)', b'compare.ne(pn,zero_n)'),
    ]
    for label, function, before, after in edits:
        cases.append((label, changed(function, before, after)))
    for name, before, operation, ending in p.HOOKS:
        cases.append(('removed-hook-' + name, p.replace(candidate, p.addition(operation, ending), before)))
    for name, before, after in p.EXTRA_HOOKS:
        cases.append(('removed-extra-hook-' + name, p.replace(candidate, after, before)))
    for name in sorted(p.ADDED | p.RENAMED.keys()):
        cases.append(('missing-function-' + name, p.replace(candidate, rows[name], b'')))
    p.need(len(cases) == len({name for name, _ in cases}) == 54, 'all54 fixed CELU source corruptions')
    return cases


def local_variants(p, parent, candidate):
    previous = p.base()
    controls = load(previous.HERE / 'source_controls.py', 'celu_original1083_controls')
    original1063 = previous.recover_parent(parent)
    originals = controls.local_variants(previous, original1063, parent)
    p.need(len(originals) == PARENT_LOCAL, 'all143 frozen1083 mutations')
    results = []
    for label, damaged, origin in originals:
        results.append(('parent1083/' + label, lift_parent(p, parent, damaged, candidate),
                        {'parent_mutant_sha256': p.sha(damaged), 'original': origin,
                         'actual_complete_executing_source_mutated': True}))
    for label, damaged in variants(p, candidate):
        results.append(('celu/' + label, damaged, {'actual_complete_executing_source_mutated': True}))
    p.need(len(results) == len({name for name, _, _ in results}) == 197, 'all197 unique executing-source controls')
    return results


def shared_semantics(p, parent, candidate):
    previous = p.base()
    controls = load(previous.HERE / 'source_controls.py', 'celu_original1083_predicate_interpreter')
    rows = p.bodies(candidate)
    count = 0
    for name, _, after, prefix, _, _ in previous.selu_hooks():
        fragment = prefix + after
        _, before, operation, ending = next(row for row in p.HOOKS if row[0] == name)
        fragment = p.replace(fragment, before, p.addition(operation, ending))
        p.need(rows[name].count(fragment) == 1, 'whole actual composed Saved/direct/owned predicate')
        for graph in range(81):
            for inherited in (False, True):
                for other in (False, True):
                    observed = controls.interpret(p, fragment, {operation: graph, 'mish_or_previous': inherited,
                         'v377': 37, 'v363': 19, 'v11': other, 'v352': other})
                    union = inherited or graph in (75, 76, 79)
                    key = {'record_body': 'v378', 'gradient_direct': 'direct_edge',
                           'to_original_incoming_describe': 'owned_contribution'}[name]
                    expected = (37 if union else 19) if name == 'record_body' else other or union
                    p.need(observed[key] == expected, 'actual composed CELU membership')
                    count += 1
    for name, _, after, prefix, _, _ in previous.selu_extra_hooks():
        fragment = prefix + after
        _, before, following = next(row for row in p.EXTRA_HOOKS if row[0] == name)
        fragment = p.replace(fragment, before, following)
        p.need(rows[name].count(fragment) == 1, 'whole actual composed layout/preservation predicate')
        for graph in range(81):
            for first in (False, True):
                for second in (False, True):
                    if name == 'scalar_previous_incoming_mark_preserve_targets':
                        env = {'v61': graph, 'mish_preserve_previous': first, 'mish_preserve_selected': second}
                        key, expected = 'v63', first or second or graph in (75, 76, 79)
                    else:
                        env = {'lgo': graph, 'mish_or_tanhshrink_layout': first, 'elu_graph_match': second}
                        key, expected = 'silu_or_elu_layout', first or second or graph in (76, 79)
                    p.need(controls.interpret(p, fragment, env)[key] == expected, 'actual layout or preservation union')
                    count += 1
    p.need(count == 1620, 'all1620 actual graph0..80 predicate truth assignments')
    return {'status': 'PASS_ACTUAL_SOURCE_MEMBERSHIP_ONLY', 'cases': count, 'source_sha256': p.sha(candidate),
            'native_runtime_executed': False}


def run_local(p, parent, candidate):
    previous = p.base()
    original1063 = previous.recover_parent(parent)
    guards = {}
    for kind in ('refresh', 'metadata'):
        component = previous.component(kind)
        guard = load(component.HERE / 'guard_controls.py', 'celu_frozen_' + kind + '_guards')
        guards[kind] = guard.observe(component, original1063, candidate)
    interfaces = load(HERE / 'check_source_abi.py', 'celu_complete_native_interfaces').observe(p, candidate)
    membership = shared_semantics(p, parent, candidate)
    results = []
    for name, damaged, origin in local_variants(p, parent, candidate):
        p.need(damaged != candidate, 'actual whole executing-source damage')
        refusals = 0
        for reader in (lambda: p.recover_parent(damaged), lambda: p.verify_parent(parent, damaged)):
            try:
                reader()
            except (ValueError, KeyError):
                refusals += 1
            else:
                raise AssertionError('damaged executing source admitted: ' + name)
        results.append({'name': name, 'sha256': p.sha(damaged), 'origin': origin,
                        'rejected_by_production_readers': refusals})
    p.need(len(results) == 197 and all(row['rejected_by_production_readers'] == 2 for row in results),
           'all197 actual-source mutations refused twice')
    return {'status': 'PASS_LOCAL_SOURCE_CONTROLS_ONLY', 'corrupted_candidates': 197,
            'production_refusals': 394, 'controls': results, 'guards': guards,
            'static_interfaces': interfaces, 'shared_membership': membership,
            'source_sha256': p.sha(candidate), 'functions': p.FUNCTIONS, 'native_runtime_executed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('parent-source', 'fixed858-source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--local-only', action='store_true')
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2] == (3, 12)):
        raise ValueError('isolated unoptimized CPython3.12 source controls')
    p = load(HERE / 'project.py', 'celu_production_source_project')
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    proof = p.verify_parent(parent, candidate)
    local = run_local(p, parent, candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.with_name(args.output.name + '.local.json').open('x') as stream:
        json.dump(local, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({'stage': 'CELU-local-controls', 'mutants': 197, 'production_refusals': 394}), flush=True)
    inherited, process = None, None
    if not args.local_only:
        directory = args.output.parent / 'inherited-source-controls'
        directory.mkdir(exist_ok=False)
        original1063 = p.base().recover_parent(parent)
        module1063 = p.base().base()
        original1056 = module1063.recover_parent(original1063)
        source_path = directory / 'original1056.hepta'
        source_path.write_bytes(original1056)
        report = directory / 'report.json'
        argv = [sys.executable, '-I', '-S', '-B', str(module1063.HERE / 'source_controls.py'),
                '--parent-source', str(source_path), '--fixed858-source', str(args.fixed858_source),
                '--output', str(report)]
        started = time.monotonic()
        with (directory / 'stdout').open('xb') as out, (directory / 'stderr').open('xb') as err:
            child = subprocess.run(argv, cwd=p.ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                   timeout=7200, check=False)
        process = {'argv': argv, 'cwd': str(p.ROOT), 'exit_code': child.returncode,
                   'seconds': time.monotonic() - started, 'stdout_EOF': True, 'stderr_EOF': True,
                   'stdout_sha256': p.sha((directory / 'stdout').read_bytes()),
                   'stderr_sha256': p.sha((directory / 'stderr').read_bytes())}
        (directory / 'process.json').write_text(json.dumps(process, sort_keys=True, indent=2) + '\n')
        p.need(child.returncode == 0, 'entire inherited111 source controls execute once')
        inherited = json.loads(p.read(report.resolve(strict=True)))
        p.need(inherited['status'] == 'PASS_SOURCE_CONTROLS_ONLY'
               and inherited['source_sha256'] == p.sha(original1063) and inherited['functions'] == 1063
               and inherited['corrupted_candidates'] == 111 and inherited['production_refusals'] == 222
               and inherited['all_inputs_unchanged'] is True and source_path.read_bytes() == original1056,
               'all original111/222 controls and original parent bytes')
    p.need(all(p.read(path) == raw for path, raw in watched.items()), 'every physical source unchanged')
    inherited_count = 0 if args.local_only else 111
    result = {'schema': 'heptatorch.celu-f32.source-controls.v1',
              'status': 'PASS_LOCAL_SOURCE_CONTROLS_ONLY' if args.local_only else 'PASS_SOURCE_CONTROLS_ONLY',
              'source_sha256': p.sha(candidate), 'functions': p.FUNCTIONS, 'source_proof': proof,
              'local_controls': local, 'inherited_controls': inherited, 'inherited_process': process,
              'inherited111_executions': 0 if args.local_only else 1,
              'corrupted_candidates': 197 + inherited_count, 'production_refusals': 394 + 2 * inherited_count,
              'all_inputs_unchanged': True, 'native_runtime_executed': False,
              'numerical_qualification_transferred': False, 'full_pytorch_rewrite_complete': False}
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'source_sha256', 'functions',
          'corrupted_candidates', 'production_refusals', 'inherited111_executions')}), flush=True)


if __name__ == '__main__':
    main()
