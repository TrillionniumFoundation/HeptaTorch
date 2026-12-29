#!/usr/bin/env python3
"""Validate recovered whole bodies against both exact pre-loss commitments."""
import hashlib
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])

def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

functions = {}
files = {}
for name in ('command_argument', 'zero_grad', 'f64zero3143_zero_grad', 'module_gradient_zero_class_r54_v1'):
    functions[name] = {}
    for stage in ('before', 'after'):
        if name == 'module_gradient_zero_class_r54_v1' and stage == 'before':
            functions[name][stage] = None
            continue
        rel = 'native-functions-v2/' + name + '.' + stage + '.hepta'
        data = (root / rel).read_bytes()
        assert data.startswith(('fn ' + name + '(').encode()) and data.endswith(b'\nend\n')
        functions[name][stage] = {'path': rel, **pin(data)}
        files[rel] = data
spec = {
    'schema': 'heptatorch.module-gradient.native-whole-functions.r54.v2',
    'base_runtime': {'bytes': 15699801, 'sha256': 'cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63'},
    'functions': functions,
    'new_function_owner': 'scan3920v1_22',
    'old_functions_preserved_except_exact_whole_preimages': True,
    'reuse': ['f64zero3143_zero_grad', 'cumprodad3845_store', 'u1524_rankn_fill_address', 'typed_store', 'gradient_detach_inplace', 'version_can_bump', 'bump_version'],
    'new_admission': {'opcode': 8, 'position': 1, 'leaf_kind': 0, 'view_state': 0, 'requires_grad': [0, 1], 'low_rank': [0, 4], 'low_dtype': [4, 5, 6], 'high_rank': [5, 64], 'high_dtype': [0, 4], 'validators': ['f64ad_node_valid', 'halfad2774_leaf_valid', 'gradient_query_state_r53_v1']},
    'python_numerical_fallback': False,
    'native_executed': False,
}
data = encoded(spec)
assert pin(data) == {'bytes': 2642, 'sha256': '6ea4f0735eb66638085bed08795e37c998b70c48913a5e651cd3eb614b25c8ad'}, pin(data)
files['NATIVE_PATCH_SPEC_V2.json'] = data
partition = {
    'schema': 'heptatorch.module-gradient.native-partition.r54.v3',
    'whole_function_spec_sha256': '6ea4f0735eb66638085bed08795e37c998b70c48913a5e651cd3eb614b25c8ad',
    'destination': 'resize_inplace_storage_v1',
    'relocations': {'f64zero3143_zero_grad': {'before': 'scan3920v1_22', 'after': 'resize_inplace_storage_v1'}, 'module_gradient_zero_class_r54_v1': {'before': None, 'after': 'resize_inplace_storage_v1'}},
    'purpose': 'Keep exact full function bodies while satisfying original declaration capacity; no new unit or limit change.',
    'original_unit_function_limit': 256,
    'rejected_unit_total_signatures': 260,
    'original_physical_unit_count': 64,
    'new_physical_unit_count': 64,
    'preflight': 'Full 64-module import DAG independently checked; rejected normalization bridge partition retained separately.',
}
data = encoded(partition)
assert pin(data) == {'bytes': 871, 'sha256': 'd8651141a4facd3d57d6ea93ee800922916640184f4952f68ef231d2d0ecc030'}, pin(data)
files['NATIVE_PARTITION_V3.json'] = data
manifest = {}
for rel, data in files.items():
    p = root / rel
    if p.exists():
        assert p.read_bytes() == data
    else:
        with p.open('xb') as h:
            h.write(data)
    assert p.read_bytes() == data
    manifest[rel] = {**pin(data), 'git_blob_sha1': hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()}
receipt = {
    'schema': 'heptatorch.module-gradient.whole-body-recovery.r54.v1',
    'status': 'PASS_EXACT_FROZEN_SPEC_AND_PARTITION',
    'method': 'Reconstruct complete function texts from retained context, verify exact pre-loss spec and partition hashes, then read back every output byte.',
    'original_full_index': {'bytes': 21037, 'sha256': 'd02ac30802068f73b6ce0220045aea1bc1ce9779904e21c03d5713852e8a7552'},
    'full_110_source_materialized': False,
    'native_execution_performed': False,
    'files': manifest,
}
data = encoded(receipt)
with (root / 'RECOVERY.json').open('xb') as h:
    h.write(data)
print(json.dumps({'status': receipt['status'], 'files': manifest, 'receipt': pin(data)}, sort_keys=True, indent=2))
