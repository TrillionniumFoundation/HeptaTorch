#!/usr/bin/env python3
"""Repair Half/BF16 roots, aliases, byte alignment and bounded storage geometry."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent.parent
REPOSITORY = RUNTIME.parents[1]
HEADER = b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n'
FUNCTION = 'half_dtype_audit'
OLD_BODY = '5529e00cd28c70e0800fb9fa4c62316a689a3104cc3e6c384fb87c222634438b'
NEW_BODY = '3e1e9874407af28920fce076660aa1159f0702fd66959d72e0fa717a3e0f070f'
DONOR_BODY = '61c449424cf9ac56f7e3caba4666e89fd75d8b7b56b86e6ea93b5efb2f3c2d06'
CHANGED = {FUNCTION}
ADDED = set()
FORBIDDEN_AD_OFFSETS = [24, 32, 40, 48, 56, 288, 384, 584, 592, 608, 616, 624, 632]
DEPENDENCIES = {
    'f64_dtype_audit': DONOR_BODY,
    'so_tensor_live': '870008810c809a4039bca043f8f07e407109722daaedadd165caf808125ca83b',
    'to_view_audit': 'd6dfce458a4dd3ff6fbb8f5b1d3cba55aaa150f13d19492512a129caf9a3dba4',
    'so_audit_references': '14f86e477b6bcd416f9b2084b0942b3d3a283a2ba96913e183cf435c7c636fc7',
    'so_audit_records': '7b8169a2338aa0ea8cf0d3767f843ab787c8ac124713b2feac1eb9ffcb78700c',
    'so_audit': 'f3fcf902defb03a9484c9effdddc589de314a3c53ba8cc425b406510794d5eb3',
    'dtype_audit': 'e4418e752e249202d52d5575889ca5e540ac4f42f2d4cff215db1dc5bc629a4a',
    'graph_audit': '56b2618ee46bb13732f65fa614c3479dcc2bb688a02cdf7d3e42041252ca841f',
    'so_storage_live': '7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7',
    'so_uget': '41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf',
    'getw': 'ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a',
    'dptr': '627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def regular(path):
    need(path.is_file() and not path.is_symlink() and path.resolve() == path,
         'regular canonical owner-audit source entity: ' + str(path))
    return path.read_bytes()


def contract():
    raw = regular(HERE / 'source-contract.json')
    value = json.loads(raw)
    need(value['schema'] == 'heptatorch.half-view-owner-audit-source-contract.v2'
        and value['changed_functions'] == [FUNCTION] and value['added_functions'] == []
        and value['old_body_sha256'] == OLD_BODY and value['new_body_sha256'] == NEW_BODY
        and value['donor_f64_body_sha256'] == DONOR_BODY and value['native_dependencies'] == DEPENDENCIES
        and value['forbidden_AD_offsets'] == FORBIDDEN_AD_OFFSETS
        and value['supplied_parent_function_counts'] == [927, 933]
        and value['parent_source_admission_required_from_caller'] is True
        and value['prior_failed_audit_body_sha256'] == 'df42007fb31dfdd05447b81fa4a9858e20a8ae90613bd0f255564e13ab2b436d'
        and sha(value['geometry_block'].encode()) == value['geometry_block_sha256']
        and value['geometry_block_sha256'] == 'f07196c28c942bbe0b95f3ce55671c7216a318ca7b3e2c2e87ce9f6758a5df05'
        and value['alignment_bytes'] == 2 and value['nonempty_span_uses_storage_bytes'] is True
        and value['checked_before_multiplication'] is True and value['legal_empty_storage_offsets_retained'] is True,
        'exact narrow audit source contract; caller must separately admit its full parent')
    return value


def verify_inputs(repository):
    need(Path(repository).resolve() == REPOSITORY and not sys.flags.optimize,
         'same actual repository and enabled source predicates')
    contract()
    inputs = {HERE / name: regular(HERE / name) for name in ('project.py', 'audit.hepta', 'source-contract.json')}
    need(sha(inputs[HERE / 'audit.hepta']) == NEW_BODY, 'exact new owner-audit HIA body')
    return inputs


def bodies(raw):
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    value = {match[1].decode(): match[0] for match in matches}
    need(len(value) == len(matches) and raw == HEADER + b''.join(value.values()),
         'complete ordered unique HIA program; no ignored bytes')
    return value


def replacement(parent_functions):
    donor = parent_functions['f64_dtype_audit']
    need(sha(donor) == DONOR_BODY, 'exact existing F64 no-AD audit donor')
    substitutions = [
        (b'fn f64_dtype_audit(', b'fn half_dtype_audit('),
        (b'{"function":"scalar_previous_dtype_audit"}', b'{"function":"f64_dtype_audit"}'),
        (b'  four4:u64 = const() {"value":4}\n  zero4:u64 = const() {"value":0}\n  is_f644:bool = compare.eq(dtype4,four4)\n',
         b'  half4:u64 = const() {"value":5}\n  bfloat4:u64 = const() {"value":6}\n  zero4:u64 = const() {"value":0}\n  is_half4:bool = compare.eq(dtype4,half4)\n  is_bfloat4:bool = compare.eq(dtype4,bfloat4)\n  is_f644:bool = bool.or(is_half4,is_bfloat4)\n'),
    ]
    geometry = contract()['geometry_block'].encode()
    substitutions += [
        (b'  branch invalid_state8 invalid() next(s8,index8)\n',
         b'  branch invalid_state8 invalid() geometry(s8,index8,node8)\n'),
        (b'block invalid()\n', geometry + b'block invalid()\n'),
    ]
    derived = donor
    for before, after in substitutions:
        need(derived.count(before) == 1, 'one exact F64-to-Half donor transition anchor')
        derived = derived.replace(before, after, 1)
    restored = derived
    for before, after in reversed(substitutions):
        need(restored.count(after) == 1, 'one exact donor inverse anchor')
        restored = restored.replace(after, before, 1)
    need(restored == donor and sha(derived) == NEW_BODY and derived == regular(HERE / 'audit.hepta'),
         'whole donor inverse and exact reviewed new audit body')
    return derived


def apply_extension(source):
    verify_inputs(REPOSITORY)
    old = bodies(source)
    need(len(old) in (927, 933), 'complete supported parent inventory supplied by caller')
    need(sha(old[FUNCTION]) == OLD_BODY, 'unpatched exact Half audit predecessor')
    for name, digest in DEPENDENCIES.items():
        need(sha(old[name]) == digest, 'complete preserved owner validation dependency: ' + name)
    new_body = replacement(old)
    need(source.count(old[FUNCTION]) == 1, 'unique old audit body')
    candidate = source.replace(old[FUNCTION], new_body, 1)
    new = bodies(candidate)
    need(list(new) == list(old) and {name for name in old if new[name] != old[name]} == CHANGED,
         'only half_dtype_audit changes; every other body and order is identical')
    need(candidate.count(new_body) == 1 and candidate.replace(new_body, old[FUNCTION], 1) == source,
         'whole-source inverse restores every original parent byte')
    return candidate


def verify(source, candidate):
    need(candidate == apply_extension(source), 'candidate must be the exact one-function projection')
    old, new = bodies(source), bodies(candidate)
    return dict(schema='heptatorch.half-view-owner-audit-source.v2', status='SOURCE_CHECKED_NATIVE_NOT_RUN',
        predecessor_sha256=sha(source), source_sha256=sha(candidate), functions=len(new),
        unchanged_predecessor_functions=len(old) - 1, changed_functions=[FUNCTION], added_functions=[],
        whole_source_inverse_verified=True, whole_definition_order_unchanged=True,
        old_body_sha256=OLD_BODY, new_body_sha256=NEW_BODY, donor_f64_body_sha256=DONOR_BODY,
        whole_F64_donor_inverse_verified=True, native_dependency_sha256=DEPENDENCIES,
        forbidden_AD_offsets=FORBIDDEN_AD_OFFSETS, no_AD_only=True, admitted_dtypes=[5, 6],
        root_flag_domain=[0, 1], view_flag_must_equal_root_flag=True,
        original_owner_geometry_root_version_count_checks_preserved=True,
        prior_geometry_failures_retained=True, alignment_bytes=2,
        nonempty_span_uses_actual_storage_bytes=True, bounded_multiplication_verified=True,
        legal_empty_storage_offsets_retained=True,
        parent_source_admission_required_from_caller=True,
        source_contract_sha256=sha(regular(HERE / 'source-contract.json')),
        native_execution_performed=False, canonical_credit=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--expected-parent-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    parent = regular(args.parent_source.resolve(strict=True))
    need(sha(parent) == args.expected_parent_sha256, 'explicit complete parent identity')
    candidate = apply_extension(parent)
    proof = verify(parent, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / 'aggregate.hepta'
    aggregate.write_bytes(candidate)
    (args.output / 'projection.json').write_text(json.dumps(proof, indent=2, sort_keys=True) + '\n')
    subprocess.run([sys.executable, '-I', '-S', '-B', str(RUNTIME / 'partition.py'),
        '--runtime', str(aggregate), '--name', 'native-half-view-owner-geometry-audit', '--prefix', 'halfviewgeometry',
        '--output', str(args.output / 'source')], check=True)
    print(json.dumps(proof, sort_keys=True))


if __name__ == '__main__':
    raise SystemExit(main())
