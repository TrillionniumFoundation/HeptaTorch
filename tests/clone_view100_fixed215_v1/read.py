#!/usr/bin/env python3
"""Read all original100 actual references, layouts and gradients without Torch or processes."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('complete original100 reference replay forbids processes: ' + event)
    if event == 'import' and args and (args[0] == 'torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('complete original100 reference replay cannot import Torch')
sys.addaudithook(audit)

import argparse
import hashlib
import gzip
import itertools
import math
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON_SHA = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
if hashlib.sha256((FIXED / 'common.py').read_bytes()).hexdigest() != COMMON_SHA:
    raise AssertionError('whole fixed common source before loading')
spec = importlib.util.spec_from_file_location('cloneview100_pure_common', FIXED / 'common.py')
common = importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
need = common.need
CHECKS = {'python_matches', 'platform_matches', 'version_backend_matches',
          'git_matches_oracle_build_pin', 'distribution_version_matches', 'direct_url_matches',
          'direct_url_archive_sha256_matches', 'pip_report_url_matches',
          'pip_report_archive_sha256_matches', 'pip_report_version_matches', 'pip_report_requested'}
TENSOR_FIELDS = {'dtype', 'device', 'element_size', 'shape', 'strides', 'numel',
                 'storage_offset', 'storage_bytes', 'version', 'requires_grad', 'is_leaf',
                 'is_view', 'retains_grad', 'history_present', 'grad_is_none',
                 'tensor_identity', 'storage_identity', 'base_tensor_identity', 'logical', 'storage'}

class Inputs:
    def __init__(self):
        self.rows = {}
    def bind(self, path, expected=None, size=None):
        path = Path(path).resolve(strict=True)
        row = common.identity(path)
        if isinstance(expected, str):
            need(row['sha256'] == expected and (size is None or row['bytes'] == size), 'whole explicitly fixed input')
        elif expected is not None:
            need(common.simple(row) == expected, 'whole input size and digest')
        need(str(path) not in self.rows or self.rows[str(path)] == row, 'same complete physical input remains identical')
        self.rows[str(path)] = row
        return common.read(path, common.simple(row))
    def unchanged(self):
        common.unchanged(self.rows)

def complete_equal(left, right):
    with left.open('rb') as a, right.open('rb') as b:
        while True:
            x, y = a.read(common.CHUNK), b.read(common.CHUNK)
            need(x == y, 'every byte of original full custody before and after')
            if not x:
                return True

def verify(args):
    actual_root = args.actual.resolve(strict=True)
    inputs = Inputs()
    source_rows = common.source_manifest(HERE, args.source_manifest_sha256)
    source_rows.update(common.source_manifest(FIXED, FIXED_MANIFEST))
    for name, pin in source_rows.items():
        inputs.bind(name, common.simple(pin))
    environment_path = args.environment.resolve(strict=True)
    environment_raw = inputs.bind(environment_path, args.environment_sha256)
    environment = json.loads(environment_raw)
    need(environment['source_manifest_sha256'] == FIXED_MANIFEST, 'same complete fixed environment producer')
    prefix = Path(environment['private_prefix']).resolve(strict=True)
    repository = Path(environment['reference_repository']).resolve(strict=True)
    outer_raw = inputs.bind(actual_root / 'report.json')
    outer = json.loads(outer_raw)
    need(outer['status'] == 'PASS_ALL100_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY'
         and outer['source_manifest_sha256'] == args.source_manifest_sha256
         and outer['environment_path'] == str(environment_path)
         and outer['environment'] == common.bytes_pin(environment_raw)
         and outer['entire_before_after_custody_equal'] is True
         and outer['full_PyTorch_qualified'] is False
         and outer['native_executed'] is False
         and outer['previous_reference_raw_or_PASS_transferred'] is False,
         'whole actual completed outer reference scope')
    command = [str(prefix / 'bin/python3.12'), '-B', str(HERE / 'collect.py'),
               '--environment', str(environment_path), '--environment-sha256', args.environment_sha256,
               '--output', str(actual_root / 'reference')]
    receipt = json.loads(inputs.bind(actual_root / 'process/runner.json'))
    intent = json.loads(inputs.bind(actual_root / 'process/request-intent.json'))
    need(receipt == outer['process'] and common.complete_receipt(receipt, command)
         and intent == outer['request_intent'] == dict(argv=command, cwd=str(repository)),
         'whole original pidfd process receipt, true command and both EOF')
    for channel in ('stdout', 'stderr'):
        inputs.bind(actual_root / ('process/runner.' + channel),
            dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']))
    base_raw = inputs.bind(actual_root / 'reference/report.json', outer['original_provenance_report'])
    base = json.loads(base_raw)
    new_raw = inputs.bind(actual_root / 'reference/hundred-report.json', outer['actual_hundred_report'])
    actual = json.loads(new_raw)
    need(base['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
         and actual['status'] == 'OBSERVED_ALL100_ORIGINAL_CLONE_VIEW_REQUESTS_AND_GRADIENT_LIFECYCLES'
         and actual['original_provenance_report'] == common.bytes_pin(base_raw)
         and actual['oracle_provenance'] == base['oracle_provenance']
         and base['oracle_provenance']['status'] == 'PASS'
         and set(base['oracle_provenance']['checks']) == CHECKS
         and all(value is True for value in base['oracle_provenance']['checks'].values())
         and base['oracle_provenance']['lock_sha256'] == 'ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944',
         'every unchanged original predicate and exact fixed oracle lock')
    need(actual['actual_process'] == base['actual_process']
         and actual['actual_process']['pid'] == receipt['pid']
         and actual['actual_process']['argv'] == command
         and actual['actual_process']['cwd'] == str(repository)
         and actual['actual_process']['flags'] == dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0)
         and actual['actual_process']['python'] == common.identity(prefix / 'bin/python3.12')
         and actual['environment_path'] == str(environment_path)
         and actual['environment'] == common.bytes_pin(environment_raw)
         and actual['source_manifest_sha256'] == args.source_manifest_sha256
         and actual['audit'] == base['audit'] == dict(process_attempts=0)
         and actual['requested_cpu_capability'] == actual['actual_cpu_capability'].lower() == 'avx2'
         and actual['torch_threads'] == 1 and actual['new_physical_reference_environment'] is False
         and actual['existing_qualified_physical_environment_reused'] is True
         and actual['Torch_executed'] is True and actual['native_executed'] is False
         and actual['previous_reference_raw_or_PASS_transferred'] is False
         and actual['expected_outputs_computed_on_host'] is False
         and actual['full_PyTorch_qualified'] is False,
         'exact actual physical interpreter, flags, original process, explicit CPU scope and finite population')
    need(actual['actual_torch_module'] == base['actual_torch_module']
         == common.identity(prefix / 'lib/python3.12/site-packages/torch/__init__.py'),
         'complete actual Torch module identity')
    population = common.module(HERE / 'population.py', 'pure_original100_literal_requests')
    cases, source_proof = population.population(inputs.bind)
    need(actual['cases'] == cases and actual['original_input_source_proof'] == source_proof
         and actual['cases_observed'] == len(actual['rows']) == len(cases) == 100
         and actual['actual_backward_calls'] == 200 and actual['actual_original_view_requests'] == 140
         and actual['failures'] == [],
         'all original100 request cases and all140 unmodified view wire geometries')
    numeric = actual_root / 'reference/hundred'
    all_files = common.physical_files(numeric)
    recorded_blobs = actual['all_observed_blobs']
    expected_names = {'case-%03d.json.gz' % row['index'] for row in cases}
    expected_names |= {'blobs/' + digest + '.bin' for digest in recorded_blobs}
    need(set(all_files) == expected_names, 'all and only complete original100 case files and raw blobs')
    blobs = {}
    for digest, entry in recorded_blobs.items():
        need(set(entry) == {'bytes', 'sha256', 'path'} and entry['sha256'] == digest
             and entry['path'] == 'blobs/' + digest + '.bin', 'canonical complete actual raw blob')
        blobs[digest] = inputs.bind(numeric / entry['path'], common.simple(entry))
    used = set()
    def blob(entry):
        need(set(entry) == {'bytes', 'sha256', 'path'} and entry == recorded_blobs.get(entry['sha256']),
             'whole raw blob belongs to this exact actual process')
        used.add(entry['sha256'])
        raw = blobs[entry['sha256']]
        need(common.bytes_pin(raw) == common.simple(entry), 'every complete logical/storage byte')
        return raw
    def addresses(value):
        return [value['storage_offset'] + sum(i * stride for i, stride in zip(index, value['strides']))
                for index in itertools.product(*(range(size) for size in value['shape']))]
    def check_tensor(value, case):
        need(set(value) == TENSOR_FIELDS
             and value['dtype'] == {5: 'torch.float16', 6: 'torch.bfloat16'}[case['dtype']]
             and value['device'] == 'cpu' and value['element_size'] == 2
             and len(value['shape']) == len(value['strides']) == case['rank']
             and all(type(x) is int and x >= 0 for x in value['shape'] + value['strides'])
             and type(value['storage_offset']) is int and value['storage_offset'] >= 0
             and value['numel'] == math.prod(value['shape']) and 0 <= value['numel'] <= 6
             and type(value['version']) is int and value['version'] >= 0
             and all(type(value[key]) is bool for key in
                 ('requires_grad', 'is_leaf', 'is_view', 'retains_grad', 'history_present', 'grad_is_none'))
             and value['tensor_identity'].isdigit() and int(value['tensor_identity']) > 0
             and value['storage_identity'].isdigit() and int(value['storage_identity']) > 0
             and (value['base_tensor_identity'] is None or
                  (value['base_tensor_identity'].isdigit() and int(value['base_tensor_identity']) > 0)),
             'all complete observed Tensor geometry, flags and actual identities')
        logical, physical = blob(value['logical']), blob(value['storage'])
        at = addresses(value)
        need(len(logical) == 2 * value['numel']
             and len(physical) == value['storage_bytes'] <= 12 and len(physical) % 2 == 0
             and all(0 <= i < len(physical) // 2 for i in at)
             and logical == b''.join(physical[2*i:2*i+2] for i in at),
             'complete actual logical bits exactly select the recorded entire Storage')
    def walk(value, case):
        if isinstance(value, dict) and set(value) == TENSOR_FIELDS:
            check_tensor(value, case)
            return 1
        if isinstance(value, dict):
            return sum(walk(v, case) for v in value.values())
        if isinstance(value, list):
            return sum(walk(v, case) for v in value)
        return 0
    def decode_integer(raw, dtype):
        need(len(raw) % 2 == 0, 'whole actual gradient words')
        values = []
        for index in range(0, len(raw), 2):
            if dtype == 5:
                value = struct.unpack('<e', raw[index:index+2])[0]
            else:
                value = struct.unpack('<f', b'\0\0' + raw[index:index+2])[0]
            need(math.isfinite(value) and value.is_integer() and abs(value) <= 256,
                 'actual observed gradient is an exactly represented bounded integer')
            values.append(int(value))
        return values
    proofs = []
    all_snapshots = 0
    for index, case in enumerate(cases):
        record = actual['rows'][index]
        need(set(record) == {'index', 'path', 'status', 'uncompressed', 'compressed', 'tensor_snapshots'}
             and record['index'] == index and record['path'] == 'case-%03d.json.gz' % index
             and record['status'] == 'OBSERVED_COMPLETE_REAL_TORCH_CLONE_VIEW_CHAIN',
             'exact complete actual case census')
        compressed = inputs.bind(numeric / record['path'], record['compressed'])
        raw = gzip.decompress(compressed)
        need(common.bytes_pin(raw) == record['uncompressed'], 'all uncompressed original actual case bytes')
        row = json.loads(raw)
        need(row['index'] == index and row['spec'] == case and row['status'] == record['status']
             and row['expected_outputs_computed_on_host'] is False
             and row['numerical_values_from_actual_Torch'] is True
             and row['native_owner_or_heap_release_claimed'] is False
             and row['actual_backward_calls'] == 2 and row['RNG_unchanged'] is True,
             'literal request identity, original actual provenance and finite scope')
        count = walk(row, case)
        need(count == record['tensor_snapshots'] == row['tensor_snapshots'],
             'every actual Tensor snapshot was independently read')
        all_snapshots += count
        forward = row['forward']
        n = len(case['steps']) + 1
        need(len(forward) == n and forward[0]['label'] == 'leaf'
             and len(forward[0]['nodes']) == 1,
             'every requested construction has its complete ordered forward endpoint')
        leaf = forward[0]['nodes'][0]
        need(leaf['shape'] == case['leaf_shape'] and leaf['strides'] == case['leaf_strides']
             and leaf['storage_offset'] == 0 and leaf['storage_bytes'] == 12
             and leaf['version'] == 0 and leaf['is_leaf'] is True and leaf['requires_grad'] is True
             and leaf['history_present'] is False and leaf['retains_grad'] is False
             and leaf['is_view'] is False and leaf['base_tensor_identity'] is None
             and leaf['grad_is_none'] is True
             and blob(leaf['logical']).hex() == blob(leaf['storage']).hex() == case['leaf_literal_hex'],
             'complete exact original leaf bits, shape, Storage and flags')
        mappings = []
        for edge, step in enumerate(case['steps']):
            mark = forward[edge+1]
            need(mark['label'] == 'step-%d' % edge and mark['request'] == step
                 and len(mark['nodes']) == edge+2 and mark['nodes'][:-1] == forward[edge]['nodes'],
                 'all existing parent forward values/metadata remain unchanged at each construction')
            parent, current = mark['nodes'][-2:]
            need(current['shape'] == step['output_shape'] and current['storage_offset'] == 0
                 and current['requires_grad'] is True and current['retains_grad'] is True
                 and current['is_leaf'] is False and current['history_present'] is True
                 and current['grad_is_none'] is True and current['version'] == 0
                 and current['tensor_identity'] not in
                     [item['tensor_identity'] for item in mark['nodes'][:-1]],
                 'each actual new retained graph Tensor is distinct and has the requested shape')
            parent_addresses = addresses(parent)
            if step['operation'] == 'C':
                need(current['is_view'] is False and current['base_tensor_identity'] is None
                     and current['storage_identity'] != parent['storage_identity']
                     and blob(current['logical']) == blob(parent['logical'])
                     and current['storage_bytes'] == 2 * current['numel']
                     and sorted(addresses(current)) == list(range(current['numel'])),
                     'actual clone preserves every logical bit in a new dense nonoverlapping Storage')
                if sorted(parent_addresses) == list(range(parent['numel'])):
                    need(current['strides'] == parent['strides'],
                         'actual default preserve-format clone retains a dense nonoverlapping parent layout')
                mapping = list(range(parent['numel']))
            else:
                need(parent['is_view'] is False and len(set(parent_addresses)) == parent['numel']
                     and current['strides'] == step['strides']
                     and current['storage_offset'] == step['storage_offset']
                     and current['storage_bytes'] == parent['storage_bytes']
                     == 2 * step['native_requested_storage_elements']
                     and current['storage_identity'] == parent['storage_identity']
                     and current['is_view'] is True
                     and current['base_tensor_identity'] == parent['tensor_identity']
                     and blob(current['storage']) == blob(parent['storage']),
                     'entire original literal view geometry and actual parent Storage/base identity')
                inverse = {address: logical for logical, address in enumerate(parent_addresses)}
                need(all(at in inverse for at in addresses(current)), 'every view address belongs to its complete parent')
                mapping = [inverse[at] for at in addresses(current)]
            mappings.append(mapping)
        nodes = forward[-1]['nodes']
        seed = row['seed']
        need(seed['shape'] == case['seed_shape'] and seed['storage_offset'] == 0
             and seed['requires_grad'] is False and seed['history_present'] is False
             and seed['is_leaf'] is True and seed['grad_is_none'] is True
             and blob(seed['logical']).hex() == case['seed_literal_hex']
             and decode_integer(blob(seed['logical']), case['dtype']) == case['seed_literal_integers'],
             'all actual seed bytes match the original literal input')
        derivatives = [None] * n
        derivatives[-1] = list(case['seed_literal_integers'])
        for edge in reversed(range(n-1)):
            values = [0] * nodes[edge]['numel']
            need(len(derivatives[edge+1]) == len(mappings[edge]), 'complete independent observed-address edge')
            for value, target in zip(derivatives[edge+1], mappings[edge]):
                values[target] += value
            derivatives[edge] = values
        cycles = row['cycles']
        need(len(cycles) == 2 and len(row['clears']) == n and len(row['held_final']) == 2*n,
             'both backward cycles and every clear/held endpoint are preserved')
        for cycle in range(2):
            item = cycles[cycle]
            need(item['cycle'] == cycle and len(item['nodes']) == len(item['gradients']) == n
                 and len(item['held_all']) == n*(cycle+1), 'all actual nodes and gradient bindings after backward')
            for i in range(n):
                need(item['nodes'][i] == dict(nodes[i], grad_is_none=False),
                     'all graph Tensor forward bits and metadata are preserved by backward')
                gradient = item['gradients'][i]
                need(gradient['shape'] == nodes[i]['shape'] and gradient['requires_grad'] is False
                     and gradient['is_leaf'] is True and gradient['history_present'] is False
                     and gradient['grad_is_none'] is True
                     and decode_integer(blob(gradient['logical']), case['dtype']) == derivatives[i]
                     and gradient['tensor_identity'] not in [node['tensor_identity'] for node in nodes],
                     'every actual node gradient equals the independent exact observed-address pullback')
                if cycle:
                    need(gradient['tensor_identity'] != cycles[0]['gradients'][i]['tensor_identity'],
                         'actual new binding after clear differs from the still-held original gradient')
            need(item['held_all'] == cycles[0]['gradients'] + (item['gradients'] if cycle else []),
                 'complete held old gradients remain unchanged through the next backward')
        for i, item in enumerate(row['clears']):
            need(item['index'] == i and item['node'] == dict(nodes[i], grad_is_none=True)
                 and item['held_all'] == cycles[0]['gradients'],
                 'actual public clear removes binding and preserves each held old Tensor bit and metadata')
        need(row['held_final'] == cycles[0]['gradients'] + cycles[1]['gradients'],
             'all old and rebound gradient bytes survive until the recorded final hold endpoint')
        need([item['index'] for item in row['releases']] == case['graph_release_order'],
             'original alternating ascending/reverse public release order retained')
        before_node, before_grad = [True]*n, [True]*(2*n)
        for release in row['releases'] + [row['final']]:
            now_node, now_grad = release['tracked_node_wrapper_alive'], release['tracked_gradient_wrapper_alive']
            need(len(now_node) == n and len(now_grad) == 2*n
                 and all(type(value) is bool for value in now_node+now_grad)
                 and all(old or not new for old,new in zip(before_node,now_node))
                 and all(old or not new for old,new in zip(before_grad,now_grad)),
                 'all tracked actual wrapper lifetimes are complete and monotone')
            before_node, before_grad = now_node, now_grad
        need(not any(before_node+before_grad), 'all explicitly tracked Tensor wrappers end released')
        need(blob(row['rng']['before']) == blob(row['rng']['after']), 'all actual case RNG bytes remain unchanged')
        proofs.append(dict(index=index, case_id=case['case_id'], tensor_snapshots=count,
            actual_backward_calls=2, full_forward_nodes=n, every_node_gradient_checked=True,
            original_literal_view_requests_preserved=True, all_held_bytes_preserved=True,
            tracked_wrapper_release_only_not_native_heap_release=True,
            independent_exact_integer_pullback_from_actual_layouts=True,
            actual_forward_layouts=[dict(shape=value['shape'],strides=value['strides'],
                storage_offset=value['storage_offset'],storage_bytes=value['storage_bytes'])
                for value in nodes]))
    need(blob(actual['rng']['before']) == blob(actual['rng']['after'])
         and used == set(blobs) and all_snapshots == actual['tensor_snapshots'] == 7240,
         'all actual RNG/numerical blobs and all7240 Tensor snapshots consumed without omission')
    before_path, after_path = actual_root / 'complete-private-before.json', actual_root / 'complete-private-after.json'
    need(common.identity(before_path) == outer['complete_before']
         and common.identity(after_path) == outer['complete_after'], 'whole physical original custody proofs')
    complete_equal(before_path, after_path)
    before_raw = inputs.bind(before_path)
    inputs.bind(after_path, common.bytes_pin(before_raw))
    original_custody = json.loads(before_raw)
    custody = common.module(FIXED / 'custody.py', 'pure_cloneview100_current_complete_fixed_custody',
        dict(bytes=8581, sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'))
    current = custody.verify(environment_path, args.environment_sha256)
    need(current == original_custody, 'all17467 actual files and all12567 complete official members still match the original actual custody')
    current_pin = common.bytes_pin(common.encode(current))
    del current, original_custody, before_raw
    for rows in (outer['input_sources'], actual['input_sources'], actual['original_provenance_inputs'], base['inputs']):
        common.unchanged(rows)
        for path, row in rows.items():
            inputs.bind(path, common.simple(row))
    inputs.unchanged()
    need(AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'earliest actual pure audit saw no forbidden attempt')
    return dict(schema='heptatorch.clone-view-original100.complete-reference-replay.v1',
        status='PASS_ALL100_ACTUAL_REFERENCES_LAYOUTS_GRADIENTS_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS',
        cases=100, tensor_snapshots=all_snapshots, actual_backward_calls=200, proofs=proofs, source_manifest_sha256=args.source_manifest_sha256,
        original_actual_hundred_report=common.bytes_pin(new_raw),
        original_actual_provenance_report=common.bytes_pin(base_raw),
        original_actual_supervisor=common.bytes_pin(outer_raw),
        complete_current_custody=current_pin, original_custody_bytes_equal=True,
        all_complete_numerical_files_read=True, complete_numerical_files=len(all_files),
        complete_observed_blobs=len(blobs), inputs=inputs.rows, all_complete_inputs_unchanged=True,
        audit=AUDIT, native_executed=False, Torch_executed=False,
        observed_reference_values_from_actual_fixed_Torch=True,
        independent_exact_integer_consistency_model_computed_on_host=True,
        negative_zero_bits_not_normalized_in_original_evidence=True,
        previous_reference_raw_or_PASS_transferred=False, full_PyTorch_qualified=False,
        original_case_denominator=100, original_view_request_denominator=140)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--actual', type=Path, required=True)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--environment-sha256', required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual -I -S -B complete evidence reader')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        report = verify(args)
    except BaseException as error:
        report = dict(status='FAIL_COMPLETE_CLONE_VIEW100_REFERENCE_REPLAY', audit=AUDIT,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            native_executed=False, Torch_executed=False,
            full_PyTorch_qualified=False)
    common.save(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'cases', 'audit', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_ALL100_ACTUAL_REFERENCES_LAYOUTS_GRADIENTS_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
