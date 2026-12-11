#!/usr/bin/env python3
"""Reject every lifted parent mutation and damaged graph82 preserve allocation path."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PARENT_CONTROLS = 247


def load_project():
    import importlib.util
    path = HERE / 'project.py'
    spec = importlib.util.spec_from_file_location('expm1_preserve_controls_project', path)
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), p.__dict__)
    return p


def lift_parent(p, parent, damaged, candidate):
    if damaged == parent[:-1]:
        return candidate[:-1]
    if damaged == parent + b'\n':
        return candidate + b'\n'
    for name in (b'wrong_runtime', b'invalid_runtime', b'incorrect_runtime'):
        if damaged == parent.replace(b'heptatorch_runtime', name, 1):
            return p.replace(candidate, b'heptatorch_runtime\n', name + b'\n')
    old, bad, actual = p.bodies(parent), p.bodies(damaged), p.bodies(candidate)
    removed = old.keys() - bad.keys()
    changed = {name for name in old.keys() & bad.keys() if old[name] != bad[name]}
    p.need(not (bad.keys() - old.keys()) and len(removed | changed) == 1,
           'one complete original executing body changed or removed')
    name = next(iter(removed | changed))
    p.need(p.replace(parent, old[name], b'' if name in removed else bad[name]) == damaged,
           'all other parent bytes identical')
    expected = p.patch_body(old[name]) if name == p.TARGET else old[name]
    p.need(actual[name] == expected, 'entire actual executing body before mutation')
    replacement = b'' if name in removed else (
        p.patch_body(bad[name], flexible=True) if name == p.TARGET else bad[name])
    return p.replace(candidate, actual[name], replacement)


def variants(p, candidate):
    rows = p.bodies(candidate)
    body = rows[p.TARGET]
    result = [
        ('truncated-source', candidate[:-1], False, False),
        ('extra-source-byte', candidate + b'\n', False, False),
        ('changed-envelope', candidate.replace(b'heptatorch_runtime', b'incorrect_runtime', 1), False, False),
        ('complete-old-marker-restored', p.replace(candidate, body, p.read(HERE / 'parent-marker.hepta')), True, False),
        ('missing-complete-marker', p.replace(candidate, body, b''), False, False),
    ]
    edits = [
        ('wrong-graph81', b'expm1_preserve_graph:u64 = const() {"value":82}', b'expm1_preserve_graph:u64 = const() {"value":81}'),
        ('wrong-graph83', b'expm1_preserve_graph:u64 = const() {"value":82}', b'expm1_preserve_graph:u64 = const() {"value":83}'),
        ('reversed-selection', b'compare.eq(v61,expm1_preserve_graph)', b'compare.ne(v61,expm1_preserve_graph)'),
        ('unconditional-selection', b'compare.eq(v61,expm1_preserve_graph)', b'compare.eq(v61,v61)'),
        ('drop-existing-domain', b'bool.or(expm1_preserve_previous,expm1_preserve_selected)', b'bool.or(expm1_preserve_selected,expm1_preserve_selected)'),
        ('drop-new-domain', b'bool.or(expm1_preserve_previous,expm1_preserve_selected)', b'bool.or(expm1_preserve_previous,expm1_preserve_previous)'),
        ('wrong-mark-field552', b'v167:u64 = const() {"value":544}', b'v167:u64 = const() {"value":552}'),
        ('write-zero-marker', b'v169:u64 = const() {"value":1}', b'v169:u64 = const() {"value":0}'),
        ('write-wrong-parent-field', b'call(v153,v168,v169) {"function":"putw"}', b'call(v153,v159,v169) {"function":"putw"}'),
        ('skip-prior-dview-domain', b'call(v0,v1,v2) {"function":"dview_previous_mark_preserve_targets"}', b'const() {"value":1}'),
        ('stale-output-mark-selected', b'compare.eq(v47,v35)', b'compare.ne(v47,v35)'),
        ('dead-parent-admitted', b'compare.eq(v109,v110)', b'compare.ne(v109,v110)'),
        ('empty-parent-marked', b'compare.ne(v150,v151)', b'compare.eq(v150,v151)'),
        ('skip-original-error9', b'v146:u64 = const() {"value":9}', b'v146:u64 = const() {"value":0}'),
        ('wrong-parent-edge', b'call(v81,v84,v91) {"function":"gradient_parent_at"}', b'call(v81,v84,v84) {"function":"gradient_parent_at"}'),
    ]
    for label, before, after in edits:
        result.append((label, p.replace(candidate, body, p.replace(body, before, after)), True, False))
    for label, name in [('duplicate-current-block-ssa', b'v61'), ('duplicate-cross-block-ssa', b'v4')]:
        changed = body.replace(b'expm1_preserve_graph', name)
        p.need(changed != body, 'actual full-function binder mutation')
        result.append((label, p.replace(candidate, body, changed), False, False))
    insertion = b'block preserve_negative_arity(' + b','.join(
        ('negative' + str(i) + ':u64').encode() for i in range(17)) + b')\n  ret(negative0)\n'
    result.append(('seventeen-block-parameters', p.replace(candidate, body, body[:-4] + insertion + b'end\n'), False, True))
    # An unchanged physical ownership guard is in the admitted source domain too.
    old = rows['dview_trim_preserve']
    damaged = old.replace(b'{"value":9}', b'{"value":0}', 1)
    p.need(damaged != old, 'actual fixed constructor error code')
    result.append(('weaken-unchanged-dview-guard', p.replace(candidate, old, damaged), True, False))
    p.need(len(result) == len({r[0] for r in result}), 'unique repair controls')
    return result


def contract_controls(p, parent):
    original_read = p.read
    raw = original_read(HERE / 'source-contract.json')
    value = json.loads(raw)
    variants = []
    def add(name, change):
        item = json.loads(raw)
        change(item)
        variants.append((name, item))
    add('unknown-contract-field', lambda d: d.update(unknown_field=True))
    add('missing-contract-field', lambda d: d.pop('only_new_graph82_preserve_membership'))
    add('wrong-parent-source', lambda d: d.update(parent_source_sha256='0' * 64))
    add('wrong-candidate-source', lambda d: d.update(source_sha256='0' * 64, candidate_source_sha256='0' * 64))
    add('extra-changed-function', lambda d: d['changed_functions'].append('incoming_construct'))
    add('native-credit', lambda d: d.update(native_execution_performed=True))
    add('wrong-body-pin', lambda d: d['body_inputs'].update({'marker.hepta': '0' * 64}))
    add('unknown-local-input', lambda d: d['local_inputs'].update({'extra.py': '0' * 64}))
    results = []
    for name, modified in variants:
        encoded = (json.dumps(modified, sort_keys=True, indent=2) + '\n').encode()
        def substituted(path, expected=None):
            if Path(path) == HERE / 'source-contract.json':
                p.need(expected is None or p.sha(encoded) == expected, 'modified whole contract hash')
                return encoded
            return original_read(path, expected)
        p.read = substituted
        try:
            try:
                p.verify_inputs()
                p.apply_extension(parent)
            except (ValueError, KeyError, AssertionError):
                results.append({'name': name, 'sha256': p.sha(encoded), 'production_refused': True})
            else:
                raise AssertionError('damaged source contract admitted: ' + name)
        finally:
            p.read = original_read
    p.need(original_read(HERE / 'source-contract.json') == raw, 'contract controls never write production')
    return results


def run_local(p, parent, candidate):
    previous = p.base()
    frozen = previous.contract()
    old_controls = p.module(previous.HERE / 'source_controls.py',
        frozen['local_inputs']['source_controls.py'], 'expm1_preserve_original247_controls')
    inherited = old_controls.local_variants(previous, previous.recover_parent(parent), parent)
    p.need(len(inherited) == PARENT_CONTROLS, 'all247 complete frozen parent controls')
    cases = [('parent1104/' + label, lift_parent(p, parent, bad, candidate), False, False,
              {'parent_mutant_sha256': p.sha(bad), 'original': origin})
             for label, bad, origin in inherited]
    cases += [('preserve/' + label, bad, semantic, parser, {})
              for label, bad, semantic, parser in variants(p, candidate)]
    model = p.module(HERE / 'semantic_model.py', p.contract()['local_inputs']['semantic_model.py'],
                     'expm1_preserve_complete_marker_model')
    model_report = model.check(p, candidate)
    abi = p.module(previous.HERE / 'check_source_abi.py',
        frozen['local_inputs']['check_source_abi.py'], 'expm1_preserve_original_static_abi')
    interfaces = abi.observe(p, candidate)
    build_path = HERE.parent / 'build.py'
    builder = p.module(build_path, '9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d',
                       'expm1_preserve_original_parser')
    builder.parse_source(candidate)
    records = []
    semantic_refusals = 0
    for label, damaged, semantic, parser_required, origin in cases:
        p.need(damaged != candidate, 'whole actual executing candidate damaged')
        refused = 0
        for reader in (lambda: p.recover_parent(damaged), lambda: p.verify_parent(parent, damaged)):
            try:
                reader()
            except (ValueError, KeyError):
                refused += 1
            else:
                raise AssertionError('damaged full source admitted: ' + label)
        record = dict(name=label, sha256=p.sha(damaged), origin=origin,
                      production_refusals=refused)
        if semantic:
            try:
                model.check(p, damaged, compact=True)
            except (ValueError, KeyError):
                record['actual_marker_model_refused'] = True
                semantic_refusals += 1
            else:
                raise AssertionError('damaged marker semantics admitted: ' + label)
        if 'duplicate-' in label:
            try:
                abi.observe(p, damaged)
            except ValueError:
                record['whole_function_ssa_refused'] = True
            else:
                raise AssertionError('duplicate actual binder admitted')
        if parser_required:
            try:
                builder.parse_source(damaged)
            except ValueError as exc:
                p.need('block exceeds parameter limit' in str(exc), 'unchanged original parser boundary')
                record['fixed_parser_refused'] = True
            else:
                raise AssertionError('fixed17 parameter boundary not enforced')
        records.append(record)
    p.need(len(records) == len({row['name'] for row in records})
           and all(row['production_refusals'] == 2 for row in records),
           'all distinct actual-source mutants refused by both production readers')
    contracts = contract_controls(p, parent)
    return dict(
        status='PASS_EXPM1_PRESERVE_LOCAL_SOURCE_CONTROLS_ONLY',
        source_sha256=p.sha(candidate), functions=p.FUNCTIONS,
        inherited_expm1104_corruptions=PARENT_CONTROLS,
        preserve_corruptions=len(records) - PARENT_CONTROLS,
        corrupted_candidates=len(records), production_refusals=2 * len(records),
        semantic_mutations_refused=semantic_refusals,
        contract_mutations_refused=len(contracts), contract_controls=contracts,
        controls=records, complete_marker_model=model_report, static_interfaces=interfaces,
        all_actual_ownership_refusal_bodies_unchanged=True,
        inherited111_executions=0, native_runtime_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--parent-source', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if not (sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
            and not sys.flags.optimize and __debug__):
        raise ValueError('isolated unoptimized CPython3.12')
    p = load_project()
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    candidate = p.apply_extension(parent)
    result = run_local(p, parent, candidate)
    p.need(all(p.read(path) == raw for path, raw in watched.items()), 'all source inputs unchanged')
    result['all_inputs_unchanged'] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in
          ('status', 'source_sha256', 'functions', 'corrupted_candidates',
           'production_refusals', 'semantic_mutations_refused', 'contract_mutations_refused')}), flush=True)


if __name__ == '__main__':
    main()
