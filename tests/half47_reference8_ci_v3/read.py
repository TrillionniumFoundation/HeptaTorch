#!/usr/bin/env python3
"""Read every byte of the new eight-reference evidence without Torch or processes."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('complete eight-reference replay forbids processes: ' + event)
    if event == 'import' and args and (args[0] == 'torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('complete eight-reference replay cannot import Torch')
sys.addaudithook(audit)

import argparse
import hashlib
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
spec = importlib.util.spec_from_file_location('half47_eight_pure_common', FIXED / 'common.py')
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
    need(outer['status'] == 'PASS_EIGHT_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY'
         and outer['source_manifest_sha256'] == args.source_manifest_sha256
         and outer['environment_path'] == str(environment_path)
         and outer['environment'] == common.bytes_pin(environment_raw)
         and outer['entire_before_after_custody_equal'] is True
         and outer['original47_qualified'] is False
         and outer['original239_sequential_qualified'] is False
         and outer['native_executed'] is False
         and outer['old_finite8_raw_or_PASS_transferred'] is False,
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
    new_raw = inputs.bind(actual_root / 'reference/eight-report.json', outer['actual_eight_report'])
    actual = json.loads(new_raw)
    need(base['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
         and actual['status'] == 'OBSERVED_ALL_EIGHT_ORIGINAL_ALIAS_VIEW_INPUTS_AND_ACTUAL_LIFECYCLES'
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
         and actual['torch_threads'] == 1 and actual['new_physical_reference_environment'] is True
         and actual['Torch_executed'] is True and actual['native_executed'] is False
         and actual['previous_finite8_raw_or_PASS_transferred'] is False
         and actual['expected_outputs_computed_on_host'] is False
         and actual['original47_qualified'] is False and actual['original239_sequential_qualified'] is False,
         'exact actual physical interpreter, flags, original process, explicit CPU scope and finite population')
    need(actual['actual_torch_module'] == base['actual_torch_module']
         == common.identity(prefix / 'lib/python3.12/site-packages/torch/__init__.py'),
         'complete actual Torch module identity')
    cases_module = common.module(HERE / 'cases.py', 'pure_actual_original_eight_cases')
    cases, source_proof = cases_module.population(inputs.bind)
    need(actual['cases'] == cases and actual['original_input_source_proof'] == source_proof
         and actual['cases_observed'] == len(actual['rows']) == len(cases) == 8,
         'entire unchanged original7497-byte entry mapping and all eight exact source inputs')
    numeric = actual_root / 'reference/eight'
    all_files = common.physical_files(numeric)
    recorded_blobs = actual['all_observed_blobs']
    expected_names = {'case-%03d.json' % row['index'] for row in cases}
    expected_names |= {'blobs/' + digest + '.bin' for digest in recorded_blobs}
    need(set(all_files) == expected_names, 'all and only complete original numerical records and raw blobs')
    blobs = {}
    for digest, pin in recorded_blobs.items():
        need(set(pin) == {'bytes', 'sha256', 'path'} and pin['sha256'] == digest
             and pin['path'] == 'blobs/' + digest + '.bin', 'canonical actual whole blob identity')
        blobs[digest] = inputs.bind(numeric / pin['path'], common.simple(pin))
    used = set()
    def blob(pin):
        need(set(pin) == {'bytes', 'sha256', 'path'} and pin == recorded_blobs.get(pin['sha256']),
             'complete raw blob reference belongs to this exact process')
        used.add(pin['sha256'])
        raw = blobs[pin['sha256']]
        need(common.bytes_pin(raw) == common.simple(pin), 'every byte of the complete observed blob')
        return raw
    def tensor(value, case, view, base_id, tensor_id, storage_id):
        need(set(value) == TENSOR_FIELDS
             and value['dtype'] == {5: 'torch.float16', 6: 'torch.bfloat16'}[case['dtype']]
             and value['device'] == 'cpu' and value['element_size'] == 2
             and value['shape'] == [2] and value['strides'] == [1]
             and value['numel'] == 2 and value['storage_bytes'] == 4 and value['storage_offset'] == 0
             and value['requires_grad'] is False and value['is_leaf'] is True
             and value['is_view'] is view and value['retains_grad'] is False
             and value['history_present'] is False and value['grad_is_none'] is True
             and value['base_tensor_identity'] == base_id
             and value['tensor_identity'] == tensor_id and value['storage_identity'] == storage_id,
             'all observed complete public Tensor metadata and actual alias/base identity')
        logical, physical = blob(value['logical']), blob(value['storage'])
        need(len(logical) == len(physical) == 4 and logical == physical,
             'all logical and complete Storage bytes for the original contiguous two-element view')
    proofs = []
    for index, case in enumerate(cases):
        row = actual['rows'][index]
        standalone = json.loads(inputs.bind(numeric / ('case-%03d.json' % index)))
        need(row == standalone and row['index'] == index and row['spec'] == case and row['accepted'] is True
             and row['tracked_source_and_result_objects_released'] is True
             and row['rng_unchanged'] is True and row['input_unchanged_after_alias'] is True,
             'whole standalone actual row and both tracked lifetimes')
        marks = row['marks']
        need(len(marks) == 4 and [mark['label'] for mark in marks]
             == ['after-alias', 'after-alias-write', 'after-source-write', 'after-source-release']
             and row['input'] == marks[0]['source'] and row['result'] == marks[0]['result'],
             'all four ordered actual lifecycle endpoints')
        view = case['opcode'] == 111
        source_id, result_id = marks[0]['source']['tensor_identity'], marks[0]['result']['tensor_identity']
        storage_id = marks[0]['source']['storage_identity']
        need(source_id != result_id and row['relation'] == dict(same_Tensor=False, same_Storage=True,
             source_base_absent=True, result_base_absent=not view, result_base_is_source=view),
             'actual new Tensor, shared Storage and exact view base relation')
        source_versions = [0, 0, 1] if case['opcode'] == 55 else [0, 1, 2]
        result_versions = [0, 1, 1, 1] if case['opcode'] == 55 else [0, 1, 2, 2]
        for stage in range(4):
            value = marks[stage]['result']
            tensor(value, case, view, source_id if view else None, result_id, storage_id)
            need(value['version'] == result_versions[stage], 'actual alias Version progression under the two explicit writes')
            if stage < 3:
                source = marks[stage]['source']
                tensor(source, case, False, None, source_id, storage_id)
                need(source['version'] == source_versions[stage]
                     and blob(source['logical']) == blob(value['logical'])
                     and blob(source['storage']) == blob(value['storage']),
                     'actual complete shared Storage and source Version progression')
        literal = struct.pack('<2H', *case['words'])
        need(blob(row['input']['logical']) == blob(row['input']['storage'])
             == blob(row['result']['logical']) == literal,
             'all exact original literal words, including separate FE words1/2')
        need(marks[3]['source'] is None and marks[3]['source_python_object_alive'] is view
             and marks[3]['result_python_object_alive'] is True
             and marks[3]['result'] == marks[2]['result'],
             'actual source-first release preserves result bytes and Version')
        if view:
            need(marks[3]['base'] == marks[2]['source'], 'entire retained original base Tensor remains observed')
            tensor(marks[3]['base'], case, False, None, source_id, storage_id)
        else:
            need(marks[3]['base'] is None, 'ordinary alias has no view base')
        version = row['version_relation_inferred_from_actual_mutations']
        need(version == dict(inference_not_a_direct_Torch_Version_identity=True,
             source_changed_after_alias_write=case['opcode'] != 55,
             source_versions=source_versions, result_versions=result_versions),
             'Version sharing is reported as inference from real writes, never as a Torch internal pointer')
        need(blob(row['rng']['before']) == blob(row['rng']['after']), 'all per-case actual RNG bytes unchanged')
        proofs.append(dict(index=index, label=case['label'], opcode=case['opcode'], dtype=case['dtype'],
            same_frame_factory_input_context=case['same_frame_factory'],
            complete_Tensor_observations=8 if view else 7,
            actual_source_and_result_final_release=True, output_values_from_actual_fixed_Torch=True))
    need(blob(actual['rng']['before']) == blob(actual['rng']['after'])
         and used == set(blobs), 'all actual RNG and numerical blobs consumed without omission')
    before_path, after_path = actual_root / 'complete-private-before.json', actual_root / 'complete-private-after.json'
    need(common.identity(before_path) == outer['complete_before']
         and common.identity(after_path) == outer['complete_after'], 'whole physical original custody proofs')
    complete_equal(before_path, after_path)
    before_raw = inputs.bind(before_path)
    inputs.bind(after_path, common.bytes_pin(before_raw))
    original_custody = json.loads(before_raw)
    custody = common.module(FIXED / 'custody.py', 'pure_eight_current_complete_fixed_custody',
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
    return dict(schema='heptatorch.Half47.original-eight-complete-reference-replay.v3',
        status='PASS_ALL_EIGHT_ACTUAL_REFERENCES_LIFECYCLES_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS',
        cases=8, proofs=proofs, source_manifest_sha256=args.source_manifest_sha256,
        original_actual_eight_report=common.bytes_pin(new_raw),
        original_actual_provenance_report=common.bytes_pin(base_raw),
        original_actual_supervisor=common.bytes_pin(outer_raw),
        complete_current_custody=current_pin, original_custody_bytes_equal=True,
        all_complete_numerical_files_read=True, complete_numerical_files=len(all_files),
        complete_observed_blobs=len(blobs), inputs=inputs.rows, all_complete_inputs_unchanged=True,
        audit=AUDIT, native_executed=False, Torch_executed=False, expected_outputs_computed_on_host=False,
        old_finite8_raw_or_PASS_transferred=False, original47_qualified=False,
        original239_sequential_qualified=False, original47_denominator=47, original239_denominator=239)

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
        report = dict(status='FAIL_COMPLETE_EIGHT_REFERENCE_REPLAY', audit=AUDIT,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            native_executed=False, Torch_executed=False,
            original47_qualified=False, original239_sequential_qualified=False)
    common.save(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'cases', 'audit', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_ALL_EIGHT_ACTUAL_REFERENCES_LIFECYCLES_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
