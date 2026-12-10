#!/usr/bin/env python3
"""Execute production source inverses and exact supplemental input refusal controls."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name):
    path = HERE / (name + '.py')
    spec = importlib.util.spec_from_file_location('celu_supplement_source_' + name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def main(args):
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert 'torch' not in sys.modules
    common, framework, controls, resources, gate = [load(name) for name in
        ('common', 'framework_controls', 'controls', 'resources', 'gate')]
    raw_contract = (HERE / 'reference-input-contract.json').read_bytes()
    assert sha(raw_contract) == args.expected_contract_sha256
    contract = json.loads(raw_contract)
    _, inverse = framework.verify(HERE, ROOT if args.repository else None)
    specs = common.validate_specifications(controls, contract)
    record = json.loads((HERE / 'framework-derivation.json').read_bytes())
    refusals = []
    def reject(label, operation):
        try:
            operation()
        except (AssertionError, ValueError, KeyError, TypeError):
            refusals.append(dict(name=label, rejected=True))
        else:
            raise AssertionError('source mutation accepted: ' + label)
    for name, row in record['files'].items():
        actual, original = (HERE / name).read_bytes(), (HERE / row['template']).read_bytes()
        reject(name + ':derived-byte', lambda a=actual, r=row, o=original: framework.reverse(a + b'\n', r, o))
        reject(name + ':original-byte', lambda a=actual, r=row, o=original: framework.reverse(a, r, o + b'\n'))
        changed = copy.deepcopy(row)
        if changed['changes']:
            changed['changes'][0]['old_hex'] += '00'
            reject(name + ':inverse-byte', lambda a=actual, r=changed, o=original: framework.reverse(a, r, o))
    for index, spec in enumerate(specs):
        packet = gate.command(0x100000001, spec)
        assert packet == (3, 65558, 0x100000001, spec['alpha_word'])
        assert struct.unpack('<d', struct.pack('<Q', packet[3]))[0] == (1.0 if index < 43 else 0.5)
    for value in (-1, 1 << 64, True, False, 1.0, None, '0x3ff0000000000000'):
        reject('raw-alpha-type-or-width:' + repr(value), lambda v=value: gate.command(1, dict(alpha_word=v)))
    for index in range(len(specs)):
        changed = copy.deepcopy(specs); changed[index]['alpha_word'] ^= 1
        fake = type('Fixed', (), {'specifications': staticmethod(lambda v=changed: v)})
        reject('case-alpha-bit:' + str(index), lambda f=fake: common.validate_specifications(f, contract))
    for label, changed in (('missing-case', specs[:-1]), ('reverse-order', list(reversed(specs))),
                           ('unknown-field', [dict(row, extra=True) if i == 3 else row for i,row in enumerate(specs)])):
        fake = type('Fixed', (), {'specifications': staticmethod(lambda v=changed: v)})
        reject(label, lambda f=fake: common.validate_specifications(f, contract))
    counters = gate.counter()
    gate.compare(struct.pack('<4I', 0, 0x80000000, 0x7f800000, 0xffc00123),
                 struct.pack('<4I', 0, 0x80000000, 0x7f800000, 0xffc00123), 'positive-exact-words', counters)
    assert counters == dict(words=4, finite=0, NaN_bits=1, infinity_bits=1, zero_bits=2)
    for label,a,b in (('finite-bit',0x3f800001,0x3f800000), ('zero-sign',0,0x80000000),
                       ('NaN-payload',0x7fc00001,0x7fc00000), ('NaN-sign',0xffc00000,0x7fc00000),
                       ('NaN-quiet',0x7fa00001,0x7fe00001), ('infinity-sign',0x7f800000,0xff800000)):
        reject(label, lambda a=a,b=b: gate.compare(struct.pack('<I',a),struct.pack('<I',b),label,gate.counter()))
    for mode in ('forward','backward'):
        refusal = dict(status=3, frame=7)
        if mode == 'forward':
            reference = dict(**refusal,request_sha256='a'*64,native_limit_bytes=65536,
                successful_pressure_allocations=2,alpha_word=0x3ff0000000000000,
                recovery_forward_succeeded=True,recovery_backward_succeeded=True,terminal_counts={'live':0})
            validate = lambda row: controls.validate_resource_result(row,refusal,'a'*64,65536,2,0x3ff0000000000000,{'live':0})
        else:
            refusal['request_sha256'] = 'a'*64
            reference = dict(**refusal,native_limit_bytes=65536,alpha_word=0x3ff0000000000000,
                recovery_backward_succeeded=True,terminal_counts={'live':0})
            validate = lambda row: resources.validate_backward_resource_result(row,refusal,0x3ff0000000000000,65536,{'live':0})
        validate(reference)
        for key in reference:
            changed=copy.deepcopy(reference); del changed[key]
            reject(mode + ':deleted:' + key, lambda row=changed: validate(row))
            changed=copy.deepcopy(reference); changed[key] = None
            reject(mode + ':changed:' + key, lambda row=changed: validate(row))
        reject(mode + ':unknown-field', lambda row=dict(reference,unexpected=1): validate(row))
    for name,digest in contract['local_inputs'].items():
        assert sha((HERE/name).read_bytes()) == digest
    result = dict(status='PASS_SUPPLEMENT_SOURCE_INVERSES_AND_REFUSALS_ONLY', source_contract_sha256=args.expected_contract_sha256,
        lifecycle_cases=86, resource_reference_cases=4, raw64_wire_cases=86, refusals=refusals,
        refusal_count=len(refusals), complete_source_inverses=inverse,
        unchanged_raw_word_and_Owner_helpers=True,native_execution_performed=False,Torch_executed=False)
    args.output.mkdir(parents=True, exist_ok=False)
    common.dump(args.output/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','lifecycle_cases','resource_reference_cases','refusal_count')},sort_keys=True),flush=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--repository',action='store_true')
    main(parser.parse_args())
