#!/usr/bin/env python3
"""Compare complete already-recorded native and Torch observations without execution.

This reader reports observation equality only. The caller independently admits
the original reference process/runtime custody and supplies its exact two whole
file SHA256 pins. No imported Torch/HIA computation or new child is involved.
"""
import argparse
import hashlib
import json
from pathlib import Path

SOURCE_SHA = '2280f308744eca43f5901f0143dbdd088b1c30b016bd49705a7fbdb2c5a1cf08'
BINARY_SHA = '1b57d050cdac42c4269357bafed662062467c5c4c474b88e5dbfc7634c635824'
PLAN_SHA = 'bb511358c915f4d1ffbb162ee0bb904414eb649a8e3c65da96e3e55da5073b72'
FIELDS = {'shape', 'strides', 'numel', 'storage_offset', 'storage_bytes', 'version',
    'requires_grad', 'is_leaf', 'grad_fn', 'physical_hex', 'logical_hex', 'contiguous',
    'channels_last', 'dtype', 'element_width', 'is_view', 'base_is_none'}
ORDERS = ('source_then_output', 'output_then_source')

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native', required=True)
    parser.add_argument('--reference', required=True)
    parser.add_argument('--reference-report-sha256', required=True)
    parser.add_argument('--reference-observations-sha256', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    native = Path(args.native); reference = Path(args.reference); output = Path(args.output)
    need(not output.exists(), 'new comparison report path')
    nraw = (native / 'report.json').read_bytes(); nr = json.loads(nraw)
    need(nr['status'] == 'PASS_NATIVE_INTEGER_MODEL_AND_OWNER_ONLY'
         and nr['source_sha256'] == SOURCE_SHA and nr['binary_sha256'] == BINARY_SHA
         and nr['cases'] == 72 and nr['lifecycle_instances'] == 144,
         'complete actual own2044 finite native report')
    rraw = (reference / 'observer-report.json').read_bytes(); rr = json.loads(rraw)
    oraw = (reference / 'observations.jsonl').read_bytes(); lines = oraw.splitlines(keepends=True)
    need(pin(rraw)['sha256'] == args.reference_report_sha256
         and pin(oraw)['sha256'] == args.reference_observations_sha256,
         'two complete external reference pins supplied by the caller')
    need(rr['schema'] == 'heptatorch.transpose2026.reference72-observer.v1'
         and rr['original_recipe_sha256'] == PLAN_SHA and rr['original_recipes'] == 72
         and rr['lifetime_instances'] == len(rr['rows']) == len(lines) == 144,
         'all original72 reference cases and both release orders')
    plan_raw = (Path(__file__).resolve().parent / 'original-validation-plan.json').read_bytes()
    need(pin(plan_raw)['sha256'] == PLAN_SHA, 'original whole recipe identity')
    recipes = json.loads(plan_raw)['finite_cases']
    native_rows = {(row['case_id'], row['order']): row for row in nr['cases_result']}
    need(len(native_rows) == 144, 'unique native case/order identities')
    comparisons, differences, inputs = [], [], []
    field_comparisons = 0
    for index, (line, ledger) in enumerate(zip(lines, rr['rows'])):
        need(line.endswith(b'\n') and pin(line) == {'bytes': ledger['bytes'], 'sha256': ledger['sha256']},
             'exact original reference line framing and complete ledger identity')
        row = json.loads(line); key = (index // 2, ORDERS[index % 2])
        need((row['case_id'], row['order']) == (ledger['case_id'], ledger['order']) == key,
             'complete ordered reference identities')
        need(row['recipe'] == recipes[key[0]]
             and native_rows[key]['recipe_sha256'] == pin(canonical(row['recipe']))['sha256'],
             'same complete original recipe without a derived expectation')
        case_path = native / ('case-%03d-%s' % key)
        actual_raw = (case_path / 'observations.json').read_bytes()
        actual = json.loads(actual_raw)
        inputs.append(dict(file=str(case_path / 'observations.json'), **pin(actual_raw)))
        groups = [event for event in actual['structural'] if 'snapshots' in event]
        begin = len(differences)
        if row['status'] != 'ok':
            differences.append(dict(case_id=key[0], order=key[1], kind='upstream-error',
                                    stage=row['stage'], error=row.get('error')))
            comparisons.append(dict(case_id=key[0], order=key[1], equality=False,
                                    reason='actual upstream observation failed'))
            continue
        need([x['label'] for x in groups] == [x['label'] for x in row['timeline']],
             'all original observation stages are present once in exact order')
        snapshots = 0
        for actual_group, reference_group in zip(groups, row['timeline']):
            label = actual_group['label']
            need(set(actual_group['snapshots']) == set(reference_group['snapshots']),
                 ('complete survivor-role population', key, label))
            for role, expected in reference_group['snapshots'].items():
                seen = actual_group['snapshots'][role]
                need(set(seen) == set(expected) == FIELDS, 'all original17 fields present')
                snapshots += 1
                for field in sorted(FIELDS):
                    field_comparisons += 1
                    if seen[field] != expected[field]:
                        differences.append(dict(case_id=key[0], order=key[1], stage=label,
                            role=role, field=field, native=seen[field], reference=expected[field]))
            need(set(actual_group['relations']) == set(reference_group['relations']),
                 'complete pairwise public-wrapper and storage relations')
            for pair, relationship in reference_group['relations'].items():
                seen = actual_group['relations'][pair]
                for field in ('same_tensor', 'same_storage'):
                    if seen[field] != relationship[field]:
                        differences.append(dict(case_id=key[0], order=key[1], stage=label,
                            pair=pair, field=field, native=seen[field], reference=relationship[field]))
            need(reference_group['weak_liveness'] == {role: role in reference_group['snapshots']
                   for role in reference_group['weak_liveness']},
                 'reference public wrappers live exactly until their recorded release')
        need(snapshots == row['snapshots'] == ledger['snapshots'] == native_rows[key]['snapshots'],
             'whole original snapshot denominator')
        need(not any(row['final_weak_liveness'].values()), 'reference final wrapper reclamation')
        comparisons.append(dict(case_id=key[0], order=key[1], snapshots=snapshots,
                                equality=len(differences) == begin))
    result = dict(schema='heptatorch.transpose2044.full-observation-comparison.v1',
        status='PASS_COMPLETE_OBSERVATION_EQUALITY' if not differences else 'FAIL_OBSERVATION_DIFFERENCES',
        cases=72, lifetime_instances=144, snapshot_fields=17, compared_fields=field_comparisons,
        source_sha256=SOURCE_SHA, native_sha256=BINARY_SHA, native_report=pin(nraw),
        reference_report=pin(rraw), reference_observations=pin(oraw),
        native_case_inputs=inputs, comparisons=comparisons, differences=differences,
        new_native_processes=0, Torch_imported=False,
        reference_runtime_custody_must_be_verified_separately=True,
        complete_autograd_or_OOM_qualification=False)
    with output.open('xb') as stream:
        stream.write((json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode())
    print(json.dumps({k: v for k, v in result.items() if k not in
        ('native_case_inputs', 'comparisons', 'differences')}, sort_keys=True))
    return 0 if not differences else 1

if __name__ == '__main__':
    raise SystemExit(main())
