#!/usr/bin/env python3
"""Compose a bounded Half clone donor with the complete current typed-view runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

BASE_PIN = {"bytes": 9389554, "sha256": "66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95"}
DONOR_PIN = {"bytes": 9401638, "sha256": "12ec3417d71801273b51e27e98db4808d157c7ed2fe688c45496ac7cc60636a0"}
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
PREFIX = 'unifiedhalf2876_'
CHANGED = ('typed_descriptor', 'leaf_requires_grad', 'scalar_previous_typed_from_wire',
           'typed_clone', 'gradient_assign', 'backward_execute', 'scalar_previous_dtype_audit',
           'u1542_rankn_adview_admit', 'tensor_row_release', 'dtype_original_graph_node_release',
           'command_argument')
ROOTS = ('halfad2774_geometry', 'halfad2774_leaf_valid')
SCOPE = '''fn unifiedhalf2876_selected(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  selected:u64 = call(start_s,start_node) {"function":"halfclone2806_selected"}
  one:u64 = const() {"value":1}
  found:bool = compare.eq(selected,one)
  branch found validate(start_s,start_node) no()
block validate(validate_s:mutbuf,validate_node:u64)
  valid:u64 = call(validate_s,validate_node) {"function":"halfclone2806_node_valid"}
  ret(valid)
block no()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode('ascii')
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bodies(source, count=None):
    matches = list(FUNCTION.finditer(source))
    result = {m[1]: m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(r'^fn ', source, re.M)), 'unique entire function population')
    if count is not None:
        need(len(matches) == count, 'exact function count')
    return result


def rename(body, old, new):
    before, after = 'fn '+old+'(', 'fn '+new+'('
    need(body.startswith(before) and body.count(before) == 1, 'whole function declaration rename')
    return body.replace(before, after, 1)


def redirect(body, old, new):
    before, after = '"function":"'+old+'"', '"function":"'+new+'"'
    need(before in body and after not in body, 'exact call rebind '+old)
    return body.replace(before, after)


def compose(base_raw, donor_raw, checker):
    need(pin(base_raw) == BASE_PIN, 'exact whole2876 base')
    need(pin(donor_raw) == DONOR_PIN, 'exact whole2835 donor')
    base, donor = base_raw.decode('ascii'), donor_raw.decode('ascii')
    old, take = bodies(base, 2876), bodies(donor, 2835)
    need(not any(name.startswith(PREFIX) for name in old | take), 'fresh integration namespace')
    roots = set(ROOTS) | {n for n in take if n.startswith('halfclone2806_') and not n.startswith('halfclone2806_previous_')}
    closure = set(roots)
    todo = list(roots)
    while todo:
        name = todo.pop()
        need(name not in old, 'no donor helper overwrites base')
        for _, called in CALL.findall(take[name]):
            if called in take and called not in old and called not in closure:
                closure.add(called)
                todo.append(called)
    need(len(closure) == 20, 'exact20 new closed donor helpers')
    added = {name: take[name] for name in take if name in closure}
    aliases = {name: PREFIX+'previous_'+name for name in CHANGED}
    for name, alias in aliases.items():
        added[alias] = rename(old[name], name, alias)
    added[PREFIX+'selected'] = SCOPE
    modified = {name: take[name] for name in CHANGED}
    for name in CHANGED:
        for prior in ('halfad2774_previous_'+name, 'halfclone2806_previous_'+name):
            if '"function":"'+prior+'"' in modified[name]:
                modified[name] = redirect(modified[name], prior, aliases[name])
    # Retain all2876 routes outside the validated leaf/clone-only donor domain.
    narrowed = ('typed_clone', 'gradient_assign', 'backward_execute',
                'tensor_row_release', 'dtype_original_graph_node_release')
    for name in narrowed:
        modified[name] = redirect(modified[name], 'halfclone2806_selected', PREFIX+'selected')
    incoming = 'clonemix2670_previous_stridedchain2414_incoming_valid'
    need(rename(take[incoming], incoming, 'stridedchain2414_incoming_valid') == old['stridedchain2414_incoming_valid'],
         'entire donor incoming census equals current base body')
    modified['tensor_row_release'] = redirect(modified['tensor_row_release'], incoming, 'stridedchain2414_incoming_valid')
    # These two donor public bodies are exact bounded extensions of2876.
    need(take['scalar_previous_dtype_audit'] == redirect(old['scalar_previous_dtype_audit'],
          'f64ad_global_dtype_audit', 'halfclone2806_global_dtype_audit'), 'exact audit extension')
    wire_before = '  v121:bool = bool.and(f64ad_non_float,v120)\n'
    wire_after = ('  halfad_five:u64 = const() {"value":5}\n'
        '  halfad_six:u64 = const() {"value":6}\n'
        '  halfad_not_half:bool = compare.ne(v110,halfad_five)\n'
        '  halfad_not_bf16:bool = compare.ne(v110,halfad_six)\n'
        '  halfad_not_float1:bool = bool.and(f64ad_non_float,halfad_not_half)\n'
        '  halfad_not_float2:bool = bool.and(halfad_not_float1,halfad_not_bf16)\n'
        '  v121:bool = bool.and(halfad_not_float2,v120)\n')
    need(old['scalar_previous_typed_from_wire'].count(wire_before) == 1 and
         old['scalar_previous_typed_from_wire'].replace(wire_before, wire_after, 1) == take['scalar_previous_typed_from_wire'],
         'exact Half wire constructor extension')
    result = base
    for name, body in modified.items():
        need(result.count(old[name]) == 1, 'unique whole base replacement')
        result = result.replace(old[name], body, 1)
    suffix = ''.join(added.values())
    result += suffix
    current = bodies(result, 2908)
    inverse = result[:-len(suffix)]
    for name in reversed(CHANGED):
        preserved = rename(current[aliases[name]], aliases[name], name)
        need(preserved == old[name], 'complete base body preserved '+name)
        need(inverse.count(modified[name]) == 1, 'unique inverse whole function')
        inverse = inverse.replace(modified[name], preserved, 1)
    need(inverse == base and pin(inverse) == BASE_PIN, 'every original2876 source byte recovered')
    need(all(current[n] == body for n, body in old.items() if n not in CHANGED), 'all2865 unselected base functions unchanged')
    need(FUNCTION.sub('', result) == FUNCTION.sub('', base), 'all nonfunction envelope bytes unchanged')
    edges = {n: {callee for _, callee in CALL.findall(body)} for n, body in current.items()}
    arities = {m[1]: len(m[2].split(',')) if m[2] else 0 for m in FUNCTION.finditer(result)}
    external = {'cg_putw':3,'rng_next':1,'rng_next64':1,'rng_restore':3,'rng_seed':2,
                'rng_unit32':1,'rng_unit64':1,'round_bf16':1,'round_f16':1}
    arities.update(external)
    need(set().union(*edges.values()) - current.keys() == set(external), 'same nine native externals')
    calls = 0
    for name, body in current.items():
        for arguments, callee in CALL.findall(body):
            need(callee in arities and arities[callee] == (len(arguments.split(',')) if arguments else 0),
                 'complete native call arity '+name+' -> '+callee)
            calls += 1
        checker.check_function(name, body.encode('ascii'))
    active, done = set(), set()
    def visit(name):
        need(name not in active, 'acyclic whole native callgraph '+name)
        if name in done:
            return
        active.add(name)
        for callee in sorted(edges[name] & current.keys()):
            visit(callee)
        active.remove(name)
        done.add(name)
    for name in sorted(current):
        visit(name)
    readonly = set()
    todo = [PREFIX+'selected']
    while todo:
        name = todo.pop()
        if name in readonly:
            continue
        readonly.add(name)
        need(not re.search(r'\b(buffer\.store|buffer\.try_new|owner\.drop|buf\.store|store\.|mutbuf\.|mem\.)', current[name]), 'pure selector operation closure')
        need(not (edges[name] - current.keys()), 'selector has no external call')
        need(not (edges[name] & {'putw','so_put','so_uput','terror','typed_store','bump_version','set_byte','cg_putw'}),
             'read-only selection closure '+name)
        todo.extend(edges[name] & current.keys())
    report = dict(schema='heptatorch.combined-half-layout.source.v1', status='PASS_COMPLETE_COMPOSED_SOURCE_ONLY',
        parent=BASE_PIN, donor=DONOR_PIN, source=pin(result), functions=len(current), parent_functions=2876,
        changed_functions=list(CHANGED), added_functions=list(added), complete_original_public_function_aliases=aliases,
        unchanged_parent_functions=2865, complete_parent_inverse=True, whole_native_callgraph_acyclic=True,
        all_new_direct_call_arities_verified=True, all_function_SSA_and_block_arities_checked=True,
        native_calls_checked=calls, selector_readonly_closure_functions=len(readonly),
        donor_helper_count=len(closure), donor_helpers_unchanged=True, base_incoming_census_whole_body_equal=True,
        selected_domain='valid low-rank Half/BFloat16 leaf or ordinary clone chain',
        narrowed_public_routes=list(narrowed), unselected_routes='complete original2876 public bodies',
        donor_functions={name:pin(take[name]) for name in closure | set(CHANGED) | {incoming}},
        native_executed=False, runtime_qualified=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return result.encode('ascii'), report, ''.join(list(modified.values())+list(added.values())).encode('ascii')


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--donor',type=Path,required=True)
    p.add_argument('--checker',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    checker_raw=a.checker.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7', 'original full source checker')
    spec=importlib.util.spec_from_file_location('combined_half_source_checker',a.checker)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    raw,report,delta=compose(a.base.read_bytes(),a.donor.read_bytes(),checker)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'aggregate.hepta').write_bytes(raw)
    (a.output/'complete-delta.hepta').write_bytes(delta)
    (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source','functions','complete_parent_inverse')}))

if __name__=='__main__':
    main()
