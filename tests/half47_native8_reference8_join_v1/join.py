#!/usr/bin/env python3
"""Join complete exact native8 and real fixedTorch8 without processes or Torch."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def reject(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty',
                 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('complete eight-way join forbids processes: ' + event)
    if event == 'import' and args and (args[0] == 'torch' or str(args[0]).startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('complete eight-way join forbids Torch import')
sys.addaudithook(reject)

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import traceback

HERE = Path(__file__).resolve().parent
COMMON_SHA = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
NATIVE_MANIFEST = '9f76135157b8ff7875a946fd7f492da48ef9d42c6862d7de9d1a601035439be8'
REFERENCE_MANIFEST = 'bf4860694235b8126f844b5f4594b527bbbc4895a03ab5d96993b0cb35dd2cf6'
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
raw_common = (HERE / 'common.py').read_bytes()
if hashlib.sha256(raw_common).hexdigest() != COMMON_SHA:
    raise AssertionError('entire exact common source before import')
spec = importlib.util.spec_from_file_location('half47_finite8_join_complete_common', HERE / 'common.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
need = C.need

class Inputs:
    def __init__(self):
        self.rows = {}
    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        current = C.identity(path)
        if isinstance(expected, str):
            need(current['sha256'] == expected, 'whole caller-fixed evidence digest')
        elif expected is not None:
            need(C.simple(current) == C.simple(expected), 'all bytes of the bound original evidence')
        need(str(path) not in self.rows or self.rows[str(path)] == current,
             'same complete input retains its original physical identity')
        self.rows[str(path)] = current
        return C.read(path, C.simple(current))
    def add(self, rows):
        for path, expected in rows.items():
            need(C.identity(path) == expected, 'all recorded original bytes and physical identity still equal')
            self.bind(path, expected)
    def unchanged(self):
        C.unchanged(self.rows)

def complete_census(inputs, root, expected):
    root = root.resolve(strict=True)
    current = C.physical_files(root)
    need({str(path) for path in current.values()} == set(expected),
         'all and only original complete native files are still present')
    inputs.add(expected)
    return len(current)

def load_native(args, inputs):
    source = args.native_source.resolve(strict=True)
    execution = args.native_execution.resolve(strict=True)
    source_rows = C.source_manifest(source, NATIVE_MANIFEST)
    inputs.add(source_rows)
    loader = C.module(source / 'loader.py', 'half47_finite8_join_physical_native_loader')
    bound = loader.setup(NATIVE_MANIFEST)
    need(bound.inputs == source_rows, 'complete exact v6 source and all literal predecessor inverses')
    outer_raw = inputs.bind(execution / 'report.json', args.native_supervisor_sha256)
    outer = json.loads(outer_raw)
    need(outer['status'] == 'PASS_NATIVE8_AND_COMPLETE_INDEPENDENT_OWNER_REPLAY'
         and outer['bootstrap_only'] is False
         and outer['original47_qualified'] is False
         and outer['original239_qualified'] is False
         and outer['actual_Torch_compared'] is False
         and outer['source_inputs'] == source_rows
         and [row['name'] for row in outer['processes']] == ['run_native.py', 'replay.py'],
         'entire original native8 and independently executed pure supervisor scope')
    native_root = execution / 'native'
    native_raw = inputs.bind(native_root / 'report.json', outer['native_report'])
    native = json.loads(native_raw)
    pure_raw = inputs.bind(execution / 'pure/report.json', outer['pure_report'])
    pure = json.loads(pure_raw)
    need(native['status'] == 'PASS_EIGHT_REAL_NATIVE_PROCESSES_COMPLETE_OWNER_AND_LIFETIME'
         and native['native_cases'] == len(native['cases']) == 8
         and native['source_manifest_sha256'] == NATIVE_MANIFEST
         and native['source_inputs'] == source_rows
         and native['all_source_and_capsule_inputs_physically_unchanged'] is True
         and native['original47_qualified'] is False
         and native['original239_qualified'] is False
         and native['actual_Torch_compared'] is False
         and native['full_process_heap_coverage_claimed'] is False
         and native['flags'] == dict(isolated=1, no_site=1, dont_write_bytecode=1),
         'all eight original native cases and actual isolated process flags')
    need(pure['status'] == 'PASS_ALL_EIGHT_FULL_NATIVE_OWNER_AND_RAW_FRAME_REPLAY'
         and len(pure['cases']) == 8 and pure['source_inputs'] == source_rows
         and pure['process_attempts'] == []
         and pure['original47_qualified'] is False and pure['original239_qualified'] is False
         and pure['actual_Torch_compared'] is False
         and pure['full_transition_recomputed'] is False
         and pure['full_process_heap_coverage_claimed'] is False
         and sum(row['frames'] for row in pure['cases']) == 232
         and sum(row['complete_owner_captures'] for row in pure['cases']) == 550,
         'whole original independently executed complete raw/Owner replay and its exact finite scope')
    cap = loader.capsule(bound, native['capsule']['root'], native['capsule']['manifest'])
    need(cap == native['capsule'] == pure['capsule'], 'same entire207 source/ELF/capsule through both actual gates')
    inputs.add(cap['inputs'])
    receipts = []
    for row in outer['processes']:
        name = row['name']
        directory = execution / ('process-' + name[:-3])
        receipt = json.loads(inputs.bind(directory / 'runner.json'))
        intent = json.loads(inputs.bind(directory / 'request-intent.json'))
        need(receipt == row['receipt'] and isinstance(receipt['argv'], list)
             and Path(receipt['argv'][0]).is_absolute(), 'complete recorded original process receipt')
        command = [receipt['argv'][0], '-I', '-S', '-B', str(source / name),
                   '--source-manifest-sha256', NATIVE_MANIFEST,
                   '--capsule', cap['root'], '--capsule-manifest', cap['manifest']]
        if name == 'run_native.py':
            command += ['--output', str(native_root)]
        else:
            command += ['--native', str(native_root), '--native-report-sha256',
                        C.bytes_pin(native_raw)['sha256'], '--output', str(execution / 'pure')]
        need(C.complete_receipt(receipt, command)
             and intent == dict(argv=command, cwd=str(source)),
             'the exact real native/pure command, successful terminal, no forced cleanup, and both EOF')
        for channel in ('stdout', 'stderr'):
            inputs.bind(directory / ('runner.' + channel),
                dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']))
        if name == 'run_native.py':
            need(native['argv'] == command[4:] and native['pid'] == receipt['pid']
                 and native['cwd'] == str(source)
                 and native['python'] == str(Path(command[0]).resolve(strict=True)),
                 'native report came from this exact original supervisor child')
        receipts.append(dict(name=name, receipt=receipt))
    files = complete_census(inputs, native_root, pure['complete_original_native_files'])
    rows = []
    for expected, row, replayed in zip(bound.population, native['cases'], pure['cases']):
        index = expected['index']
        directory = native_root / ('case-%02d' % index)
        value = json.loads(inputs.bind(directory / 'report.json', row['report']))
        need(row['index'] == replayed['index'] == index
             and row['label'] == replayed['label'] == expected['label']
             and value['case'] == expected
             and value['status'] == 'PASS_EXACT_NATIVE_ALIAS_VIEW_AND_LIFETIME'
             and value['frames'] == replayed['frames']
             and value['complete_owner_captures'] == replayed['complete_owner_captures']
             and replayed['all_original84_word_fields_checked'] is True
             and replayed['all_original_full_graph_counts_and_pool_partition_checked'] is True
             and replayed['actual_full_storage_bytes_and_public_reads_replayed'] is True
             and replayed['final_release'] == value['after_last_release']['release'],
             'every native case belongs to its own complete earlier actual Owner/raw replay')
        events = [json.loads(line) for line in inputs.bind(directory / 'owner-captures.jsonl').splitlines()]
        need(len(events) == value['complete_owner_captures']
             and [item['index'] for item in events] == list(range(len(events))),
             'all complete original Owner capture events')
        endpoints = {C.encode(item['endpoint']) for item in events}
        rows.append(dict(directory=directory, value=value, endpoints=endpoints, replayed=replayed))
    return dict(loader=loader, bound=bound, cap=cap, outer=outer, native=native, pure=pure,
                rows=rows, receipts=receipts, complete_files=files,
                outer_pin=C.bytes_pin(outer_raw), native_pin=C.bytes_pin(native_raw),
                pure_pin=C.bytes_pin(pure_raw))

def verify(args):
    inputs = Inputs()
    inputs.add(C.source_manifest(HERE, args.source_manifest_sha256))
    observed = load_native(args, inputs)
    reference_source = args.reference_source.resolve(strict=True)
    inputs.add(C.source_manifest(reference_source, REFERENCE_MANIFEST))
    inputs.add(C.source_manifest(reference_source.parent / 'fixed_torch_ci_v2', FIXED_MANIFEST))
    reference = args.reference_execution.resolve(strict=True)
    inputs.bind(reference / 'report.json', args.reference_supervisor_sha256)
    reader = C.module(reference_source / 'read.py', 'half47_finite8_join_complete_reference_reader')
    reference_proof = reader.verify(SimpleNamespace(
        actual=reference, environment=args.environment, environment_sha256=args.environment_sha256,
        source_manifest_sha256=REFERENCE_MANIFEST))
    need(reference_proof['status'] ==
         'PASS_ALL_EIGHT_ACTUAL_REFERENCES_LIFECYCLES_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS'
         and reference_proof['cases'] == 8
         and reference_proof['audit'] == dict(process_attempts=0, Torch_import_attempts=0),
         'entire unchanged real fixedTorch8 reader, all original11, and complete17467/12567 custody')
    inputs.add(reference_proof['inputs'])
    actual = json.loads(inputs.bind(reference / 'reference/eight-report.json',
                                    reference_proof['original_actual_eight_report']))
    need(actual['cases'] == observed['bound'].population
         and actual['original_input_source_proof'] == observed['bound'].population_scope,
         'same whole original7497-byte recipe and exact eight input slots for both actual producers')
    native_fields = {
        'dtype', 'device', 'element_size', 'shape', 'strides', 'numel', 'storage_bytes',
        'storage_offset_elements', 'storage_offset_bytes', 'version', 'requires_grad',
        'is_leaf', 'is_view', 'grad_fn', 'grad_is_none', 'retains_grad', 'tensor_identity',
        'storage_identity', 'base_tensor_identity', 'native_version_identity',
        'native_public_token', 'native_node', 'logical', 'storage', 'owner'}
    equal_fields = (
        'dtype', 'device', 'element_size', 'shape', 'strides', 'numel', 'storage_bytes',
        'version', 'requires_grad', 'is_leaf', 'is_view', 'grad_is_none', 'retains_grad')
    results = []
    comparisons = 0
    raw_pairs = 0
    for native_row, reference_row in zip(observed['rows'], actual['rows']):
        value = native_row['value']
        case = value['case']
        index = case['index']
        need(reference_row['index'] == index and reference_row['spec'] == case
             and reference_row['accepted'] is True, 'same actual complete case on both sides')
        directory = native_row['directory']
        blobs = value['tensor_blobs']
        maps = {name: {} for name in ('Tensor', 'Storage')}
        reverse = {name: {} for name in maps}
        native_nodes = {}
        compared = 0
        compared_bytes = 0
        def relation(kind, native_id, torch_id):
            need(isinstance(native_id, str) and native_id.isdecimal() and int(native_id) > 0
                 and isinstance(torch_id, str) and torch_id.isdecimal() and int(torch_id) > 0,
                 'both actual identities are nonzero complete observed values')
            need(native_id not in maps[kind] or maps[kind][native_id] == torch_id,
                 'one native identity maps to the same actual Torch identity at every endpoint')
            need(torch_id not in reverse[kind] or reverse[kind][torch_id] == native_id,
                 'cross-process identity correspondence is one-to-one')
            maps[kind][native_id] = torch_id
            reverse[kind][torch_id] = native_id
        def tensor(left, right, retained=False, count=True):
            nonlocal compared, compared_bytes
            need(set(left) == native_fields | ({'observation'} if retained else set())
                 and set(right) == reader.TENSOR_FIELDS,
                 'all complete native and Torch Tensor fields are explicitly accounted for')
            for key in equal_fields:
                need(left[key] == right[key], 'actual native/Torch Tensor metadata: ' + key)
            need(left['storage_offset_elements'] == right['storage_offset']
                 and left['storage_offset_bytes'] == right['storage_offset'] * right['element_size']
                 and (left['grad_fn'] is not None) == right['history_present'],
                 'actual byte/element offset units and actual history presence')
            relation('Tensor', left['tensor_identity'], right['tensor_identity'])
            relation('Storage', left['storage_identity'], right['storage_identity'])
            if left['base_tensor_identity'] is None:
                need(right['base_tensor_identity'] is None, 'actual base absent on both sides')
            else:
                need(right['base_tensor_identity'] is not None, 'actual base present on both sides')
                relation('Tensor', left['base_tensor_identity'], right['base_tensor_identity'])
            need(type(left['native_node']) is int and left['native_node'] > 0
                 and type(left['native_version_identity']) is int and left['native_version_identity'] > 0,
                 'complete actual native Tensor node and Version token')
            token = left['native_public_token']
            need(token is None if retained else type(token) is int and token > 0,
                 'only a genuinely private retained base lacks a live public capability')
            identity = left['tensor_identity']
            pair = (left['native_node'], left['native_version_identity'])
            need(identity not in native_nodes or native_nodes[identity] == pair,
                 'actual native Tensor node and Version identity stay stable throughout its lifetime')
            native_nodes[identity] = pair
            need(C.encode(left['owner']) in native_row['endpoints'],
                 'complete Tensor observation is anchored to an actual full Owner capture')
            for name in ('logical', 'storage'):
                pin = left[name]
                need(set(pin) == {'path', 'bytes', 'sha256'}
                     and pin['path'] == 'tensor-blobs/' + pin['sha256'] + '.bin'
                     and blobs.get(pin['path']) == pin,
                     'native raw Tensor bytes belong to the complete original actual case')
                raw_native = inputs.bind(directory / pin['path'], pin)
                other = right[name]
                need(other['path'] == 'blobs/' + other['sha256'] + '.bin'
                     and actual['all_observed_blobs'].get(other['sha256']) == other,
                     'Torch raw Tensor bytes belong to the actual fixed reference process')
                raw_reference = inputs.bind(reference / 'reference/eight' / other['path'], other)
                need(raw_native == raw_reference and len(raw_native) == 4,
                     'every logical and complete four-byte Storage value equals actual fixed Torch')
                if count:
                    compared_bytes += len(raw_native)
            if count:
                compared += 1
        # This comparison does not pretend that native FE had an intermediate
        # Owner. Its source_initial is explicitly the post-atomic observed source.
        tensor(value['source_initial'], reference_row['input'], count=False)
        need([mark['label'] for mark in value['marks']] ==
             ['after-alias', 'after-fill-result-2', 'after-fill-source-3'],
             'all native mutation endpoints in their original order')
        for stage, mark in enumerate(value['marks']):
            target = reference_row['marks'][stage]
            for role in ('source', 'result'):
                tensor(mark[role], target[role])
        retained = value['after_source_release']
        target = reference_row['marks'][3]
        is_view = case['opcode'] == 111
        need(retained['actual_source_Tensor_retained'] is is_view
             and target['source_python_object_alive'] is is_view
             and target['result_python_object_alive'] is True,
             'actual source-first release agrees across complete native Owner and Torch weak references')
        tensor(retained['result'], target['result'])
        if is_view:
            need(retained['retained_base'] is not None and target['base'] is not None,
                 'the same actual base survives only while an owning view is alive')
            tensor(retained['retained_base'], target['base'], retained=True)
        else:
            need(retained['retained_base'] is None and target['base'] is None,
                 'detach/data actual lifetime contains no retained ViewInfo base')
        first = value['marks'][0]
        source_version = first['source']['native_version_identity']
        result_version = first['result']['native_version_identity']
        need((source_version != result_version) is (case['opcode'] == 55),
             'actual native Version tokens have the relation inferred from actual Torch writes')
        need(reference_row['version_relation_inferred_from_actual_mutations'][
                 'inference_not_a_direct_Torch_Version_identity'] is True,
             'Torch Version relation remains explicitly an inference, never a sampled internal identity')
        final = value['after_last_release']['release']
        need(final['all_actual_Tensors_Versions_Weak_Saved_Generator_Optimizer_released'] is True
             and final['only_original_descriptor_page_allocator_records_retained'] is True
             and final['owner_allocator_backing_released_claimed'] is False
             and final['full_process_heap_released_claimed'] is False
             and final['complete_original_pool_partition_checked'] is True
             and final['original_owner_check']['live_nodes'] == 0
             and final['original_owner_check']['public_nodes'] == []
             and reference_row['tracked_source_and_result_objects_released'] is True,
             'both actual final lifetimes complete while native descriptor allocator scope remains explicit')
        need(len(maps['Tensor']) == 2 and len(maps['Storage']) == 1
             and compared == (8 if is_view else 7),
             'every canonical lifecycle Tensor endpoint compared exactly once')
        comparisons += compared
        raw_pairs += 2 * compared
        results.append(dict(index=index, label=case['label'], dtype=case['dtype'],
            opcode=case['opcode'], same_frame_input_context=case['same_frame_factory'],
            complete_Tensor_endpoint_comparisons=compared,
            complete_logical_and_Storage_byte_pairs=2 * compared,
            complete_bytes_compared=compared_bytes,
            actual_identity_bijections=maps,
            actual_native_Version_tokens=dict(source=source_version, result=result_version),
            Torch_Version_relation_is_inferred_from_actual_writes=True,
            separate_initial_source_fields_also_compared=True,
            native_FE_intermediate_Owner_observed=False if case['same_frame_factory'] else None,
            source_first_release_and_final_release_both_match=True,
            native_original84_word_Owner_and_full_raw_replay_bound=native_row['replayed']))
    need(comparisons == 60 and raw_pairs == 120 and len(results) == 8,
         'all eight actual cases and all sixty complete canonical Tensor observations')
    inputs.unchanged()
    need(AUDIT == dict(process_attempts=0, Torch_import_attempts=0),
         'earliest join audit recorded no process or Torch attempt')
    return dict(schema='heptatorch.Half47.actual-native8-fixedTorch8-complete-join.v1',
        status='PASS_COMPLETE_ACTUAL_NATIVE8_FIXED_TORCH8_VALUES_METADATA_IDENTITIES_AND_LIFETIMES',
        cases=results, native_cases=8, reference_cases=8,
        complete_Tensor_endpoint_comparisons=60, complete_logical_and_Storage_byte_pairs=120,
        complete_actual_bytes_compared=480, native_frames=232, native_complete_Owner_captures=550,
        native_outer_report=observed['outer_pin'], native_report=observed['native_pin'],
        native_prior_independent_full_raw_pure_report=observed['pure_pin'],
        native_prior_independent_full_raw_pure_actual_processes=observed['receipts'],
        native_full_original_files_rebound=observed['complete_files'],
        reference_complete_semantic_reader=reference_proof,
        source_manifest_sha256=args.source_manifest_sha256,
        native_source_manifest_sha256=NATIVE_MANIFEST,
        reference_source_manifest_sha256=REFERENCE_MANIFEST,
        fixed_environment_path=str(args.environment.resolve(strict=True)),
        fixed_environment_sha256=args.environment_sha256,
        complete_inputs=inputs.rows, all_complete_original_inputs_unchanged=True,
        audit=AUDIT, native_executed=False, Torch_executed=False,
        expected_outputs_computed_on_host=False,
        earlier_native_pure_semantics_reexecuted_in_this_join=False,
        earlier_actual_native_pure_receipts_sources_and_every_input_rebound=True,
        actual_reference_rng_unchanged_verified=True,
        native_global_rng_captured_here=False, native_global_rng_equivalence_claimed=False,
        full_process_heap_coverage_claimed=False, original47_qualified=False,
        original239_sequential_qualified=False, original47_denominator=47, original239_denominator=239,
        fresh_twenty_layer_build_replayed_here=False, full_PyTorch_coverage_claimed=False,
        default_or_registry_promotion_claimed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('native-source', 'native-execution', 'reference-source', 'reference-execution',
                 'environment', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('native-supervisor-sha256', 'reference-supervisor-sha256',
                 'environment-sha256', 'source-manifest-sha256'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1,
         'actual join uses real unoptimized I S B flags')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        report = verify(args)
    except BaseException as error:
        report = dict(status='FAIL_PRESERVED_COMPLETE_NATIVE8_REFERENCE8_JOIN', audit=AUDIT,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            native_executed=False, Torch_executed=False,
            original47_qualified=False, original239_sequential_qualified=False)
    C.save(output / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'native_cases', 'reference_cases',
        'complete_Tensor_endpoint_comparisons', 'audit', 'error')}), flush=True)
    return 0 if report['status'].startswith('PASS_COMPLETE_ACTUAL_') else 1

if __name__ == '__main__':
    raise SystemExit(main())
