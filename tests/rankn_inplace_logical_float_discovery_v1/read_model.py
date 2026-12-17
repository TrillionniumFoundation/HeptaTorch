#!/usr/bin/env python3
"""Read every actual observation and interpret the complete new scalar HIA body."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import re
import sys

SOURCE = Path('/tmp/HeptaTorch-inplace-float-not-discovery-source-v2')
ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
KERNEL = ROOT / 'tools/current_runtime/rankn_inplace_logical_float_v1/algorithms.hepta'
KERNEL_SHA = '6227ba67769bbe897f2d9ac5c0fbaede51f52c124309c1aba557979d9f95215d'
OVERLAP = 'unsupported operation: more than one element of the written-to tensor refers to a single memory location. Please clone() the tensor before performing the operation.'
NAMES = {0: ('torch.float32', 'Float'), 4: ('torch.float64', 'Double'),
         5: ('torch.float16', 'Half'), 6: ('torch.bfloat16', 'BFloat16')}
CHECKED_SNAPSHOT_KEYS = {'shape', 'strides', 'offset', 'numel', 'element_bytes', 'dtype',
                         'physical_hex', 'logical_words', 'version', 'requires_grad', 'grad_fn'}


def need(ok, label):
    if not ok:
        raise ValueError(label)


def ident(path):
    path = Path(path)
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def hia_program(raw):
    need(hashlib.sha256(raw).hexdigest() == KERNEL_SHA, 'complete actual new scalar HIA bytes')
    lines = raw.decode().splitlines()
    need(lines[0] == 'fn rankn_inplace_logical_float_value(word:u64,dtype:u64) -> (u64) effects(read,write,trap) entry(start)' and
         lines[1] == 'block start(word:u64,dtype:u64)' and lines[-1] == 'end', 'complete single-block scalar signature')
    program, defined, returned = [], {'word', 'dtype'}, None
    for line in lines[2:-1]:
        if line.strip().startswith('ret('):
            need(returned is None and line == '  ret(result)', 'one final scalar return')
            returned = 'result'
            continue
        need(returned is None, 'no instruction follows scalar return')
        found = re.fullmatch(r'  ([A-Za-z_][A-Za-z_0-9]*):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?', line)
        need(found is not None, 'all scalar HIA instructions parsed without omissions')
        name, kind, op, operands, attributes = found.groups()
        args = tuple(operands.split(',')) if operands else ()
        need(name not in defined and set(args) <= defined, 'unique SSA and complete dependencies')
        if op == 'const':
            value = json.loads(attributes)
            need(kind == 'u64' and not args and set(value) == {'value'} and type(value['value']) is int and 0 <= value['value'] < 1 << 64, 'exact u64 constant')
            data = value['value']
        else:
            need(attributes is None and op in ('compare.eq', 'bit.and', 'select'), 'complete allowed scalar instruction')
            need(len(args) == (3 if op == 'select' else 2), 'scalar instruction operand count')
            need(kind == ('bool' if op == 'compare.eq' else 'u64'), 'scalar instruction output type')
            data = None
        program.append((name, op, args, data))
        defined.add(name)
    need(returned == 'result' and returned in defined and len(program) == 21, 'all twenty-one scalar instructions and return')
    return program


def value(program, word, dtype):
    values = {'word': word, 'dtype': dtype}
    for name, op, args, data in program:
        if op == 'const': result = data
        elif op == 'compare.eq': result = values[args[0]] == values[args[1]]
        elif op == 'bit.and': result = values[args[0]] & values[args[1]]
        else:
            need(type(values[args[0]]) is bool, 'actual select condition type')
            result = values[args[1]] if values[args[0]] else values[args[2]]
        values[name] = result
    return values['result']


def offsets(shape, strides, offset):
    for point in itertools.product(*(range(size) for size in shape)):
        yield offset + sum(a * b for a, b in zip(point, strides))


def snap(shape, strides, offset, raw, width, dtype, version, requires, grad):
    words = [raw[pos * width:(pos + 1) * width].hex() for pos in offsets(shape, strides, offset)]
    return {'shape': list(shape), 'strides': list(strides), 'offset': offset, 'numel': math.prod(shape),
            'element_bytes': width, 'dtype': NAMES[dtype][0], 'physical_hex': raw.hex(), 'logical_words': words,
            'version': version, 'requires_grad': requires, 'grad_fn': grad}


def detached(snapshot):
    return {**snapshot, 'requires_grad': False, 'grad_fn': None}


def valid_identity(row):
    need(set(row) == {'tensor_impl', 'storage_impl', 'data_pointer', 'storage_pointer'}, 'entire four-field tensor identity')
    need(all(type(v) is int and v >= 0 for v in row.values()) and row['tensor_impl'] > 0 and
         row['storage_impl'] > 0 and row['storage_pointer'] > 0, 'actual tensor identity values')


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('--reference', type=Path, required=True)
    p.add_argument('--control', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not a.output.exists(), 'fresh isolated complete reader')
    a.output.mkdir(parents=True, exist_ok=False)
    producer = module(SOURCE / 'producer.py', 'complete_float_discovery_source')
    need('torch' not in sys.modules, 'reader does not import Torch')
    freeze = json.loads((SOURCE / 'source-preflight.json').read_bytes())
    for source in freeze['sources']:
        need(ident(source['path']) == source, 'all pre-execution frozen sources unchanged')
    report = json.loads((a.reference / 'report.json').read_bytes())
    process = json.loads((a.control / 'process.json').read_bytes())
    need(process['started'] is process['stdout_EOF'] is process['stderr_EOF'] is True and
         process['exit_code'] == process['stderr_bytes'] == 0 and not process['forced_cleanup'] and
         not process['cleanup_errors'] and process['running_descendants_after_cleanup'] == [], 'entire actual process terminal admission')
    resource = json.loads((a.control / 'process/resource-report.json').read_bytes())
    request = json.loads((a.control / 'request.json').read_bytes())
    need(resource['profile'] == request['profile'] and not resource['actual_process_resource_violation'] and
         not resource['final_resource_violation'], 'complete actual resource profile and no violation')
    for key, expected_limit in freeze['all_original_resource_limits'].items():
        need(resource['profile'][key] == expected_limit, 'unchanged original discovery resource limit')
    need(resource['initial']['disk_free_bytes'] >= resource['profile']['startup_disk_bytes'] and
         resource['initial']['memory_available_bytes'] >= resource['profile']['startup_memory_bytes'] and
         resource['minima']['disk_free_bytes'] >= resource['profile']['disk_reserve_bytes'] and
         resource['minima']['memory_available_bytes'] >= resource['profile']['memory_reserve_bytes'] and
         resource['peaks']['group_allocated_bytes'] < resource['profile']['stop_before_group_bytes'] and
         resource['final']['group_allocated_bytes'] <= resource['profile']['group_output_cap_bytes'], 'all actual startup continuous and output bounds')
    process_inverse = resource['complete_original_process_inverse']
    process_raw = (a.control / 'process/complete-process-derived.py').read_bytes()
    insertion = process_inverse['insertion']
    need(len(process_raw) == process_inverse['derived_bytes'] and hashlib.sha256(process_raw).hexdigest() == process_inverse['derived_sha256'] and
         process_raw.count(insertion['after'].encode()) == 1 and
         process_raw.replace(insertion['after'].encode(), insertion['before'].encode(), 1) ==
         (ROOT / 'tests/current_runtime_process.py').read_bytes(), 'whole actual exact-PID process inverse')
    need(report['status'] == 'PASS_COMPLETE_ACTUAL_FLOATING_DISCOVERY_CAPTURE' and report['torch_version'] == producer.old.TORCH_VERSION and
         report['torch_git'] == producer.old.TORCH_GIT and report['cpu_capability'] == 'AVX2', 'actual fixed Torch and CPU identities')
    for name, row in report['outputs'].items():
        need(producer.identity(a.reference / name) == row, 'complete original reference output bytes')
    need(report['loaded_members_before'] == report['loaded_members_after'], 'all complete loaded member before/after records')
    for path, row in report['loaded_members_before'].items():
        need(producer.identity(path) == row, 'whole actual immutable loaded Torch member remains equal')
    need((a.reference / 'producer.py').read_bytes() == (SOURCE / 'producer.py').read_bytes() and
         (a.reference / 'original-producer.py').read_bytes() == producer.original_raw, 'both entire original observer source captures')
    cases = producer.cases()
    need(json.loads((a.reference / 'cases.json').read_bytes()) == cases, 'all 226 actual original recipes')
    expected = [(recipe, operation) for recipe in cases for operation in recipe['operators']]
    program_raw = KERNEL.read_bytes()
    program = hia_program(program_raw)
    known = {spec['dtype']: spec for spec in producer.SPECS}
    totals = collections.Counter()
    categories, checked, seen, patterns = {}, [], set(), set()
    with gzip.open(a.reference / 'observations.jsonl.gz', 'rt', encoding='utf-8') as stream:
        for index, line in enumerate(stream):
            need(index < len(expected), 'no extra observation rows')
            row = json.loads(line)
            recipe, operation = expected[index]
            need(row['id'] == recipe['id'] and row['operator'] == operation and row['original_recipe'] == recipe, 'complete ordered original recipe and operator')
            need((row['id'], operation) not in seen, 'global observation uniqueness')
            seen.add((row['id'], operation))
            need(set(row) == {'id', 'operator', 'original_recipe', 'initial', 'initial_identity', 'alias_identity',
                 'base_identity', 'initial_leaf', 'leaf_identity', 'leaf_final', 'events',
                 'alias_before_parent_release', 'alias_after_parent_release'}, 'every complete row field')
            dtype, width, mode = recipe['dtype'], recipe['width'], recipe['mode']
            raw = bytes.fromhex(recipe['physical_hex'])
            leaf_initial = snap(recipe['shape'], recipe['strides'], recipe['offset'], raw, width, dtype, 0, True, None)
            initial = {**leaf_initial, 'requires_grad': mode in ('leaf', 'nonleaf-neg', 'leaf-no-grad')}
            if mode == 'nonleaf-neg':
                logical_raw = b''.join((int.from_bytes(raw[pos * width:(pos + 1) * width], 'little') ^ known[dtype]['sign']).to_bytes(width, 'little')
                                       for pos in offsets(recipe['shape'], recipe['strides'], recipe['offset']))
                strides, stride = [], 1
                for size in reversed(recipe['shape']):
                    strides.insert(0, stride); stride *= max(1, size)
                initial = snap(recipe['shape'], strides, 0, logical_raw, width, dtype, 0, True, 'NegBackward0')
            need(set(row['initial']) == CHECKED_SNAPSHOT_KEYS and row['initial'] == initial, 'entire actual initial tensor geometry raw bits and graph fields')
            need(row['initial_leaf'] == (None if mode == 'noad' else leaf_initial), 'entire actual source leaf initial snapshot')
            for identity in (row['initial_identity'], row['alias_identity'], row['base_identity']): valid_identity(identity)
            need(row['initial_identity']['tensor_impl'] != row['alias_identity']['tensor_impl'] and
                 all(row['initial_identity'][field] == row['alias_identity'][field] for field in ('storage_impl', 'storage_pointer', 'data_pointer')), 'distinct alias descriptor sharing exact storage')
            need((row['initial_identity']['storage_impl'] == row['base_identity']['storage_impl']) == (mode != 'nonleaf-neg'), 'neg creates independent storage; all other inputs retain shared original storage')
            if mode == 'noad': need(row['leaf_identity'] is None, 'no hidden leaf identity')
            else: valid_identity(row['leaf_identity'])
            if recipe['shape'] == [65536]:
                need(dtype in (5, 6) and operation == 'logical_not_' and
                     [int.from_bytes(bytes.fromhex(x), 'little') for x in initial['logical_words']] == list(range(65536)), 'entire ordered raw sixteen-bit population')
                patterns.add(dtype)
            current = initial
            current_leaf = None if mode == 'noad' else leaf_initial
            need(len(row['events']) == 2, 'both actual in-place calls')
            key = str(dtype) + ':' + mode + ':' + operation
            counts = categories.setdefault(key, {'rows': 0, 'successful_calls': 0, 'failed_calls': 0})
            counts['rows'] += 1
            for iteration, event in enumerate(row['events'], 1):
                need(event['iteration'] == iteration and event['before'] == current and event['alias_before'] == detached(current) and
                     event['leaf_before'] == current_leaf, 'all complete before snapshots and call order')
                need(event['grad_enabled_during_call'] == (mode != 'leaf-no-grad'), 'actual grad-mode boundary')
                rejected = operation == 'bitwise_not_' or (current['numel'] != 0 and any(size > 1 and stride == 0 for size, stride in zip(current['shape'], current['strides'])))
                common = {'iteration', 'status', 'before', 'after', 'alias_before', 'alias_after',
                          'same_input_identity', 'same_alias_identity', 'same_base_identity', 'grad_enabled_during_call',
                          'leaf_before', 'leaf_after', 'same_leaf_identity'}
                if rejected:
                    need(set(event) == common | {'error_type', 'message'} and event['status'] == 'error', 'complete actual error event')
                    need((event['error_type'], event['message']) == (('NotImplementedError', '\"bitwise_not_cpu\" not implemented for ' + repr(NAMES[dtype][1])) if operation == 'bitwise_not_' else ('RuntimeError', OVERLAP)), 'complete actual fixed error type and text')
                    expected_after = current
                    counts['failed_calls'] += 1
                    totals['refusals'] += 1
                else:
                    need(set(event) == common | {'result', 'return_is_self', 'result_identity'} and event['status'] == 'success', 'complete actual successful event')
                    physical = bytearray.fromhex(current['physical_hex'])
                    for pos in offsets(current['shape'], current['strides'], current['offset']):
                        word = int.from_bytes(physical[pos * width:(pos + 1) * width], 'little')
                        answer = value(program, word, dtype)
                        physical[pos * width:(pos + 1) * width] = answer.to_bytes(width, 'little')
                        totals['modeled_scalar_stores'] += 1
                    expected_after = snap(current['shape'], current['strides'], current['offset'], physical, width, dtype,
                                          current['version'] + 1, current['requires_grad'], current['grad_fn'])
                    need(event['return_is_self'] is True and event['result_identity'] == row['initial_identity'] and
                         event['result'] == expected_after, 'same input descriptor returned with entire actual result')
                    counts['successful_calls'] += 1
                    totals['successes'] += 1
                if mode in ('leaf', 'detached-leaf', 'leaf-no-grad'):
                    current_leaf = {**expected_after, 'requires_grad': True, 'grad_fn': None}
                need(event['after'] == expected_after and event['alias_after'] == detached(expected_after) and event['leaf_after'] == current_leaf,
                     'all physical/logical bytes shape strides offset dtype shared Version and graph fields')
                need(event['same_input_identity'] is event['same_alias_identity'] is event['same_base_identity'] is True and
                     event['same_leaf_identity'] is (None if mode == 'noad' else True), 'all complete native identity witnesses remain equal')
                totals['compared_physical_bytes'] += len(bytes.fromhex(expected_after['physical_hex'])) * (3 if rejected else 4)
                totals['events'] += 1
                current = expected_after
            need(row['leaf_final'] == current_leaf and row['alias_before_parent_release'] == row['alias_after_parent_release'] == detached(current),
                 'whole source leaf and alias after original parent release')
            checked.append({'id': row['id'], 'operator': operation, 'row_sha256': hashlib.sha256(line.encode()).hexdigest(),
                            'events': 2, 'dtype': dtype, 'mode': mode, 'complete_snapshots_equal': True})
    need(len(checked) == len(expected) == 238 and len(seen) == 238 and patterns == {5, 6}, 'entire global row census and gzip EOF')
    need(totals['events'] == 476 and totals['successes'] == 436 and totals['refusals'] == 40 and categories == report['categories'], 'entire independent category and global summary')
    need(report['cases'] == 226 and report['noad_cases'] == 194 and report['observation_rows'] == 238 and
         report['actual_inplace_Torch_calls'] == 476 and report['successful_calls'] == 436 and report['failed_calls'] == 40, 'all reported whole-population counts')
    need(KERNEL.read_bytes() == program_raw and 'torch' not in sys.modules, 'frozen HIA scalar source and no Torch execution')
    for source in freeze['sources']: need(ident(source['path']) == source, 'all original producer bytes still unchanged')
    out = {'schema': 'heptatorch.inplace-float-not.complete-independent-model.v1',
           'status': 'PASS_COMPLETE_ACTUAL_REFERENCE_AND_SCALAR_RAW_MODEL', 'cases': 226, 'rows': 238,
           'totals': dict(totals), 'categories': categories, 'rows_checked': checked,
           'complete_hia_scalar': ident(KERNEL), 'hia_scalar_instructions': len(program),
           'reference_report': ident(a.reference / 'report.json'), 'complete_reference_raw': ident(a.reference / 'observations.jsonl.gz'),
           'producer_freeze': ident(SOURCE / 'source-preflight.json'), 'reader': ident(__file__),
           'complete_original_resource_proof': ident(a.control / 'process/resource-report.json'),
           'actual_resource_peaks': resource['peaks'], 'complete_original_process_inverse': True,
           'native_executed': False, 'new_Torch_calls': 0, 'production_modified': False,
           'qualification_scope': 'Full actual forward observations and scalar raw truth model only; no HIA native qualification or backward/gradient claim.',
           'noAD_native_contract': 'The proposed native branch retains its explicit requires_grad refusal. Actual Torch accepted all 64 captured grad-boundary calls; those are a remaining implementation domain, not matching Torch refusals.'}
    (a.output / 'report.json').write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'status': out['status'], 'cases': 226, 'rows': 238, 'totals': dict(totals), 'report': ident(a.output / 'report.json')}, sort_keys=True))


if __name__ == '__main__':
    main()
