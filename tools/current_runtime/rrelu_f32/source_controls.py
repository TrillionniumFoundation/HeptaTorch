#!/usr/bin/env python3
"""Reject complete RReLU source mutations and retain all 143 actual1083 controls."""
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
OWN_LOCAL = 89
LOCAL_TOTAL = PARENT_LOCAL + OWN_LOCAL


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
                after = p.replace(after, b'bool.or(selu_or_previous,rrelu_selected)',
                                  b'bool.or(' + previous + b',rrelu_selected)')
        result = p.replace(result, before, after)
        changes.append((before, after))
    for function, before, after in p.EXTRA_HOOKS:
        if function != name:
            continue
        if flexible and result.count(before) != 1:
            if name == 'scalar_previous_incoming_mark_preserve_targets':
                matches = list(re.finditer(rb'  v63:bool = bool.or\((\w+),(\w+)\)\n', result))
                p.need(len(matches) == 1, 'one whole damaged predecessor preservation result')
                before, first, second = matches[0][0], matches[0][1], matches[0][2]
                old = b'bool.or(selu_preserve_previous,selu_preserve_selected)'
                new = b'bool.or(' + first + b',' + second + b')'
                if old != new:
                    after = p.replace(after, old, new)
            else:
                p.need(False, 'unchanged RReLU Saved-noise and early-layout insertion sites')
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
        ('changed-envelope', p.replace(candidate,b'heptatorch_runtime\n',b'incorrect_runtime\n')),
    ]
    edits = json.loads("[[\"wrong-wire\",\"native_parameterized_elu_unary\",\"{\\\"value\\\":65560}\",\"{\\\"value\\\":65561}\"],[\"wrong-backward-graph\",\"partial_apply_node\",\"{\\\"value\\\":81}\",\"{\\\"value\\\":82}\"],[\"wrong-forward-graph\",\"native_f32_rrelu\",\"{\\\"value\\\":81}\",\"{\\\"value\\\":82}\"],[\"wrong-reserved-slot\",\"native_parameterized_elu_unary\",\"reserved_offset:u64 = const() {\\\"value\\\":56}\",\"reserved_offset:u64 = const() {\\\"value\\\":48}\"],[\"accept-reserved-nonzero\",\"native_parameterized_elu_unary\",\"compare.eq(reserved,zero)\",\"compare.ne(reserved,zero)\"],[\"wrong-reserved-error\",\"native_parameterized_elu_unary\",\"error:u64 = const() {\\\"value\\\":7}\",\"error:u64 = const() {\\\"value\\\":1}\"],[\"wrong-lower-offset\",\"native_parameterized_elu_unary\",\"lower_offset:u64 = const() {\\\"value\\\":24}\",\"lower_offset:u64 = const() {\\\"value\\\":32}\"],[\"wrong-upper-offset\",\"native_parameterized_elu_unary\",\"upper_offset:u64 = const() {\\\"value\\\":32}\",\"upper_offset:u64 = const() {\\\"value\\\":24}\"],[\"wrong-training-offset\",\"native_parameterized_elu_unary\",\"training_offset:u64 = const() {\\\"value\\\":40}\",\"training_offset:u64 = const() {\\\"value\\\":32}\"],[\"wrong-generator-offset\",\"native_parameterized_elu_unary\",\"generator_offset:u64 = const() {\\\"value\\\":48}\",\"generator_offset:u64 = const() {\\\"value\\\":56}\"],[\"swap-bounds\",\"native_parameterized_elu_unary\",\"call(vs,vx,lower,upper,training,generator)\",\"call(vs,vx,upper,lower,training,generator)\"],[\"skip-input-F32\",\"native_f32_rrelu\",\"{\\\"function\\\":\\\"valid_f32\\\"}\",\"{\\\"function\\\":\\\"valid\\\"}\"],[\"parameters-ignore-mode\",\"native_f32_rrelu\",\"call(ps,pl,pu,pm)\",\"call(ps,pl,pu,px)\"],[\"ignore-parameter-error\",\"native_f32_rrelu\",\"compare.ne(parameter_error,parameter_zero)\",\"compare.eq(parameter_error,parameter_zero)\"],[\"wrong-generator-conversion\",\"native_f32_rrelu\",\"{\\\"function\\\":\\\"rng_object\\\"}\",\"{\\\"function\\\":\\\"resolve_handle\\\"}\"],[\"missing-view-refresh\",\"native_f32_rrelu\",\"call(rs,rx) {\\\"function\\\":\\\"to_view_refresh\\\"}\",\"const() {\\\"value\\\":1}\"],[\"noise-requires-gradient\",\"native_f32_rrelu\",\"call(ns,nrank,nshape,no_gradient)\",\"call(ns,nrank,nshape,nrequires)\"],[\"private-handle-as-address\",\"native_f32_rrelu\",\"call(ps_,pg_) {\\\"function\\\":\\\"object_address\\\"}\",\"call(ps_,pg_) {\\\"function\\\":\\\"resolve_handle\\\"}\"],[\"wrong-forward-phase\",\"native_f32_rrelu\",\"call(es,ed,ei,eos,eis)\",\"call(es,ed,ei,eis,eis)\"],[\"wrong-forward-params\",\"native_f32_rrelu\",\"call(es,eg,word,ep,em,phase)\",\"call(es,eg,word,em,ep,phase)\"],[\"wrong-output-low-lane\",\"native_f32_rrelu\",\"bit.and(pair,word_mask)\",\"bit.or(pair,word_mask)\"],[\"wrong-noise-high-lane\",\"native_f32_rrelu\",\"int.shr.checked(pair,high_shift)\",\"int.shl.checked(pair,high_shift)\"],[\"overwrite-input\",\"native_f32_rrelu\",\"call(es,ey,ei)\",\"call(es,ex,ei)\"],[\"wrong-noise-word\",\"native_f32_rrelu\",\"call(es,noise_address,noise_word)\",\"call(es,noise_address,output_word)\"],[\"wrong-parameter-slot\",\"native_f32_rrelu\",\"parameter_slot:u64 = const() {\\\"value\\\":176}\",\"parameter_slot:u64 = const() {\\\"value\\\":184}\"],[\"wrong-training-slot\",\"native_f32_rrelu\",\"training_slot:u64 = const() {\\\"value\\\":184}\",\"training_slot:u64 = const() {\\\"value\\\":176}\"],[\"drop-Saved-input\",\"native_f32_rrelu\",\"call(ss,sy,graph_operation,sx,sb)\",\"call(ss,sy,graph_operation,sb,sb)\"],[\"drop-Saved-noise\",\"native_f32_rrelu\",\"call(ss,sy,graph_operation,sx,sb)\",\"call(ss,sy,graph_operation,sx,sx)\"],[\"backward-wrong-input-slot\",\"native_f32_rrelu_backward\",\"input_offset:u64 = const() {\\\"value\\\":48}\",\"input_offset:u64 = const() {\\\"value\\\":56}\"],[\"backward-wrong-noise-slot\",\"native_f32_rrelu_backward\",\"noise_offset:u64 = const() {\\\"value\\\":56}\",\"noise_offset:u64 = const() {\\\"value\\\":48}\"],[\"backward-wrong-input-strides\",\"native_f32_rrelu_backward\",\"input_stride_offset:u64 = const() {\\\"value\\\":128}\",\"input_stride_offset:u64 = const() {\\\"value\\\":96}\"],[\"backward-wrong-seed-strides\",\"native_f32_rrelu_backward\",\"incoming_stride_offset:u64 = const() {\\\"value\\\":496}\",\"incoming_stride_offset:u64 = const() {\\\"value\\\":128}\"],[\"backward-wrong-params-slot\",\"native_f32_rrelu_backward\",\"parameters_offset:u64 = const() {\\\"value\\\":176}\",\"parameters_offset:u64 = const() {\\\"value\\\":184}\"],[\"backward-wrong-mode-slot\",\"native_f32_rrelu_backward\",\"training_offset:u64 = const() {\\\"value\\\":184}\",\"training_offset:u64 = const() {\\\"value\\\":176}\"],[\"backward-wrong-phase\",\"native_f32_rrelu_backward\",\"call(es,ed,ei,eg_s,ei_s)\",\"call(es,ed,ei,ei_s,ei_s)\"],[\"backward-swapped-noise-seed\",\"native_f32_rrelu_backward\",\"call(input_word,noise_word,incoming,ep,em,phase)\",\"call(input_word,incoming,noise_word,ep,em,phase)\"],[\"backward-wrong-gradient-owner\",\"native_f32_rrelu_backward\",\"call(es,ex,ei,contribution)\",\"call(es,eb,ei,contribution)\"],[\"layout-wrong-mode\",\"native_rrelu_incoming_layout\",\"compare.ne(rrelu_training,rrelu_eval)\",\"compare.eq(rrelu_training,rrelu_eval)\"],[\"layout-wrong-Saved-operand\",\"native_rrelu_incoming_layout\",\"select(rrelu_is_training,rrelu_noise_offset,rrelu_input_offset)\",\"select(rrelu_is_training,rrelu_input_offset,rrelu_noise_offset)\"],[\"layout-wrong-seed-strides\",\"native_rrelu_incoming_layout\",\"incoming_offset:u64 = const() {\\\"value\\\":496}\",\"incoming_offset:u64 = const() {\\\"value\\\":128}\"],[\"layout-wrong-axis-precedence\",\"native_rrelu_incoming_layout\",\"call(gs,gp,gg,gi)\",\"call(gs,gp,gi,gg)\"],[\"unknown-support-call\",\"native_rrelu_draw_slope\",\"{\\\"function\\\":\\\"rng_unit64\\\"}\",\"{\\\"function\\\":\\\"unknown_rng_support\\\"}\"],[\"wrong-support-call-arity\",\"native_rrelu_draw_slope\",\"call(rr7) {\\\"function\\\":\\\"rng_unit64\\\"}\",\"call(rr7,rr7) {\\\"function\\\":\\\"rng_unit64\\\"}\"]]")
    for label, function, before, after in edits:
        cases.append((label, changed(function, before.encode(), after.encode())))
    math_names = sorted(p.MATH_NAMES)
    p.need(len(math_names) == 14, 'all14 original mathematical and RNG bodies')
    for name in math_names:
        match = re.search(rb'(?m)^  \w+:u64 = const\(\) \{"value":([0-9]+)\}\n', rows[name])
        if match:
            before = match[0]
            after = before.replace(b'{"value":' + match[1] + b'}',
                                   b'{"value":' + str((int(match[1]) + 1) % (1 << 64)).encode() + b'}')
        else:
            p.need(name in ('native_rrelu_getw','native_rrelu_get4','native_rrelu_putw','native_rrelu_put4'),
                   'only four constant-free relative-address helpers')
            before, after = b'int.add.wrap(base,offset)', b'int.sub.wrap(base,offset)'
        cases.append(('math-body-value-' + name, changed(name, before, after)))
    duplicate = p.replace(rows['native_f32_rrelu'], b'block generator_object(gs:mutbuf,gx:u64,gp:u64,gm:u64,gg:u64)\n',
                          b'block generator_object(ps:mutbuf,gx:u64,gp:u64,gm:u64,gg:u64)\n')
    duplicate = p.replace(duplicate,b'call(gs,gg)',b'call(ps,gg)')
    duplicate = p.replace(duplicate,b'refresh(gs,gx,gp,gm,private_generator)',b'refresh(ps,gx,gp,gm,private_generator)')
    free = p.replace(rows['native_f32_rrelu'],b'call(gs,gg)',b'call(ps,gg)')
    cases.append(('function-global-SSA-duplicate',p.replace(candidate,rows['native_f32_rrelu'],duplicate)))
    cases.append(('cross-block-free-reference',p.replace(candidate,rows['native_f32_rrelu'],free)))
    for name, before, operation, ending in p.HOOKS:
        cases.append(('removed-hook-'+name,p.replace(candidate,p.addition(operation,ending),before)))
    for name, before, after in p.EXTRA_HOOKS:
        cases.append(('removed-extra-hook-'+name,p.replace(candidate,after,before)))
    for name in sorted(p.ADDED|p.RENAMED.keys()):
        cases.append(('missing-function-'+name,p.replace(candidate,rows[name],b'')))
    p.need(len(cases)==len({name for name,_ in cases})==OWN_LOCAL,'all89 fixed RReLU corruptions')
    p.need(len({raw for _,raw in cases})==len(cases),'each complete source corruption is distinct')
    return cases


def local_variants(p, parent, candidate):
    previous = p.base()
    controls = load(previous.HERE / 'source_controls.py', 'rrelu_original1083_controls')
    original1063 = previous.recover_parent(parent)
    originals = controls.local_variants(previous, original1063, parent)
    p.need(len(originals) == PARENT_LOCAL, 'all143 frozen1083 mutations')
    results = []
    for label, damaged, origin in originals:
        results.append(('parent1083/' + label, lift_parent(p, parent, damaged, candidate),
                        {'parent_mutant_sha256': p.sha(damaged), 'original': origin,
                         'actual_complete_executing_source_mutated': True}))
    for label, damaged in variants(p, candidate):
        results.append(('rrelu/' + label, damaged, {'actual_complete_executing_source_mutated': True}))
    p.need(len(results) == len({name for name, _, _ in results}) == LOCAL_TOTAL, 'all232 unique executing-source controls')
    return results


def shared_semantics(p, parent, candidate):
    previous = p.base()
    controls = load(previous.HERE / 'source_controls.py', 'rrelu_original1083_predicate_interpreter')
    rows = p.bodies(candidate)
    count = 0
    for name, _, after, prefix, _, _ in previous.selu_hooks():
        fragment = prefix + after
        _, before, operation, ending = next(row for row in p.HOOKS if row[0] == name)
        fragment = p.replace(fragment,before,p.addition(operation,ending))
        p.need(rows[name].count(fragment)==1,'whole actual Saved/direct/owned predicate')
        for graph in range(83):
            for inherited in (False,True):
                for other in (False,True):
                    observed=controls.interpret(p,fragment,{operation:graph,'mish_or_previous':inherited,
                        'v377':37,'v363':19,'v11':other,'v352':other})
                    union=inherited or graph in (75,76,81)
                    key={'record_body':'v378','gradient_direct':'direct_edge',
                         'to_original_incoming_describe':'owned_contribution'}[name]
                    expected=(37 if union else 19) if name=='record_body' else other or union
                    p.need(observed[key]==expected,'actual composed RReLU membership')
                    count+=1
    for name, _, after, prefix, _, _ in previous.selu_extra_hooks():
        fragment=prefix+after
        if name=='scalar_previous_incoming_mark_preserve_targets':
            _,before,following=next(row for row in p.EXTRA_HOOKS if row[0]==name)
            fragment=p.replace(fragment,before,following)
        p.need(rows[name].count(fragment)==1,'complete actual prior layout or extended preservation predicate')
        for graph in range(83):
            for first in (False,True):
                for second in (False,True):
                    if name=='scalar_previous_incoming_mark_preserve_targets':
                        env={'v61':graph,'mish_preserve_previous':first,'mish_preserve_selected':second}
                        key,expected='v63',first or second or graph in (75,76,81)
                    else:
                        env={'lgo':graph,'mish_or_tanhshrink_layout':first,'elu_graph_match':second}
                        key,expected='silu_or_elu_layout',first or second or graph==76
                    p.need(controls.interpret(p,fragment,env)[key]==expected,'actual original layout or preservation union')
                    count+=1
    _,_,noise_fragment=next(row for row in p.EXTRA_HOOKS if row[0]=='record_body')
    p.need(rows['record_body'].count(noise_fragment)==1,'whole actual second Saved tensor predicate')
    _,_,route=next(row for row in p.EXTRA_HOOKS if row[0]=='to_original_incoming_describe')
    route_fragment=route.split(b'  branch ',1)[0]
    p.need(rows['to_original_incoming_describe'].count(route)==1,'whole early RReLU mode-dependent layout dispatch')
    for graph in range(83):
        for earlier in (False,True):
            for saved in (0,19):
                env={'logsigmoid_selected':earlier,'rrelu_selected':graph==81,
                    'v377':37,'logsigmoid_previous_save_b':saved}
                actual=controls.interpret(p,noise_fragment,env)['v381']
                p.need(actual==(37 if earlier or graph==81 else saved),'actual hidden noise Saved union')
                count+=1
        observed=controls.interpret(p,route_fragment,{'v11':graph})
        p.need(observed['rrelu_layout_selected']==(graph==81),'actual early layout operation dispatch')
        count+=1
    p.need(count==2075,'all2075 complete actual shared predicate assignments')
    return {'status':'PASS_ACTUAL_SOURCE_MEMBERSHIP_ONLY','cases':count,'source_sha256':p.sha(candidate),
            'native_runtime_executed':False}


def run_local(p, parent, candidate):
    previous = p.base()
    original1063 = previous.recover_parent(parent)
    guards = {}
    for kind in ('refresh', 'metadata'):
        component = previous.component(kind)
        guard = load(component.HERE / 'guard_controls.py', 'rrelu_frozen_' + kind + '_guards')
        guards[kind] = guard.observe(component, original1063, candidate)
    interfaces = load(HERE / 'check_source_abi.py', 'rrelu_complete_native_interfaces').observe(p, candidate)
    membership = shared_semantics(p, parent, candidate)
    results = []
    for name, damaged, origin in local_variants(p, parent, candidate):
        p.need(damaged != candidate, 'actual whole executing-source damage')
        if name in ('rrelu/function-global-SSA-duplicate', 'rrelu/cross-block-free-reference', 'rrelu/unknown-support-call', 'rrelu/wrong-support-call-arity'):
            checker = load(HERE / 'check_source_abi.py', 'rrelu_complete_invalid_scope_check')
            try:
                checker.observe(p, damaged)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid function scope admitted: ' + name)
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
    p.need(len(results) == LOCAL_TOTAL and all(row['rejected_by_production_readers'] == 2 for row in results),
           'all232 actual-source mutations refused twice')
    return {'status': 'PASS_LOCAL_SOURCE_CONTROLS_ONLY', 'corrupted_candidates': LOCAL_TOTAL,
            'production_refusals': 2*LOCAL_TOTAL, 'controls': results, 'guards': guards,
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
    p = load(HERE / 'project.py', 'rrelu_production_source_project')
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
    print(json.dumps({'stage': 'RReLU-local-controls', 'mutants': LOCAL_TOTAL, 'production_refusals': 2*LOCAL_TOTAL}), flush=True)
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
    result = {'schema': 'heptatorch.rrelu-f32.source-controls.v1',
              'status': 'PASS_LOCAL_SOURCE_CONTROLS_ONLY' if args.local_only else 'PASS_SOURCE_CONTROLS_ONLY',
              'source_sha256': p.sha(candidate), 'functions': p.FUNCTIONS, 'source_proof': proof,
              'local_controls': local, 'inherited_controls': inherited, 'inherited_process': process,
              'inherited111_executions': 0 if args.local_only else 1,
              'corrupted_candidates': LOCAL_TOTAL + inherited_count, 'production_refusals': 2*LOCAL_TOTAL + 2*inherited_count,
              'all_inputs_unchanged': True, 'native_runtime_executed': False,
              'numerical_qualification_transferred': False, 'full_pytorch_rewrite_complete': False}
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'source_sha256', 'functions',
          'corrupted_candidates', 'production_refusals', 'inherited111_executions')}), flush=True)


if __name__ == '__main__':
    main()
