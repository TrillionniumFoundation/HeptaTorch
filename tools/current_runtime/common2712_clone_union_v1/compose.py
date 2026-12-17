#!/usr/bin/env python3
"""Compose three complete disjoint HIA successors of the same fixed parent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = '5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026'
FUNCTION = re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), ('ordinary complete input', str(path)))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, n) == getattr(after, n) for n in fields),
         ('stable complete input', str(path)))
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb'^fn ', raw, re.M)), 'all complete unique HIA functions')
    return result


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def combine(parent, variants, lock):
    need(identity(parent) == lock['parent'] and lock['parent']['sha256'] == PARENT, 'complete common2712 parent')
    before = functions(parent)
    need(len(before) == 2712, 'all common2712 functions')
    replacements, additions, proofs = {}, {}, []
    for spec, raw in zip(lock['variants'], variants):
        need(identity(raw) == spec['source'], ('whole generated variant', spec['name']))
        bodies = functions(raw)
        need(len(bodies) == spec['functions'] and set(before) <= set(bodies), 'entire variant census without removals')
        changed = {name: bodies[name] for name in before if bodies[name] != before[name]}
        extra = {name: body for name, body in bodies.items() if name not in before}
        need(set(changed) == set(spec['changed_functions']) and len(extra) == spec['added_functions'],
             ('entire explicitly reviewed variant change set', spec['name']))
        need(not set(changed) & set(replacements) and not set(extra) & (set(additions) | set(before)),
             'all three original change sets and addition namespaces are disjoint')
        replaced = FUNCTION.sub(lambda m: changed.get(m[1].decode(), m[0]), parent)
        suffix = b''.join(extra.values())
        need(replaced + suffix == raw, 'every variant byte is a full-body replacement or declared ordered addition')
        inverse = raw[:-len(suffix)]
        for name, body in reversed(list(changed.items())):
            need(inverse.count(body) == 1, 'one whole variant replacement')
            inverse = inverse.replace(body, before[name], 1)
        need(inverse == parent, 'every variant independently recovers every fixed parent byte')
        replacements.update(changed)
        additions.update(extra)
        proofs.append(dict(name=spec['name'], source=identity(raw),
                           changed_functions={n: identity(b) for n, b in changed.items()},
                           added_functions={n: identity(b) for n, b in extra.items()},
                           complete_parent_inverse=True, original_separators_and_order_preserved=True))
    need(len(variants) == len(lock['variants']) == 3, 'all three complete variants supplied')
    need(len(replacements) == 23 and len(additions) == 51, 'exact combined replacement and addition census')
    result = FUNCTION.sub(lambda m: replacements.get(m[1].decode(), m[0]), parent) + b''.join(additions.values())
    after = functions(result)
    need(len(after) == 2763 and set(after) == set(before) | set(additions), 'all 2763 combined functions')
    for name, body in before.items():
        if name not in replacements:
            need(after[name] == body, ('whole unaffected original function', name))
    inverse = result[:-sum(map(len, additions.values()))]
    for name, body in reversed(list(replacements.items())):
        need(inverse.count(body) == 1, 'one whole combined replacement')
        inverse = inverse.replace(body, before[name], 1)
    need(inverse == parent, 'every combined source byte inverses to the fixed common parent')
    return result, dict(complete_parent_inverse=True, variants=proofs,
                        changed_functions=list(replacements), added_functions=list(additions),
                        unchanged_parent_functions=2689)


def structural(parent, source, lock, captured):
    before, after = functions(parent), functions(source)
    checks = {}
    for key, spec in lock['checkers'].items():
        path = ROOT / spec['path']
        raw = read(path)
        need(identity(raw) == spec['identity'], ('whole original structural checker', key))
        captured[str(path)] = identity(raw)
        checks[key] = json.loads(raw) if key == 'contract' else module(path, 'clone_union_' + key)
    h, readonly = checks['functions'], checks['readonly']
    need(h.external(before) == h.external(after), 'all external machine dependencies unchanged')
    changed = {n: body for n, body in after.items() if before.get(n) != body}
    arities = {}
    for name, body in after.items():
        arguments = re.match(rb'^fn [^(]+\(([^)]*)\)', body)[1]
        arities[name] = len(arguments.split(b',')) if arguments else 0
    abi_calls = 0
    for name, body in changed.items():
        h.check_function(name, body)
        for arguments, target in re.findall(rb' = call\(([^)]*)\) \{"function":"([^\"]+)"\}', body):
            callee = target.decode()
            need(callee in after and arities[callee] == (len(arguments.split(b',')) if arguments else 0),
                 ('whole combined direct call ABI', name, callee))
            abi_calls += 1
    visited, stack = set(), []

    def visit(name):
        need(name not in stack, ('combined native direct-call cycle', stack + [name]))
        if name in visited:
            return
        stack.append(name)
        for m in CALL.finditer(after[name]):
            target = m[1].decode()
            if target in after:
                visit(target)
            else:
                need(target in h.external(before), 'only exact inherited machine dependencies')
        stack.pop()
        visited.add(name)

    for name in after:
        visit(name)
    need(len(visited) == len(after), 'complete combined native call graph')
    routes = checks['routes']
    old_routes, new_routes = routes.partition(before), routes.partition(after)
    # The complete symbolic router must remain identical. Its leaf body hash
    # necessarily changes for the explicitly extended typed clone command.
    # Normalize that one reviewed hash only, retaining every other route field.
    normalized = json.loads(json.dumps(new_routes))
    extended_handlers = {}
    for key, row in old_routes['exact_routes'].items():
        current = new_routes['exact_routes'][key]
        need(current['handler'] == row['handler'], 'every original opcode still selects the same complete handler')
        if current['handler_identity'] != row['handler_identity']:
            name = row['handler']
            need(name == 'rankn_clone_ad_command' and current['handler_identity'] == identity(after[name])
                 and row['handler_identity'] == identity(before[name]), 'only the full reviewed typed clone handler extends')
            normalized['exact_routes'][key]['handler_identity'] = row['handler_identity']
            extended_handlers[key] = dict(handler=name, original=row['handler_identity'], integrated=current['handler_identity'])
    need(len(extended_handlers) == 1 and normalized == old_routes,
         'entire original u64 routing partition and all other complete handler identities unchanged')
    original_readonly = readonly.readonly_closures(after, checks['contract'], SimpleNamespace(need=need))
    allow = checks['contract']['readonly_closures']['rankn_adview_common_private_base']['opcodes']
    roots = ['f64clone_leaf_valid', 'f64clone_copy_valid', 'f64clone_contract_matches', 'f64ad_node_valid']
    roots += ['typedclone2696_' + n for n in ('header', 'copy_structure', 'source_valid', 'copy_valid',
                                           'leaf_valid', 'leaf_census', 'owner_census')]
    extra_readonly = readonly.readonly_closures(after, {'readonly_closures': {
        n: {'opcodes': allow} for n in roots}}, SimpleNamespace(need=need))
    # No broad row-release wrapper is introduced by typed integration. The F64
    # change owns tensor_row_release; typed retention owns only collector sites.
    old_call = b'"function":"tensor_row_release"'
    new_call = b'"function":"typedclone2696_collector_dispatch"'
    need(before['graph_collect_since'].count(old_call) == after['graph_collect_since'].count(new_call) == 2,
         'only both original collector sites use typed retention')
    need(after['graph_collect_since'].replace(new_call, old_call) == before['graph_collect_since'],
         'entire original collector apart from two targeted calls')
    need(after['typedclone2696_collector_dispatch'].count(old_call) == 1,
         'non-typed collector dispatch retains current complete F64 release behavior')
    # The layout fix's complete original backward caller is now the F64 clone
    # fallback; declaration-only recovery proves its assignment order survives.
    alias = 'f64clone_previous_f64ad_backward'
    restored = after[alias].replace(('fn ' + alias + '(').encode(), b'fn f64ad_backward(', 1)
    need(restored == before['f64ad_backward'], 'whole original seed caller and assignment order remain in fallback')
    callers = sorted(n for n, body in after.items() if b'"function":"f64ad_seed"' in body)
    need(callers == [alias], 'the new seed is called only by the complete original backward fallback')
    return dict(functions_checked=len(changed), complete_direct_call_ABIs=abi_calls,
                complete_native_call_graph_acyclic=True, original_public_routes_preserved=True,
                extended_complete_leaf_handlers=extended_handlers,
                original_public_partition=old_routes, combined_public_partition=new_routes,
                original_readonly_allowlists_unchanged=True, original_readonly_closures=original_readonly,
                new_readonly_closures=extra_readonly, only_two_original_collector_sites_changed=True,
                complete_original_seed_caller_preserved_under_alias=True,
                seed_callers=callers, external_dependencies=sorted(h.external(after)))


def compose(parent_path, expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, 'the whole common2712 parent cannot be overridden')
    lock_raw = read(HERE / 'source-lock.json')
    lock = json.loads(lock_raw)
    need(lock['schema'] == 'heptatorch.common2712-clone-union.source-lock.v1', 'explicit complete union lock')
    parent = read(parent_path)
    need(identity(parent) == lock['parent'], 'complete fixed parent before generation')
    captured = {str(Path(parent_path).resolve()): identity(parent),
                str(HERE / 'source-lock.json'): identity(lock_raw), str(Path(__file__)): identity(read(__file__))}
    variants, reports = [], []
    for item in lock['variants']:
        path = ROOT / item['composer']
        raw = read(path)
        need(identity(raw) == item['composer_identity'], ('whole independently reviewed producer', item['name']))
        captured[str(path)] = identity(raw)
        generated, report = module(path, 'clone_union_variant_' + item['name']).compose(parent_path, PARENT)
        need(identity(generated) == item['source'], 'entire freshly generated variant matches fixed source')
        for source_path, pin in report['inputs'].items():
            expected = {key: pin[key] for key in ('bytes', 'sha256')}
            need(captured.setdefault(source_path, expected) == expected and identity(read(source_path)) == expected,
                 'all original complete variant producer inputs share one stable identity')
        variants.append(generated)
        reports.append(report)
    source, proof = combine(parent, variants, lock)
    need(identity(source) == lock['source'], 'entire fixed combined native source')
    structure = structural(parent, source, lock, captured)
    need(all(identity(read(path)) == pin for path, pin in captured.items()), 'all complete parent and producer bytes unchanged')
    return source, dict(schema='heptatorch.common2712-clone-union.source-admission.v1',
                        status='PASS_COMPLETE_COMMON2763_SOURCE_INVERSES_AND_COMBINED_CLOSURES',
                        parent=identity(parent), source=identity(source), functions=2763,
                        disjoint_union=proof, structure=structure, original_variant_reports=reports,
                        inputs=captured, all_inputs_unchanged=True,
                        native_executed=False, Torch_executed=False,
                        variant_runtime_qualification_transferred=False,
                        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('--parent', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'functions', 'source')}, sort_keys=True))


if __name__ == '__main__':
    main()
