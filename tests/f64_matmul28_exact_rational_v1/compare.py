#!/usr/bin/env python3
"""Compare actual saved matmul results to independent exact rational contractions."""
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct
import sys

SOURCE = '7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147'
NATIVE = 'b3decbe47ef0507d272228062025eecb924094403e65f3a742c186ae10b251ed'
CASES = '8c90f1932217603443a179f80491169fa7304236e13f888dccb6bd7c97a73d34'

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def bits(value, dtype):
    return struct.pack('<'+{0:'f',4:'d'}[dtype], value)

def exact(value, dtype):
    raw = bits(value, dtype)
    decoded = struct.unpack('<'+{0:'f',4:'d'}[dtype], raw)[0]
    need(math.isfinite(decoded), 'this independent exact-value corpus contains finite inputs')
    return Fraction.from_float(decoded)

def tuples(shape):
    return itertools.product(*(range(extent) for extent in shape))

def contiguous(shape):
    stride, result = 1, []
    for extent in reversed(shape):
        result.append(stride)
        stride *= max(extent, 1)
    return list(reversed(result))

def element(spec, coordinate):
    shape = spec['shape']
    need(len(coordinate) == len(shape), 'every input coordinate has the declared rank')
    need(all(0 <= index < extent for index, extent in zip(coordinate, shape)), 'bounded input coordinate')
    strides = spec.get('strides', contiguous(shape))
    offset = spec.get('offset', 0)+sum(index*stride for index, stride in zip(coordinate, strides))
    need(0 <= offset < len(spec['values']), 'input coordinate belongs to the literal backing storage')
    return exact(spec['values'][offset], spec['dtype'])

def literal_tensor(spec):
    return b''.join(bits(float(element(spec, coordinate)), spec['dtype']) for coordinate in tuples(spec['shape']))

def contraction(a, b):
    sa, sb = a['shape'], b['shape']
    need(sa and sb and a['dtype'] == b['dtype'], 'supported two-input matrix product')
    left_vector, right_vector = len(sa) == 1, len(sb) == 1
    inner = sa[-1]
    need(inner == (sb[-1] if right_vector else sb[-2]), 'matching contraction dimension')
    ba, bb = sa[:-2], sb[:-2]
    width = max(len(ba), len(bb))
    aa, ab = [1]*(width-len(ba))+ba, [1]*(width-len(bb))+bb
    shape = []
    for x, y in zip(aa, ab):
        need(x == y or x == 1 or y == 1, 'broadcast-compatible batch extent')
        shape.append(y if x == 1 else x)
    shape += ([] if left_vector else [sa[-2]])+([] if right_vector else [sb[-1]])
    raw = bytearray()
    operations = []
    for output in tuples(shape):
        batch = output[:width]
        ac = [0 if extent == 1 else batch[width-len(ba)+i] for i, extent in enumerate(ba)]
        bc = [0 if extent == 1 else batch[width-len(bb)+i] for i, extent in enumerate(bb)]
        row = None if left_vector else output[width]
        column = None if right_vector else output[width+(not left_vector)]
        total = Fraction(0)
        terms = []
        for k in range(inner):
            left = element(a, ac+([k] if left_vector else [row,k]))
            right = element(b, bc+([k] if right_vector else [k,column]))
            product = left*right
            total += product
            # Every exact product and partial sum must be representable. This
            # explicitly excludes any dependency on BLAS reduction order/FMA.
            need(exact(float(product), a['dtype']) == product, 'every product is exactly representable')
            need(exact(float(total), a['dtype']) == total, 'every partial sum is exactly representable')
            terms.append({'left': str(left), 'right': str(right), 'product': str(product), 'partial_sum': str(total)})
        raw.extend(bits(float(total), a['dtype']))
        operations.append({'coordinate': list(output), 'terms': terms, 'sum': str(total)})
    need(len(raw) == math.prod(shape)*{0:4,4:8}[a['dtype']], 'entire independent output population')
    return shape, bytes(raw), operations

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'run the independent reader with -I -S -B')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--native-report', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    case_raw, native_raw = args.cases.read_bytes(), args.native_report.read_bytes()
    need(pin(case_raw)['sha256'] == CASES, 'unchanged original literal28 inputs')
    cases, native = json.loads(case_raw)['cases'], json.loads(native_raw)
    need(native['status'] == 'PASS_ALL_NORMAL_CASES_AND_COMPLETE_SELECTED_OWNER'
         and native['source']['sha256'] == SOURCE and native['native']['sha256'] == NATIVE
         and native['native_executed'] is True and not native['Torch_executed']
         and len(cases) == len(native['rows']) == 28, 'exact complete actual native execution')
    rows, value_count, term_count = [], 0, 0
    for index, (spec, actual) in enumerate(zip(cases, native['rows'])):
        need(actual['spec'] == spec and actual['name'] == spec['name']
             and actual['status'] == 'PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER'
             and actual['native_exit_code'] == 0 and actual['actual_pid'] > 0,
             'original actual case, native PID and terminal result')
        need(actual['observed_matmul_status'] == spec['error'], 'exact original public error scope')
        result = {'index': index, 'name': spec['name'], 'native_status': actual['observed_matmul_status']}
        for key, field in [('a','input_a'),('b','input_b')]:
            need(actual[field]['logical_hex'] == literal_tensor(spec[key]).hex(), 'actual full input bytes equal independent literal indexing')
        if spec['error'] == 0:
            shape, raw, operations = contraction(spec['a'], spec['b'])
            observed = actual['result']
            need(observed['shape'] == shape and observed['dtype'] == spec['a']['dtype']
                 and observed['numel'] == math.prod(shape), 'entire independent output shape and dtype')
            need(observed['logical_hex'] == raw.hex(), 'all output bytes equal exact rational contractions: '+spec['name'])
            need(observed['storage_hex'] == raw.hex() and observed['storage_offset'] == 0
                 and observed['strides'] == contiguous(shape), 'fresh complete contiguous physical result')
            result.update(status='PASS_ALL_EXACT_RATIONAL_VALUES', shape=shape, values=math.prod(shape),
                          bytes=len(raw), expected_hex=raw.hex(), contractions=operations)
            value_count += math.prod(shape)
            term_count += sum(len(x['terms']) for x in operations)
        else:
            result.update(status='ORIGINAL_NATIVE_REFUSAL_RETAINED', numerical_result_compared=False)
        rows.append(result)
    need(sum(r['status']=='PASS_ALL_EXACT_RATIONAL_VALUES' for r in rows) == 20, 'all20 original successful cases')
    need(args.cases.read_bytes() == case_raw and args.native_report.read_bytes() == native_raw, 'all complete original inputs unchanged')
    report = {'schema': 'heptatorch.f64-matmul28.independent-exact-rational.v1',
              'status': 'PASS_ALL20_SUPPORTED_EXACT_RATIONAL_OUTPUTS', 'rows': rows,
              'cases': 28, 'supported_cases': 20, 'original_refusals_retained': 8,
              'values': value_count, 'exact_products_and_partial_sums': term_count,
              'inputs': {'cases': {'path': str(args.cases), **pin(case_raw)},
                         'native_report': {'path': str(args.native_report), **pin(native_raw)},
                         'reader': {'path': str(Path(__file__).resolve()), **pin(Path(__file__).read_bytes())}},
              'native_source_sha256': SOURCE, 'native_elf_sha256': NATIVE,
              'Torch_executed': False, 'new_native_processes': 0,
              'compares_original_actual_native_outputs': True,
              'generic_floating_rounding_or_nonfinite_qualification': False,
              'full_pytorch_rewrite_complete': False}
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','cases','supported_cases','values','exact_products_and_partial_sums')},sort_keys=True))

if __name__ == '__main__':
    main()
